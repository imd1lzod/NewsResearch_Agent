import os
from functools import lru_cache
from typing import Optional

from groq import Groq
from dotenv import load_dotenv

load_dotenv()

_client: Optional[Groq] = None

def _get_client() -> Groq:
    global _client
    if _client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError("GROQ_API_KEY is not set")
        _client = Groq(api_key=api_key)
    return _client

@lru_cache(maxsize=256)
def summarize(text: str, *, model: str = "llama-3.3-70b-versatile") -> str:
    text = (text or "").strip()
    if not text:
        return ""

    prompt = f"""
Summarize this AI news in 2 sentences.

{text}
"""

    try:
        response = _get_client().chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
        )
        content = response.choices[0].message.content or ""
        return content.strip()
    except Exception:
        # Fail-soft: return a short truncated version rather than crashing the whole run
        return (text[:280].strip() + ("..." if len(text) > 280 else ""))