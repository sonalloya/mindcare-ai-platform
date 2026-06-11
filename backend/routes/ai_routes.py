"""
routes/ai_routes.py — Flask blueprint for AI Chatbot API endpoints.

Endpoints:
    GET    /api/chat/sessions               - List sessions for user
    POST   /api/chat/sessions               - Create new session
    DELETE /api/chat/sessions/<session_id>  - Delete a session
    GET    /api/chat/sessions/<session_id>  - Get chat history
    POST   /api/chat/message                - Send message, get response
"""

from flask import Blueprint, request, jsonify
from database import execute_query
from ai.gemini_service import get_or_create_session, get_session_messages, generate_chat_response, delete_session

ai_routes_bp = Blueprint("ai_routes", __name__, url_prefix="/api/chat")


@ai_routes_bp.route("/sessions", methods=["GET"])
def list_sessions():
    """List all chat sessions for a given user."""
    user_id = request.args.get("user_id")
    if not user_id:
        return jsonify({"success": False, "message": "user_id required"}), 400
        
    rows = execute_query(
        "SELECT id, title, updated_at FROM chat_sessions WHERE user_id = ? ORDER BY updated_at DESC",
        (user_id,)
    )
    sessions = [{"id": r["id"], "title": r["title"], "updated_at": r["updated_at"]} for r in rows]
    return jsonify({"success": True, "sessions": sessions}), 200


@ai_routes_bp.route("/sessions", methods=["POST"])
def create_session():
    """Create a new chat session."""
    data = request.get_json() or {}
    user_id = data.get("user_id")
    if not user_id:
        return jsonify({"success": False, "message": "user_id required"}), 400
        
    # We use a custom insert here instead of get_or_create to explicitly force a new one
    from database import execute_insert
    session_id = execute_insert("INSERT INTO chat_sessions (user_id) VALUES (?)", (user_id,))
    return jsonify({"success": True, "session_id": session_id}), 201


@ai_routes_bp.route("/sessions/<int:session_id>", methods=["DELETE"])
def delete_session_route(session_id):
    data = request.get_json() or {}
    user_id = data.get("user_id")
    if not user_id:
        return jsonify({"success": False, "message": "user_id required"}), 400
        
    success = delete_session(session_id, user_id)
    if success:
        return jsonify({"success": True}), 200
    return jsonify({"success": False, "message": "Session not found or unauthorized"}), 404


@ai_routes_bp.route("/sessions/<int:session_id>/messages", methods=["GET"])
def get_messages(session_id):
    messages = get_session_messages(session_id)
    return jsonify({"success": True, "messages": messages}), 200


@ai_routes_bp.route("/message", methods=["POST"])
def send_message():
    data = request.get_json() or {}
    user_id = data.get("user_id")
    session_id = data.get("session_id")
    message = data.get("message")
    
    if not all([user_id, message]):
        return jsonify({"success": False, "message": "user_id and message required"}), 400
        
    # Create a session on the fly if none is provided
    if not session_id:
        session_id = get_or_create_session(user_id)
        
    ai_response = generate_chat_response(session_id, user_id, message)
    
    return jsonify({
        "success": True,
        "session_id": session_id,
        "response": ai_response
    }), 200
