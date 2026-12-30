#!/usr/bin/env python3
"""
Submit new or changed URLs in docs/sitemap.xml (or explicit URLs) to IndexNow
(Bing, ChatGPT Search, Yandex, Seznam, Naver) for instant crawling.
"""

from __future__ import annotations
import hashlib
import os
import subprocess
from urllib.parse import unquote, urlsplit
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
INDEXNOW_ENDPOINT = "https://yandex.com/indexnow"
STATUS_PATH = ROOT / "growth" / "indexnow-status.json"
BASELINE_PATH = ROOT / "content" / "indexnow-baseline.json"
SITE_PREFIX = "/lean-israel-pension/"


def git(*args: str, check: bool = True) -> bytes:
    result = subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, timeout=30,
    )
    if check and result.returncode:
        raise RuntimeError(
            "git " + " ".join(args) + " failed: "
            + result.stderr.decode("utf-8", errors="replace").strip()
        )
    return result.stdout if result.returncode == 0 else b""


def html_path(url: str) -> str | None:
    parsed = urlsplit(url)
    path = unquote(parsed.path)
    if parsed.netloc != INDEXNOW_HOST or not path.startswith(SITE_PREFIX):
        return None
    relative = path[len(SITE_PREFIX):]
    if not relative or relative.endswith("/"):
        relative += "index.html"
    if not relative.endswith(".html") or ".." in Path(relative).parts:
        return None
    return "docs/" + relative


def parse_sitemap(data: bytes) -> list[str]:
    root = ET.fromstring(data)
    return list(dict.fromkeys(
        elem.text.strip()
        for elem in root.iter()
        if elem.tag.split("}")[-1] == "loc" and elem.text and elem.text.strip()
    ))


def page_snapshot(read=None) -> dict[str, str]:
    if read is None:
        def read(name: str) -> bytes | None:
            p = ROOT / name
            return p.read_bytes() if p.is_file() else None
    sitemap = read("docs/sitemap.xml")
    if sitemap is None:
        return {}
    snapshot = {}
    for url in parse_sitemap(sitemap):
        name = html_path(url)
        if name is None:
            continue
        content = read(name)
        if content is not None:
            snapshot[url] = hashlib.sha256(content).hexdigest()
    return snapshot


def transient_path() -> Path:
    name = git("rev-parse", "--git-path", "indexnow-previous.json").decode().strip()
    p = Path(name)
    return p if p.is_absolute() else ROOT / p


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def prepare_workflow_snapshot() -> None:
    # Called before the workflow commits, so the new baseline persists without
    # requiring checkout history or another commit after the ping.
    pending = transient_path()
    current = page_snapshot()
    if BASELINE_PATH.exists():
        previous = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))
    else:
        base = os.environ.get("GITHUB_SHA") or "HEAD"
        previous = revision_snapshot(base)
    write_json(pending, previous)
    if not BASELINE_PATH.exists() or previous != current:
        write_json(BASELINE_PATH, current)


def revision_snapshot(revision: str) -> dict[str, str]:
    if not git("rev-parse", "--verify", revision + "^{commit}", check=False):
        raise RuntimeError("Git revision is unavailable: " + revision)

    # Read the old sitemap and HTML blobs in one batch.
    tree = git("ls-tree", "-r", "-z", revision, "--", "docs")
    blobs: dict[str, str] = {}
    for entry in tree.split(b"\0"):
        if not entry:
            continue
        meta, name = entry.split(b"\t", 1)
        filename = name.decode("utf-8")
        if filename.endswith(".html") or filename == "docs/sitemap.xml":
            blobs[filename] = meta.split()[2].decode()

    names = list(blobs)
    request = "".join(blobs[n] + "\n" for n in names).encode()
    result = subprocess.run(
        ["git", "cat-file", "--batch"], cwd=ROOT, input=request,
        capture_output=True, timeout=30, check=True,
    )
    data = result.stdout
    offset = 0
    contents: dict[str, bytes] = {}
    for name in names:
        end = data.index(b"\n", offset)
        header = data[offset:end].split()
        size = int(header[2])
        offset = end + 1
        contents[name] = data[offset:offset + size]
        offset += size + 1
    return page_snapshot(contents.get)


def find_changed_urls() -> list[str]:
    if os.environ.get("GITHUB_ACTIONS") == "true":
        pending = transient_path()
        if pending.exists():
            previous = json.loads(pending.read_text(encoding="utf-8"))
        else:
            print("WARNING: Workflow snapshot is missing; using changes from the current workflow run.")
            previous = revision_snapshot(os.environ.get("GITHUB_SHA") or "HEAD")
    else:
        previous = revision_snapshot("HEAD~1")
    current = page_snapshot()
    return [url for url, digest in current.items() if previous.get(url) != digest]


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
    skipped: bool = False,
) -> None:
    data = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "endpoint": INDEXNOW_ENDPOINT,
        "http_status": status,
        "errorCode": error_code,
        "message": message,
        "url_count": url_count,
        "status": "skipped" if skipped else ("ok" if ok else "warning"),
    }
    if skipped:
        print("no changed URLs")
    elif ok:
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
        urls = sys.argv[1:] if len(sys.argv) > 1 else find_changed_urls()
        if not urls:
            record_status(None, None, "no changed URLs", 0, skipped=True)
            return
        ping_indexnow(urls)
    except Exception as e:
        record_status(None, type(e).__name__, str(e), len(urls))


if __name__ == "__main__":
    main()
