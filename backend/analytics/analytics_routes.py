"""
backend/analytics/analytics_routes.py

Flask API routes for Phase 8 Analytics Dashboard.
"""

from flask import Blueprint, jsonify
from .analytics_service import get_student_metrics, get_counselor_metrics, get_admin_summary, get_export_data

analytics_routes_bp = Blueprint("analytics_routes", __name__, url_prefix="/api/analytics")

@analytics_routes_bp.route("/student/<int:user_id>", methods=["GET"])
def student_analytics(user_id):
    data = get_student_metrics(user_id)
    return jsonify({"success": True, "data": data}), 200

@analytics_routes_bp.route("/counselor/<int:counselor_id>", methods=["GET"])
def counselor_analytics(counselor_id):
    data = get_counselor_metrics(counselor_id)
    return jsonify({"success": True, "data": data}), 200

@analytics_routes_bp.route("/admin/summary", methods=["GET"])
def admin_analytics():
    data = get_admin_summary()
    return jsonify({"success": True, "data": data}), 200

@analytics_routes_bp.route("/export/data", methods=["GET"])
def export_analytics():
    data = get_export_data()
    return jsonify({"success": True, "data": data}), 200
