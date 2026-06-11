"""
ai/mood_detector.py — Simple keyword-based mood classification.

Detects the primary mood from a user's message.
Valid moods: Happy, Sad, Stressed, Anxious, Burnout, Angry, Lonely, Neutral.
"""

import re

MOOD_MAP = {
    "Happy": [r"\bhappy\b", r"\bgreat\b", r"\bgood\b", r"\bexcited\b", r"\bwonderful\b", r"\bjoy\b"],
    "Sad": [r"\bsad\b", r"\bdepressed\b", r"\bdown\b", r"\bcrying\b", r"\bunhappy\b", r"\bmiserable\b"],
    "Stressed": [r"\bstress\b", r"\boverwhelmed\b", r"\bpressure\b", r"\btoo much\b", r"\btensed\b"],
    "Anxious": [r"\banxious\b", r"\bpanic\b", r"\bworry\b", r"\bworried\b", r"\bnervous\b", r"\bafraid\b"],
    "Burnout": [r"\bburnout\b", r"\bexhausted\b", r"\btired\b", r"\bno energy\b", r"\bdrained\b"],
    "Angry": [r"\bangry\b", r"\bmad\b", r"\bfrustrated\b", r"\bpissed\b", r"\bannoyed\b"],
    "Lonely": [r"\blonely\b", r"\balone\b", r"\bisolated\b", r"\bno friends\b", r"\bmiss\b"],
}

# Pre-compile for performance
COMPILED_MOODS = {
    mood: re.compile("|".join(keywords), re.IGNORECASE)
    for mood, keywords in MOOD_MAP.items()
}

def detect_mood(message: str) -> str:
    """
    Classify the message into one of the predefined moods.
    Returns the first matching mood, or "Neutral" if no match is found.
    """
    for mood, pattern in COMPILED_MOODS.items():
        if pattern.search(message):
            return mood
    return "Neutral"
