#!/usr/bin/env python3
"""
Autonomous Daily SEO/GEO Blog & Growth Bot for `lean-israel-pension`.
Runs via GitHub Actions on a daily cron schedule (or manually via `--dry-run`):
  1. Picks the next unpublished topic from `content/topic-queue.json`.
  2. Generates a grounded Hebrew article JSON (anchored to Lean-verified 2026 numbers)
     via Gemini API (`GEMINI_API_KEY`) or deterministic structured fallback.
  3. Generates a bespoke 16:9 editorial illustration via Nano Banana 3
     (`gemini-2.5-flash-image` / `gemini-3-pro-image-preview`) into `docs/assets/`.
  4. Rebuilds the static site (`tools/make-site.py`) including `sitemap.xml`,
     `feed.xml` (RSS), `llms.txt`, and `llms-full.txt` for AI search traffic.
  5. Optionally distributes the new article link to Telegram and/or X (Twitter)
     when secrets are configured in GitHub Actions.
"""

from __future__ import annotations
import argparse
import base64
import datetime as dt
import difflib
import json
import re
import os
import subprocess
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE_PATH = ROOT / "content" / "topic-queue.json"
POSTS_DIR = ROOT / "content" / "posts"
ASSETS_DIR = ROOT / "docs" / "assets"
BASE_URL = "https://assafch.github.io/lean-israel-pension"

VERIFIED_2026_FACTS = """
Verified 2026 Israeli Pension Statutory Parameters (Lean 4 checked):
- Average wage (השכר הממוצע במשק): 13,769 NIS/month
- §9a Form 161d qualifying pension cap: 9,430 NIS/month
- §9a Exemption ramp-up: 57.0% (2025, 967,518 NIS) -> 57.5% (2026, 976,005 NIS) -> 62.5% (2027, 1,060,875 NIS) -> 67.0% (2028, 1,137,258 NIS)
- Form 161d severance clawback: 1.35 NIS burned per 1 NIS of exempt severance withdrawn within 32 years
- Amendment 190 minimal pension threshold: 5,306 NIS/month; locked first tier: 38,412 NIS; lump-sum 15% nominal beats 25% real when inflation < 40% of nominal gain; annuity = 0% tax
- Investment Provident Fund (קופת גמל להשקעה) annual cap: 81,711 NIS/year per person (163,422 NIS/couple)
- Controlling shareholder (בעל שליטה) §32(9) deductible severance cap: 13,750 NIS/year; dividend effective tax: 46.10% (23% corp + 30% div) or 49.95% with 5% surtax
- Self-employed optimal pension: 16.5% up to 232,800 NIS (DERIVED: arithmetic from the 9,700 NIS/month self-employed income cap under sec. 47(a), i.e. 2 x 9,700 x 12; not an official annual number in the Tax Authority booklet, so say 'about'/'calculated', never 'official annual cap'); Keren Hishtalmut 4.5% deductible up to the 293,397 NIS annual determining-income cap (sec. 17(5a)); 20,566 NIS/year is the annual preferential-deposit cap (הפקדה מוטבת 9(16א)/(16ב)) - an annual benefit-eligible deposit cap, NOT 'tax-exempt' and NOT a deduction
- Reg. 38a small total balance <= 108,000 NIS (age 60+), inactive <= 8,000 NIS
"""


def existing_slugs() -> set[str]:
    slugs = set()
    for p in POSTS_DIR.glob("*.json"):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            if "slug" in data:
                slugs.add(data["slug"])
        except Exception:
            pass
    return slugs


def pick_next_topic() -> dict | None:
    queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
    done = existing_slugs()
    for item in queue:
        if item["slug"] not in done:
            return item
    return None


def http_json(url: str, payload: dict, headers: dict | None = None, timeout: int = 60) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **(headers or {})},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def related_page_context(topic: dict, limit: int = 3500) -> str:
    """Visible text of the topic's related site page, used to ground conditions and wording."""
    rel = (topic.get("relatedPage") or "").strip()
    path = ROOT / "docs" / rel
    if not rel or not path.is_file():
        return ""
    try:
        import html as _html
        raw = path.read_text(encoding="utf-8")
    except Exception:
        return ""
    raw = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.S)
    m = re.search(r"<main[^>]*>(.*?)</main>", raw, flags=re.S)
    raw = m.group(1) if m else raw
    cut = raw.find("מדריכים ומחשבונים נוספים באתר")
    if cut > 0:
        raw = raw[:cut]
    text = _html.unescape(re.sub(r"<[^>]+>", " ", raw))
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return ""
    return (
        f"\nתוכן העמוד הקשור באתר ({rel}), לשימוש כמקור לניסוח, לתנאים ולמספרים של הנושא:\n"
        + text[:limit]
        + "\n"
    )


def generate_article_with_gemini(topic: dict, api_key: str, retry_reasons: list[str] | None = None) -> dict | None:
    retry_note = ""
    if retry_reasons:
        retry_note = (
            "\nהניסיון הקודם נפסל בבדיקת האיכות מהסיבות הבאות:\n- "
            + "\n- ".join(retry_reasons)
            + "\nכתוב את המאמר מחדש ותקן את כל הבעיות האלה.\n"
        )
    prompt = f"""
כתוב מאמר SEO/GEO חד, מסקרן ובעל CTR גבוה בעברית (כאב + מספר מדויק + סקרנות, בלי שקרים, בלי מילות באזז של AI וללא קווים מפרידים ארוכים) על הנושא:
נושא בסיס: {topic['title']}

כללי ניסוח מחייבים:
- כתוב עברית טבעית ומלאה. אל תדביק מילות מפתח גולמיות או רשימות מילים בלי פסיקים לתוך משפטים.
- לעולם אל תכתוב מזהים של Lean (מחרוזות שמתחילות ב-IlPension.) בשום שדה.
- כתוב מספרים עם פסיקים לאלפים וסימן ₪ (למשל 38,412 ₪).
- אל תציג 31.12, 28.12 או "עד סוף דצמבר" כדדליין עובדתי.
- אל תכניס משפט על מועד הפקדה ("מתי הכסף צריך להגיע") אם הנושא אינו על הפקדות. אם הנושא על הפקדות, כתוב "בדרך כלל עד סוף השנה, ודאו מול הקופה מתי הכסף צריך להגיע".
- אל תחזור על הכותרת כלשונה ב-TL;DR, בגוף הסעיפים או בתשובות ה-FAQ. כל סעיף צריך להסביר משהו חדש.
- כשמספר תלוי בתנאי (למשל מצב משפחתי, גיל, סוג קופה), כתוב את התנאי במפורש ליד המספר.
- אל תוסיף מספרים שאינם קשורים לנושא רק כי הם מופיעים ברשימת הנתונים.
- אל תציג דוגמה מספרית כחיסכון כללי או מובטח. ציין לאיזו תקופה הדוגמה מתייחסת (למשל "בשנה הראשונה") ומול מה משווים.
- כתוב מאמר מלא: 5 עד 6 סעיפים, תרשים של 4 שלבים ו-4 עד 5 שאלות נפוצות.
- תקרת 9,430 ₪ לחודש לפי 9א(א) נקראת "קצבה מזכה", לא "קצבה מוכרת".
- כתוב עברית בלבד: בלי אותיות ערביות, רוסיות או משפות אחרות, ובלי מילים שמערבבות אותיות עבריות ולטיניות (למשל לא "הדeadline"). מילים לועזיות כמו API, ZIP או Lean 4 כותבים כמילים נפרדות.

השתמש אך ורק בנתונים המאומתים הבאים (אל תמציא מספרים):
{VERIFIED_2026_FACTS}
{related_page_context(topic)}
{example_facts_context(topic)}

החזר JSON תקין בלבד (ללא markdown fences) עם המפתחות הבאים:
{{
  "title": "כותרת High-CTR מסקרנת עם מספר מדויק בעברית (עד 72 תווים)",
  "description": "תיאור מטא בעברית עד 155 תווים",
  "tldr": "תשובה ישירה ב-2 עד 3 משפטים עם מספרים מדויקים ל-Featured Snippet ולמנועי AI",
  "flowchart": [
    {{"step": "שלב 1", "title": "כותרת קצרה", "detail": "הסבר מעשי קצר"}},
    {{"step": "שלב 2", "title": "כותרת קצרה", "detail": "הסבר מעשי קצר"}},
    {{"step": "שלב 3", "title": "כותרת קצרה", "detail": "הסבר מעשי קצר"}},
    {{"step": "שלב 4", "title": "כותרת קצרה", "detail": "הסבר מעשי קצר"}}
  ],
  "sections": [
    {{"heading": "כותרת משנה 1", "body": "פסקה מקצועית מעשית בעברית"}},
    {{"heading": "כותרת משנה 2", "body": "פסקה מקצועית מעשית עם דוגמה מספרית"}},
    {{"heading": "כותרת משנה 3", "body": "מה עושים בפועל ואיזה טופס מגישים"}}
  ],
  "faq": [
    {{"q": "שאלה נפוצה 1", "a": "תשובה מדויקת"}},
    {{"q": "שאלה נפוצה 2", "a": "תשובה מדויקת"}}
  ]
}}
{retry_note}"""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    try:
        res = http_json(
            url,
            {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json", "temperature": 0.3},
            },
        )
        raw = res["candidates"][0]["content"]["parts"][0]["text"]
        return json.loads(raw)
    except Exception as e:
        print(f"[warn] Gemini text generation skipped/failed: {e}", file=sys.stderr)
        return None


def generate_nano_banana_image(topic: dict, api_key: str, out_path: Path) -> bool:
    """Generate a 16:9 editorial image via Nano Banana 3 (Gemini Image API)."""
    models = ["gemini-3-pro-image-preview", "gemini-2.5-flash-image"]
    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": topic["imagePrompt"]}]}],
            "generationConfig": {"responseModalities": ["IMAGE"]},
        }
        try:
            res = http_json(url, payload, timeout=90)
            parts = res["candidates"][0]["content"]["parts"]
            for part in parts:
                inline = part.get("inlineData") or part.get("inline_data")
                if inline and inline.get("data"):
                    out_path.parent.mkdir(parents=True, exist_ok=True)
                    out_path.write_bytes(base64.b64decode(inline["data"]))
                    print(f"[ok] Generated Nano Banana image via {model}: {out_path}")
                    return True
        except Exception as e:
            print(f"[warn] Nano Banana model {model} unavailable: {e}", file=sys.stderr)
    return False


def _page_text(fragment: str) -> str:
    import html as _html
    return re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def related_page_parts(topic: dict) -> dict | None:
    """Structured, already-published facts from the topic's related site page."""
    rel = (topic.get("relatedPage") or "").strip()
    path = ROOT / "docs" / rel
    if not rel or not path.is_file():
        return None
    try:
        raw = path.read_text(encoding="utf-8")
    except Exception:
        return None
    m = re.search(r'<section class="tldr-box">(.*?)</section>', raw, flags=re.S)
    tldr = ""
    if m:
        pm = re.search(r"<p[^>]*>(.*?)</p>", m.group(1), flags=re.S)
        tldr = _page_text(pm.group(1) if pm else m.group(1))
    if not tldr:
        dm = re.search(r'<meta name="description" content="([^"]*)"', raw)
        if dm:
            import html as _html
            tldr = _html.unescape(dm.group(1)).strip()
    steps = []
    chunks = raw.split('<div class="flow-step">')[1:]
    for block in chunks:
        block = block.split('<div class="flow-step">')[0]
        hm = re.search(r"<h3[^>]*>(.*?)</h3>", block, flags=re.S)
        pm = re.search(r"<p[^>]*>(.*?)</p>", block, flags=re.S)
        if hm and pm:
            steps.append({"title": _page_text(hm.group(1)), "detail": _page_text(pm.group(1))})
    faqs = []
    for fm in re.finditer(r'<div class="faq-item">\s*<h3[^>]*>(.*?)</h3>\s*<p[^>]*>(.*?)</p>', raw, flags=re.S):
        faqs.append({"q": _page_text(fm.group(1)), "a": _page_text(fm.group(2))})
    if not tldr and not faqs:
        return None
    return {"tldr": tldr, "steps": steps, "faq": faqs}


def build_fallback_article(topic: dict) -> dict:
    article = _build_page_fallback_article(topic)
    if "המדריך מסביר את הכללים" in article.get("tldr", ""):
        return article
    candidate = {"title": topic["title"], "imageAlt": f"איור למדריך: {topic['title']}", **article}
    if example_facts_problems(candidate, topic):
        tokens = set()
        for _, text in _rendered_strings(candidate):
            tokens.update(_numeric_tokens(text))
        added = []
        for f in topic_example_facts(topic) or []:
            if isinstance(f, dict) and f.get("context"):
                context = f["context"]
                if _token_key(f.get("result", "")) in tokens and context not in added:
                    article["sections"].append({"heading": "הדוגמה המספרית וההנחות שלה", "body": context})
                    added.append(context)
    return article


def _build_page_fallback_article(topic: dict) -> dict:
    """Last-resort article. Uses the related page's published facts when available
    (short and specific), otherwise the clean generic fallback."""
    parts = related_page_parts(topic)
    if parts and not parts["steps"] and len(parts["faq"]) >= 3:
        parts["steps"] = [{"title": f["q"], "detail": f["a"]} for f in parts["faq"][:4]]
    if parts and parts["tldr"] and len(parts["faq"]) >= 2 and len(parts["steps"]) >= 3:
        title = topic["title"].strip()
        tldr = parts["tldr"]
        if difflib.SequenceMatcher(None, _normalize_text(title), _normalize_text(tldr)).ratio() >= 0.8:
            tldr = "בקצרה: " + tldr
        steps = parts["steps"][:4]
        while len(steps) < 4:
            steps.append({"title": "בדיקה במחשבון", "detail": "בודקים את הנתונים במחשבון באתר, שרץ בדפדפן בלי הרשמה."})
        sections = [{"heading": st["title"], "body": st["detail"]} for st in parts["steps"][:4]]
        for f in parts["faq"][:2]:
            sections.append({"heading": f["q"], "body": f["a"]})
        return {
            "description": tldr[:155],
            "tldr": tldr,
            "flowchart": [
                {"step": f"שלב {i + 1}", "title": st["title"], "detail": st["detail"]}
                for i, st in enumerate(steps)
            ],
            "sections": sections,
            "faq": parts["faq"][:5],
        }
    return build_generic_fallback_article(topic)


def build_generic_fallback_article(topic: dict) -> dict:
    """Deterministic Hebrew fallback built only from the topic title (no raw keyword, no Lean id)."""
    title = topic["title"].strip()
    timing = "בדרך כלל עד סוף השנה, ודאו מול הקופה מתי הכסף צריך להגיע"
    deposit_topic = topic_is_about_deposits(topic)
    return {
        "description": f"{title[:150]}",
        "tldr": (
            "המדריך מסביר את הכללים ואת המספרים המאומתים לשנת 2026, "
            "ומציע צעדים לבדיקה לפני שמחליטים."
            + (f" לגבי מועד ההפקדה: {timing}." if deposit_topic else "")
        ),
        "flowchart": [
            {"step": "שלב 1", "title": "איסוף הנתונים", "detail": "אוספים את הדוחות השנתיים של הקופות או את קובץ המסלקה הפנסיונית, ובודקים את הסכומים שנצברו ושהופקדו."},
            {"step": "שלב 2", "title": "בדיקה במחשבון", "detail": "מזינים את הנתונים במחשבון באתר. החישוב רץ בדפדפן, בלי הרשמה ובלי שליחת פרטים מזהים."},
            {"step": "שלב 3", "title": "בדיקה מול הקופה", "detail": "מוודאים מול הקופה את הנתונים ואת המועדים הרלוונטיים." + (f" {timing}." if deposit_topic else "")},
            {"step": "שלב 4", "title": "החלטה ותיעוד", "detail": "מקבלים החלטה אחרי בדיקה מול יועץ פנסיוני מורשה או רואה חשבון, ושומרים את האישורים."},
        ],
        "sections": [
            {"heading": "על מה המדריך", "body": "המדריך מרכז את הכללים ואת המספרים המאומתים לשנת 2026 בנושא, ומה כדאי לבדוק לפני שמקבלים החלטה."},
            {"heading": "מה בודקים בפועל", "body": "בודקים את הנתונים האישיים מול הדוחות של הקופה, משווים אותם לכללים ולתקרות של 2026, ובודקים את התוצאה במחשבון באתר לפני שמקבלים החלטה."},
            {"heading": "מועד ופעולה", "body": (f"אם מדובר בהפקדה לשנת המס הנוכחית: {timing}, ומבקשים אישור הפקדה." if deposit_topic else "בודקים מול הקופה ופקיד השומה את המועדים הרלוונטיים לנושא, ושומרים את האישורים.")},
        ],
        "faq": [
            {"q": "האם החישוב באתר חינמי וללא פרטים מזהים?", "a": "כן. פנסיה פתוחה הוא כלי חישוב חינמי בקוד פתוח, והחישוב רץ בדפדפן בלי הרשמה."},
            {"q": "עד מתי צריך לפעול?", "a": (f"אין תאריך אחד שהוא דדליין רשמי לכל הקופות. {timing}." if deposit_topic else "המועדים תלויים בנושא ובקופה. ודאו מול הקופה ופקיד השומה.")},
        ],
    }


# Strings that must never appear in rendered post text.
BOILERPLATE_MARKERS = (
    "מדריך פרקטי המבוסס על החקיקה הפנסיונית",
    "מדריך מעשי עם תרשים זרימה ומחשבון חי",
    "מאומת מתמטית במודל הקוד הפתוח שלנו",
    "הנוסחה וההוכחה זמינות בקוד פתוח בעמוד הוכחות Lean 4 תחת",
    "מילת מפתח",
)


def _rendered_strings(post: dict) -> list[tuple[str, str]]:
    """All text fields that end up in HTML/llms output. leanTheorem is metadata and excluded."""
    out: list[tuple[str, str]] = []
    for key in ("title", "description", "imageAlt", "tldr"):
        if isinstance(post.get(key), str):
            out.append((key, post[key]))
    for i, st in enumerate(post.get("flowchart") or []):
        for k in ("step", "title", "detail"):
            if isinstance(st, dict) and isinstance(st.get(k), str):
                out.append((f"flowchart[{i}].{k}", st[k]))
    for i, sec in enumerate(post.get("sections") or []):
        for k in ("heading", "body"):
            if isinstance(sec, dict) and isinstance(sec.get(k), str):
                out.append((f"sections[{i}].{k}", sec[k]))
    for i, f in enumerate(post.get("faq") or []):
        for k in ("q", "a"):
            if isinstance(f, dict) and isinstance(f.get(k), str):
                out.append((f"faq[{i}].{k}", f[k]))
    for i, l in enumerate(post.get("internalLinks") or []):
        if isinstance(l, dict) and isinstance(l.get("text"), str):
            out.append((f"internalLinks[{i}].text", l["text"]))
    cta = post.get("cta")
    if isinstance(cta, dict) and isinstance(cta.get("text"), str):
        out.append(("cta.text", cta["text"]))
    return out


def keyword_is_raw(keyword: str) -> bool:
    """A keyword counts as raw when it has 4+ digit numbers without thousands commas
    (e.g. 38412, 5306) or is a long unpunctuated word list (6+ tokens, no punctuation).
    Natural short phrases such as "הודעה על תשלומים פטורים" are allowed in text."""
    k = keyword.strip()
    # 4-digit years (1990-2099) are natural in Hebrew text and do not make a keyword raw.
    for m in re.finditer(r"(?<![\d,])\d{4,}(?![\d,])", k):
        n = m.group(0)
        if len(n) == 4 and 1990 <= int(n) <= 2099:
            continue
        return True
    if len(k.split()) >= 6 and not re.search(r"[,.:;?!–—]", k):
        return True
    return False


_ARABIC_RANGES = ((0x0600, 0x06FF), (0x0750, 0x077F), (0xFB50, 0xFDFF), (0xFE70, 0xFEFF))


def foreign_script_problems(text: str) -> list[str]:
    """Detect Arabic/Cyrillic/other non-Hebrew non-Latin letters and tokens mixing Hebrew and Latin letters."""
    found: list[str] = []
    for ch in text:
        cp = ord(ch)
        if any(a <= cp <= b for a, b in _ARABIC_RANGES):
            found.append("Arabic character")
            break
    if re.search(r"[\u0400-\u04FF]", text):
        found.append("Cyrillic character")
    for ch in text:
        if ch.isalpha() and not ("\u0590" <= ch <= "\u05FF") and "LATIN" not in unicodedata.name(ch, ""):
            cp = ord(ch)
            if not any(a <= cp <= b for a, b in _ARABIC_RANGES) and not (0x0400 <= cp <= 0x04FF):
                found.append(f"foreign letter U+{cp:04X}")
                break
    for tok in re.findall(r"[A-Za-z\u0590-\u05FF]+", text):
        if re.search(r"[A-Za-z]", tok) and re.search(r"[\u0590-\u05FF]", tok):
            found.append(f"mixed Hebrew-Latin token ({tok})")
            break
    return found


DEPOSIT_TOPIC_MARKERS = ("הפקד", "סוף שנה", "סוף השנה", "קרן השתלמות", "מוטבת")
DEPOSIT_DEADLINE_MARKERS = ("מועד ההפקדה", "מתי הכסף צריך להגיע", "מועד הגעת הכספים")


def topic_is_about_deposits(topic: dict) -> bool:
    text = f"{topic.get('title', '')} {topic.get('keyword', '')} {topic.get('slug', '')}"
    return any(m in text for m in DEPOSIT_TOPIC_MARKERS)


def _normalize_text(text: str) -> str:
    text = re.sub(r"[^\w\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def title_repetition_problems(post: dict) -> list[str]:
    """Reject posts whose title (or near-verbatim title) is repeated as body text."""
    title = post.get("title") if isinstance(post.get("title"), str) else ""
    nt = _normalize_text(title)
    if len(nt) < 20:
        return []
    problems: list[str] = []
    fields: list[tuple[str, str]] = []
    if isinstance(post.get("tldr"), str):
        fields.append(("tldr", post["tldr"]))
    for i, sec in enumerate(post.get("sections") or []):
        if isinstance(sec, dict) and isinstance(sec.get("body"), str):
            fields.append((f"sections[{i}].body", sec["body"]))
    for i, f in enumerate(post.get("faq") or []):
        if isinstance(f, dict) and isinstance(f.get("a"), str):
            fields.append((f"faq[{i}].a", f["a"]))
    for where, text in fields:
        n = _normalize_text(text)
        if nt in n:
            problems.append(f"{where}: title repeated verbatim")
            continue
        # Body mostly the title: compare against the whole field and against its sentences.
        candidates = [n] + [_normalize_text(x) for x in re.split(r"[.!?]\s+", text)]
        best = max((difflib.SequenceMatcher(None, nt, c).ratio() for c in candidates if c), default=0.0)
        if best >= 0.85:
            problems.append(f"{where}: text mostly repeats the title (similarity {best:.2f})")
    return problems


# Known numeric examples. A topic's own exampleFacts take precedence; these defaults
# also cover new topics that reuse the same Lean theorem.
DEFAULT_EXAMPLE_FACTS = {'IlPension.AssetLocation.haSolidit300kExample': [{'result': '2,175',
                                                   'required': ['150,000', '7%', '2%', '2,625', '450'],
                                                   'context': 'לדוגמה, בשנה הראשונה: 150,000 ₪ במניות בתשואה '
                                                              'של 7% ו-150,000 ₪ באגרות חוב שקליות לא צמודות '
                                                              'בתשואה של 2%. מניות בתיק ממוסה במס של 25% '
                                                              'ריאלי (סעיף 91) ואגרות חוב בקרן השתלמות: מס '
                                                              'של 2,625 ₪. אגרות חוב בתיק ממוסה במס של 15% '
                                                              'נומינלי (סעיף 125ג) ומניות בקרן השתלמות: מס '
                                                              'של 450 ₪. ההפרש הוא 2,175 ₪ בשנה הראשונה.'}],
 'IlPension.FeeCompounding.maxVsDefaultExample': [{'result': '2,260',
                                                   'required': ['200,000', '30,000', '3,300', '1,040'],
                                                   'context': 'לדוגמה: צבירה של 200,000 ₪ והפקדה שנתית של '
                                                              '30,000 ₪. בתקרה החוקית, 0.50% מהצבירה, 6.00% '
                                                              'מההפקדה ו-0.25% הוצאות השקעה ישירות, העלות '
                                                              'היא 3,300 ₪ בשנה. בקרן ברירת המחדל, 0.22% '
                                                              'מהצבירה, 1.00% מההפקדה ו-0.15% הוצאות השקעה '
                                                              'ישירות, העלות היא 1,040 ₪ בשנה. ההפרש הוא '
                                                              '2,260 ₪ בשנה.'}]}


def _normalize_number(n: str) -> str:
    n = n.replace(",", "")
    if "." in n:
        n = n.rstrip("0").rstrip(".")
    return n or "0"


_NUMBER_RE = re.compile(
    r"(?<![\d.,])(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?!\d)"
    r"(\s*%|\s*מיליון(?:\s*₪)?|\s*אחוז(?:ים)?)?"
)


def _numeric_tokens(text: str) -> set[str]:
    """Normalized numeric tokens; percentages stay distinct from amounts."""
    out: set[str] = set()
    for m in _NUMBER_RE.finditer(text):
        n = _normalize_number(m.group(1))
        suffix = (m.group(2) or "").strip()
        if suffix == "%" or suffix.startswith("אחוז"):
            out.add(n + "%")
        elif suffix.startswith("מיליון"):
            from decimal import Decimal
            out.add(_normalize_number(format(Decimal(n) * 1000000, "f")))
        else:
            out.add(n)
    if re.search(r"(?<![\d\u0590-\u05FF.,])[ובהלמכש]?מיליון(?![\u0590-\u05FF])", text):
        out.add("1000000")
    return out


def _token_key(token: str) -> str:
    token = str(token).strip()
    # A required item may be a short phrase such as "150,000 ₪"; use its first numeric token.
    m = _NUMBER_RE.search(token)
    if m:
        keys = _numeric_tokens(m.group(0))
        if keys:
            return next(iter(keys))
    return token


def topic_example_facts(topic: dict) -> list[dict]:
    if "exampleFacts" in topic and topic["exampleFacts"] is not None:
        return topic["exampleFacts"]
    theorem = (topic.get("leanTheorem") or "").strip()
    if not theorem:
        return []
    if theorem in DEFAULT_EXAMPLE_FACTS:
        return DEFAULT_EXAMPLE_FACTS[theorem]
    try:
        queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
        for item in queue:
            if item.get("leanTheorem") == theorem and item.get("exampleFacts"):
                return item["exampleFacts"]
    except Exception:
        pass
    return []


def lean_theorem_doc(topic: dict) -> str:
    """The cited theorem's Lean documentation, without raw identifiers."""
    theorem = (topic.get("leanTheorem") or "").strip()
    if not theorem.startswith("IlPension."):
        return ""
    parts = theorem.split(".")
    name = parts[-1]
    preferred = ROOT / "IlPension" / (parts[1] + ".lean")
    files = ([preferred] if preferred.is_file() else []) + [
        p for p in sorted((ROOT / "IlPension").rglob("*.lean")) if p != preferred
    ]
    for path in files:
        try:
            src = path.read_text(encoding="utf-8")
        except OSError:
            continue
        m = re.search(
            r"/--((?:(?!-/).)*?)-/\s*(?:theorem|lemma)\s+" + re.escape(name) + r"\b",
            src, flags=re.S,
        )
        if m:
            doc = re.sub(r"\s+", " ", m.group(1)).strip()
            return re.sub(r"IlPension\.[\w.]+", "", doc)
    return ""


def example_facts_context(topic: dict) -> str:
    facts = topic_example_facts(topic)
    lines = []
    doc = lean_theorem_doc(topic)
    if doc:
        lines.append("תיעוד המשפט ב-Lean 4 שעליו מבוסס הנושא (לשימוש כמקור; אין להעתיק מזהים):\n" + doc)
    if isinstance(facts, list) and facts:
        lines.append("נתוני הדוגמאות המחייבים: אם תוצאה כלשהי מופיעה במאמר, חובה לכתוב לפחות במקום אחד בגוף המאמר (TL;DR, סעיף או תשובה לשאלה) את התוצאה יחד עם כל ההנחות ובסיס ההשוואה. סמנו דוגמה במילים \"לדוגמה\", ואל תשנו את בסיס ההשוואה.")
        for f in facts:
            if isinstance(f, dict):
                lines.append(
                    f"- תוצאה: {f.get('result', '')}. מספרים שחובה לכלול: "
                    + ", ".join(str(x) for x in f.get("required", []))
                    + f". {f.get('context', '')}"
                )
    return ("\n" + "\n".join(lines) + "\n") if lines else ""


def example_facts_problems(post: dict, topic: dict) -> list[str]:
    facts = topic_example_facts(topic)
    if not facts:
        return []
    if not isinstance(facts, list) or any(
        not isinstance(f, dict) or not f.get("result") or not isinstance(f.get("required"), list)
        for f in facts
    ):
        return ["exampleFacts: invalid structure in topic queue"]
    tokens: set[str] = set()
    for _, text in _rendered_strings(post):
        tokens.update(_numeric_tokens(text))

    # Logical units: a section, FAQ pair or flowchart step is read together.
    units: list[str] = []
    if isinstance(post.get("tldr"), str):
        units.append(post["tldr"])
    for key, members in (
        ("sections", ("heading", "body")),
        ("faq", ("q", "a")),
        ("flowchart", ("title", "detail")),
    ):
        items = post.get(key)
        if isinstance(items, list):
            for item in items:
                if isinstance(item, dict):
                    units.append(" ".join(str(item.get(k, "")) for k in members))

    problems = []
    for f in facts:
        result = str(f["result"])
        rk = _token_key(result)
        if rk not in tokens:
            continue
        required = [str(x) for x in f["required"]]
        missing = [x for x in required if _token_key(x) not in tokens]
        if missing:
            problems.append(
                f"example {result}: missing assumptions or comparison values ({', '.join(missing)}). "
                f"Write the full example: {f.get('context', '')}"
            )
            continue
        full = False
        for u in units:
            ut = _numeric_tokens(u)
            if rk in ut and all(_token_key(x) in ut for x in required):
                full = True
                break
        if not full:
            problems.append(
                f"example {result}: no single TL;DR, section or FAQ states the result together with all "
                f"required values ({', '.join(required)}). Write the full example: {f.get('context', '')}"
            )
    return problems


def validate_post(post: dict, topic: dict) -> list[str]:
    """Return a list of problems; empty list means the post is safe to publish."""
    problems: list[str] = []
    for key in ("title", "description", "tldr"):
        if not isinstance(post.get(key), str) or not post.get(key, "").strip():
            problems.append(f"missing or empty field: {key}")
    for key in ("sections", "faq", "flowchart"):
        if not isinstance(post.get(key), list) or not post.get(key):
            problems.append(f"missing or empty list: {key}")
    keyword = (topic.get("keyword") or "").strip()
    theorem = (topic.get("leanTheorem") or "").strip()
    for where, text in _rendered_strings(post):
        if "IlPension." in text or (theorem and theorem in text):
            problems.append(f"{where}: raw Lean identifier")
        # Never reject text just because the topic's own title wording appears in it.
        if keyword and keyword in text and keyword_is_raw(keyword) and keyword not in (topic.get("title") or ""):
            problems.append(f"{where}: raw keyword string pasted verbatim")
        for marker in BOILERPLATE_MARKERS:
            if marker in text:
                problems.append(f"{where}: template boilerplate ({marker})")
        for fp in foreign_script_problems(text):
            problems.append(f"{where}: {fp}")
        if not topic_is_about_deposits(topic) and where != "title":
            for dm in DEPOSIT_DEADLINE_MARKERS:
                if dm in text:
                    problems.append(f"{where}: deposit-deadline sentence in a topic that is not about deposits")
                    break
    problems.extend(title_repetition_problems(post))
    problems.extend(example_facts_problems(post, topic))
    return problems


def notify_telegram(article: dict, article_url: str) -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        return
    msg = f"📌 {article['title']}\n\n{article['tldr']}\n\n🔗 למדריך המלא, תרשים הזרימה והמחשבון:\n{article_url}?utm_source=telegram"
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        http_json(url, {"chat_id": chat_id, "text": msg, "disable_web_page_preview": False})
        print("[ok] Posted to Telegram.")
    except Exception as e:
        print(f"[warn] Telegram post failed: {e}", file=sys.stderr)


def _self_test_example_retry(topic: dict, bad_text: str, good_text: str) -> int:
    """Mock the generation flow; writes only to a temporary directory."""
    import contextlib
    import io
    import tempfile

    g = globals()
    saved = {k: g[k] for k in ("pick_next_topic", "http_json", "generate_nano_banana_image", "notify_telegram", "POSTS_DIR")}
    saved_run = subprocess.run
    saved_argv = sys.argv
    saved_key = os.environ.get("GEMINI_API_KEY")
    failures = 0

    def sample(text: str) -> dict:
        return {"title": "מדריך לדוגמה", "description": "תיאור", "tldr": text,
                "sections": [{"heading": "חישוב", "body": text}],
                "faq": [{"q": "שאלה", "a": "תשובה"}],
                "flowchart": [{"step": "שלב 1", "title": "בדיקה", "detail": "בודקים את הנתונים."}]}

    try:
        for second_succeeds in (True, False):
            prompts: list[str] = []
            test_topic = {**topic, "slug": "self-test-example", "relatedPage": "keren-hishtalmut-prisha.html",
                          "title": "מיקום נכסים: 2,175 ₪ (לדוגמה)", "imagePrompt": ""}

            def fake_http(url, payload, headers=None, timeout=60):
                prompts.append(payload["contents"][0]["parts"][0]["text"])
                data = sample(good_text if (second_succeeds and len(prompts) == 2) else bad_text)
                return {"candidates": [{"content": {"parts": [{"text": json.dumps(data, ensure_ascii=False)}]}}]}

            with tempfile.TemporaryDirectory() as tmp:
                g["pick_next_topic"] = lambda: test_topic
                g["http_json"] = fake_http
                g["generate_nano_banana_image"] = lambda *a, **k: False
                g["notify_telegram"] = lambda *a, **k: None
                g["POSTS_DIR"] = Path(tmp)
                subprocess.run = lambda *a, **k: None
                sys.argv = ["daily_blog_bot.py"]
                os.environ["GEMINI_API_KEY"] = "self-test"
                code = 0
                output = io.StringIO()
                with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                    try:
                        main()
                    except SystemExit as e:
                        code = e.code or 0
                files = list(Path(tmp).glob("*.json"))
                written = json.loads(files[0].read_text(encoding="utf-8")) if files else None
                ok = (
                    code == 0 and len(prompts) == 2 and written is not None
                    and "example 2,175" in prompts[1]
                    and not example_facts_problems(written, test_topic)
                    and ((written["tldr"] == good_text) if second_succeeds else written["tldr"] != bad_text)
                )
                failures += 0 if ok else 1
                label = "retry succeeds" if second_succeeds else "second failure uses related-page fallback"
                print(f"[{'ok' if ok else 'FAIL'}] regression: example gate flow, {label}")
                if not ok:
                    print(output.getvalue())
    finally:
        g.update(saved)
        subprocess.run = saved_run
        sys.argv = saved_argv
        if saved_key is None:
            os.environ.pop("GEMINI_API_KEY", None)
        else:
            os.environ["GEMINI_API_KEY"] = saved_key
    return failures


def self_test() -> int:
    """Offline check of fallback + gate for every unpublished queued topic. Writes nothing."""
    queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
    done = existing_slugs()
    failures = 0
    for topic in queue:
        if topic["slug"] in done:
            continue
        fb = build_fallback_article(topic)
        post = {"title": topic["title"], "imageAlt": f"איור למדריך: {topic['title']}", **fb}
        probs = validate_post(post, topic)
        bad = dict(post)
        bad["tldr"] = post["tldr"] + f" {topic.get('keyword', '')} {topic.get('leanTheorem', '')}"
        bad_probs = validate_post(bad, topic)
        status = "ok" if not probs and bad_probs else "FAIL"
        if status == "FAIL":
            failures += 1
        print(f"[{status}] {topic['slug']}: fallback problems={probs or 'none'}; injected-bad rejected={bool(bad_probs)} ({len(bad_probs)} issues)")
    # Old fallback boilerplate must be rejected.
    t0 = next(t for t in queue if t["slug"] not in done)
    legacy = {"title": t0["title"], "description": "x", "tldr": f"מדריך פרקטי המבוסס על החקיקה הפנסיונית בישראל לשנת 2026 ועל ההוכחה הפורמלית {t0['leanTheorem']}.", "sections": [{"heading": "a", "body": "b"}], "faq": [{"q": "a", "a": "b"}], "flowchart": [{"step": "1", "title": "a", "detail": "b"}]}
    legacy_probs = validate_post(legacy, t0)
    print(f"[{'ok' if legacy_probs else 'FAIL'}] legacy boilerplate sample rejected={bool(legacy_probs)}: {legacy_probs}")
    if not legacy_probs:
        failures += 1
    regressions = [
        ("tikun-190 raw keyword rejected",
         {"keyword": "תיקון 190 מול קופת גמל להשקעה 2026 רובד נעול 38412 קצבה מזערית 5306", "title": "תיקון 190 מול קופת גמל להשקעה", "leanTheorem": ""},
         "בשנת 2026, תיקון 190 מול קופת גמל להשקעה 2026 רובד נעול 38412 קצבה מזערית 5306 מעורר שאלה.", True),
        ("natural short keyword with year allowed",
         {"keyword": "דחיית ממשקי API פנסיה 2028", "title": "ממשקי ה-API בפנסיה", "leanTheorem": ""},
         "לפי דיווחים, דחיית ממשקי API פנסיה 2028 נבחנת כעת.", False),
        ("long unpunctuated keyword list still rejected",
         {"keyword": "ממשקי API פנסיה 2028 המסלקה הפנסיונית בדיקת תיק פנסיוני", "title": "ממשקי ה-API בפנסיה", "leanTheorem": ""},
         "בדיקה: ממשקי API פנסיה 2028 המסלקה הפנסיונית בדיקת תיק פנסיוני.", True),
        ("keyword that is part of the topic title allowed",
         {"keyword": "קופות קטנות 108000 תקנה 38א", "title": "קופות קטנות 108000 תקנה 38א: מדריך", "leanTheorem": ""},
         "בודקים אם קופות קטנות 108000 תקנה 38א חלות על החשבון, לפי היתרה והגיל.", False),
        ("raw Lean id still rejected",
         {"keyword": "", "title": "x", "leanTheorem": "IlPension.A.b"},
         "לפי IlPension.A.b", True),
        ("Arabic inside Hebrew word rejected",
         {"keyword": "", "title": "x", "leanTheorem": ""},
         "היתרות המעודכنات בתיק", True),
        ("Arabic phrase rejected",
         {"keyword": "", "title": "x", "leanTheorem": ""},
         "קופה לא פעילה, بغض النظر عن הגיל", True),
        ("Russian word rejected",
         {"keyword": "", "title": "x", "leanTheorem": ""},
         "פנו לשירות Клиент של החברה", True),
        ("mixed Hebrew-Latin token rejected",
         {"keyword": "", "title": "x", "leanTheorem": ""},
         "רגע לפני הדeadline", True),
        ("Ethiopic letter inside Hebrew word rejected",
         {"keyword": "", "title": "x", "leanTheorem": ""},
         "במתכונתה המቅלה", True),
        ("broken 7c3f214 fallback post rejected (title repeated + deposit sentence)",
         {"keyword": "תיאום מס לגמלאים 2027 טופס 161ד קיבוע זכויות קצבה מזכה", "title": "תיאום מס לגמלאים 2027 וטופס 161ד: למה קודם משריינים את קפיצת הפטור ל-62.5% (1,060,875 ₪) ורק אחר כך מגישים תיאום מס", "leanTheorem": ""},
         "תיאום מס לגמלאים 2027 וטופס 161ד: למה קודם משריינים את קפיצת הפטור ל-62.5% (1,060,875 ₪) ורק אחר כך מגישים תיאום מס. המדריך מסביר את הכללים ואת המספרים המאומתים לשנת 2026, ומציע צעדים לבדיקה לפני שמחליטים. לגבי מועד ההפקדה: בדרך כלל עד סוף השנה, ודאו מול הקופה מתי הכסף צריך להגיע.", True),
        ("near-verbatim title in a section rejected",
         {"keyword": "", "title": "תיאום מס לגמלאים 2027 וטופס 161ד: למה קודם משריינים את קפיצת הפטור", "leanTheorem": ""},
         "תיאום מס לגמלאים 2027 וטופס 161ד, למה קודם משריינים את קפיצת הפטור.", True),
        ("separate API, ZIP, Lean 4 words allowed",
         {"keyword": "", "title": "x", "leanTheorem": ""},
         "ממשקי ה-API וקובץ ה-ZIP של המסלקה, לפי משפט Lean 4 באתר.", False),
    ]
    for name, topic_r, text, expect_reject in regressions:
        sample = {"title": topic_r.get("title") or "כותרת", "description": "תיאור", "tldr": text, "sections": [{"heading": "a", "body": "b"}], "faq": [{"q": "a", "a": "b"}], "flowchart": [{"step": "1", "title": "a", "detail": "b"}]}
        rejected = bool(validate_post(sample, topic_r))
        ok = rejected == expect_reject
        failures += 0 if ok else 1
        print(f"[{'ok' if ok else 'FAIL'}] regression: {name}: rejected={rejected}")
    # Numeric examples must carry their assumptions and comparison basis.
    def _example_sample(text: str) -> dict:
        return {"title": "מדריך לדוגמה", "description": "תיאור", "tldr": "הסבר כללי.",
                "sections": [{"heading": "חישוב", "body": text}],
                "faq": [{"q": "שאלה", "a": "תשובה"}],
                "flowchart": [{"step": "שלב 1", "title": "בדיקה", "detail": "בודקים את הנתונים."}]}

    asset_topic = {"keyword": "", "title": "מיקום נכסים", "leanTheorem": "IlPension.AssetLocation.haSolidit300kExample"}
    fee_topic = {"keyword": "", "title": "ניוד פנסיה", "leanTheorem": "IlPension.FeeCompounding.maxVsDefaultExample"}
    asset_fixed = DEFAULT_EXAMPLE_FACTS[asset_topic["leanTheorem"]][0]["context"]
    fee_fixed = DEFAULT_EXAMPLE_FACTS[fee_topic["leanTheorem"]][0]["context"]
    example_regressions = [
        ("29.12 asset-location text without assumptions rejected", asset_topic,
         "בינואר 2027, ניהול נכון של תיק השקעות בסך 300,000 ₪ בחלוקה של חמישים אחוז בקרן השתלמות הפטורה ממס וחמישים אחוז באג\"ח בתיק ממוסה לפי שיעור של חמישה עשר אחוז נומינלי, חוסך באופן מוכח 2,175 ₪ בשנה בהשוואה למודלים פחות יעילים.", True),
        ("28.12 million-shekel misattribution rejected", fee_topic,
         "בדיקה מדגמית של תיק פנסיוני בהיקף של מיליון ₪ שבה דמי הניהול עומדים על 0.5% במקום להתקרב לתקרת 0.22% בקרנות הנבחרות, חושפת פער של 2,260 ₪ בשנה.", True),
        ("complete asset-location example allowed", asset_topic, asset_fixed, False),
        ("complete fee example allowed", fee_topic, fee_fixed, False),
        ("post without the example result allowed", asset_topic, "בודקים באיזה חשבון מוחזק כל נכס.", False),
    ]
    for name, topic_e, text, expect_reject in example_regressions:
        probs = example_facts_problems(_example_sample(text), topic_e)
        rejected = bool(probs) and bool(validate_post(_example_sample(text), topic_e))
        ok = rejected == expect_reject
        if not ok:
            failures += 1
        print(f"[{'ok' if ok else 'FAIL'}] regression: {name}: rejected={rejected}" + (f" {probs}" if not ok else ""))

    # The actual 28.12 post placed 2,260 in the TL;DR and the million-shekel basis in another section.
    split_fee = _example_sample("בדיקה מדגמית של תיק פנסיוני בהיקף של מיליון ₪ שבה דמי הניהול עומדים על 0.5% במקום להתקרב לתקרת 0.22% בקרנות הנבחרות, חושפת פער משמעותי של אלפי שקלים בשנה.")
    split_fee["tldr"] = "ניתן לגלות חריגות בדמי הניהול או פערים בצבירה שיכולים להגיע ליותר מ-2,260 ₪ בשנה בתיקים גדולים."
    split_rejected = bool(example_facts_problems(split_fee, fee_topic))
    failures += 0 if split_rejected else 1
    print(f"[{'ok' if split_rejected else 'FAIL'}] regression: original 28.12 TL;DR and section rejected={split_rejected}")

    # Substring safety: 17% and 12% must not satisfy 7% and 2%.
    similar = "חיסכון של 2,175 ₪ על 1,150,000 ₪ בתשואה של 17% או 12%, מס 12,625 ₪ או 1,450 ₪."
    similar_rejected = bool(example_facts_problems(_example_sample(similar), asset_topic))
    failures += 0 if similar_rejected else 1
    print(f"[{'ok' if similar_rejected else 'FAIL'}] regression: similar but different numbers rejected={similar_rejected}")

    prompt_ok = "150,000" in example_facts_context(asset_topic) and "2,625" in example_facts_context(asset_topic) and "IlPension." not in example_facts_context(asset_topic)
    failures += 0 if prompt_ok else 1
    print(f"[{'ok' if prompt_ok else 'FAIL'}] regression: example facts included in prompt={prompt_ok}")

    failures += _self_test_example_retry(asset_topic, example_regressions[0][2], asset_fixed)

    # Every unpublished topic: fallback must pass even if its title were reused verbatim everywhere.
    return 1 if failures else 0


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Print next queued topic without writing files.")
    parser.add_argument("--self-test", action="store_true", help="Offline: build fallback articles for queued topics, run the validation gate, and check that bad samples are rejected. Writes nothing.")
    args = parser.parse_args()

    if args.self_test:
        sys.exit(self_test())

    topic = pick_next_topic()
    if not topic:
        print("All topics in content/topic-queue.json are already published.")
        return

    today = dt.date.today().isoformat()
    slug = topic["slug"]
    print(f"Next queued topic: {slug} — {topic['title']}")
    if args.dry_run:
        return

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    body = None
    if api_key:
        reasons: list[str] | None = None
        for attempt in (1, 2):
            gen = generate_article_with_gemini(topic, api_key, retry_reasons=reasons)
            if gen and isinstance(gen, dict):
                gen_problems = validate_post(
                    {**gen, "title": gen.get("title") or topic["title"],
                     "imageAlt": f"איור למדריך: {topic['title']}"},
                    topic,
                )
                if not gen_problems:
                    body = gen
                    break
                reasons = gen_problems
            else:
                reasons = ["Gemini returned no valid JSON article"]
            print(
                f"[warn] Gemini attempt {attempt} rejected: " + "; ".join(reasons)
                + (" — retrying once with the rejection reasons" if attempt == 1 else ""),
                file=sys.stderr,
            )
    if body is None:
        body = build_fallback_article(topic)
        if "המדריך מסביר את הכללים" in body.get("tldr", ""):
            print(
                "[error] Gemini failed twice and the related page has no published facts to build a short, specific fallback. "
                "Not publishing a generic template post.",
                file=sys.stderr,
            )
            sys.exit(1)
        print("[warn] Using short fallback built from the related page's published facts (last resort).", file=sys.stderr)

    img_rel = "assets/blog-161d.jpg"
    if api_key:
        img_target = ASSETS_DIR / f"blog-{slug}.png"
        if generate_nano_banana_image(topic, api_key, img_target):
            img_rel = f"assets/blog-{slug}.png"

    post_data = {
        "slug": slug,
        "date": today,
        "title": body.get("title") or topic["title"],
        "description": body["description"],
        "image": img_rel,
        "imageAlt": f"איור למדריך: {topic['title']}",
        "relatedPage": topic["relatedPage"],
        "leanTheorem": topic["leanTheorem"],
        "tldr": body["tldr"],
        "flowchart": body["flowchart"],
        "sections": body["sections"],
        "faq": body["faq"],
    }

    # A queue item may carry direct links for the published post.
    if topic.get("internalLinks"):
        post_data["internalLinks"] = [dict(link) for link in topic["internalLinks"]]

    problems = validate_post(post_data, topic)
    if problems:
        print("[error] Refusing to publish: post failed the validation gate:", file=sys.stderr)
        for pr in problems:
            print(f"  - {pr}", file=sys.stderr)
        sys.exit(1)

    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    post_file = POSTS_DIR / f"{today}-{slug}.json"
    post_file.write_text(json.dumps(post_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[ok] Wrote {post_file}")

    subprocess.run([sys.executable, str(ROOT / "tools" / "make-site.py")], check=True)
    notify_telegram(post_data, f"{BASE_URL}/blog/{slug}.html")


if __name__ == "__main__":
    main()
    if (
        os.environ.get("GITHUB_ACTIONS") == "true"
        and "--dry-run" not in sys.argv[1:]
        and "--self-test" not in sys.argv[1:]
    ):
        try:
            from indexnow_ping import prepare_workflow_snapshot
            prepare_workflow_snapshot()
        except Exception as e:
            print(f"WARNING: Could not prepare IndexNow snapshot: {e}")
