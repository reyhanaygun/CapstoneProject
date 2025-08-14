import re
import httpx
from ..core.config import settings

API_URL = "https://language.googleapis.com/v1/documents:analyzeSentiment"


def _analyze_offline(text: str) -> dict:
    """Lightweight heuristic sentiment when GOOGLE_API_KEY is absent.

    Returns a structure compatible with Google API's analyzeSentiment.
    Score range: [-1, 1], Magnitude: [0, +inf)
    """
    if not text.strip():
        return {"documentSentiment": {"score": 0.0, "magnitude": 0.0}}

    positive_words = {
        "good", "great", "excellent", "happy", "joy", "love", "awesome",
        "fantastic", "amazing", "positive", "fortunate", "pleased", "nice",
        "calm", "relaxed", "satisfied", "grateful", "wonderful",
    }
    negative_words = {
        "bad", "terrible", "awful", "sad", "angry", "hate", "horrible",
        "disappointing", "upset", "negative", "unfortunate", "annoyed",
        "stressed", "anxious", "worried", "depressed", "frustrated",
    }

    tokens = re.findall(r"[a-zA-Z']+", text.lower())
    if not tokens:
        return {"documentSentiment": {"score": 0.0, "magnitude": 0.0}}

    positive_hits = sum(1 for t in tokens if t in positive_words)
    negative_hits = sum(1 for t in tokens if t in negative_words)

    net = positive_hits - negative_hits
    total_hits = positive_hits + negative_hits

    if total_hits == 0:
        score = 0.0
        magnitude = 0.0
    else:
        # Normalize score into [-1, 1] by dividing net by total hits
        score = max(-1.0, min(1.0, net / float(total_hits)))
        # Magnitude as the density of sentiment terms among tokens
        magnitude = min(1.0, total_hits / float(len(tokens)))

    return {"documentSentiment": {"score": score, "magnitude": magnitude}}


async def analyze_sentiment(text: str) -> dict:
    if not settings.google_api_key:
        return _analyze_offline(text)

    payload = {
        "document": {
            "type": "PLAIN_TEXT",
            "content": text,
        },
        "encodingType": "UTF8",
    }

    params = {"key": settings.google_api_key}

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(API_URL, params=params, json=payload)
            resp.raise_for_status()
            return resp.json()
    except Exception:
        # If remote API fails (e.g., invalid/restricted key or offline), use local heuristic
        return _analyze_offline(text)
