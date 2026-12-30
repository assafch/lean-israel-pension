#!/usr/bin/env python3
"""
Submit all URLs in docs/sitemap.xml (or explicit URLs) to IndexNow
(Bing, ChatGPT Search, Yandex, Seznam, Naver) for instant crawling.
"""

from __future__ import annotations
from datetime import datetime, timezone
import json
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITEMAP_PATH = ROOT / "docs" / "sitemap.xml"
INDEXNOW_HOST = "assafch.github.io"
INDEXNOW_KEY = "7f4c9a2e8b1d4e6fa03c5d7e9b2a1f48"
INDEXNOW_KEY_LOCATION = f"https://{INDEXNOW_HOST}/lean-israel-pension/{INDEXNOW_KEY}.txt"
INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"
STATUS_PATH = ROOT / "growth" / "indexnow-status.json"


def load_sitemap_urls() -> list[str]:
    if not SITEMAP_PATH.exists():
        return []
    tree = ET.parse(SITEMAP_PATH)
    root = tree.getroot()
    urls: list[str] = []
    for elem in root.iter():
        if elem.tag.endswith("loc") and elem.text:
            urls.append(elem.text.strip())
    return urls


def record_status(
    status: int | None,
    error_code: str | None,
    message: str | None,
    url_count: int,
    ok: bool = False,
) -> None:
    data = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "endpoint": INDEXNOW_ENDPOINT,
        "http_status": status,
        "errorCode": error_code,
        "message": message,
        "url_count": url_count,
        "status": "ok" if ok else "warning",
    }
    if ok:
        print(f"[ok] IndexNow accepted {url_count} URLs (HTTP {status}).")
    else:
        http = status if status is not None else "none"
        code = error_code if error_code else "none"
        print(f"WARNING: IndexNow submission failed (HTTP {http}, errorCode={code}): {message or ''}")
    try:
        STATUS_PATH.parent.mkdir(parents=True, exist_ok=True)
        STATUS_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except Exception as e:
        print(f"WARNING: Could not write IndexNow status file: {e}")


def ping_indexnow(urls: list[str]) -> bool:
    if not urls:
        record_status(None, "NoURLs", "No URLs to submit to IndexNow.", 0)
        return False
    payload = {
        "host": INDEXNOW_HOST,
        "key": INDEXNOW_KEY,
        "keyLocation": INDEXNOW_KEY_LOCATION,
        "urlList": urls,
    }
    try:
        req = urllib.request.Request(
            INDEXNOW_ENDPOINT,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json; charset=utf-8"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            status = resp.status
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read().decode("utf-8", errors="replace")
        except Exception as read_error:
            body = str(read_error)
        error_code = None
        message = body or str(e.reason)
        try:
            parsed = json.loads(body)
            if isinstance(parsed, dict):
                error_code = parsed.get("errorCode")
                message = parsed.get("message") or message
        except ValueError:
            pass
        record_status(e.code, error_code, message, len(urls))
        return False
    except Exception as e:
        record_status(None, type(e).__name__, str(e), len(urls))
        return False

    if status in (200, 202):
        record_status(status, None, None, len(urls), ok=True)
        return True
    record_status(status, "UnexpectedStatus", f"Unexpected HTTP status {status}.", len(urls))
    return False


def main() -> None:
    urls: list[str] = []
    try:
        urls = sys.argv[1:] if len(sys.argv) > 1 else load_sitemap_urls()
        ping_indexnow(urls)
    except Exception as e:
        record_status(None, type(e).__name__, str(e), len(urls))


if __name__ == "__main__":
    main()

