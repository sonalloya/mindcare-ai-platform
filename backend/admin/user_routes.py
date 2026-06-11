"""
backend/admin/user_routes.py

Flask API routes for User Management.
"""

from flask import Blueprint, request, jsonify
from .user_service import get_all_users, add_counselor, delete_counselor

user_routes_bp = Blueprint("user_routes", __name__, url_prefix="/api/admin")

@user_routes_bp.route("/users", methods=["GET"])
def get_users():
    users = get_all_users()
    return jsonify({"success": True, "users": users}), 200

@user_routes_bp.route("/counselors", methods=["POST"])
def create_counselor():
    data = request.get_json()
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    specialization = data.get("specialization")

    if not all([name, email, password]):
        return jsonify({"success": False, "message": "Missing required fields."}), 400

    if len(password) < 6:
        return jsonify({"success": False, "message": "Password must be at least 6 characters."}), 400

    result = add_counselor(name, email, password, specialization)
    return jsonify(result), 200 if result["success"] else 400

@user_routes_bp.route("/counselors/<int:user_id>", methods=["DELETE"])
def remove_counselor(user_id):
    result = delete_counselor(user_id)
    return jsonify(result), 200 if result["success"] else 400
