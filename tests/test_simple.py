#!/usr/bin/env python3
"""Simple test without encoding issues"""

import json
import requests
from ..src.signal_1 import evaluate_semantic_signal
from ..src.signal_2 import evaluate_stylometric_signal
from ..src.signal_3 import evaluate_signal_3

API_BASE = "http://localhost:5000"

def run_simple_test():
    print("=" * 80)
    print("PROVENANCE GUARD - REAL WEB DATA TEST")
    print("=" * 80)

    # Load dataset - try real scraped data first, fallback to blogs_poems
    dataset_file = "dataset_scraped_real.json"
    try:
        with open(dataset_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        samples = data.get("samples", [])
        print(f"\n[OK] Loaded {len(samples)} REAL WEB SAMPLES from {dataset_file}\n")
    except FileNotFoundError:
        print(f"[WARN] {dataset_file} not found, trying blogs_poems dataset...")
        try:
            with open("dataset_blogs_poems.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            samples = data.get("samples", [])
            print(f"\n[OK] Loaded {len(samples)} samples from blogs_poems\n")
        except Exception as e:
            print(f"Error loading dataset: {e}")
            return
    except Exception as e:
        print(f"Error loading dataset: {e}")
        return

    print(f"\nLoaded {len(samples)} samples\n")

    correct = 0
    results = []

    for i, sample in enumerate(samples, 1):
        try:
            text = sample.get("content", "")
            label = sample.get("label", "")
            sample_id = sample.get("id", "unknown")

            if not text:
                continue

            # Calculate signals locally
            s1 = evaluate_semantic_signal(text)
            s2 = evaluate_stylometric_signal(text)
            s3 = evaluate_signal_3(text)

            combined = (s1 * 0.4) + (s2 * 0.3) + (s3 * 0.3)

            # Predict locally
            if combined < 0.40:
                prediction = "Verified Human"
            elif combined <= 0.60:
                prediction = "Uncertain"
            else:
                prediction = "AI-Generated"

            # Also call API to get server-side results
            try:
                api_response = requests.post(
                    f"{API_BASE}/submit",
                    json={"text": text, "creator_id": f"test_{i}"},
                    timeout=10
                )
                api_data = api_response.json()
                api_prediction = api_data.get("label", "Error")
                api_confidence = api_data.get("confidence", 0)
            except Exception as e:
                api_prediction = "API Error"
                api_confidence = 0

            # Check correctness
            is_correct_local = (prediction == "Verified Human" and label == "Human-written") or \
                              (prediction == "AI-Generated" and label == "AI-generated")
            is_correct_api = (api_prediction == "Verified Human" and label == "Human-written") or \
                            (api_prediction == "AI-Generated" and label == "AI-generated")

            if is_correct_api:
                correct += 1
                status = "OK"
            else:
                status = "FAIL"

            print(f"[{i:2d}] {sample_id[:15]:15s} | Truth: {label:15s} | API: {api_prediction:15s} | [{status}]")
            print(f"     Signals - S1:{s1:.3f} S2:{s2:.3f} S3:{s3:.3f}")
            print(f"     Local Combined:{combined:.3f} -> {prediction}")
            print(f"     API Confidence:{api_confidence:.3f} -> {api_prediction}")

            results.append({
                "sample_id": sample_id,
                "label": label,
                "prediction": prediction,
                "score": combined,
                "correct": is_correct_api
            })

        except Exception as e:
            print(f"Error processing sample {i}: {str(e)[:50]}")
            continue

    # Summary
    accuracy = (correct / len(results)) * 100 if results else 0
    print("\n" + "=" * 80)
    print(f"RESULTS: {correct}/{len(results)} correct = {accuracy:.1f}% accuracy")
    print("=" * 80)

    return accuracy

if __name__ == "__main__":
    try:
        acc = run_simple_test()
        if acc >= 70:
            print("\nSUCCESS: Target accuracy reached!")
        else:
            print(f"\nAccuracy is {acc:.1f}% (target: 70%+)")
    except Exception as e:
        print(f"Fatal error: {e}")
        import traceback
        traceback.print_exc()
