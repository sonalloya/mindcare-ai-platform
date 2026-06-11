"""
backend/forum/forum_service.py

Handles database operations for the community forum.
"""

from database import execute_query, execute_insert
import logging

logger = logging.getLogger(__name__)

def create_post(user_id: int, title: str, content: str, category: str, is_anonymous: bool):
    """Create a new forum post."""
    anon_val = 1 if is_anonymous else 0
    query = """
        INSERT INTO forum_posts (user_id, title, content, category, is_anonymous)
        VALUES (?, ?, ?, ?, ?)
    """
    return execute_insert(query, (user_id, title, content, category, anon_val))

def get_posts(category=None):
    """Fetch all posts, optionally filtered by category. Includes reaction counts and comment counts."""
    query = """
        SELECT p.id, p.title, p.content, p.category, p.is_anonymous, p.created_at, p.user_id,
               u.name as author_name,
               (SELECT COUNT(*) FROM forum_comments WHERE post_id = p.id) as comment_count,
               (SELECT COUNT(*) FROM forum_reactions WHERE post_id = p.id) as reaction_count
        FROM forum_posts p
        JOIN users u ON p.user_id = u.id
    """
    params = []
    if category and category != "All":
        query += " WHERE p.category = ?"
        params.append(category)
        
    query += " ORDER BY p.created_at DESC"
    rows = execute_query(query, tuple(params))
    
    posts = []
    for row in rows:
        post = dict(row)
        if post['is_anonymous']:
            post['author_name'] = "Anonymous Student"
        posts.append(post)
    return posts

def delete_post(post_id: int):
    """Delete a post by ID."""
    execute_insert("DELETE FROM forum_posts WHERE id = ?", (post_id,))
    return True

def add_comment(post_id: int, user_id: int, content: str, is_anonymous: bool):
    """Add a comment to a post."""
    anon_val = 1 if is_anonymous else 0
    query = "INSERT INTO forum_comments (post_id, user_id, content, is_anonymous) VALUES (?, ?, ?, ?)"
    return execute_insert(query, (post_id, user_id, content, anon_val))

def get_comments(post_id: int):
    """Get all comments for a post."""
    query = """
        SELECT c.id, c.content, c.is_anonymous, c.created_at, c.user_id, u.name as author_name
        FROM forum_comments c
        JOIN users u ON c.user_id = u.id
        WHERE c.post_id = ?
        ORDER BY c.created_at ASC
    """
    rows = execute_query(query, (post_id,))
    comments = []
    for row in rows:
        comment = dict(row)
        if comment['is_anonymous']:
            comment['author_name'] = "Anonymous Student"
        comments.append(comment)
    return comments

def delete_comment(comment_id: int):
    """Delete a comment."""
    execute_insert("DELETE FROM forum_comments WHERE id = ?", (comment_id,))
    return True

def toggle_reaction(post_id: int, user_id: int, reaction_type: str = 'like'):
    """Toggle a reaction on a post."""
    # Check if exists
    existing = execute_query(
        "SELECT id FROM forum_reactions WHERE post_id = ? AND user_id = ? AND reaction_type = ?",
        (post_id, user_id, reaction_type)
    )
    if existing:
        # Remove it
        execute_insert("DELETE FROM forum_reactions WHERE id = ?", (existing[0]['id'],))
        return "removed"
    else:
        # Add it
        execute_insert(
            "INSERT INTO forum_reactions (post_id, user_id, reaction_type) VALUES (?, ?, ?)",
            (post_id, user_id, reaction_type)
        )
        return "added"
