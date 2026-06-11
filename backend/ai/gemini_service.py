"""
ai/gemini_service.py — Core AI interactions using Google Gemini API.

Handles:
- Loading chat history for context memory (last 10 messages)
- Managing database state for chat sessions/messages/mood logs
- Intercepting crisis keywords
- Calling the Gemini API
"""

import os
import logging
import google.generativeai as genai

from database import execute_query, execute_insert
from ai.prompts import SYSTEM_PROMPT
from ai.crisis_detector import detect_crisis, CRISIS_RESPONSE
from ai.mood_detector import detect_mood

logger = logging.getLogger(__name__)

# Configure Gemini
# Fallback to a dummy key if not present (only for UI testing without real AI)
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    logger.warning("GEMINI_API_KEY not found. AI responses will be simulated.")


def get_or_create_session(user_id: int) -> int:
    """Return the most recent chat session for a user, or create a new one."""
    rows = execute_query(
        "SELECT id FROM chat_sessions WHERE user_id = ? ORDER BY updated_at DESC LIMIT 1",
        (user_id,)
    )
    if rows:
        return rows[0]["id"]
    
    # Create new
    session_id = execute_insert(
        "INSERT INTO chat_sessions (user_id) VALUES (?)",
        (user_id,)
    )
    return session_id


def get_session_messages(session_id: int) -> list[dict]:
    """Return all messages for a session, ordered by time."""
    rows = execute_query(
        "SELECT role, content FROM chat_messages WHERE session_id = ? ORDER BY id ASC",
        (session_id,)
    )
    return [{"role": r["role"], "content": r["content"]} for r in rows]


def delete_session(session_id: int, user_id: int) -> bool:
    """Delete a chat session (cascades to messages and mood_logs)."""
    # Verify ownership
    rows = execute_query("SELECT id FROM chat_sessions WHERE id = ? AND user_id = ?", (session_id, user_id))
    if not rows:
        return False
    
    execute_insert("DELETE FROM chat_sessions WHERE id = ?", (session_id,))
    return True


def _save_message(session_id: int, role: str, content: str):
    """Internal helper to save a chat message and update session timestamp."""
    execute_insert(
        "INSERT INTO chat_messages (session_id, role, content) VALUES (?, ?, ?)",
        (session_id, role, content)
    )
    execute_insert(
        "UPDATE chat_sessions SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (session_id,)
    )


def _save_mood(user_id: int, session_id: int, mood: str):
    """Log the detected mood to the database."""
    execute_insert(
        "INSERT INTO mood_logs (user_id, session_id, detected_mood) VALUES (?, ?, ?)",
        (user_id, session_id, mood)
    )


def generate_chat_response(session_id: int, user_id: int, user_message: str) -> str:
    """
    Process a user message and return the AI response.
    1. Check for crisis.
    2. Save user message.
    3. Detect & log mood.
    4. Fetch context.
    5. Call Gemini.
    6. Save AI message.
    """
    # 1. Save user message
    _save_message(session_id, "user", user_message)

    # 2. Mood detection
    mood = detect_mood(user_message)
    if mood != "Neutral":
        _save_mood(user_id, session_id, mood)

    # 3. Crisis interception
    if detect_crisis(user_message):
        _save_message(session_id, "ai", CRISIS_RESPONSE)
        return CRISIS_RESPONSE

    # 4. Fetch context (last 10 messages)
    history = get_session_messages(session_id)[-10:]
    
    # 5. Call Gemini
    if not GEMINI_API_KEY:
        # Simulation mode if no key is provided
        ai_msg = f"[SIMULATION: Gemini API Key missing] I hear that you're feeling {mood.lower() if mood != 'Neutral' else 'neutral'}. How can I support you?"
        _save_message(session_id, "ai", ai_msg)
        return ai_msg

    try:
        # Format history for Gemini SDK
        # user -> user, ai -> model
        contents = []
        for msg in history[:-1]:  # exclude the last user message we just appended above, we'll send it as current
            role = "user" if msg["role"] == "user" else "model"
            contents.append({"role": role, "parts": [msg["content"]]})
            
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            system_instruction=SYSTEM_PROMPT
        )
        
        chat = model.start_chat(history=contents)
        response = chat.send_message(user_message)
        ai_msg = response.text
        
    except Exception as e:
        logger.error(f"Gemini API error: {e}")
        ai_msg = "I'm having trouble connecting to my brain right now. Please try again in a moment."

    # 6. Save AI message
    _save_message(session_id, "ai", ai_msg)
    return ai_msg
