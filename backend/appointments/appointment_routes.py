"""
backend/appointments/appointment_routes.py

Flask API routes for Phase 5 Counseling features.
"""

from flask import Blueprint, request, jsonify
from .appointment_service import (
    get_all_counselors, book_appointment, get_student_appointments, 
    get_counselor_appointments, update_appointment_status, get_all_appointments,
    get_user_notifications, mark_notifications_read
)

appointment_routes_bp = Blueprint("appointment_routes", __name__, url_prefix="/api/appointments")
notification_routes_bp = Blueprint("notification_routes", __name__, url_prefix="/api/notifications")

# --- Counselors ---
@appointment_routes_bp.route("/counselors", methods=["GET"])
def list_counselors():
    counselors = get_all_counselors()
    return jsonify({"success": True, "counselors": counselors}), 200

# --- Appointments ---
@appointment_routes_bp.route("/book", methods=["POST"])
def book():
    data = request.get_json() or {}
    student_id = data.get("student_id")
    counselor_id = data.get("counselor_id")
    date = data.get("date")
    time = data.get("time")
    reason = data.get("reason", "")
    
    if not all([student_id, counselor_id, date, time]):
        return jsonify({"success": False, "message": "Missing required fields"}), 400
        
    success, msg = book_appointment(student_id, counselor_id, date, time, reason)
    return jsonify({"success": success, "message": msg}), 201 if success else 400

@appointment_routes_bp.route("/student/<int:student_id>", methods=["GET"])
def get_student_apps(student_id):
    apps = get_student_appointments(student_id)
    return jsonify({"success": True, "appointments": apps}), 200

@appointment_routes_bp.route("/counselor/<int:counselor_id>", methods=["GET"])
def get_counselor_apps(counselor_id):
    apps = get_counselor_appointments(counselor_id)
    return jsonify({"success": True, "appointments": apps}), 200

@appointment_routes_bp.route("/all", methods=["GET"])
def get_admin_apps():
    apps = get_all_appointments()
    return jsonify({"success": True, "appointments": apps}), 200

@appointment_routes_bp.route("/<int:appointment_id>/status", methods=["PUT"])
def update_status(appointment_id):
    data = request.get_json() or {}
    counselor_id = data.get("counselor_id")
    status = data.get("status")
    
    if not all([counselor_id, status]):
        return jsonify({"success": False, "message": "counselor_id and status required"}), 400
        
    success, msg = update_appointment_status(appointment_id, counselor_id, status)
    return jsonify({"success": success, "message": msg}), 200 if success else 400

# --- Notifications ---
@notification_routes_bp.route("/<int:user_id>", methods=["GET"])
def get_notifications(user_id):
    notifs = get_user_notifications(user_id)
    return jsonify({"success": True, "notifications": notifs}), 200

@notification_routes_bp.route("/<int:user_id>/read", methods=["POST"])
def mark_read(user_id):
    mark_notifications_read(user_id)
    return jsonify({"success": True}), 200
