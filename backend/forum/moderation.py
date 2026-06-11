"""
backend/forum/moderation.py

Simple keyword-based content moderation to detect abusive language.
"""

import re

# A basic sample list of flagged words for demonstration purposes.
BANNED_WORDS = {
    "hate", "stupid", "idiot", "kill", "die", "ugly", "loser", 
    "dumb", "moron", "worthless", "pathetic", "trash"
}

def check_content(text: str) -> bool:
    """
    Checks the text against a list of banned words.
    Returns True if the content is clean (no banned words).
    Returns False if banned words are detected.
    """
    if not text:
        return True
        
    # Convert to lowercase and find words
    words = re.findall(r'\b\w+\b', text.lower())
    
    for word in words:
        if word in BANNED_WORDS:
            return False
            
    return True
