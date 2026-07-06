#!/usr/bin/env python3
"""
Test the explainability endpoint - shows suspected AI parts in text
"""

import requests
import json

API_BASE = "http://localhost:5000"

# Test with the AI text that fooled our system
test_texts = [
    {
        "name": "AI-Generated (Polished)",
        "text": """Some days feel like they're blending into each other. You wake up, hope to be productive, and somehow end up repeating the same loop. It's frustrating — especially when you're trying hard to fix something in your life or move toward a dream, yet nothing seems to change.

Big goals and big problems can feel overwhelming, but most of the time the issue isn't effort — it's direction. We push and push, but without a clear path, even our best attempts don't get us anywhere. It's like applying force without a vector: energy with no direction.

In software terms, it's a bit like "verification and validation." You can work endlessly, but if you're not checking whether you're moving in the right direction, progress becomes accidental instead of intentional."""
    },
    {
        "name": "Human-Written (Original)",
        "text": """Everyday is becoming the same. I wish I could be more productive, and this loop goes on and on.

Problems and Dreams might be big but to solve them we need to divide them and choose the best options to get closer to solve a problem or fulfil our dream. There might be the time where we have thought we gave all our efforts yet still not get results. Well this may be because of not knowing the "path". The path here I refer to is the path we move.

Just the simple physics word "vector". Consider both your direction and efforts to your goal."""
    }
]

print("=" * 80)
print("EXPLAINABILITY TEST - Suspected AI Parts Detection")
print("=" * 80)

for test in test_texts:
    print(f"\n\nTesting: {test['name']}")
    print("-" * 80)

    try:
        response = requests.post(
            f"{API_BASE}/explain",
            json={"text": test["text"]},
            timeout=10
        )

        result = response.json()

        print(f"Overall AI Score: {result['overall_score']:.3f}")
        print(f"Summary: {result['summary']}")
        print(f"Paragraphs analyzed: {result['paragraph_count']}")

        if result['suspicious_sections']:
            print(f"\nSuspicious AI-Like Parts ({len(result['suspicious_sections'])} found):")
            for i, section in enumerate(result['suspicious_sections'][:3], 1):
                print(f"  [{i}] AI Score: {section['score']:.3f}")
                print(f"      Text: {section['text'][:60]}...")

        else:
            print("\nNo suspicious AI sections detected")

        if result['human_sections']:
            print(f"\nHuman-Like Parts ({len(result['human_sections'])} found):")
            for i, section in enumerate(result['human_sections'][:3], 1):
                print(f"  [{i}] Human Score: {1 - section['score']:.3f}")
                print(f"      Text: {section['text'][:60]}...")
        else:
            print("\nNo strongly human-like sections detected")

    except Exception as e:
        print(f"Error: {e}")

print("\n" + "=" * 80)
print("ENDPOINT USAGE:")
print("=" * 80)
print("""
POST /explain
{
    "text": "Your text here..."
}

Response:
{
    "overall_score": 0.35,
    "summary": "HUMAN-LIKE text with 0 suspicious parts detected",
    "suspicious_sections": [...],
    "human_sections": [...],
    "paragraph_count": 3
}
""")

