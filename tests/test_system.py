#!/usr/bin/env python3
"""
Milestone 6: System Validation & Testing
Tests the complete Provenance Guard pipeline with real samples.
"""

import json
import sys
import requests
import statistics

# Fix encoding for Windows
if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from ..src.signal_1 import evaluate_semantic_signal, count_transition_indicators
from ..src.signal_2 import evaluate_stylometric_signal, get_stylometric_details
from ..src.signal_3 import evaluate_signal_3, get_specificity_details


API_BASE = "http://localhost:5000"
TEST_SAMPLES_FILE = "dataset_blogs_poems.json"


def load_test_samples():
    """Load test samples from JSON file."""
    with open(TEST_SAMPLES_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Support both formats
    if "test_samples" in data:
        samples = data["test_samples"]
    else:
        samples = data["samples"]

    # Normalize to use 'text' field
    for sample in samples:
        if "answer" in sample and "text" not in sample:
            sample["text"] = sample["answer"]

    return samples


def test_single_sample(sample):
    """Test a single sample through the API."""
    payload = {
        "text": sample["text"],
        "creator_id": f"test-{sample['id']}"
    }

    try:
        response = requests.post(
            f"{API_BASE}/submit",
            json=payload,
            timeout=10
        )
        result = response.json()
        return result
    except Exception as e:
        return {"error": str(e)}


def analyze_sample(sample):
    """Analyze a sample using all three signals directly."""
    text = sample["text"]

    signal_1 = evaluate_semantic_signal(text)
    signal_2 = evaluate_stylometric_signal(text)
    signal_3 = evaluate_signal_3(text)
    combined = (signal_1 * 0.4) + (signal_2 * 0.3) + (signal_3 * 0.3)

    stylometric = get_stylometric_details(text)
    specificity = get_specificity_details(text)
    transitions = count_transition_indicators(text)

    return {
        "signal_1_score": round(signal_1, 3),
        "signal_2_score": round(signal_2, 3),
        "signal_3_score": round(signal_3, 3),
        "combined_score": round(combined, 3),
        "stylometric_details": {
            "variance": round(stylometric["variance"], 2),
            "num_sentences": stylometric["num_sentences"],
            "mean_sentence_length": round(stylometric["mean_length"], 1),
            "transition_indicators": transitions
        },
        "specificity_details": {
            "generic_count": specificity["generic_indicators"],
            "specific_count": specificity["specific_indicators"],
            "vagueness": round(specificity["vagueness_score"], 3)
        }
    }


def determine_prediction(combined_score):
    """Determine label based on combined score."""
    if combined_score < 0.40:
        return "Verified Human"
    elif combined_score <= 0.65:
        return "Uncertain"
    else:
        return "AI-Generated"


def run_tests():
    """Run full test suite."""
    print("\n" + "="*80)
    print("PROVENANCE GUARD - SYSTEM VALIDATION (Milestone 6)")
    print("="*80)

    samples = load_test_samples()
    results = []

    print(f"\nLoading {len(samples)} test samples...\n")

    correct = 0
    incorrect = 0

    for i, sample in enumerate(samples, 1):
        print(f"[{i}/{len(samples)}] Testing: {sample['id']}")
        print(f"   Ground Truth: {sample['label']}")

        analysis = analyze_sample(sample)
        api_result = test_single_sample(sample)

        prediction = determine_prediction(analysis["combined_score"])
        print(f"   Prediction: {prediction}")
        print(f"   Confidence: {analysis['combined_score']}")
        print(f"   Signal 1 (Personal Voice): {analysis['signal_1_score']}")
        print(f"   Signal 2 (Variance): {analysis['signal_2_score']}")
        print(f"   Signal 3 (Specificity): {analysis['signal_3_score']}")
        print(f"   Variance: {analysis['stylometric_details']['variance']}")
        print(f"   Sentences: {analysis['stylometric_details']['num_sentences']}")
        print(f"   Vagueness: {analysis['specificity_details']['vagueness']}")

        is_correct = (
            (prediction == "AI-Generated" and sample['label'] == "AI-generated") or
            (prediction == "Verified Human" and sample['label'] == "Human-written")
        )

        if is_correct:
            print("   ✅ CORRECT")
            correct += 1
        else:
            print("   ❌ INCORRECT")
            incorrect += 1

        results.append({
            "sample_id": sample['id'],
            "ground_truth": sample['label'],
            "prediction": prediction,
            "confidence": analysis['combined_score'],
            "signal_1": analysis['signal_1_score'],
            "signal_2": analysis['signal_2_score'],
            "correct": is_correct,
            "analysis": analysis['stylometric_details']
        })

        print()

    accuracy = (correct / len(samples)) * 100 if samples else 0

    print("\n" + "="*80)
    print("RESULTS SUMMARY")
    print("="*80)
    print(f"Total Samples: {len(samples)}")
    print(f"Correct: {correct}")
    print(f"Incorrect: {incorrect}")
    print(f"Accuracy: {accuracy:.1f}%")
    print("="*80)

    # Save results
    with open("test_results.json", "w") as f:
        json.dump({
            "summary": {
                "total": len(samples),
                "correct": correct,
                "incorrect": incorrect,
                "accuracy_percent": round(accuracy, 1)
            },
            "results": results
        }, f, indent=2)

    print("\n✅ Test results saved to test_results.json")

    return accuracy >= 80.0


if __name__ == "__main__":
    try:
        success = run_tests()
        exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        exit(1)
