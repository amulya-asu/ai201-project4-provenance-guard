import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key) if api_key else None

LLM_INDICATORS = [
    "furthermore",
    "moreover",
    "in conclusion",
    "in addition",
    "it is important to note",
    "to summarize",
    "on the other hand",
    "therefore",
    "however",
    "ultimately",
    "hence",
    "subsequently",
    "correspondingly",
    "notably",
    "significantly",
    "essentially",
    "fundamentally",
    "admittedly",
]


def evaluate_semantic_signal(text):
    """
    Evaluate text using semantic features.
    Returns a score between 0.0 (confident human) and 1.0 (confident AI).

    Detects:
    - Personal voice (contractions, first person) = Human
    - Formal patterns, hedging, transitions = AI
    """
    text_lower = text.lower()
    words = text_lower.split()

    # Count different types of patterns
    import re
    personal_words = len(re.findall(r"\b(i've|i'm|i'd|i'll|i|me|my|we|our)\b", text_lower))
    contractions = len(re.findall(r"\b\w+\'[a-z]+\b", text_lower))

    formal_transitions = sum(1 for phrase in [
        "furthermore", "moreover", "in addition", "additionally",
        "in conclusion", "to summarize", "ultimately", "therefore",
        "however", "on the other hand", "subsequently"
    ] if phrase in text_lower)

    hedging = sum(1 for phrase in [
        "it is important to note", "one could argue", "it could be argued",
        "it is worth noting", "it is often said"
    ] if phrase in text_lower)

    # Calculate scores
    personal_score = personal_words + contractions
    formal_score = formal_transitions + (hedging * 2)

    if personal_score + formal_score == 0:
        return 0.5

    ai_likelihood = formal_score / (personal_score + formal_score)
    return min(1.0, ai_likelihood)


def count_transition_indicators(text):
    """Count occurrences of common LLM transition words (for analysis)."""
    text_lower = text.lower()
    count = 0
    for indicator in LLM_INDICATORS:
        count += text_lower.count(indicator)
    return count
