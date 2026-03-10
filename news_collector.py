import feedparser
import re
from typing import Dict, List, Set, Tuple

SOURCES = [
    "https://techcrunch.com/category/artificial-intelligence/feed/",
    "https://venturebeat.com/category/ai/feed/",
    "https://www.theverge.com/ai-artificial-intelligence/rss/index.xml",
    "https://www.wired.com/tag/artificial-intelligence/feed/",
    "https://www.artificialintelligence-news.com/feed/",
    "https://syncedreview.com/feed/",
    "https://www.marktechpost.com/feed/",
    "https://www.unite.ai/feed/",
    "https://machinelearningmastery.com/blog/feed/",
    "https://towardsdatascience.com/feed/",
    "https://export.arxiv.org/rss/cs.AI",
    "https://export.arxiv.org/rss/cs.LG",
    "https://export.arxiv.org/rss/cs.CL"
]

KEYWORDS = [
    "ai",
    "artificial intelligence",
    "machine learning",
    "llm",
    "openai",
    "anthropic",
    "deepmind",
    "gpt",
    "gemini",
]

MAX_NEWS_PER_SOURCE = 5

_TAG_RE = re.compile(r"<[^>]+>")

def _clean_html(text: str) -> str:
    if not text:
        return ""
    text = _TAG_RE.sub("", text)
    return re.sub(r"\s+", " ", text).strip()

def _is_relevant(title: str, summary: str) -> bool:
    text = f"{title} {summary}".lower()
    return any(keyword in text for keyword in KEYWORDS)

def _extract_image_url(entry) -> str:
    # Try common RSS patterns: media_content, media_thumbnail, enclosures/links.
    for attr in ("media_content", "media_thumbnail"):
        items = getattr(entry, attr, None)
        if isinstance(items, list) and items:
            for it in items:
                url = (it.get("url") if isinstance(it, dict) else "") or ""
                url = str(url).strip()
                if url.startswith("http"):
                    return url

    for attr in ("enclosures", "links"):
        items = getattr(entry, attr, None)
        if isinstance(items, list) and items:
            for it in items:
                if not isinstance(it, dict):
                    continue
                url = str(it.get("href") or it.get("url") or "").strip()
                mime = str(it.get("type") or "").lower()
                rel = str(it.get("rel") or "").lower()
                if url.startswith("http") and ("image/" in mime or rel == "enclosure"):
                    return url

    return ""


def _deduplicate(news: List[Dict[str, str]]) -> List[Dict[str, str]]:
    seen: Set[Tuple[str, str]] = set()
    unique_news: List[Dict[str, str]] = []

    for item in news:
        key = (item.get("title", "").strip().lower(), item.get("link", "").strip())
        if key not in seen:
            seen.add(key)
            unique_news.append(item)

    return unique_news


def get_news(max_news_per_source: int = MAX_NEWS_PER_SOURCE) -> List[Dict[str, str]]:
    collected_news: List[Dict[str, str]] = []

    for url in SOURCES:
        feed = feedparser.parse(url)

        if getattr(feed, "bozo", False):
            # Malformed feed; skip gracefully
            continue

        if not feed.entries:
            continue

        for entry in feed.entries[: max(0, int(max_news_per_source))]:

            title = getattr(entry, "title", "").strip()
            link = getattr(entry, "link", "").strip()
            summary = getattr(entry, "summary", "") or getattr(entry, "description", "")
            summary = _clean_html(summary)

            if not title or not link:
                continue

            if not _is_relevant(title, summary):
                continue

            image_url = _extract_image_url(entry)

            collected_news.append({
                "title": title,
                "link": link,
                "summary": summary,
                "image_url": image_url,
            })

    return _deduplicate(collected_news)