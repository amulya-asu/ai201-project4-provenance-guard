"""
Signal 3: Personal Voice Detection
Detects personal, emotional, specific language (human) vs formal, abstract language (AI)
"""

import re


def evaluate_signal_3(text):
    """
    Evaluate text for personal voice and emotion.
    Returns score 0.0 (human-like) to 1.0 (AI-like)
    """
    text_lower = text.lower()

    # Strong human indicators (personal, emotional, specific)
    human_indicators = {
        "personal_pronouns": len(re.findall(r"\b(i|me|my|we|us|our)\b", text_lower)),
        "contractions": len(re.findall(r"\w+\'(s|t|d|m|re|ve|ll)", text_lower)),
        "emotional_words": sum(1 for word in [
            "remember", "felt", "realized", "noticed", "loved", "hated",
            "amazing", "terrible", "wonderful", "awful", "incredible"
        ] if word in text_lower),
        "specific_numbers": len(re.findall(r"\d+", text_lower)),
        "specific_examples": sum(1 for phrase in [
            "for example", "like when", "specifically", "such as", "in particular"
        ] if phrase in text_lower),
    }

    # AI indicators (formal, abstract, hedging)
    ai_indicators = {
        "formal_transitions": sum(1 for word in [
            "however", "furthermore", "moreover", "additionally",
            "ultimately", "essentially", "notably", "consequently"
        ] if word in text_lower),
        "hedging_language": sum(1 for phrase in [
            "it is important", "one could argue", "may be", "can be",
            "tends to", "likely to", "is believed"
        ] if phrase in text_lower),
        "abstract_nouns": sum(1 for word in [
            "concept", "framework", "approach", "methodology",
            "process", "system", "structure", "paradigm"
        ] if word in text_lower),
        "passive_voice": len(re.findall(r"\bwas\b|\bwere\b|\bbeing\b|\bby\b", text_lower)) // 3,
    }

    # Calculate totals
    human_score = sum(human_indicators.values())
    ai_score = sum(ai_indicators.values())

    if human_score + ai_score == 0:
        return 0.5

    # AI likelihood: higher AI indicators = higher score
    ai_likelihood = ai_score / (human_score + ai_score)

    return min(1.0, ai_likelihood)


def get_specificity_details(text):
    """Return detailed analysis."""
    return {
        "generic_indicators": {},
        "specific_indicators": {},
        "vagueness_score": evaluate_signal_3(text)
    }
