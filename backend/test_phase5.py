"""
test_phase5.py — Integration tests for Phase 5 Counseling Appointments
"""

import os
import sys
import tempfile
import sqlite3
import pytest

# Add backend directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from database import initialize_database, create_connection

@pytest.fixture
def client():
    # Setup a temporary database for testing
    db_fd, db_path = tempfile.mkstemp()
    os.environ["APP_ENV"] = "development"
    os.environ["DATABASE_PATH"] = db_path
    
    app = create_app()
    app.config["TESTING"] = True

    # Override config for tests
    from config import active_config
    active_config.DATABASE_PATH = db_path

    with app.test_client() as client:
        with app.app_context():
            initialize_database(db_path)
            
            # Seed test data
            conn = create_connection(db_path)
            cursor = conn.cursor()
            # Insert a student
            cursor.execute("INSERT INTO users (name, email, password, role) VALUES ('Test Student', 'student@test.com', 'hashed', 'student')")
            student_id = cursor.lastrowid
            
            # Insert a counselor
            cursor.execute("INSERT INTO users (name, email, password, role) VALUES ('Test Counselor', 'counselor@test.com', 'hashed', 'counselor')")
            counselor_id = cursor.lastrowid
            
            # Insert counselor profile
            cursor.execute("INSERT INTO counselor_profiles (user_id, specialization, availability) VALUES (?, 'Testing', '24/7')", (counselor_id,))
            conn.commit()
            conn.close()
            
            client.environ_base['student_id'] = student_id
            client.environ_base['counselor_id'] = counselor_id
            
        yield client

    os.close(db_fd)
    os.unlink(db_path)


def test_list_counselors(client):
    response = client.get("/api/appointments/counselors")
    assert response.status_code == 200
    data = response.get_json()
    assert data["success"] is True
    assert len(data["counselors"]) == 1
    assert data["counselors"][0]["name"] == "Test Counselor"

def test_book_and_double_booking(client):
    sid = client.environ_base['student_id']
    cid = client.environ_base['counselor_id']
    
    payload = {
        "student_id": sid,
        "counselor_id": cid,
        "date": "2030-01-01",
        "time": "10:00",
        "reason": "Test appointment"
    }
    
    # 1. Book first appointment
    response = client.post("/api/appointments/book", json=payload)
    assert response.status_code == 201
    assert response.get_json()["success"] is True
    
    # 2. Attempt double booking
    response = client.post("/api/appointments/book", json=payload)
    assert response.status_code == 400
    assert response.get_json()["success"] is False

def test_get_appointments(client):
    sid = client.environ_base['student_id']
    cid = client.environ_base['counselor_id']
    
    # Book
    client.post("/api/appointments/book", json={"student_id": sid, "counselor_id": cid, "date": "2030-02-01", "time": "11:00", "reason": "Test"})
    
    # Student view
    s_resp = client.get(f"/api/appointments/student/{sid}")
    assert s_resp.get_json()["success"] is True
    assert len(s_resp.get_json()["appointments"]) == 1
    
    # Counselor view
    c_resp = client.get(f"/api/appointments/counselor/{cid}")
    assert c_resp.get_json()["success"] is True
    assert len(c_resp.get_json()["appointments"]) == 1

def test_update_status_and_notification(client):
    sid = client.environ_base['student_id']
    cid = client.environ_base['counselor_id']
    
    # Book
    client.post("/api/appointments/book", json={"student_id": sid, "counselor_id": cid, "date": "2030-03-01", "time": "14:00", "reason": "Test"})
    
    # Get appointment ID
    c_resp = client.get(f"/api/appointments/counselor/{cid}")
    app_id = c_resp.get_json()["appointments"][0]["id"]
    
    # Update Status
    up_resp = client.put(f"/api/appointments/{app_id}/status", json={"counselor_id": cid, "status": "Accepted"})
    assert up_resp.status_code == 200
    
    # Verify status changed
    c_resp2 = client.get(f"/api/appointments/counselor/{cid}")
    assert c_resp2.get_json()["appointments"][0]["status"] == "Accepted"
    
    # Verify student notification
    n_resp = client.get(f"/api/notifications/{sid}")
    assert len(n_resp.get_json()["notifications"]) == 1
    assert "ACCEPTED" in n_resp.get_json()["notifications"][0]["message"]

if __name__ == "__main__":
    pytest.main(["-v", __file__])
