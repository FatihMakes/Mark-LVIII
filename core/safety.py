"""Thread-safe safety state for the JARVIS interface.

This module has no Qt dependency.  It gives workers, plugins and the GUI one
small place to publish privacy and safety events.
"""
from __future__ import annotations

from collections import deque
from threading import Lock
import time

_lock = Lock()
_events = deque(maxlen=200)
_privacy = {"microphone": "OFF", "camera": "OFF", "screen": "OFF", "lock": "UNLOCKED"}


def record(category: str, message: str, level: str = "INFO") -> None:
    category = str(category or "system").strip().upper()[:24] or "SYSTEM"
    level = str(level or "INFO").strip().upper()[:8] or "INFO"
    entry = {
        "time": time.time(),
        "category": category,
        "level": level,
        "message": str(message or "").strip()[:500],
    }
    with _lock:
        _events.appendleft(entry)


def set_privacy(name: str, state: str) -> None:
    name = str(name or "").strip().lower()
    if name not in _privacy:
        return
    with _lock:
        _privacy[name] = str(state or "OFF").strip().upper()[:16]


def snapshot_privacy() -> dict:
    with _lock:
        return dict(_privacy)


def snapshot_events(limit: int = 100) -> list[dict]:
    limit = max(1, min(200, int(limit)))
    with _lock:
        return [dict(item) for item in list(_events)[:limit]]

