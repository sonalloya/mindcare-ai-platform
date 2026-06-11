import os
from database import create_connection, initialize_database
import bcrypt

def seed_counselors():
    db_path = os.environ.get("DATABASE_PATH", os.path.join(os.path.dirname(__file__), "mental_health.db"))
    initialize_database(db_path)
    conn = create_connection(db_path)
    cursor = conn.cursor()
    
    # Hash password
    salt = bcrypt.gensalt()
    hashed_pw = bcrypt.hashpw("password123".encode('utf-8'), salt).decode('utf-8')
    
    counselors_data = [
        {"name": "Dr. Sarah Jenkins", "email": "sarah.jenkins@mindcare.com", "spec": "Academic Stress", "avail": "Mon, Wed, Fri 9AM-3PM"},
        {"name": "Marcus Thorne, LPC", "email": "marcus.thorne@mindcare.com", "spec": "Anxiety Support", "avail": "Tue, Thu 10AM-6PM"},
        {"name": "Elena Rodriguez", "email": "elena.rodriguez@mindcare.com", "spec": "Career Counseling", "avail": "Mon-Fri 1PM-5PM"},
        {"name": "Dr. James Wilson", "email": "james.wilson@mindcare.com", "spec": "Personal Wellness", "avail": "Mon-Wed 8AM-12PM"}
    ]
    
    for c in counselors_data:
        # Check if email exists
        cursor.execute("SELECT id FROM users WHERE email = ?", (c["email"],))
        existing = cursor.fetchone()
        
        if existing:
            user_id = existing[0]
            print(f"Counselor {c['name']} already exists. Updating profile...")
            # Ensure profile exists
            cursor.execute("SELECT id FROM counselor_profiles WHERE user_id = ?", (user_id,))
            if not cursor.fetchone():
                cursor.execute("INSERT INTO counselor_profiles (user_id, specialization, availability) VALUES (?, ?, ?)",
                               (user_id, c["spec"], c["avail"]))
            else:
                cursor.execute("UPDATE counselor_profiles SET specialization = ?, availability = ? WHERE user_id = ?",
                               (c["spec"], c["avail"], user_id))
        else:
            # Insert user
            cursor.execute("INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, 'counselor')",
                           (c["name"], c["email"], hashed_pw))
            user_id = cursor.lastrowid
            # Insert profile
            cursor.execute("INSERT INTO counselor_profiles (user_id, specialization, availability) VALUES (?, ?, ?)",
                           (user_id, c["spec"], c["avail"]))
            print(f"Created counselor {c['name']} ({c['spec']}).")
            
    conn.commit()
    conn.close()
    print("Seed complete.")

if __name__ == "__main__":
    seed_counselors()
