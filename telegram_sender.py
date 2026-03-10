import os
import time
from typing import Iterable, Optional

import requests

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

TELEGRAM_TEXT_LIMIT = 4096
TELEGRAM_CAPTION_LIMIT = 1024

def _chunks(text: str, limit: int = TELEGRAM_TEXT_LIMIT) -> Iterable[str]:
    text = text or ""
    if len(text) <= limit:
        yield text
        return
    start = 0
    while start < len(text):
        end = min(start + limit, len(text))
        if end < len(text):
            # try not to split mid-word
            split = text.rfind("\n", start, end)
            if split == -1:
                split = text.rfind(" ", start, end)
            if split > start + 100:
                end = split
        yield text[start:end].strip()
        start = end

def _post_with_retry(url: str, *, data: dict, timeout_s: float, retries: int) -> None:
    last_err: Optional[Exception] = None
    for attempt in range(retries + 1):
        try:
            resp = requests.post(url, data=data, timeout=timeout_s)
            if resp.status_code >= 400:
                raise RuntimeError(f"Telegram API error {resp.status_code}: {resp.text[:200]}")
            return
        except Exception as e:
            last_err = e
            if attempt >= retries:
                raise
            time.sleep(1.5 * (attempt + 1))

def send_message(
    text: str,
    *,
    parse_mode: Optional[str] = "HTML",
    disable_web_page_preview: bool = True,
    timeout_s: float = 15.0,
    retries: int = 3,
    chat_id: Optional[str] = None,
) -> None:
    token = BOT_TOKEN or os.getenv("BOT_TOKEN")
    cid = chat_id or CHAT_ID or os.getenv("CHAT_ID")
    if not token:
        raise RuntimeError("BOT_TOKEN is not set")
    if not cid:
        raise RuntimeError("CHAT_ID is not set")

    url = f"https://api.telegram.org/bot{token}/sendMessage"

    for part in _chunks(text):
        data = {
            "chat_id": cid,
            "text": part,
            "disable_web_page_preview": disable_web_page_preview,
        }
        if parse_mode:
            data["parse_mode"] = parse_mode
        _post_with_retry(url, data=data, timeout_s=timeout_s, retries=retries)

def send_photo(
    photo_url: str,
    *,
    caption: str = "",
    parse_mode: Optional[str] = "HTML",
    timeout_s: float = 20.0,
    retries: int = 3,
    chat_id: Optional[str] = None,
) -> None:
    photo_url = (photo_url or "").strip()
    if not photo_url:
        return

    token = BOT_TOKEN or os.getenv("BOT_TOKEN")
    cid = chat_id or CHAT_ID or os.getenv("CHAT_ID")
    if not token:
        raise RuntimeError("BOT_TOKEN is not set")
    if not cid:
        raise RuntimeError("CHAT_ID is not set")

    url = f"https://api.telegram.org/bot{token}/sendPhoto"
    data = {"chat_id": cid, "photo": photo_url}
    if caption:
        data["caption"] = caption[:TELEGRAM_CAPTION_LIMIT]
        if parse_mode:
            data["parse_mode"] = parse_mode

    _post_with_retry(url, data=data, timeout_s=timeout_s, retries=retries)