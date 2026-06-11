"""
backend/forum/forum_routes.py

Flask API routes for Phase 7 Community Forum.
"""

from flask import Blueprint, request, jsonify
from .forum_service import (
    create_post, get_posts, delete_post, 
    add_comment, get_comments, delete_comment, 
    toggle_reaction
)
from .moderation import check_content

forum_routes_bp = Blueprint("forum_routes", __name__, url_prefix="/api/forum")

@forum_routes_bp.route("/posts", methods=["GET"])
def fetch_posts():
    category = request.args.get("category", "All")
    posts = get_posts(category)
    return jsonify({"success": True, "posts": posts}), 200

@forum_routes_bp.route("/posts", methods=["POST"])
def new_post():
    data = request.get_json() or {}
    user_id = data.get("user_id")
    title = data.get("title", "")
    content = data.get("content", "")
    category = data.get("category", "General Discussion")
    is_anonymous = data.get("is_anonymous", False)
    
    if not all([user_id, title, content]):
        return jsonify({"success": False, "message": "Missing required fields."}), 400
        
    # Moderation Check
    if not check_content(title) or not check_content(content):
        return jsonify({"success": False, "message": "Post rejected: Contains flagged or abusive language."}), 400
        
    post_id = create_post(user_id, title, content, category, is_anonymous)
    if post_id:
        return jsonify({"success": True, "message": "Post created.", "post_id": post_id}), 201
    return jsonify({"success": False, "message": "Database error."}), 500

@forum_routes_bp.route("/posts/<int:post_id>", methods=["DELETE"])
def remove_post(post_id):
    delete_post(post_id)
    return jsonify({"success": True, "message": "Post deleted."}), 200

@forum_routes_bp.route("/posts/<int:post_id>/comments", methods=["GET"])
def fetch_comments(post_id):
    comments = get_comments(post_id)
    return jsonify({"success": True, "comments": comments}), 200

@forum_routes_bp.route("/posts/<int:post_id>/comments", methods=["POST"])
def new_comment(post_id):
    data = request.get_json() or {}
    user_id = data.get("user_id")
    content = data.get("content", "")
    is_anonymous = data.get("is_anonymous", False)
    
    if not all([user_id, content]):
        return jsonify({"success": False, "message": "Missing required fields."}), 400
        
    # Moderation Check
    if not check_content(content):
        return jsonify({"success": False, "message": "Comment rejected: Contains flagged or abusive language."}), 400
        
    comment_id = add_comment(post_id, user_id, content, is_anonymous)
    if comment_id:
        return jsonify({"success": True, "message": "Comment added.", "comment_id": comment_id}), 201
    return jsonify({"success": False, "message": "Database error."}), 500

@forum_routes_bp.route("/comments/<int:comment_id>", methods=["DELETE"])
def remove_comment(comment_id):
    delete_comment(comment_id)
    return jsonify({"success": True, "message": "Comment deleted."}), 200

@forum_routes_bp.route("/posts/<int:post_id>/react", methods=["POST"])
def react_to_post(post_id):
    data = request.get_json() or {}
    user_id = data.get("user_id")
    reaction_type = data.get("reaction_type", "like")
    
    if not user_id:
        return jsonify({"success": False, "message": "User ID required."}), 400
        
    action = toggle_reaction(post_id, user_id, reaction_type)
    return jsonify({"success": True, "action": action}), 200
