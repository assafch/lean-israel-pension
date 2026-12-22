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
import json
import os
import subprocess
import sys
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


def generate_article_with_gemini(topic: dict, api_key: str) -> dict | None:
    prompt = f"""
כתוב מאמר SEO/GEO חד, מסקרן ובעל CTR גבוה בעברית (כאב + מספר מדויק + סקרנות, בלי שקרים, בלי מילות באזז של AI וללא קווים מפרידים ארוכים) על הנושא:
נושא בסיס: {topic['title']}
מילת מפתח יעד: {topic['keyword']}
משפט Lean 4 רלוונטי: {topic['leanTheorem']}

השתמש אך ורק בנתונים המאומתים הבאים (אל תמציא מספרים):
{VERIFIED_2026_FACTS}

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
"""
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


def build_fallback_article(topic: dict) -> dict:
    return {
        "description": f"מדריך מעשי עם תרשים זרימה ומחשבון חי: {topic['title']} ({topic['keyword']}).",
        "tldr": f"מדריך פרקטי המבוסס על החקיקה הפנסיונית בישראל לשנת 2026 ועל ההוכחה הפורמלית {topic['leanTheorem']}. בדוק את המספרים שלך בחינם באופטימייזר המקומי.",
        "flowchart": [
            {"step": "שלב 1", "title": "איסוף נתונים", "detail": "אסוף טופס 161, דוח שנתי או קובץ ZIP מהמסלקה הפנסיונית."},
            {"step": "שלב 2", "title": "בדיקה באופטימייזר", "detail": "הזן את הנתונים (100% מקומית בדפדפן) וראה את ההפרש בנטו."},
            {"step": "שלב 3", "title": "הכנת הטופס", "detail": "העתק את נוסח הפניה המוכן והטופס הרלוונטי (161ד / 116ג / פניה לקופה)."},
            {"step": "שלב 4", "title": "הגשה ומעקב", "detail": "הגש באזור האישי ברשות המסים (gov.il) או לקרן הפנסיה ושמור את האישור."},
        ],
        "sections": [
            {"heading": "עיקרי הכלל לפי חוקי הפנסיה ב-2026", "body": f"נושא זה ({topic['title']}) מאומת מתמטית במודל הקוד הפתוח שלנו ({topic['leanTheorem']}). שילוב נכון של תקרות המס והטפסים המתאימים יכול לחסוך עשרות אלפי שקלים בנטו."},
            {"heading": "איך ליישם בפועל בלי טעויות", "body": "פתח את האופטימייזר החינמי באתר, בדוק את השפעת המהלך על הקצבה החודשית והמס החד-פעמי, והשתמש בנוסח הפניה המוכן לשליחה למעסיק, לקרן הפנסיה או לפקיד השומה."},
        ],
        "faq": [
            {"q": f"האם החישוב עבור {topic['keyword']} חינמי וללא פרטים מזהים?", "a": "כן. הכלי הוא קוד פתוח וחינמי לחלוטין ורץ 100% על המחשב שלך בדפדפן."},
            {"q": "היכן ניתן לראות את ההוכחה המתמטית לכלל?", "a": f"הנוסחה וההוכחה זמינות בקוד פתוח בעמוד הוכחות Lean 4 תחת {topic['leanTheorem']}."},
        ],
    }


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


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Print next queued topic without writing files.")
    args = parser.parse_args()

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
    gen = generate_article_with_gemini(topic, api_key) if api_key else None
    body = gen or build_fallback_article(topic)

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

    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    post_file = POSTS_DIR / f"{today}-{slug}.json"
    post_file.write_text(json.dumps(post_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[ok] Wrote {post_file}")

    subprocess.run([sys.executable, str(ROOT / "tools" / "make-site.py")], check=True)
    notify_telegram(post_data, f"{BASE_URL}/blog/{slug}.html")


if __name__ == "__main__":
    main()
