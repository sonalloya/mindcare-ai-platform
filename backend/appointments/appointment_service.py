"""
backend/appointments/appointment_service.py

Handles business logic for:
- Fetching counselors
- Booking, accepting, rejecting, rescheduling appointments
- Creating notifications
"""

from database import execute_query, execute_insert
import logging

logger = logging.getLogger(__name__)

# --- Counselors ---
def get_all_counselors():
    """Fetch all users with role 'counselor' and their profiles."""
    query = """
        SELECT u.id as user_id, u.name, u.email, cp.specialization, cp.availability
        FROM users u
        LEFT JOIN counselor_profiles cp ON u.id = cp.user_id
        WHERE u.role = 'counselor'
    """
    rows = execute_query(query)
    return [dict(r) for r in rows]


# --- Notifications ---
def create_notification(user_id: int, message: str):
    """Create a notification for a user."""
    execute_insert("INSERT INTO notifications (user_id, message) VALUES (?, ?)", (user_id, message))

def get_user_notifications(user_id: int):
    """Get all notifications for a user."""
    rows = execute_query(
        "SELECT id, message, is_read, created_at FROM notifications WHERE user_id = ? ORDER BY created_at DESC",
        (user_id,)
    )
    return [dict(r) for r in rows]

def mark_notifications_read(user_id: int):
    """Mark all notifications as read for a user."""
    execute_insert("UPDATE notifications SET is_read = 1 WHERE user_id = ?", (user_id,))


# --- Appointments ---
def book_appointment(student_id: int, counselor_id: int, date: str, time: str, reason: str):
    """Book a new appointment if the slot is free and valid."""
    from datetime import datetime
    
    # 1. Validate Date and Time
    try:
        dt = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
        if dt < datetime.now():
            return False, "Cannot book an appointment in the past."
            
        hour = dt.hour
        if hour < 9 or hour > 17:
            return False, "Appointments must be between 9:00 AM and 5:00 PM."
    except ValueError:
        return False, "Invalid date or time format."

    # 2. Check for double booking (Counselor level)
    existing_counselor = execute_query(
        "SELECT id FROM appointments WHERE counselor_id = ? AND appointment_date = ? AND appointment_time = ? AND status != 'Rejected'",
        (counselor_id, date, time)
    )
    if existing_counselor:
        return False, "This time slot is already booked for the counselor."
        
    # 3. Check for double booking (Student level)
    existing_student = execute_query(
        "SELECT id FROM appointments WHERE student_id = ? AND appointment_date = ? AND appointment_time = ? AND status != 'Rejected'",
        (student_id, date, time)
    )
    if existing_student:
        return False, "You already have an appointment booked at this time."
        
    app_id = execute_insert(
        """INSERT INTO appointments (student_id, counselor_id, appointment_date, appointment_time, reason) 
           VALUES (?, ?, ?, ?, ?)""",
        (student_id, counselor_id, date, time, reason)
    )
    
    if app_id:
        student = execute_query("SELECT name FROM users WHERE id=?", (student_id,))
        s_name = student[0]['name'] if student else "A student"
        create_notification(counselor_id, f"New appointment request from {s_name} on {date} at {time}.")
        return True, "Appointment requested successfully."
    return False, "Failed to book appointment."

def get_student_appointments(student_id: int):
    query = """
        SELECT a.id, a.appointment_date, a.appointment_time, a.reason, a.status, u.name as counselor_name
        FROM appointments a
        JOIN users u ON a.counselor_id = u.id
        WHERE a.student_id = ?
        ORDER BY a.appointment_date DESC, a.appointment_time DESC
    """
    return [dict(r) for r in execute_query(query, (student_id,))]

def get_counselor_appointments(counselor_id: int):
    query = """
        SELECT a.id, a.appointment_date, a.appointment_time, a.reason, a.status, a.student_id, u.name as student_name
        FROM appointments a
        JOIN users u ON a.student_id = u.id
        WHERE a.counselor_id = ?
        ORDER BY a.appointment_date DESC, a.appointment_time DESC
    """
    return [dict(r) for r in execute_query(query, (counselor_id,))]

def update_appointment_status(appointment_id: int, counselor_id: int, new_status: str):
    """Accept, Reject or Reschedule an appointment."""
    # Verify ownership
    app = execute_query("SELECT student_id, appointment_date, appointment_time FROM appointments WHERE id = ? AND counselor_id = ?", (appointment_id, counselor_id))
    if not app:
        return False, "Appointment not found or unauthorized."
        
    student_id = app[0]['student_id']
    date = app[0]['appointment_date']
    time = app[0]['appointment_time']
    
    execute_insert(
        "UPDATE appointments SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (new_status, appointment_id)
    )
    
    # Notify student
    counselor = execute_query("SELECT name FROM users WHERE id=?", (counselor_id,))
    c_name = counselor[0]['name'] if counselor else "Your counselor"
    msg = f"Your appointment on {date} at {time} with {c_name} has been {new_status.upper()}."
    create_notification(student_id, msg)
    
    return True, f"Status updated to {new_status}."

# --- Admin ---
def get_all_appointments():
    query = """
        SELECT a.id, a.appointment_date, a.appointment_time, a.status, 
               s.name as student_name, c.name as counselor_name
        FROM appointments a
        JOIN users s ON a.student_id = s.id
        JOIN users c ON a.counselor_id = c.id
        ORDER BY a.appointment_date DESC
    """
    return [dict(r) for r in execute_query(query)]
