import logging
import os
import time
from collections import deque
from typing import Deque, Dict, List

from news_collector import get_news
from summarizer import summarize
from telegram_sender import send_message, send_photo

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

def _escape_html(s: str) -> str:
    s = s or ""
    return (
        s.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )

def _build_message(title: str, summary: str, link: str) -> str:
    title = (title or "").strip()
    summary = (summary or "").strip()
    link = (link or "").strip()
    title_html = f"<b>{_escape_html(title)}</b>" if title else "<b>AI news</b>"
    summary_html = _escape_html(summary)
    link_html = f'<a href="{_escape_html(link)}">Source link</a>' if link else ""
    parts = [
        title_html,
        "",
        "<b>Summary</b>",
        summary_html,
        "",
        "<b>Source</b>",
        link_html or _escape_html(link),
    ]
    return "\n".join([p for p in parts if p is not None]).strip()

def main() -> None:
    interval_s = int(os.getenv("POST_INTERVAL_SECONDS", "3600"))
    if interval_s < 60:
        interval_s = 60

    queue: Deque[Dict[str, str]] = deque()
    seen_links: set[str] = set()

    while True:
        if not queue:
            news: List[Dict[str, str]] = get_news()
            logging.info("Collected %s news items", len(news))
            for it in news:
                link = (it.get("link") or "").strip()
                if link and link in seen_links:
                    continue
                if link:
                    seen_links.add(link)
                queue.append(it)

        if not queue:
            logging.info("No relevant news found. Sleeping %ss", interval_s)
            time.sleep(interval_s)
            continue

        item = queue.popleft()
        try:
            raw = (item.get("summary") or "")[:4000]
            short = summarize(raw)
            message = _build_message(item.get("title", ""), short, item.get("link", ""))

            # First: nicely formatted message. Then: image right after it (if available).
            send_message(message, parse_mode="HTML", disable_web_page_preview=True)
            img = (item.get("image_url") or "").strip()
            if img:
                send_photo(img)

            logging.info("Sent: %s", (item.get("title", "")[:80] + "...") if len(item.get("title", "")) > 80 else item.get("title", ""))
        except Exception as e:
            logging.warning("Failed item (%s): %s", item.get("title", "unknown"), e)

        time.sleep(interval_s)

if __name__ == "__main__":
    main()