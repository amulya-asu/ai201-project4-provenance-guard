# Provenance Guard - Setup Guide

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Groq API Key
Create a `.env` file in the project root:
```bash
cp .env.example .env
```

Then edit `.env` and add your Groq API key:
```
GROQ_API_KEY=your_actual_key_here
```

Get your API key from: https://console.groq.com/keys

### 3. Run the Flask App
```bash
python app.py
```

The server will start at `http://localhost:5000`

---

## Testing the API

### Submit Text for Detection
```bash
curl -X POST http://localhost:5000/submit \
  -H "Content-Type: application/json" \
  -d '{"text": "Your text here", "creator_id": "user123"}'
```

Response:
```json
{
  "content_id": "uuid-string",
  "attribution": "Verified Human: ...",
  "confidence": 0.35,
  "label": "Verified Human"
}
```

### View Audit Log
```bash
curl http://localhost:5000/log
```

### Appeal a Classification
```bash
curl -X POST http://localhost:5000/appeal \
  -H "Content-Type: application/json" \
  -d '{"content_id": "uuid-string", "creator_reasoning": "This is actually human-written"}'
```

---

## Project Structure

- `app.py` - Main Flask application with routes
- `signal_1.py` - Semantic/LLM pattern detector (Groq API)
- `signal_2.py` - Stylometric analysis (coming next)
- `requirements.txt` - Python dependencies
- `audit_log.json` - Stores all submission records
- `test_samples_real.json` - 10 real test samples

---

## Testing & Validation

### Run Full System Test (Milestone 6)
```bash
python test_system.py
```
Tests all 10 real samples, calculates accuracy, saves results to `test_results.json`

### Run Appeals & Rate Limiting Test (Milestone 5)
```bash
python test_appeals.py
```
Tests: submit → appeal → audit log verification, rate limiting, error handling

### Manual API Testing
```powershell
# Submit text
$body = @{
    text = "Your test text here"
    creator_id = "user123"
} | ConvertTo-Json
Invoke-WebRequest -Uri http://localhost:5000/submit -Method POST -ContentType "application/json" -Body $body | Select-Object -ExpandProperty Content | ConvertFrom-Json

# View audit log
curl.exe http://localhost:5000/log

# Appeal a classification
$appealBody = @{
    content_id = "uuid-from-response"
    creator_reasoning = "This is human-written, not AI"
} | ConvertTo-Json
Invoke-WebRequest -Uri http://localhost:5000/appeal -Method POST -ContentType "application/json" -Body $appealBody
```

---

## Project Status

✅ **Milestone 3: Skeleton & Signal 1**
- Flask app with POST /submit, GET /log, POST /appeal
- Signal 1 using Groq LLM for semantic analysis
- Rate limiting enabled
- Audit logging to JSON file

✅ **Milestone 4: Multi-Signal Integration**
- Signal 2 (stylometric variance) - sentence length analysis
- Calibrated thresholds: Human [35-100+], AI [18-28]
- Combined scoring: 60% Signal 1, 40% Signal 2
- Label mapping: Verified Human / Uncertain / AI-Generated

✅ **Milestone 5: Production Operational Layer**
- Complete appeal workflow (submit → appeal → log update)
- Flask-Limiter rate limiting (10/min on submit, 5/min on appeals)
- Audit trail with timestamps and reasoning
- Error handling for invalid requests

✅ **Milestone 6: System Validation & Testing**
- Comprehensive test suite with 10 real samples
- Signal breakdown analysis (variance, transitions, etc.)
- Accuracy measurement & result logging
- Rate limiting verification
