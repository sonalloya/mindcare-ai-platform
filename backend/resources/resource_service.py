"""
backend/resources/resource_service.py

Handles business logic for the Psychoeducational Resource Hub.
"""

from database import execute_query, execute_insert
import logging

logger = logging.getLogger(__name__)

def add_resource(title: str, description: str, category: str, resource_type: str, resource_url: str, thumbnail_url: str = None, language: str = 'English'):
    """Add a new educational resource."""
    query = """
        INSERT INTO resources (title, description, category, resource_type, resource_url, thumbnail_url, language)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """
    resource_id = execute_insert(query, (title, description, category, resource_type, resource_url, thumbnail_url, language))
    return resource_id

def get_all_resources():
    """Get all resources, ordered by latest first."""
    query = "SELECT * FROM resources ORDER BY created_at DESC"
    rows = execute_query(query)
    return [dict(row) for row in rows]

def delete_resource(resource_id: int):
    """Delete a resource by ID."""
    # First get the URLs so we can delete the physical files later if needed
    query = "SELECT resource_url, thumbnail_url FROM resources WHERE id = ?"
    rows = execute_query(query, (resource_id,))
    if not rows:
        return False, None
    
    execute_insert("DELETE FROM resources WHERE id = ?", (resource_id,))
    return True, dict(rows[0])

def log_resource_usage(user_id: int, resource_id: int):
    """Log that a user viewed a specific resource."""
    query = "INSERT INTO resource_usage (user_id, resource_id) VALUES (?, ?)"
    execute_insert(query, (user_id, resource_id))
    return True
