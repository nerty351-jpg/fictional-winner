"""
Генерация текста ответа через Google Gemini API.

Требуется переменная окружения GEMINI_API_KEY (получить ключ можно в
Google AI Studio: https://aistudio.google.com/apikey).

Ключ НИКОГДА не хранится в файлах проекта — только в переменной окружения.
"""

import logging
import os

import requests

logger = logging.getLogger(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

_ENV_MODEL = os.getenv("GEMINI_MODEL")
FALLBACK_MODELS = [
    "gemini-3.6-flash",
    "gemini-3.1-flash-lite",
    "gemini-2.5-flash-lite",
]
MODEL_CANDIDATES = [_ENV_MODEL] if _ENV_MODEL else FALLBACK_MODELS
_working_model: str | None = None


def _api_url(model: str) -> str:
    return f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def is_configured() -> bool:
    return bool(GEMINI_API_KEY)


def generate_reply(user_message: str, persona: str) -> str | None:
    if not GEMINI_API_KEY:
        logger.warning("GEMINI_API_KEY не задан — ИИ-ответ невозможен.")
        return None

    prompt = (
        f"{persona}\n\n"
        f"Сообщение собеседника в чате: {user_message}\n\n"
        "Напиши только сам ответ, без кавычек и пояснений."
    )

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 1.0,
            "maxOutputTokens": 500,
            "thinkingConfig": {"thinkingBudget": 0},
        },
    }

    global _working_model
    models_to_try = [_working_model] if _working_model else MODEL_CANDIDATES

    data = None
    last_error: Exception | None = None
    for model in models_to_try:
        try:
            resp = requests.post(
                _api_url(model),
                params={"key": GEMINI_API_KEY},
                json=payload,
                timeout=25,
            )
            resp.raise_for_status()
            data = resp.json()
            _working_model = model
            break
        except Exception as e:
            last_error = e
            logger.warning(f"Ошибка запроса к Gemini (модель {model}): {e}")
            _working_model = None
            continue

    if data is None:
        logger.warning(f"Все модели Gemini недоступны. Последняя ошибка: {last_error}")
        return None

    candidates = data.get("candidates") or []
    if not candidates:
        logger.warning(f"Gemini не вернул вариантов ответа: {data}")
        return None

    finish_reason = candidates[0].get("finishReason")
    if finish_reason == "MAX_TOKENS":
        logger.warning(
            "Ответ Gemini обрезан по лимиту токенов (finishReason=MAX_TOKENS) — "
            "увеличьте maxOutputTokens при повторении проблемы."
        )

    parts = candidates[0].get("content", {}).get("parts", [])
    text = "".join(p.get("text", "") for p in parts).strip()
    return text or None
