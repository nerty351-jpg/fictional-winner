import json
import os

SETTINGS_FILE = "settings.json"

DEFAULT_PERSONA = (
    "Ты — обычный живой человек, который переписывается в Telegram. "
    "Отвечай по-русски, коротко (1-2 предложения), непринуждённо и по-дружески, "
    "как реальный собеседник в чате, а не как ассистент. Не упоминай, что ты ИИ. "
    "Не используй длинные вступления."
)


def _defaults() -> dict:
    return {
        "enabled": True,
        "chat_interval": 5,
        "chat_counters": {},
        "dm_enabled": False,
        "dm_interval": 1,
        "dm_counters": {},
        "persona": DEFAULT_PERSONA,
    }


def _load() -> dict:
    if not os.path.exists(SETTINGS_FILE):
        return _defaults()
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f) or {}
    except (json.JSONDecodeError, FileNotFoundError):
        data = {}

    defaults = _defaults()
    for key, value in defaults.items():
        data.setdefault(key, value)

    return data


def _save(data: dict) -> None:
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def is_enabled() -> bool:
    return bool(_load().get("enabled", True))


def set_enabled(value: bool) -> None:
    data = _load()
    data["enabled"] = value
    _save(data)


def get_persona() -> str:
    return _load().get("persona", DEFAULT_PERSONA)


def set_persona(text: str) -> None:
    data = _load()
    data["persona"] = text.strip() or DEFAULT_PERSONA
    _save(data)


def get_chat_interval() -> int:
    return int(_load().get("chat_interval", 5))


def set_chat_interval(n: int) -> bool:
    if n < 1:
        return False
    data = _load()
    data["chat_interval"] = n
    _save(data)
    return True


def bump_and_should_reply_chat(chat_id: int) -> bool:
    data = _load()
    counters = data.setdefault("chat_counters", {})
    key = str(chat_id)
    counters[key] = counters.get(key, 0) + 1
    interval = max(1, int(data.get("chat_interval", 5)))
    if counters[key] >= interval:
        counters[key] = 0
        _save(data)
        return True
    _save(data)
    return False


def is_dm_enabled() -> bool:
    return bool(_load().get("dm_enabled", False))


def set_dm_enabled(value: bool) -> None:
    data = _load()
    data["dm_enabled"] = value
    _save(data)


def get_dm_interval() -> int:
    return int(_load().get("dm_interval", 1))


def set_dm_interval(n: int) -> bool:
    if n < 1:
        return False
    data = _load()
    data["dm_interval"] = n
    _save(data)
    return True


def bump_and_should_reply_dm(chat_id: int) -> bool:
    data = _load()
    counters = data.setdefault("dm_counters", {})
    key = str(chat_id)
    counters[key] = counters.get(key, 0) + 1
    interval = max(1, int(data.get("dm_interval", 1)))
    if counters[key] >= interval:
        counters[key] = 0
        _save(data)
        return True
    _save(data)
    return False
