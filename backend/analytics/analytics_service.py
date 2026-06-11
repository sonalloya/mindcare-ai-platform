"""
backend/analytics/analytics_service.py

SQL aggregations for Phase 8: Analytics Dashboard.
"""

from database import execute_query

def get_student_metrics(user_id: int):
    """Get personal metrics for a student."""
    chats = execute_query("SELECT COUNT(*) as cnt FROM chat_sessions WHERE user_id = ?", (user_id,))
    appts = execute_query("SELECT COUNT(*) as cnt FROM appointments WHERE student_id = ?", (user_id,))
    res_views = execute_query("SELECT COUNT(*) as cnt FROM resource_usage WHERE user_id = ?", (user_id,))
    posts = execute_query("SELECT COUNT(*) as cnt FROM forum_posts WHERE user_id = ?", (user_id,))
    
    return {
        "chats": chats[0]['cnt'] if chats else 0,
        "appointments": appts[0]['cnt'] if appts else 0,
        "resources_viewed": res_views[0]['cnt'] if res_views else 0,
        "forum_posts": posts[0]['cnt'] if posts else 0
    }

def get_counselor_metrics(counselor_id: int):
    """Get metrics relevant to a counselor."""
    total_reqs = execute_query("SELECT COUNT(*) as cnt FROM appointments WHERE counselor_id = ?", (counselor_id,))
    accepted = execute_query("SELECT COUNT(*) as cnt FROM appointments WHERE counselor_id = ? AND status IN ('Accepted', 'Completed')", (counselor_id,))
    
    # Generic platform-wide mood trends (anonymized)
    moods = execute_query("SELECT detected_mood, COUNT(*) as cnt FROM mood_logs GROUP BY detected_mood")
    mood_data = {m['detected_mood']: m['cnt'] for m in moods}
    
    return {
        "total_requests": total_reqs[0]['cnt'] if total_reqs else 0,
        "accepted_appointments": accepted[0]['cnt'] if accepted else 0,
        "mood_distribution": mood_data
    }

def get_admin_summary():
    """Get comprehensive system-wide analytics for Admin."""
    totals = {
        "students": (execute_query("SELECT COUNT(*) as cnt FROM users WHERE role = 'student'") or [{'cnt':0}])[0]['cnt'],
        "counselors": (execute_query("SELECT COUNT(*) as cnt FROM users WHERE role = 'counselor'") or [{'cnt':0}])[0]['cnt'],
        "chat_sessions": (execute_query("SELECT COUNT(*) as cnt FROM chat_sessions") or [{'cnt':0}])[0]['cnt'],
        "appointments": (execute_query("SELECT COUNT(*) as cnt FROM appointments") or [{'cnt':0}])[0]['cnt'],
        "resources": (execute_query("SELECT COUNT(*) as cnt FROM resources") or [{'cnt':0}])[0]['cnt'],
        "forum_posts": (execute_query("SELECT COUNT(*) as cnt FROM forum_posts") or [{'cnt':0}])[0]['cnt'],
    }
    
    # 1. Mood Distribution
    mood_rows = execute_query("SELECT detected_mood as name, COUNT(*) as value FROM mood_logs GROUP BY detected_mood")
    moods = [dict(r) for r in mood_rows]
    
    # 2. Appointment Status
    appt_rows = execute_query("SELECT status as name, COUNT(*) as value FROM appointments GROUP BY status")
    appts = [dict(r) for r in appt_rows]
    
    # 3. Resource Category Usage
    res_rows = execute_query("""
        SELECT r.category as name, COUNT(u.id) as value 
        FROM resources r
        LEFT JOIN resource_usage u ON r.id = u.resource_id
        GROUP BY r.category
    """)
    resources = [dict(r) for r in res_rows]
    
    # 4. Monthly Platform Activity
    # Group appointments by month
    monthly_rows = execute_query("""
        SELECT strftime('%Y-%m', appointment_date) as month, COUNT(*) as value
        FROM appointments
        GROUP BY month
        ORDER BY month
    """)
    monthly = [dict(r) for r in monthly_rows]
    
    # 5. Forum Activity (Posts vs Comments)
    forum = {
        "posts": totals["forum_posts"],
        "comments": (execute_query("SELECT COUNT(*) as cnt FROM forum_comments") or [{'cnt':0}])[0]['cnt'],
        "reactions": (execute_query("SELECT COUNT(*) as cnt FROM forum_reactions") or [{'cnt':0}])[0]['cnt']
    }
    
    return {
        "totals": totals,
        "charts": {
            "moods": moods,
            "appointments": appts,
            "resources": resources,
            "monthly": monthly,
            "forum": forum
        }
    }

def get_export_data():
    """Return raw aggregated data for CSV/Excel export without PII."""
    rows = execute_query("""
        SELECT 
            strftime('%Y-%m', created_at) as month,
            role,
            COUNT(*) as user_count
        FROM users
        GROUP BY month, role
    """)
    # Also grab appointment counts per month
    appts = execute_query("""
        SELECT 
            strftime('%Y-%m', appointment_date) as month,
            status,
            COUNT(*) as count
        FROM appointments
        GROUP BY month, status
    """)
    return {
        "users": [dict(r) for r in rows],
        "appointments": [dict(r) for r in appts]
    }
