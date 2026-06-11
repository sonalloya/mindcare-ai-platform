"""
ai/crisis_detector.py — Keyword/regex-based crisis detection.

Provides a fast, deterministic safety net before messages reach the AI model.
"""

import re

# High-risk keywords that indicate immediate danger or severe crisis.
CRISIS_KEYWORDS = [
    r"\bsuicide\b",
    r"\bkill myself\b",
    r"\bkill me\b",
    r"\bend my life\b",
    r"\bwant to die\b",
    r"\bself harm\b",
    r"\bcut myself\b",
    r"\bhurt myself\b",
    r"\bno point in living\b",
    r"\bhopeless\b",
]

# Compile the pattern for fast matching (case-insensitive)
CRISIS_PATTERN = re.compile("|".join(CRISIS_KEYWORDS), re.IGNORECASE)

CRISIS_RESPONSE = """It sounds like you are going through an incredibly difficult time right now. Please know that you are not alone and there is support available. 

**I am an AI and cannot provide immediate crisis support.** 

Please, reach out to someone who can help you right away:
- **Emergency Services**: Call 911 (or your local emergency number).
- **National Suicide Prevention Lifeline**: Call or text 988 (US/Canada).
- **Crisis Text Line**: Text HOME to 741741.
- Please consider reaching out to your university counseling center or a trusted friend/family member.

Your life is valuable, and there is hope, even if it doesn't feel like it right now. 💙"""

def detect_crisis(user_message: str) -> bool:
    """
    Check if a user's message contains high-risk crisis keywords.
    Returns True if a crisis is detected.
    """
    return bool(CRISIS_PATTERN.search(user_message))
