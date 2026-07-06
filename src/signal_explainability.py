"""
Signal Explainability: Identify suspicious AI parts in text
Breaks down text into sentences and flags likely AI-generated sections
"""

import re
from 1 import evaluate_semantic_signal
from 2 import evaluate_stylometric_signal
from 3 import evaluate_signal_3


def tokenize_sentences(text):
    """Split text into sentences while preserving original text."""
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s.strip() for s in sentences if s.strip()]


def analyze_sentence(sentence):
    """Analyze a single sentence for AI likelihood."""
    if len(sentence.split()) < 3:
        return 0.3  # Too short to analyze reliably

    # Quick sentence-level checks
    formal_words = ["however", "moreover", "furthermore", "ultimately",
                   "essentially", "notably", "consequently", "therefore"]
    personal_words = ["i", "me", "my", "we", "our", "you"]

    formal_count = sum(1 for word in formal_words if word in sentence.lower())
    personal_count = sum(1 for word in personal_words if word in sentence.lower())

    # Contractions indicator
    contractions = len(re.findall(r"\w+\'[a-z]+", sentence.lower()))

    # Calculate likelihood (0.0 = human, 1.0 = AI)
    if formal_count > 1:
        return 0.8
    if personal_count > 0 or contractions > 0:
        return 0.2
    if formal_count == 1:
        return 0.5
    return 0.4


def analyze_paragraph(paragraph):
    """Analyze a paragraph for AI likelihood."""
    sentences = tokenize_sentences(paragraph)

    if not sentences:
        return {
            "paragraph": paragraph,
            "ai_score": 0.5,
            "sentences": [],
            "confidence": "low"
        }

    sentence_scores = []
    for sentence in sentences:
        score = analyze_sentence(sentence)
        sentence_scores.append({
            "text": sentence,
            "ai_score": score,
            "confidence": get_confidence_level(score)
        })

    avg_score = sum(s["ai_score"] for s in sentence_scores) / len(sentence_scores)

    return {
        "paragraph": paragraph,
        "ai_score": avg_score,
        "sentences": sentence_scores,
        "confidence": get_confidence_level(avg_score),
        "highest_risk": max(sentence_scores, key=lambda x: x["ai_score"]) if sentence_scores else None
    }


def get_confidence_level(score):
    """Convert score to confidence label."""
    if score < 0.35:
        return "HUMAN"
    elif score < 0.65:
        return "MIXED"
    else:
        return "AI"


def explain_text(text):
    """
    Analyze text and return suspicious AI parts with explanations.
    Returns detailed breakdown by paragraph and sentence.
    """
    paragraphs = text.split('\n\n')

    analysis = {
        "overall_score": 0.0,
        "paragraphs": [],
        "suspicious_sections": [],
        "human_sections": [],
        "summary": ""
    }

    paragraph_scores = []

    for i, para in enumerate(paragraphs):
        if not para.strip():
            continue

        para_analysis = analyze_paragraph(para)
        paragraph_scores.append(para_analysis["ai_score"])

        # Mark paragraphs
        para_analysis["paragraph_num"] = i + 1

        analysis["paragraphs"].append(para_analysis)

        # Collect suspicious sections
        if para_analysis["ai_score"] > 0.65:
            analysis["suspicious_sections"].append({
                "type": "paragraph",
                "number": i + 1,
                "score": para_analysis["ai_score"],
                "text": para[:100] + "..." if len(para) > 100 else para,
                "reason": "High formal language / Low personal voice"
            })

        # Collect human sections
        if para_analysis["ai_score"] < 0.40:
            analysis["human_sections"].append({
                "type": "paragraph",
                "number": i + 1,
                "score": para_analysis["ai_score"],
                "text": para[:100] + "..." if len(para) > 100 else para,
                "reason": "Strong personal voice / Conversational tone"
            })

        # Suspicious sentences within paragraphs
        for sent in para_analysis["sentences"]:
            if sent["ai_score"] > 0.70:
                analysis["suspicious_sections"].append({
                    "type": "sentence",
                    "paragraph": i + 1,
                    "score": sent["ai_score"],
                    "text": sent["text"],
                    "reason": "Formal transitions or corporate language"
                })

    # Calculate overall score
    if paragraph_scores:
        analysis["overall_score"] = sum(paragraph_scores) / len(paragraph_scores)

    # Generate summary
    suspicious_count = len(analysis["suspicious_sections"])
    human_count = len(analysis["human_sections"])

    if analysis["overall_score"] < 0.40:
        analysis["summary"] = f"HUMAN-LIKE text with {suspicious_count} suspicious parts detected"
    elif analysis["overall_score"] < 0.60:
        analysis["summary"] = f"MIXED signals: {human_count} human sections, {suspicious_count} AI-suspected parts"
    else:
        analysis["summary"] = f"AI-SUSPECTED text with {human_count} human-like sections"

    return analysis


def format_explanation(explanation):
    """Format explanation for display."""
    output = []

    output.append("=" * 70)
    output.append("TEXT ANALYSIS: SUSPECTED AI PARTS HIGHLIGHTED")
    output.append("=" * 70)

    output.append(f"\nOverall AI Score: {explanation['overall_score']:.3f}")
    output.append(f"Assessment: {explanation['summary']}\n")

    # Suspicious sections
    if explanation["suspicious_sections"]:
        output.append("SUSPICIOUS SECTIONS (Likely AI):")
        output.append("-" * 70)
        for i, section in enumerate(explanation["suspicious_sections"][:5], 1):
            output.append(f"\n[{i}] {section['type'].upper()} - AI Score: {section['score']:.3f}")
            output.append(f"    Reason: {section['reason']}")
            output.append(f"    Text: {section['text']}")
    else:
        output.append("No suspicious AI sections detected.\n")

    # Human sections
    if explanation["human_sections"]:
        output.append("\n\nHUMAN-LIKE SECTIONS (Personal Voice):")
        output.append("-" * 70)
        for i, section in enumerate(explanation["human_sections"][:5], 1):
            output.append(f"\n[{i}] {section['type'].upper()} - Human Score: {1-section['score']:.3f}")
            output.append(f"    Reason: {section['reason']}")
            output.append(f"    Text: {section['text']}")
    else:
        output.append("\n\nNo strongly human-like sections detected.\n")

    output.append("\n" + "=" * 70)

    return "\n".join(output)
