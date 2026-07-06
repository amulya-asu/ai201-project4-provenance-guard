#!/usr/bin/env python3
"""
Scrape real human-written content from ethical public sources.
Sources: Medium, dev.to, Wikipedia, Project Gutenberg (public domain)
"""

import requests
import json
import os
from dotenv import load_dotenv
from groq import Groq
from bs4 import BeautifulSoup
import time

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def scrape_dev_to_articles():
    """Scrape articles from dev.to API (ethical, public)"""
    print("[*] Scraping dev.to articles...")
    articles = []

    try:
        # Dev.to has a free, public API
        url = "https://dev.to/api/articles?per_page=10&top=7"
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()
        for article in data:
            if article.get('body_markdown'):
                articles.append({
                    "title": article.get('title', 'Untitled'),
                    "content": article.get('body_markdown', '')[:1000],  # First 1000 chars
                    "author": article.get('user', {}).get('name', 'Unknown'),
                    "source": "dev.to"
                })

        print(f"[OK] Scraped {len(articles)} articles from dev.to")
        return articles
    except Exception as e:
        print(f"[ERROR] dev.to scraping failed: {e}")
        return []


def scrape_wikipedia_articles():
    """Scrape articles from Wikipedia (public domain)"""
    print("[*] Scraping Wikipedia articles...")
    articles = []

    try:
        import wikipedia

        topics = [
            "Machine Learning",
            "Artificial Intelligence",
            "Computer Science",
            "Data Science"
        ]

        for topic in topics:
            try:
                page = wikipedia.page(topic)
                content = page.content[:1000]  # First 1000 chars

                articles.append({
                    "title": page.title,
                    "content": content,
                    "author": "Wikipedia Contributors",
                    "source": "wikipedia"
                })
                time.sleep(1)  # Be respectful to Wikipedia
            except:
                continue

        print(f"[OK] Scraped {len(articles)} articles from Wikipedia")
        return articles
    except ImportError:
        print("[WARN] wikipedia-api not installed, skipping Wikipedia")
        return []
    except Exception as e:
        print(f"[ERROR] Wikipedia scraping failed: {e}")
        return []


def scrape_hackernews():
    """Scrape top stories from Hacker News"""
    print("[*] Scraping Hacker News...")
    articles = []

    try:
        url = "https://news.ycombinator.com/best"
        headers = {'User-Agent': 'Mozilla/5.0 (Educational Research)'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')

        # Extract story titles and links
        stories = soup.find_all('span', class_='titleline')[:5]

        for story in stories:
            title_elem = story.find('a')
            if title_elem:
                title = title_elem.get_text()
                url = title_elem.get('href', '')

                articles.append({
                    "title": title,
                    "content": f"Story: {title}. URL: {url}",
                    "author": "Hacker News Community",
                    "source": "hackernews"
                })

        print(f"[OK] Scraped {len(articles)} stories from Hacker News")
        return articles
    except Exception as e:
        print(f"[ERROR] Hacker News scraping failed: {e}")
        return []


def scrape_reddit_posts():
    """Scrape top posts from Reddit (using PRAW if available, else fallback)"""
    print("[*] Scraping Reddit posts...")
    articles = []

    try:
        # Using requests + BeautifulSoup (no API key needed)
        url = "https://www.reddit.com/r/programming/top.json?t=week"
        headers = {'User-Agent': 'Educational Research Bot 1.0'}

        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        data = response.json()

        for post in data.get('data', {}).get('children', [])[:5]:
            post_data = post.get('data', {})
            title = post_data.get('title', '')
            selftext = post_data.get('selftext', '')[:500]

            if title:
                articles.append({
                    "title": title,
                    "content": selftext or title,
                    "author": post_data.get('author', 'Unknown'),
                    "source": "reddit"
                })

        print(f"[OK] Scraped {len(articles)} posts from Reddit")
        return articles
    except Exception as e:
        print(f"[ERROR] Reddit scraping failed: {e}")
        return []


def generate_ai_version(text, title):
    """Generate AI version of human text"""
    try:
        message = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            max_tokens=200,
            messages=[{
                "role": "user",
                "content": f"Rewrite this article professionally:\n\nTitle: {title}\n\nContent: {text}\n\nProvide a well-structured, formal version."
            }]
        )
        return message.choices[0].message.content.strip()
    except Exception as e:
        print(f"[ERROR] AI generation failed: {e}")
        return None


def create_dataset_from_scraped_data():
    """Combine scraped data and generate AI versions"""
    print("\n" + "=" * 80)
    print("SCRAPING REAL HUMAN-WRITTEN CONTENT FROM THE WEB")
    print("=" * 80 + "\n")

    # Scrape from multiple sources
    all_articles = []
    all_articles.extend(scrape_dev_to_articles())
    all_articles.extend(scrape_wikipedia_articles())
    all_articles.extend(scrape_hackernews())
    all_articles.extend(scrape_reddit_posts())

    if not all_articles:
        print("\n[ERROR] No articles scraped. Proceeding with manual fallback...")
        return None

    # Create dataset
    dataset = {
        "metadata": {
            "total_samples": len(all_articles) * 2,
            "source": "Real web content (dev.to, Wikipedia, HN, Reddit) + Groq AI-generated versions",
            "note": "Real human-written content from public sources"
        },
        "samples": []
    }

    print(f"\n[OK] Scraped {len(all_articles)} real articles\n")
    print("Generating AI versions...\n")

    for i, article in enumerate(all_articles, 1):
        # Human version
        dataset["samples"].append({
            "id": f"human_{i:02d}",
            "title": article["title"],
            "content": article["content"],
            "label": "Human-written",
            "source": article["source"],
            "author": article["author"],
            "length": len(article["content"])
        })
        print(f"[{i}] Added human article from {article['source']}: {article['title'][:40]}...")

        # AI version
        ai_content = generate_ai_version(article["content"], article["title"])
        if ai_content:
            dataset["samples"].append({
                "id": f"ai_{i:02d}",
                "title": f"{article['title']} (AI Rewrite)",
                "content": ai_content,
                "label": "AI-generated",
                "source": f"{article['source']} (Groq rewrite)",
                "author": "Groq LLM",
                "length": len(ai_content)
            })
            print(f"    Generated AI version: {len(ai_content)} chars\n")

        time.sleep(1)  # Be respectful to APIs

    # Save dataset
    with open("dataset_scraped_real.json", "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=2, ensure_ascii=False)

    print("\n" + "=" * 80)
    print(f"[OK] Dataset created: dataset_scraped_real.json")
    print(f"     Total samples: {len(dataset['samples'])}")
    human_count = sum(1 for s in dataset['samples'] if s['label'] == 'Human-written')
    ai_count = sum(1 for s in dataset['samples'] if s['label'] == 'AI-generated')
    print(f"     Human: {human_count}")
    print(f"     AI: {ai_count}")
    print("=" * 80 + "\n")

    return dataset


if __name__ == "__main__":
    dataset = create_dataset_from_scraped_data()
