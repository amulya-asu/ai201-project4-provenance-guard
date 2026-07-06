# Example Outputs & Interpretations

## Example 1: Clear Human Writing

```
Input Text:
"I went to the coffee shop yesterday and it was packed. The barista messed up my order 
twice! Anyway, I eventually got my latte and sat by the window for an hour. Pretty nice 
day overall."
```

**Analysis:**
- Sentence lengths: [14, 6, 18, 5] words
- Variance (σ²): 42.25 (high variance = human-like)
- Transition words: 1 ("Anyway")

**Signal Scores:**
- Signal 1 (Semantic): 0.25 → Natural, conversational tone, minimal formal language
- Signal 2 (Stylometric): 0.06 → High variance detected
- **Combined: 0.17 → "Verified Human"** (confidence: 17% AI-likelihood)

---

## Example 2: Obvious AI Text

```
Input Text:
"Artificial intelligence continues to revolutionize various industries. Furthermore, the 
implementation of machine learning algorithms has become increasingly prevalent. In conclusion, 
organizations must prioritize digital transformation initiatives to remain competitive."
```

**Analysis:**
- Sentence lengths: [9, 13, 16] words
- Variance (σ²): 8.33 (low variance = AI-like)
- Transition words: 2 ("Furthermore", "In conclusion")

**Signal Scores:**
- Signal 1 (Semantic): 0.78 → Excessive transitions, formal boilerplate, neutral hedging
- Signal 2 (Stylometric): 0.92 → Very low variance (uniform sentence length)
- **Combined: 0.83 → "AI-Generated"** (confidence: 83% AI-likelihood)

---

## Example 3: Ambiguous/Uncertain

```
Input Text:
"The project took three months to complete. We faced several challenges along the way. 
The team worked hard. Despite obstacles, we delivered a working solution. Everyone was 
satisfied with the outcome."
```

**Analysis:**
- Sentence lengths: [7, 6, 4, 8, 7] words
- Variance (σ²): 2.5 (moderate-low variance)
- Transition words: 1 ("Despite")

**Signal Scores:**
- Signal 1 (Semantic): 0.45 → Somewhat formal but not excessive boilerplate
- Signal 2 (Stylometric): 0.58 → Moderately uniform but some variation
- **Combined: 0.50 → "Uncertain"** (confidence: 50% AI-likelihood)
- **Interpretation**: Could be either human or AI; mixed indicators

---

## Signal Calibration Reference

### Variance Ranges

| Variance (σ²) | Interpretation | Typical Source |
|---|---|---|
| 0–10 | Very uniform | AI-generated (low natural variation) |
| 10–25 | Relatively uniform | Possibly AI or formal human text |
| 25–40 | Mixed | Edge case; could be either |
| 40–60 | Clearly varied | Likely human (natural rhythm) |
| 60+ | Very chaotic | Human (very casual/conversational) |

### Semantic Signal Indicators

**High AI Likelihood (0.7–1.0):**
- Furthermore, Moreover, In conclusion, Additionally
- It is important to note, One could argue
- The importance of X cannot be overstated
- In today's modern world, contemporary society
- Systematic use of transition phrases

**High Human Likelihood (0.0–0.3):**
- Conversational tone, contractions (I'm, it's, don't)
- Exclamations, rhetorical questions
- Personal anecdotes, colloquialisms
- Irregular sentence structure
- Natural speech patterns

---

## Appeal Example

### Initial Submission (Flagged as AI)
```json
POST /submit
{
  "text": "The benefits of artificial intelligence are manifold. Furthermore, machine learning enables organizations to optimize operations. In conclusion, companies must invest in AI infrastructure.",
  "creator_id": "john_doe"
}

Response:
{
  "content_id": "abc-123-def",
  "label": "AI-Generated",
  "confidence": 0.82
}
```

### Filing an Appeal
```json
POST /appeal
{
  "content_id": "abc-123-def",
  "creator_reasoning": "I wrote this for a business proposal. My writing style is formal because it's a professional document. I didn't use any AI tools."
}

Response:
{
  "status": "under_review",
  "message": "Appeal captured and under review"
}
```

### Audit Log After Appeal
```json
GET /log

Response (filtered to show our entry):
{
  "timestamp": "2026-07-05T17:45:22.123456",
  "content_id": "abc-123-def",
  "creator_id": "john_doe",
  "signal_1_score": 0.82,
  "signal_2_score": 0.45,
  "combined_score": 0.68,
  "label": "AI-Generated",
  "status": "under_review",
  "appeal_reason": "I wrote this for a business proposal. My writing style is formal because it's a professional document. I didn't use any AI tools."
}
```

---

## Variance Calculation Example

Given text with sentences:
- Sentence 1: "Hello." (1 word)
- Sentence 2: "This is a longer sentence." (5 words)
- Sentence 3: "Mid length." (2 words)
- Sentence 4: "This is another longer sentence with more words." (8 words)

Lengths: [1, 5, 2, 8]

**Calculation:**
- Mean: (1 + 5 + 2 + 8) / 4 = 4
- Deviations: [-3, 1, -2, 4]
- Squared: [9, 1, 4, 16]
- Variance: (9 + 1 + 4 + 16) / (4-1) = 30/3 = **10.0**

**Signal 2 Score:** 1.0 - (min(10, 40) / 40) = 1.0 - 0.25 = **0.75**
→ Suggests AI-like (lower variance than human average)

---

## Testing Your Own Text

```powershell
# Quick local test
$text = "Your text here..."
$body = @{
    text = $text
    creator_id = "test"
} | ConvertTo-Json

curl.exe -s -X POST http://localhost:5000/submit `
  -H "Content-Type: application/json" `
  -d $body | python -m json.tool
```

Look for:
- **Confidence < 0.4**: Likely human ✅
- **Confidence 0.4–0.65**: Borderline ⚠️
- **Confidence > 0.65**: Likely AI ⚠️
