# Real Test Data Sources for Provenance Guard

Instead of using made-up samples, here are real datasets you can download and use for testing your AI detection system.

## Quick Download Options

### Option 1: Kaggle - Human vs AI Text Classification (Easiest)
**Best for:** Quick testing with 5,000 samples
- **Size:** 5,000 text samples (2,500 human, 2,500 AI-generated)
- **Format:** CSV with columns: `text`, `label` (0=human, 1=AI)
- **Download:**
  ```bash
  kaggle datasets download -d aknjit/human-vs-ai-text-classification-dataset
  ```
- **Website:** https://www.kaggle.com/datasets/aknjit/human-vs-ai-text-classification-dataset

### Option 2: Kaggle - AI vs Human Text Dataset
**Best for:** Diverse writing styles
- **Size:** 1,000 samples (various genres: news, blogs, product reviews, stories, technical docs)
- **Format:** CSV
- **Download:**
  ```bash
  kaggle datasets download -d shamimhasan8/ai-vs-human-text-dataset
  ```
- **Website:** https://www.kaggle.com/datasets/shamimhasan8/ai-vs-human-text-dataset

### Option 3: HC3 Dataset (Hugging Face)
**Best for:** ChatGPT-specific comparisons
- **Size:** 24,321 Q&A pairs (human vs ChatGPT answers)
- **Domains:** Finance, health, law, psychology, open-domain
- **Format:** JSON
- **Download:**
  ```python
  from datasets import load_dataset
  dataset = load_dataset("Hello-SimpleAI/HC3")
  ```
- **Website:** https://huggingface.co/datasets/Hello-SimpleAI/HC3

### Option 4: Kaggle Competition - LLM Detect AI Generated Text
**Best for:** Competition-grade benchmark
- **Size:** ~2,500 training examples
- **Format:** CSV
- **Website:** https://www.kaggle.com/competitions/llm-detect-ai-generated-text/data

---

## How to Use for Testing

1. **Download one of the datasets above** (Option 1 is easiest)
2. **Extract 5-10 samples** from the CSV or JSON
3. **Run them through your API:**
   ```bash
   curl -X POST http://localhost:5000/submit \
     -H "Content-Type: application/json" \
     -d '{"text": "your sample text here", "creator_id": "test_user"}'
   ```
4. **Record the results:** Signal 1 score, Signal 2 score, final prediction
5. **Compare against the label** in the original dataset

---

## Dataset Comparison

| Dataset | Size | Best For | Format | Ease |
|---------|------|----------|--------|------|
| Human vs AI Classification | 5,000 | General testing | CSV | Easy ✓ |
| AI vs Human (Diverse) | 1,000 | Style variety | CSV | Easy ✓ |
| HC3 (Hugging Face) | 24,321 | ChatGPT detection | JSON | Medium |
| Kaggle Competition | ~2,500 | Benchmarking | CSV | Medium |

---

## Notes

- **You'll need Kaggle API configured** for Kaggle downloads: [Setup Guide](https://github.com/Kaggle/kaggle-api#installation)
- All datasets are **free and public**
- Start with **5-10 samples** to validate your signals work
- Then scale up to 100+ for accuracy benchmarking
