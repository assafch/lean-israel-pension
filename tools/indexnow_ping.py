#!/usr/bin/env python3
"""
Submit all URLs in docs/sitemap.xml (or explicit URLs) to IndexNow
(Bing, ChatGPT Search, Yandex, Seznam, Naver) for instant crawling.
"""

from __future__ import annotations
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


def ping_indexnow(urls: list[str]) -> bool:
    if not urls:
        print("[warn] No URLs to submit to IndexNow.")
        return False
    payload = {
        "host": INDEXNOW_HOST,
        "key": INDEXNOW_KEY,
        "keyLocation": INDEXNOW_KEY_LOCATION,
        "urlList": urls,
    }
    req = urllib.request.Request(
        INDEXNOW_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            print(f"[ok] IndexNow accepted {len(urls)} URLs (HTTP {resp.status}).")
            return resp.status in (200, 202)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(f"[warn] IndexNow HTTP {e.code}: {body}", file=sys.stderr)
        return False
    except Exception as e:
        print(f"[warn] IndexNow request failed: {e}", file=sys.stderr)
        return False


def main() -> None:
    urls = sys.argv[1:] if len(sys.argv) > 1 else load_sitemap_urls()
    if not ping_indexnow(urls):
        sys.exit(1)


if __name__ == "__main__":
    main()
