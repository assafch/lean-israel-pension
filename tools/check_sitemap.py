#!/usr/bin/env python3
"""Check that docs/sitemap.xml matches the indexable pages in docs/.

Every sitemap URL must point at a real file under docs/, and every public
HTML page that should be indexed must appear in the sitemap. Pages are
left out of that set when they carry a noindex (or none) robots meta tag,
when they are not HTML documents (for example a Google site-verification
file), or when they are structural non-pages: embed.html, 404.html, and
anything under /r/ (channel redirects) or /e/ (embed host routes).

The same command then requests every sitemap URL and requires HTTP 200.
By default it serves docs/ locally under the /lean-israel-pension/ prefix
so pull requests are checked before deploy. Pass --live to request the
public site instead (sequential, with a timeout and a short retry).

Uses only the Python standard library.

Exit status is 0 when the sitemap matches and every URL returns 200,
and 1 when there is any mismatch.
"""

from __future__ import annotations

import argparse
import http.client
import re
import socket
import subprocess
import sys
import tempfile
import time
from typing import TextIO
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
SITEMAP_PATH = DOCS / "sitemap.xml"

BASE_URL = "https://assafch.github.io/lean-israel-pension"
SITE_HOST = "assafch.github.io"
SITE_PREFIX = "/lean-israel-pension"

USER_AGENT = (
    "lean-israel-pension-sitemap-check/1.0 "
    "(+https://github.com/assafch/lean-israel-pension)"
)

# Path rules for pages that must never be indexed, even if a noindex tag
# is missing. noindex itself is detected from the file, not from this list.
EXCLUDED_FILENAMES = {"embed.html", "404.html"}
EXCLUDED_DIRS = {"r", "e"}

ROBOTS_META_NAMES = {"robots", "googlebot", "bingbot"}
META_TAG_RE = re.compile(r"<meta\s+([^>]*?)>", re.IGNORECASE | re.DOTALL)
ATTR_RE = re.compile(
    r"([^\s=/>]+)\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|(\S+))",
    re.IGNORECASE,
)
COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)

# First try, then this many extra attempts. Backoff is 1s, 2s, 4s...
DEFAULT_RETRIES = 2
LOCAL_TIMEOUT_S = 10.0
LIVE_TIMEOUT_S = 20.0
LIVE_GAP_S = 0.35


def parse_meta_attrs(raw: str) -> dict[str, str]:
    attrs: dict[str, str] = {}
    for match in ATTR_RE.finditer(raw):
        key = match.group(1).lower()
        value = match.group(2) or match.group(3) or match.group(4) or ""
        attrs[key] = value
    return attrs


def has_noindex(html: str) -> bool:
    """True when a robots meta tag asks crawlers not to index the page.

    Recognises name="robots|googlebot|bingbot" in either attribute order.
    The directives noindex and none (noindex + nofollow) both exclude the page.
    Tags inside HTML comments are ignored.
    """
    visible = COMMENT_RE.sub("", html)
    for match in META_TAG_RE.finditer(visible):
        attrs = parse_meta_attrs(match.group(1))
        if attrs.get("name", "").lower() not in ROBOTS_META_NAMES:
            continue
        directives = {
            part.strip().lower()
            for part in re.split(r"[,;\s]+", attrs.get("content", ""))
            if part.strip()
        }
        if "noindex" in directives or "none" in directives:
            return True
    return False


def is_html_document(text: str) -> bool:
    """True when the file starts as an HTML document, not a verification token."""
    sample = COMMENT_RE.sub("", text[:4000])
    sample = sample.lstrip("\ufeff \t\r\n").lower()
    return sample.startswith("<!doctype html") or sample.startswith("<html")


def exclusion_reason(rel: str, text: str) -> str | None:
    """Why this docs-relative HTML path is not an indexable page, or None."""
    reasons: list[str] = []
    parts = [part for part in rel.split("/") if part]
    if parts and parts[0] in EXCLUDED_DIRS:
        label = "/r/ channel redirect" if parts[0] == "r" else "/e/ page"
        reasons.append(label)
    name = parts[-1] if parts else rel
    if name == "embed.html":
        reasons.append("embed.html")
    elif name == "404.html":
        reasons.append("404 page")
    if not is_html_document(text):
        reasons.append("not an HTML document")
    elif has_noindex(text):
        reasons.append("noindex")
    if not reasons:
        return None
    return ", ".join(reasons)


def canonical_key(rel: str) -> str:
    """Map a site-relative path onto one sitemap identity.

    The site root and index.html are the same URL. A directory index
    (blog/index.html) is the directory URL (blog/).
    """
    if rel in {"", "index.html"}:
        return ""
    if rel.endswith("/index.html"):
        return rel[: -len("index.html")]
    return rel


def key_to_url(key: str) -> str:
    if key == "":
        return f"{BASE_URL}/"
    return f"{BASE_URL}/{key}"


def split_site_url(url: str) -> tuple[str | None, str | None]:
    """Return (error, site-relative path). An empty path is the site root."""
    raw = url.strip()
    if not raw:
        return "URL is empty", None
    parsed = urllib.parse.urlsplit(raw)
    if parsed.scheme != "https" or parsed.netloc != SITE_HOST:
        return f"URL is not under {BASE_URL}", None
    if parsed.query or parsed.fragment:
        return "URL must not include a query string or fragment", None
    path = urllib.parse.unquote(parsed.path)
    if path in {SITE_PREFIX, SITE_PREFIX + "/"}:
        return None, ""
    prefix = SITE_PREFIX + "/"
    if not path.startswith(prefix):
        return f"URL path is outside {prefix}", None
    rel = path[len(prefix) :]
    if any(part in {".", ".."} for part in rel.split("/")):
        return "URL path escapes the site directory", None
    return None, rel


def display_rel(rel: str) -> str:
    if rel == "":
        return "index.html"
    if rel.endswith("/"):
        return rel + "index.html"
    return rel


def resolve_inside_docs(rel: str) -> Path | None:
    """Absolute file path for a site-relative URL, or None if it escapes docs/."""
    target = DOCS / display_rel(rel)
    docs_root = DOCS.resolve()
    candidate = target.resolve()
    try:
        candidate.relative_to(docs_root)
    except ValueError:
        return None
    return candidate


def load_sitemap_locs(path: Path) -> list[str]:
    try:
        tree = ET.parse(path)
    except ET.ParseError as exc:
        raise ValueError(f"cannot parse {path.relative_to(ROOT)}: {exc}") from exc
    root = tree.getroot()
    if root.tag.endswith("sitemapindex"):
        raise ValueError(
            f"{path.relative_to(ROOT)} is a sitemap index; expected a urlset of page URLs"
        )
    locs: list[str] = []
    for elem in root.iter():
        if elem.tag.endswith("loc"):
            locs.append((elem.text or "").strip())
    return locs


def indexable_pages() -> tuple[dict[str, str], list[tuple[str, str]]]:
    """Return (canonical key -> docs-relative path, excluded files with reasons)."""
    indexable: dict[str, str] = {}
    excluded: list[tuple[str, str]] = []
    for html_path in sorted(DOCS.rglob("*.html")):
        if not html_path.is_file():
            continue
        rel = html_path.relative_to(DOCS).as_posix()
        text = html_path.read_text(encoding="utf-8", errors="replace")
        reason = exclusion_reason(rel, text)
        if reason:
            excluded.append((rel, reason))
            continue
        key = canonical_key(rel)
        indexable[key] = rel
    return indexable, excluded


def file_mismatches(
    locs: list[str], indexable: dict[str, str]
) -> tuple[list[str], list[str], list[str]]:
    """Return (bad sitemap entries, pages missing from the sitemap, URLs to fetch)."""
    bad_entries: list[str] = []
    fetch_urls: list[str] = []
    seen: dict[str, str] = {}

    for url in locs:
        error, rel = split_site_url(url)
        if error:
            bad_entries.append(f"  - {url or '(empty loc)'}\n      {error}")
            continue
        assert rel is not None
        key = canonical_key(rel)
        previous = seen.get(key)
        if previous is not None:
            bad_entries.append(
                f"  - {url}\n      duplicate of {previous} ({key_to_url(key)})"
            )
            continue
        seen[key] = url
        fetch_urls.append(url)
        if key in indexable:
            continue
        resolved = resolve_inside_docs(rel)
        shown = display_rel(rel)
        if resolved is None:
            bad_entries.append(f"  - {url}\n      path escapes docs/")
        elif not resolved.is_file():
            bad_entries.append(f"  - {url}\n      missing file docs/{shown}")
        else:
            text = resolved.read_text(encoding="utf-8", errors="replace")
            reason = exclusion_reason(shown, text) or "not an indexable HTML page"
            bad_entries.append(
                f"  - {url}\n      docs/{shown} is not indexable ({reason})"
            )

    missing: list[str] = []
    for key, rel in sorted(indexable.items()):
        if key in seen:
            continue
        missing.append(f"  - docs/{rel}\n      expected {key_to_url(key)}")
    return bad_entries, missing, fetch_urls


class _StatusOnly(urllib.request.HTTPErrorProcessor):
    """Return the first response, including 3xx and 4xx, without following it."""

    def http_response(
        self,
        _request: urllib.request.Request,
        response: http.client.HTTPResponse,
    ) -> http.client.HTTPResponse:
        return response

    https_response = http_response


def request_status(url: str, timeout: float) -> tuple[int | None, str]:
    req = urllib.request.Request(
        url,
        method="GET",
        headers={"User-Agent": USER_AGENT, "Accept": "text/html,*/*"},
    )
    opener = urllib.request.build_opener(_StatusOnly)
    try:
        with opener.open(req, timeout=timeout) as resp:
            code = int(resp.status)
            resp.read(1)
            return code, ""
    except OSError as exc:
        return None, f"{type(exc).__name__}: {exc}"


def fetch_status(
    url: str,
    *,
    timeout: float,
    retries: int,
    live: bool,
) -> tuple[int | None, str]:
    """GET url. Retry timeouts, network errors, 429, and 5xx.

    Live checks also retry 404, in case GitHub Pages is still publishing.
    Local checks do not: a missing file is a real failure.
    """
    delay = 1.0
    code: int | None = None
    detail = ""
    attempts = max(1, retries + 1)
    for attempt in range(attempts):
        code, detail = request_status(url, timeout)
        if code == 200:
            return code, detail
        retryable = code is None or code in {429, 500, 502, 503, 504}
        if live and code == 404:
            retryable = True
        if not retryable or attempt == attempts - 1:
            return code, detail
        time.sleep(delay)
        delay *= 2
    return code, detail


def to_local_url(url: str, port: int) -> str:
    parsed = urllib.parse.urlsplit(url)
    return urllib.parse.urlunsplit(
        ("http", f"127.0.0.1:{port}", parsed.path, parsed.query, "")
    )


class LocalSite:
    """Serve docs/ at http://127.0.0.1:<port>/lean-israel-pension/."""

    def __init__(self) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="sitemap-check-")
        self._tmp: tempfile.TemporaryDirectory[str] | None = tmp
        self._log: TextIO | None = None
        self._proc: subprocess.Popen[str] | None = None
        self._log_path: Path | None = None
        try:
            root = Path(tmp.name)
            (root / "lean-israel-pension").symlink_to(DOCS.resolve(), target_is_directory=True)
            probe = socket.socket()
            try:
                probe.bind(("127.0.0.1", 0))
                self.port = int(probe.getsockname()[1])
            finally:
                probe.close()
            self._log_path = root / "http-server.log"
            log = self._log_path.open("w", encoding="utf-8")
            self._log = log
            self._proc = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "http.server",
                    str(self.port),
                    "--bind",
                    "127.0.0.1",
                    "--directory",
                    str(root),
                ],
                stdout=log,
                stderr=subprocess.STDOUT,
            )
        except OSError:
            self.close()
            raise

    def wait_until_ready(self, timeout: float = 5.0) -> None:
        if self._proc is None:
            raise RuntimeError("local HTTP server was not started")
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self._proc.poll() is not None:
                raise RuntimeError(self._failure_message())
            try:
                with socket.create_connection(("127.0.0.1", self.port), timeout=0.2):
                    return
            except OSError:
                time.sleep(0.05)
        raise RuntimeError(self._failure_message() or "local HTTP server did not accept connections")

    def _failure_message(self) -> str:
        if self._log is not None:
            self._log.flush()
        log = ""
        if self._log_path is not None:
            try:
                log = self._log_path.read_text(encoding="utf-8", errors="replace").strip()
            except OSError:
                log = ""
        code = self._proc.poll() if self._proc is not None else None
        if log:
            return f"local HTTP server failed ({code}): {log}"
        return f"local HTTP server failed ({code})"

    def close(self) -> None:
        proc = self._proc
        self._proc = None
        if proc is not None and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=3)
        log = self._log
        self._log = None
        if log is not None:
            log.close()
        tmp = self._tmp
        self._tmp = None
        if tmp is not None:
            tmp.cleanup()


def check_http(urls: list[str], *, live: bool, timeout: float, retries: int) -> list[str]:
    failures: list[str] = []
    server: LocalSite | None = None
    try:
        port: int | None = None
        if not live:
            server = LocalSite()
            server.wait_until_ready()
            port = server.port
        for index, url in enumerate(urls):
            if live and index:
                time.sleep(LIVE_GAP_S)
            if live:
                target = url
            else:
                assert port is not None
                target = to_local_url(url, port)
            code, detail = fetch_status(target, timeout=timeout, retries=retries, live=live)
            if code == 200:
                continue
            where = "live" if live else "local"
            status = str(code) if code is not None else detail
            extra = f" ({detail})" if code is not None and detail else ""
            failures.append(f"  - {url}\n      {where} HTTP {status}{extra}")
    finally:
        if server is not None:
            server.close()
    return failures


def format_report(
    *,
    bad_entries: list[str],
    missing: list[str],
    http_failures: list[str],
    excluded: list[tuple[str, str]],
    url_count: int,
    indexable_count: int,
    live: bool,
    skip_http: bool,
) -> str:
    lines: list[str] = []
    failed = bool(bad_entries or missing or http_failures)
    lines.append("Sitemap check failed." if failed else "Sitemap check passed.")
    lines.append(f"  {url_count} URLs in docs/sitemap.xml")
    lines.append(f"  {indexable_count} indexable HTML pages in docs/")
    if skip_http:
        lines.append("  HTTP check skipped")
    elif not http_failures:
        mode = "live site" if live else "local server"
        lines.append(f"  every requested sitemap URL returned HTTP 200 ({mode})")
    if bad_entries:
        lines.append("")
        lines.append("In the sitemap but not an indexable file:")
        lines.extend(bad_entries)
    if missing:
        lines.append("")
        lines.append("Indexable pages missing from the sitemap:")
        lines.extend(missing)
    if http_failures:
        lines.append("")
        lines.append("Sitemap URLs that did not return HTTP 200:")
        lines.extend(http_failures)
    if excluded:
        lines.append("")
        lines.append("Excluded (not required in the sitemap):")
        for rel, reason in excluded:
            lines.append(f"  - docs/{rel} ({reason})")
    return "\n".join(lines)


def run_check(*, live: bool, skip_http: bool, timeout: float | None, retries: int) -> int:
    if live and skip_http:
        print("Use either --live or --skip-http, not both.", file=sys.stderr)
        return 2
    if not SITEMAP_PATH.is_file():
        print(f"Missing {SITEMAP_PATH.relative_to(ROOT)}", file=sys.stderr)
        return 1
    if not DOCS.is_dir():
        print(f"Missing {DOCS.relative_to(ROOT)}/", file=sys.stderr)
        return 1
    try:
        locs = load_sitemap_locs(SITEMAP_PATH)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if not locs:
        print(f"{SITEMAP_PATH.relative_to(ROOT)} contains no <loc> URLs.", file=sys.stderr)
        return 1

    indexable, excluded = indexable_pages()
    bad_entries, missing, fetch_urls = file_mismatches(locs, indexable)
    http_failures: list[str] = []
    if not skip_http and fetch_urls:
        effective_timeout = timeout if timeout is not None else (LIVE_TIMEOUT_S if live else LOCAL_TIMEOUT_S)
        try:
            http_failures = check_http(
                fetch_urls,
                live=live,
                timeout=effective_timeout,
                retries=retries,
            )
        except RuntimeError as exc:
            print(str(exc), file=sys.stderr)
            return 1

    report = format_report(
        bad_entries=bad_entries,
        missing=missing,
        http_failures=http_failures,
        excluded=excluded,
        url_count=len(locs),
        indexable_count=len(indexable),
        live=live,
        skip_http=skip_http,
    )
    print(report)
    if bad_entries or missing or http_failures:
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live",
        action="store_true",
        help=f"Request each sitemap URL on {BASE_URL} instead of a local server",
    )
    parser.add_argument(
        "--skip-http",
        action="store_true",
        help="Only compare the sitemap to files in docs/",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=None,
        help="Per-request timeout in seconds (default: 10 local, 20 live)",
    )
    parser.add_argument(
        "--retries",
        type=int,
        default=DEFAULT_RETRIES,
        help="Extra attempts after a timeout, network error, 429, or 5xx (default: 2)",
    )
    args = parser.parse_args(argv)
    if args.retries < 0:
        print("--retries must be >= 0", file=sys.stderr)
        return 2
    if args.timeout is not None and args.timeout <= 0:
        print("--timeout must be > 0", file=sys.stderr)
        return 2
    return run_check(
        live=args.live,
        skip_http=args.skip_http,
        timeout=args.timeout,
        retries=args.retries,
    )


if __name__ == "__main__":
    sys.exit(main())
