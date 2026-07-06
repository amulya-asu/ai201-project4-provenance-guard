from flask import Flask, request, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv
import uuid
import json
from datetime import datetime
from .1 import evaluate_semantic_signal
from .2 import evaluate_stylometric_signal
from .3 import evaluate_signal_3
from .explainability import explain_text, format_explanation

load_dotenv()

app = Flask(__name__)

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

AUDIT_LOG_FILE = "audit_log.json"


def save_to_audit_log(entry):
    try:
        with open(AUDIT_LOG_FILE, 'r') as f:
            log = json.load(f)
    except FileNotFoundError:
        log = []

    log.append(entry)
    with open(AUDIT_LOG_FILE, 'w') as f:
        json.dump(log, f, indent=2)


@app.route('/submit', methods=['POST'])
@limiter.limit("10 per minute")
def submit():
    """
    Submit text for AI detection.

    Request body:
    {
        "text": "string",
        "creator_id": "string"
    }

    Response:
    {
        "content_id": "string",
        "attribution": "string",
        "confidence": float,
        "label": "string"
    }
    """
    try:
        data = request.get_json()
        text = data.get('text', '').strip()
        creator_id = data.get('creator_id', 'unknown')

        if not text:
            return jsonify({"error": "Text field is required"}), 400

        content_id = str(uuid.uuid4())

        signal_1_score = evaluate_semantic_signal(text)
        signal_2_score = evaluate_stylometric_signal(text)
        signal_3_score = evaluate_signal_3(text)

        # Combined scoring: Adjusted weights for real AI text
        # S3 (specificity) is most reliable for distinguishing real vs AI
        combined_score = (signal_1_score * 0.2) + (signal_2_score * 0.2) + (signal_3_score * 0.6)

        if combined_score < 0.40:
            label = "Verified Human"
            attribution = "Verified Human: This content exhibits the natural, organic stylistic variations characteristic of original human creation."
        elif combined_score <= 0.60:
            label = "Uncertain"
            attribution = "Uncertain: Our analysis detects mixed stylistic indicators. The system cannot definitively verify authorship attribution."
        else:
            label = "AI-Generated"
            attribution = "AI-Generated: This text displays high statistical uniformity and structural signatures highly consistent with algorithmic text generation."

        audit_entry = {
            "timestamp": datetime.now().isoformat(),
            "content_id": content_id,
            "creator_id": creator_id,
            "text_length": len(text),
            "signal_1_score": signal_1_score,
            "signal_2_score": signal_2_score,
            "signal_3_score": signal_3_score,
            "combined_score": combined_score,
            "label": label,
            "status": "classified",
            "appeal_reason": None
        }

        save_to_audit_log(audit_entry)

        return jsonify({
            "content_id": content_id,
            "attribution": attribution,
            "confidence": combined_score,
            "label": label
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/log', methods=['GET'])
def get_log():
    """Retrieve audit log."""
    try:
        with open(AUDIT_LOG_FILE, 'r') as f:
            log = json.load(f)
        return jsonify(log), 200
    except FileNotFoundError:
        return jsonify([]), 200


@app.route('/explain', methods=['POST'])
@limiter.limit("10 per minute")
def explain():
    """
    Get detailed analysis of suspected AI parts in text.

    Request body:
    {
        "text": "string"
    }

    Response:
    {
        "overall_score": float,
        "summary": "string",
        "suspicious_sections": [...],
        "human_sections": [...]
    }
    """
    try:
        data = request.get_json()
        text = data.get('text', '').strip()

        if not text:
            return jsonify({"error": "Text field is required"}), 400

        explanation = explain_text(text)

        return jsonify({
            "overall_score": explanation["overall_score"],
            "summary": explanation["summary"],
            "suspicious_sections": explanation["suspicious_sections"][:10],
            "human_sections": explanation["human_sections"][:10],
            "paragraph_count": len(explanation["paragraphs"])
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/appeal', methods=['POST'])
@limiter.limit("5 per minute")
def appeal():
    """
    Appeal a classification decision.

    Request body:
    {
        "content_id": "string",
        "creator_reasoning": "string"
    }
    """
    try:
        data = request.get_json()
        content_id = data.get('content_id')
        creator_reasoning = data.get('creator_reasoning', '')

        if not content_id:
            return jsonify({"error": "content_id is required"}), 400

        try:
            with open(AUDIT_LOG_FILE, 'r') as f:
                log = json.load(f)
        except FileNotFoundError:
            return jsonify({"error": "No audit log found"}), 404

        for entry in log:
            if entry['content_id'] == content_id:
                entry['status'] = 'under_review'
                entry['appeal_reason'] = creator_reasoning
                break
        else:
            return jsonify({"error": "Content ID not found"}), 404

        with open(AUDIT_LOG_FILE, 'w') as f:
            json.dump(log, f, indent=2)

        return jsonify({
            "status": "under_review",
            "message": "Appeal captured and under review"
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)
