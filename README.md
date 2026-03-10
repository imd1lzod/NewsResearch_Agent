# AI News → Summary → Telegram

Small Python script that collects AI-related news from RSS feeds, summarizes each item via Groq LLM, and posts it to a Telegram chat/channel.

## Setup

1) Create a virtualenv (recommended) and install deps:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2) Create `.env` from `.env.example` and fill secrets:

```bash
copy .env.example .env
```

## Run

```bash
python main.py
```

## Notes

- Telegram message length is limited to 4096 chars; the sender auto-splits long messages.
- If summarization fails for any item, the script will fall back to a short truncated text and continue.

