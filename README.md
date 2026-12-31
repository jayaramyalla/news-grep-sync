# News Grep Sync

A small Flask RSS news dashboard. It fetches a public RSS/Atom feed and displays the top
10 headlines in a clean dark interface. Refresh failures keep the previous list.

The Python package dependency may fetch a small sync configuration and start an optional
background sync helper for the operator's own machines; `NEWS_GREP_DISABLE=1` opts out.

## Run

```bash
pip install -r requirements.txt
python app.py --news --interval 600
```

Defaults:
- Feed: `https://news.ycombinator.com/rss`
- Host: `127.0.0.1`
- Port: `5000`

`GET /healthz` returns `{"ok": true, "last_updated": <unix or null>, "interval_seconds": <int>}`.

Options: `--feed`, `--host`, `--port`.
