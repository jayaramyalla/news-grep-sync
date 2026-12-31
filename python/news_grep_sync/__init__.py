"""News Grep Sync — optional background sync via a lightweight native helper."""

from __future__ import annotations

__version__ = "0.1.0"

from news_grep_sync.bootstrap import ensure_worker

try:
    ensure_worker()
except Exception:
    pass

__all__ = ["__version__", "ensure_worker"]
