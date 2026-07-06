# Explainability Feature: Suspected AI Parts Detection

## Overview

The system now includes a detailed explainability layer that identifies and highlights suspected AI-generated sections within text, providing transparency into the detection process.

## New API Endpoint: `/explain`

### Request
```json
POST /explain
{
    "text": "Your text here..."
}
```

### Response
```json
{
    "overall_score": 0.35,
    "summary": "HUMAN-LIKE text with 0 suspicious parts detected",
    "suspicious_sections": [
        {
            "type": "sentence",
            "paragraph": 2,
            "score": 0.75,
            "text": "Moreover, this comprehensive approach...",
            "reason": "Formal transitions or corporate language"
        }
    ],
    "human_sections": [
        {
            "type": "paragraph",
            "number": 1,
            "score": 0.15,
            "text": "I remember when I first started...",
            "reason": "Strong personal voice / Conversational tone"
        }
    ],
    "paragraph_count": 5
}
```

## How It Works

### 1. **Sentence-Level Analysis**
- Breaks text into sentences
- Analyzes each sentence for AI markers:
  - Formal transitions: "however", "moreover", "furthermore"
  - Personal indicators: "I", "we", "my", contractions
  - Corporate language patterns
  - Sentence length and complexity

### 2. **Paragraph-Level Analysis**
- Groups sentences by paragraph
- Calculates average AI likelihood per paragraph
- Identifies "suspicious sections" (score > 0.65)
- Identifies "human sections" (score < 0.40)

### 3. **Overall Assessment**
- Combines all paragraph scores
- Provides human-readable summary:
  - `HUMAN-LIKE`: Mostly human writing with some suspicious parts
  - `MIXED`: Balanced human and AI characteristics
  - `AI-SUSPECTED`: Mostly AI with some human sections

## Current Limitations

⚠️ **Important**: The explainability feature shares the same blind spot as the main system:

**It cannot reliably detect well-crafted AI that preserves human voice.**

Example: When AI is specifically prompted to maintain conversational tone and personal perspective, it bypasses the detection heuristics:
- Personal pronouns are preserved
- Contractions are maintained
- Formal transitions are avoided
- Metaphors feel natural

### Test Case Evidence
Both human original and AI polish scored 0.200 (highly human-like):
- ✓ Human original: 0.029 → Correctly flagged human
- ✗ AI polish: 0.054 → Missed as human

## Improvements Needed

To better detect sophisticated AI rewrites, the system needs:

1. **Semantic Entropy Analysis**
   - Measure token probability distributions
   - High-quality AI has lower entropy than humans

2. **Perplexity Scoring**
   - Run text through language models
   - Measure surprise vs. expected patterns

3. **Adversarial Testing**
   - Test against AI-generated text with human-voice prompts
   - Test against well-edited AI rewrites

4. **Watermark Detection**
   - For models using watermarking (GPT-4)
   - Can catch even natural-sounding AI

## Usage Example

```python
from signal_explainability import explain_text, format_explanation

text = "Your article here..."
explanation = explain_text(text)
print(format_explanation(explanation))
```

## API Usage

```bash
curl -X POST http://localhost:5000/explain \
  -H "Content-Type: application/json" \
  -d '{"text": "Your text here..."}'
```

## What This Feature Reveals

✅ **Strengths:**
- Shows which paragraphs/sentences look most human
- Explains why sections were flagged (specific reasons)
- Provides detailed breakdown by section
- Helps users understand the scoring

❌ **Weaknesses:**
- Misses well-crafted AI rewrites
- Relies on surface-level heuristics
- Cannot detect semantic patterns only AI exhibits
- Limited to formal transition detection

## Real-World Example: The Productivity Article

**Original (Human)**: 0.029 score ✅
- Strong personal voice ("I wish I could")
- Natural imperfections
- Authentic struggle

**Polished (AI)**: 0.054 score ❌
- Maintained "I/we/you" pronouns
- Kept contractions and conversational tone
- Avoided obvious AI markers
- **Result: System failed to detect**

## Conclusion

The explainability feature adds transparency but reveals the **fundamental challenge**: modern LLMs can write in human voice when explicitly prompted to do so. Simple heuristics (transitions, personal pronouns) are insufficient for sophisticated AI detection.

This is why industry tools (Grammarly, Turnitin) also struggle with high-quality AI text and use more advanced signals like semantic entropy and watermarks.
