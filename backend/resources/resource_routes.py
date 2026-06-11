"""
backend/resources/resource_routes.py

Flask API routes for Phase 6 Resource Hub.
"""

import os
import uuid
from flask import Blueprint, request, jsonify, send_from_directory, current_app
from werkzeug.utils import secure_filename
from .resource_service import add_resource, get_all_resources, delete_resource, log_resource_usage

resource_routes_bp = Blueprint("resource_routes", __name__, url_prefix="/api/resources")
upload_routes_bp = Blueprint("upload_routes", __name__, url_prefix="/api/uploads")

# --- Helper for file uploads ---
def save_uploaded_file(file_obj) -> str:
    """Saves a file to UPLOAD_FOLDER and returns the saved filename."""
    if not file_obj or file_obj.filename == '':
        return None
    
    filename = secure_filename(file_obj.filename)
    # Append UUID to prevent collisions
    unique_filename = f"{uuid.uuid4().hex}_{filename}"
    save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
    file_obj.save(save_path)
    return unique_filename

# --- Uploads Serving ---
@upload_routes_bp.route("/<filename>")
def serve_upload(filename):
    """Serve a file from the uploads directory."""
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)

# --- Resource Management ---
@resource_routes_bp.route("", methods=["GET"])
def list_resources():
    """List all resources."""
    resources = get_all_resources()
    return jsonify({"success": True, "resources": resources}), 200

@resource_routes_bp.route("", methods=["POST"])
def create_resource():
    """
    Create a new resource. Can accept form-data with files.
    Fields: title, description, category, resource_type, language, resource_url (if external link).
    Files: file (for PDF/Video/Audio), thumbnail (optional).
    """
    # Use request.form for multipart/form-data
    title = request.form.get("title")
    description = request.form.get("description", "")
    category = request.form.get("category", "General")
    resource_type = request.form.get("resource_type", "Article")
    language = request.form.get("language", "English")
    
    # Handle files
    resource_url = request.form.get("resource_url", "")
    file_obj = request.files.get("file")
    if file_obj:
        saved_filename = save_uploaded_file(file_obj)
        if saved_filename:
            # Construct a relative URL or just store filename and prepend in frontend
            resource_url = f"/api/uploads/{saved_filename}"

    thumbnail_url = request.form.get("thumbnail_url", "")
    thumb_obj = request.files.get("thumbnail")
    if thumb_obj:
        saved_thumb = save_uploaded_file(thumb_obj)
        if saved_thumb:
            thumbnail_url = f"/api/uploads/{saved_thumb}"

    if not title or not resource_url:
        return jsonify({"success": False, "message": "Title and Resource File/URL are required."}), 400

    resource_id = add_resource(title, description, category, resource_type, resource_url, thumbnail_url, language)
    if resource_id:
        return jsonify({"success": True, "message": "Resource created successfully", "id": resource_id}), 201
    return jsonify({"success": False, "message": "Failed to create resource"}), 500

@resource_routes_bp.route("/<int:resource_id>", methods=["DELETE"])
def remove_resource(resource_id):
    """Delete a resource."""
    success, file_info = delete_resource(resource_id)
    if success:
        # Optionally delete physical files
        if file_info:
            upload_dir = current_app.config['UPLOAD_FOLDER']
            res_url = file_info.get("resource_url", "")
            thumb_url = file_info.get("thumbnail_url", "")
            
            if res_url and res_url.startswith("/api/uploads/"):
                try:
                    os.remove(os.path.join(upload_dir, res_url.split("/")[-1]))
                except Exception:
                    pass
            if thumb_url and thumb_url.startswith("/api/uploads/"):
                try:
                    os.remove(os.path.join(upload_dir, thumb_url.split("/")[-1]))
                except Exception:
                    pass
        return jsonify({"success": True, "message": "Resource deleted."}), 200
    return jsonify({"success": False, "message": "Resource not found or could not be deleted."}), 404

# --- Usage Tracking ---
@resource_routes_bp.route("/<int:resource_id>/view", methods=["POST"])
def log_view(resource_id):
    """Log a view event for a resource."""
    data = request.get_json() or {}
    user_id = data.get("user_id")
    if not user_id:
        return jsonify({"success": False, "message": "User ID required."}), 400
        
    log_resource_usage(user_id, resource_id)
    return jsonify({"success": True}), 200
