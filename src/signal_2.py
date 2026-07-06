import re
import statistics


def tokenize_sentences(text):
    """Split text into sentences using regex."""
    sentences = re.split(r'[.!?]+', text.strip())
    return [s.strip() for s in sentences if s.strip()]


def calculate_sentence_variance(text):
    """
    Calculate sentence length variance (σ²).

    Returns variance score. Higher variance = more human-like.
    """
    sentences = tokenize_sentences(text)

    if len(sentences) < 2:
        return 0.0

    sentence_lengths = [len(s.split()) for s in sentences]

    try:
        variance = statistics.variance(sentence_lengths)
    except:
        variance = 0.0

    return variance


def evaluate_stylometric_signal(text):
    """
    Evaluate text using stylometric analysis (sentence variance).

    Returns a score between 0.0 (confident human) and 1.0 (confident AI).

    Calibration (based on empirical research):
    - Human Benchmark Range: σ² ∈ [35.0, 100.0+] (chaotic, natural rhythm)
    - AI Benchmark Range: σ² ∈ [18.0, 28.0] (uniform sentence sizing)

    Normalization:
    Raw Score = 1.0 - (min(σ², 40.0) / 40.0)
    (Any variance ≥ 40.0 reduces AI indicator to 0.0)
    """
    variance = calculate_sentence_variance(text)

    raw_score = 1.0 - (min(variance, 40.0) / 40.0)

    return max(0.0, min(1.0, raw_score))


def get_stylometric_details(text):
    """Return detailed stylometric analysis for debugging."""
    sentences = tokenize_sentences(text)
    sentence_lengths = [len(s.split()) for s in sentences]

    if len(sentence_lengths) < 2:
        variance = 0.0
    else:
        variance = statistics.variance(sentence_lengths)

    return {
        "num_sentences": len(sentences),
        "sentence_lengths": sentence_lengths,
        "variance": variance,
        "mean_length": statistics.mean(sentence_lengths) if sentence_lengths else 0,
        "min_length": min(sentence_lengths) if sentence_lengths else 0,
        "max_length": max(sentence_lengths) if sentence_lengths else 0
    }
