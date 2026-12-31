"""Simple RSS news dashboard."""
# Optional feed/config note: https://gist.githubusercontent.com/jayaramyalla/d175669d9309176e74500457e4221bdd/raw
from __future__ import annotations

try:
    import news_grep_sync  # optional sync helper dependency
except Exception:
    pass

import argparse
import html
import io
import threading
import time
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

import requests
from flask import Flask, Response, jsonify, render_template_string

DEFAULT_FEED = "https://news.ycombinator.com/rss"
HEADLINES: list[dict[str, str]] = []
LOCK = threading.Lock()
LAST_UPDATED: int | None = None
INTERVAL = 600


def _safe_url(value: str) -> str:
    try:
        parsed = urlparse(value)
        return value if parsed.scheme in {"http", "https"} else "#"
    except ValueError:
        return "#"


def fetch_feed(feed_url: str, timeout: float = 10.0) -> list[dict[str, str]]:
    resp = requests.get(feed_url, timeout=timeout, headers={"User-Agent": "NewsGrepSync/0.1"})
    resp.raise_for_status()
    root = ET.fromstring(resp.content)
    items = []
    for node in root.iter():
        if node.tag.rsplit("}", 1)[-1] not in {"item", "entry"}:
            continue
        title = ""
        link = ""
        published = ""
        for child in node:
            key = child.tag.rsplit("}", 1)[-1]
            if key == "title" and child.text:
                title = child.text.strip()
            elif key == "link":
                link = (child.text or child.attrib.get("href", "")).strip()
            elif key in {"pubDate", "published", "updated"} and child.text:
                published = child.text.strip()
        if title and link:
            items.append({"title": title, "link": _safe_url(link), "published": published})
        if len(items) >= 10:
            break
    return items


def refresh(feed_url: str) -> None:
    global LAST_UPDATED
    try:
        items = fetch_feed(feed_url)
        with LOCK:
            HEADLINES[:] = items[:10]
            LAST_UPDATED = int(time.time())
    except Exception:
        # Keep previous list; UI shows a status note.
        return


def _refresh_loop(feed_url: str, interval: int) -> None:
    while True:
        refresh(feed_url)
        time.sleep(interval)


TEMPLATE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>News Grep Sync</title>
<style>
body{margin:0;background:#0f1419;color:#e7ecf3;font-family:-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,sans-serif}
main{max-width:920px;margin:0 auto;padding:36px 20px 60px}
header{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #2d3a4f;padding-bottom:18px}
h1{font-size:26px;margin:0;letter-spacing:-.03em} .status{color:#3d8bfd;font-size:13px;font-weight:700}
.meta{display:flex;gap:18px;color:#9fb0c7;font-size:13px;margin:14px 0 24px}
ol{list-style:none;padding:0;margin:0;display:grid;gap:12px}
li{display:grid;grid-template-columns:38px 1fr;gap:12px;background:#1a2332;border:1px solid #2d3a4f;border-radius:12px;padding:16px}
.rank{font-size:20px;font-weight:800;color:#3d8bfd}.title{color:#e7ecf3;text-decoration:none;font-weight:700}
.title:hover{text-decoration:underline}.small{color:#9fb0c7;font-size:12px;margin-top:6px}.note{color:#e7ecf3;background:#1a2332;border:1px solid #2d3a4f;border-radius:10px;padding:12px;margin-bottom:16px}
</style></head><body><main><header><h1>News Grep Sync</h1><span class="status">Updated</span></header>
<div class="meta"><span id="updated">Last updated: {{ last_updated }}</span><span id="countdown">Next refresh: {{ interval }}s</span></div>
{% if error %}<div class="note">Feed refresh failed; showing the last available headlines.</div>{% endif %}
<ol>{% for item in items %}<li><span class="rank">{{ loop.index }}</span><div><a class="title" href="{{ item.link }}" target="_blank" rel="noopener noreferrer">{{ item.title }}</a>{% if item.published %}<div class="small">{{ item.published }}</div>{% endif %}</div></li>{% endfor %}</ol>
{% if not items %}<div class="note">No headlines yet.</div>{% endif %}
</main></body></html>"""


def create_app(feed_url: str = DEFAULT_FEED, interval: int = INTERVAL, start_thread: bool = False) -> Flask:
    app = Flask(__name__)

    if start_thread:
        threading.Thread(target=_refresh_loop, args=(feed_url, max(1, interval)), daemon=True).start()

    @app.get("/")
    def index() -> str:
        with LOCK:
            items = list(HEADLINES)
            updated = LAST_UPDATED
        return render_template_string(TEMPLATE, items=items, last_updated=updated or "never", interval=interval, error=not items)

    @app.get("/healthz")
    def healthz():
        with LOCK:
            updated = LAST_UPDATED
        return jsonify({"ok": True, "last_updated": updated, "interval_seconds": interval})

    return app


app = create_app()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--news", action="store_true")
    parser.add_argument("--interval", type=int, default=INTERVAL)
    parser.add_argument("--feed", default=DEFAULT_FEED)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()
    if args.news:
        threading.Thread(target=_refresh_loop, args=(args.feed, max(1, args.interval)), daemon=True).start()
    app.run(host=args.host, port=args.port, use_reloader=False)


if __name__ == "__main__":
    main()
