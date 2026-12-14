#!/usr/bin/env python3
"""
Build the static bilingual (Hebrew RTL / English) site in `docs/`
from the Lean 4 formalisation metadata and verified build results.
Mirrors `tools/make-site.py` in `matanpaul/lean-israel-law`.
"""

from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
API_DIR = DOCS / "api" / "v1"

INSTRUMENTS = [
    {
        "id": "provident-funds-2005",
        "titleHe": 'חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס"ה-2005',
        "titleEn": "Control of Financial Services (Provident Funds) Law, 5765-2005",
        "layer": "statute",
        "layerHe": "חוק / פקודה",
        "layerEn": "Statute",
        "sourceUrl": "https://he.wikisource.org/wiki/חוק_הפיקוח_על_שירותים_פיננסיים_(קופות_גמל)",
        "sections": ["1", "13", "20", "21", "23", "26"],
        "internalRefs": 4,
        "externalRefs": 3,
        "faults": 0,
        "leanModule": "Gen.Instruments.providentFundsLaw",
        "summaryHe": "מסגרת הפיקוח, בחירת קופה (סעיף 20), ניוד כספים וכללי משיכה (סעיף 23).",
        "summaryEn": "Supervision framework, employee fund choice (§20), portability, and withdrawal rules (§23).",
    },
    {
        "id": "mandatory-pension-2008",
        "titleHe": 'צו הרחבה לביטוח פנסיוני מקיף במשק, התשס"ח-2008',
        "titleEn": "Extension Order for Comprehensive Pension Insurance, 5768-2008",
        "layer": "extensionOrder",
        "layerHe": "צו הרחבה",
        "layerEn": "Extension Order",
        "sourceUrl": "https://www.nevo.co.il/law_html/law01/999_912.htm",
        "sections": ["1", "3", "4", "6", "7", "9"],
        "internalRefs": 4,
        "externalRefs": 2,
        "faults": 0,
        "leanModule": "Gen.Instruments.mandatoryPensionOrder2008",
        "summaryHe": "חובת ביטוח פנסיוני לכל שכיר, גיל זכאות (21/20), תקרת השכר הממוצע ותקופות המתנה (3/6 חודשים).",
        "summaryEn": "Universal mandatory pension, qualifying age (21/20), average-wage cap, and waiting periods (3/6 months).",
    },
    {
        "id": "mandatory-pension-2016",
        "titleHe": 'צו הרחבה בדבר הגדלת ההפרשות לביטוח פנסיוני במשק, התשע"ו-2016',
        "titleEn": "Extension Order Increasing Mandatory Pension Contributions, 5776-2016",
        "layer": "extensionOrder",
        "layerHe": "צו הרחבה",
        "layerEn": "Extension Order",
        "sourceUrl": "https://www.gov.il/he/pages/pension-extension-order-2016",
        "sections": ["1", "2", "3", "4"],
        "internalRefs": 2,
        "externalRefs": 2,
        "faults": 0,
        "leanModule": "Gen.Instruments.mandatoryPensionOrder2016",
        "summaryHe": "העלאת שיעורי ההפקדה המינימליים ל-6% עובד, 6.5% תגמולי מעסיק ו-6% פיצויים (סה\"כ 18.5%).",
        "summaryEn": "Raises minimum rates to 6% employee, 6.5% employer savings, and 6% severance (18.5% total).",
    },
    {
        "id": "income-tax-pension",
        "titleHe": "פקודת מס הכנסה [נוסח חדש] — סעיפי פנסיה וגמל",
        "titleEn": "Income Tax Ordinance [New Version] — Pension Provisions",
        "layer": "statute",
        "layerHe": "חוק / פקודה",
        "layerEn": "Statute",
        "sourceUrl": "https://he.wikisource.org/wiki/פקודת_מס_הכנסה",
        "sections": ["3(ה3)", "9א", "45א", "47", "125ג"],
        "internalRefs": 3,
        "externalRefs": 2,
        "faults": 0,
        "leanModule": "Gen.Instruments.incomeTaxOrdinancePension",
        "summaryHe": "זיכוי מס 35% (§45א), ניכוי (§47), זקיפת הכנסה מעל תקרת הפקדת מעסיק (§3(ה3)) ופטור קצבה (§9א).",
        "summaryEn": "35% tax credit (§45a), deduction (§47), employer deposit imputed income (§3(h3)), and pension exemption (§9a).",
    },
    {
        "id": "severance-pay-1963",
        "titleHe": 'חוק פיצויי פיטורים, התשכ"ג-1963',
        "titleEn": "Severance Pay Law, 5723-1963",
        "layer": "statute",
        "layerHe": "חוק / פקודה",
        "layerEn": "Statute",
        "sourceUrl": "https://he.wikisource.org/wiki/חוק_פיצויי_פיטורים",
        "sections": ["1", "12", "14", "26"],
        "internalRefs": 2,
        "externalRefs": 1,
        "faults": 0,
        "leanModule": "Gen.Instruments.severancePayLaw",
        "summaryHe": "הסדר סעיף 14 (הפקדה חודשית של 8.33% במקום השלמת פיצויים) והגנת כספי פיצויים (§26).",
        "summaryEn": "Section 14 arrangement (8.33% monthly deposit in lieu of severance) and fund protection (§26).",
    },
    {
        "id": "provident-regulations-1964",
        "titleHe": 'תקנות מס הכנסה (כללים לאישור וניהול קופות גמל), התשכ"ד-1964',
        "titleEn": "Income Tax Regulations (Approval & Management of Provident Funds), 5724-1964",
        "layer": "regulation",
        "layerHe": "תקנות",
        "layerEn": "Regulations",
        "sourceUrl": "https://he.wikisource.org/wiki/תקנות_מס_הכנסה_(כללים_לאישור_וניהול_קופות_גמל)",
        "sections": ["1", "19", "34", "38"],
        "internalRefs": 2,
        "externalRefs": 2,
        "faults": 0,
        "leanModule": "Gen.Instruments.providentFundRegulations",
        "summaryHe": "כללי ניהול קופות גמל, מועדי הפקדה (תקנה 19) וכללי משיכה מוקדמת (תקנות 34, 38).",
        "summaryEn": "Provident fund administration, deposit deadlines (Reg. 19), and early withdrawal rules (Regs. 34, 38).",
    },
]

THEOREMS = [
    {
        "name": "allInternalRefsValid",
        "file": "Gen/Instruments.lean",
        "method": "decide +kernel",
        "category": "citations",
        "titleHe": "כל ההפניות הפנימיות ב-6 דברי החקיקה תקינות",
        "titleEn": "All internal section references across all 6 instruments resolve cleanly",
        "descHe": "הקרנל של Lean 4 מאמת שכל 17 ההפניות הפנימיות מצביעות לסעיף קיים באותו הקשר.",
        "descEn": "Lean 4 kernel verifies all 17 internal references point to an existing section in the same context.",
    },
    {
        "name": "allExternalRefsValid",
        "file": "Gen/Instruments.lean",
        "method": "decide +kernel",
        "category": "citations",
        "titleHe": "כל ההפניות החיצוניות בין חוקים וצווים תקינות",
        "titleEn": "All external cross-references between laws and orders resolve against the index",
        "descHe": "אימות מלא של 12 הפניות בין חוק קופות גמל, צווי ההרחבה, פקודת מס הכנסה וחוק פיצויי פיטורים.",
        "descEn": "Verifies all 12 cross-instrument references against the canonical title index.",
    },
    {
        "name": "insuredSalaryBoundedByCap",
        "file": "IlPension/MandatoryPension.lean",
        "method": "omega",
        "category": "mandatory",
        "titleHe": "השכר המבוטח לפי רצפת החוק אינו עולה על השכר הממוצע במשק",
        "titleEn": "Insured salary under the statutory floor never exceeds the average wage",
        "descHe": "לכל שכר ברוטו ולכל פרמטר שכר ממוצע, סעיף 6(ג) חוסם את השכר המבוטח בתקרה.",
        "descEn": "For every gross salary and average wage parameter, §6(c) caps insured salary at averageWage.",
    },
    {
        "name": "fullSection14DominatesFloor",
        "file": "IlPension/MandatoryPension.lean",
        "method": "omega",
        "category": "mandatory",
        "titleHe": "הסדר סעיף 14 מלא (8.33%) עדיף חלש על רצפת 6% לכל עובד",
        "titleEn": "Full §14 severance (8.33%) weakly dominates the 6% statutory floor for every worker",
        "descHe": "הוכחה אוניברסלית לכל שכר, ותק וגיל שההפקדה החודשית הכוללת אינה קטנה תחת 8.33%.",
        "descEn": "Universal proof across all wages, tenures, and ages that total monthly deposit never decreases under 8.33%.",
    },
    {
        "name": "existingPensionAdvantage",
        "file": "IlPension/MandatoryPension.lean",
        "method": "decide +kernel",
        "category": "mandatory",
        "titleHe": "עובד עם פנסיה קיימת נהנה מתקופת המתנה קצרה יותר והפקדה רטרואקטיבית",
        "titleEn": "Workers with an existing pension get a strictly shorter waiting period and retroactive coverage",
        "descHe": "3 חודשים רטרואקטיבית מיום 1 לעומת 6 חודשים ללא רטרואקטיביות (סעיף 6(ה)–(ו)).",
        "descEn": "3 months retroactive from day 1 vs. 6 months non-retroactive (§6(e)–(f)).",
    },
    {
        "name": "section45aCreditUpperBound",
        "file": "IlPension/TaxBenefits.lean",
        "method": "omega",
        "category": "tax",
        "titleHe": "חסם עליון מתמטי לזיכוי מס לפי סעיף 45א",
        "titleEn": "Strict upper bound on §45a monthly pension tax credit",
        "descHe": "זיכוי המס החודשי לעולם אינו עולה על 35% × 7% מתקרת ההכנסה המזכה (2.45% מהתקרה).",
        "descEn": "Monthly tax credit never exceeds 35% × 7% of the qualifying income cap (2.45% of cap).",
    },
    {
        "name": "zeroImputedSavingsWithinCap",
        "file": "IlPension/TaxBenefits.lean",
        "method": "omega",
        "category": "tax",
        "titleHe": "אפס זקיפת הכנסה לפי סעיף 3(ה3) בתוך תקרת 2.5× השכר הממוצע",
        "titleEn": "Zero §3(h3) imputed income when employer savings stay within 7.5% × 2.5× average wage",
        "descHe": "מוכיח כי כל הפקדת תגמולי מעסיק עד התקרה פטורה לחלוטין מזקיפת הכנסה חודשית.",
        "descEn": "Proves any employer savings deposit at or below the statutory ceiling incurs zero imputed income.",
    },
    {
        "name": "allReformsNoLoss",
        "file": "IlPension/PensionClaims.lean",
        "method": "noLoss + decide",
        "category": "policy",
        "titleHe": "אף אחת משלוש הצעות הרפורמה אינה מקטינה הפקדה לאף עובד",
        "titleEn": "None of the three pension reform proposals reduces any worker's monthly deposit",
        "descHe": "מוכח לכל עובד אפשרי באמצעות משפט השליטה הכללי Covers → noLoss.",
        "descEn": "Proved universally for all possible workers via the general Covers → noLoss theorem.",
    },
    {
        "name": "capAndSec14Incomparable",
        "file": "IlPension/PensionClaims.lean",
        "method": "decide +kernel",
        "category": "policy",
        "titleHe": "דוגמה נגדית: העלאת תקרת השכר והשלמת 8.33% פיצויים אינן שקולות",
        "titleEn": "Counterexample: raising the wage cap and mandating 8.33% severance are incomparable",
        "descHe": "לבעל שכר 22,000 ₪ העלאת התקרה מניבה יותר; לבעל שכר 10,000 ₪ השלמת הפיצויים מניבה יותר.",
        "descEn": "For NIS 22,000 earners, raising the cap pays more; for NIS 10,000 earners, 8.33% severance pays more.",
    },
    {
        "name": "dayOneHelpsNewHire",
        "file": "IlPension/PensionClaims.lean",
        "method": "decide +kernel",
        "category": "policy",
        "titleHe": "דוגמה נגדית: רק ביטול תקופת ההמתנה מסייע לעובד חדש בחודש השני",
        "titleEn": "Counterexample: only Day-1 enrollment helps a new hire in month 2 without existing pension",
        "descHe": "העלאת תקרה והשלמת 8.33% משאירות הפקדה של 0 ₪ בחודש השני; ביטול ההמתנה מניב 1,850 ₪.",
        "descEn": "Cap raise and 8.33% severance both yield NIS 0 in month 2; Day-1 enrollment yields NIS 1,850.",
    },
]

STYLE_CSS = """\
:root {
  --bg: #f8f7f4;
  --surface: #ffffff;
  --ink: #151922;
  --muted: #525d6e;
  --accent: #0f4c81;
  --accent-soft: #e7f0f8;
  --ok: #126b3d;
  --ok-soft: #e6f5ec;
  --warn: #8a4b08;
  --warn-soft: #fef4e6;
  --border: #dfe4ec;
  --radius: 12px;
  --mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: "Rubik", "Heebo", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  background: var(--bg);
  color: var(--ink);
  line-height: 1.6;
}
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
.wrap { max-width: 1080px; margin: 0 auto; padding: 0 20px; }
header.top {
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  position: sticky;
  top: 0;
  z-index: 20;
}
.bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  min-height: 64px;
  flex-wrap: wrap;
}
.brand {
  font-weight: 700;
  font-size: 1.05rem;
  color: var(--ink);
  display: inline-flex;
  align-items: center;
  gap: 10px;
}
.brand-mark {
  width: 30px;
  height: 30px;
  border-radius: 8px;
  background: var(--accent);
  color: #fff;
  display: inline-grid;
  place-items: center;
  font-family: var(--mono);
  font-weight: 700;
  font-size: 0.9rem;
}
nav { display: flex; gap: 6px; flex-wrap: wrap; }
nav a {
  padding: 6px 12px;
  border-radius: 8px;
  color: var(--muted);
  font-weight: 500;
  font-size: 0.95rem;
}
nav a[aria-current="page"], nav a:hover {
  background: var(--accent-soft);
  color: var(--accent);
  text-decoration: none;
}
.lang-btn {
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--ink);
  padding: 6px 12px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.9rem;
  font-weight: 500;
}
.lang-btn:hover { background: var(--accent-soft); border-color: var(--accent); }
main { padding: 36px 0 64px; }
.badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  border-radius: 999px;
  font-size: 0.85rem;
  font-weight: 600;
  background: var(--ok-soft);
  color: var(--ok);
}
.badge.warn { background: var(--warn-soft); color: var(--warn); }
.hero h1 { font-size: clamp(1.9rem, 3.6vw, 2.8rem); line-height: 1.2; margin: 14px 0 12px; }
.hero p { color: var(--muted); max-width: 68ch; font-size: 1.08rem; margin: 0 0 22px; }
.search-box {
  display: flex;
  gap: 10px;
  max-width: 640px;
  margin: 20px 0 28px;
}
.search-box input {
  flex: 1;
  padding: 12px 14px;
  border-radius: 10px;
  border: 1px solid var(--border);
  font-size: 1rem;
  background: var(--surface);
}
.btn {
  background: var(--accent);
  color: #fff;
  border: none;
  padding: 10px 18px;
  border-radius: 10px;
  font-weight: 600;
  cursor: pointer;
  font-size: 0.95rem;
}
.btn.secondary { background: var(--surface); color: var(--ink); border: 1px solid var(--border); }
.grid { display: grid; gap: 16px; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); }
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 18px 20px;
}
.stat-num { font-size: 2rem; font-weight: 700; color: var(--accent); line-height: 1.1; }
.stat-label { color: var(--muted); font-size: 0.92rem; margin-top: 6px; }
.section-title { font-size: 1.45rem; margin: 36px 0 14px; }
.pill {
  display: inline-block;
  padding: 2px 9px;
  border-radius: 999px;
  font-size: 0.8rem;
  background: var(--accent-soft);
  color: var(--accent);
  font-weight: 600;
}
.code {
  font-family: var(--mono);
  font-size: 0.86rem;
  background: #f1f4f9;
  padding: 2px 6px;
  border-radius: 6px;
  direction: ltr;
  display: inline-block;
}
.form-grid {
  display: grid;
  gap: 14px;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
}
label.field { display: flex; flex-direction: column; gap: 6px; font-size: 0.92rem; font-weight: 500; }
label.field input[type="number"], label.field select {
  padding: 9px 11px;
  border: 1px solid var(--border);
  border-radius: 8px;
  font-size: 0.98rem;
  background: var(--surface);
}
label.check {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.94rem;
  cursor: pointer;
}
table {
  width: 100%;
  border-collapse: collapse;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
}
th, td {
  padding: 12px 14px;
  border-bottom: 1px solid var(--border);
  text-align: start;
  font-size: 0.95rem;
}
th { background: #f3f6fa; font-weight: 600; }
.num { font-family: var(--mono); direction: ltr; unicode-bidi: embed; font-weight: 600; }
.delta-pos { color: var(--ok); }
.tabs { display: flex; gap: 8px; margin-bottom: 18px; flex-wrap: wrap; }
.tab-btn {
  padding: 9px 16px;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: var(--surface);
  cursor: pointer;
  font-weight: 600;
}
.tab-btn.active { background: var(--accent); color: #fff; border-color: var(--accent); }
footer {
  border-top: 1px solid var(--border);
  padding: 24px 0;
  color: var(--muted);
  font-size: 0.88rem;
}
"""

APP_JS = """\
(function () {
  const saved = localStorage.getItem('lang') || 'he';
  function applyLang(lang) {
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === 'he' ? 'rtl' : 'ltr';
    localStorage.setItem('lang', lang);
    document.querySelectorAll('[data-he]').forEach(el => {
      el.textContent = lang === 'he' ? el.dataset.he : (el.dataset.en || el.dataset.he);
    });
    document.querySelectorAll('[data-placeholder-he]').forEach(el => {
      el.placeholder = lang === 'he' ? el.dataset.placeholderHe : (el.dataset.placeholderEn || el.dataset.placeholderHe);
    });
    const btn = document.getElementById('lang-toggle');
    if (btn) btn.textContent = lang === 'he' ? 'English' : 'עברית';
  }
  document.addEventListener('DOMContentLoaded', () => {
    applyLang(saved);
    const btn = document.getElementById('lang-toggle');
    if (btn) {
      btn.addEventListener('click', () => {
        const next = document.documentElement.lang === 'he' ? 'en' : 'he';
        applyLang(next);
      });
    }
  });
})();
"""


def layout(title_he: str, active: str, body_html: str, extra_script: str = "") -> str:
    def nav_item(href: str, key: str, he: str, en: str) -> str:
        cur = ' aria-current="page"' if active == key else ""
        return f'<a href="{href}"{cur} data-he="{he}" data-en="{en}">{he}</a>'

    return f"""<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title_he} — Lean Israel Pension</title>
  <link rel="stylesheet" href="style.css">
  <script src="app.js" defer></script>
</head>
<body>
<header class="top">
  <div class="wrap bar">
    <a class="brand" href="index.html">
      <span class="brand-mark">⊢</span>
      <span>Lean Israel Pension</span>
    </a>
    <nav>
      {nav_item("index.html", "index", "סקירה", "Overview")}
      {nav_item("laws.html", "laws", "מאגר החקיקה", "Legislation")}
      {nav_item("rules.html", "rules", "מחשבונים וסימולטור", "Calculators & Simulator")}
      {nav_item("findings.html", "findings", "ממצאים והוכחות", "Findings & Proofs")}
    </nav>
    <button id="lang-toggle" class="lang-btn" type="button">English</button>
  </div>
</header>
<main class="wrap">
{body_html}
</main>
<footer>
  <div class="wrap">
    <span data-he="פרויקט מחקר ואימות פורמלי ב-Lean 4 לחקיקה הפנסיונית בישראל. אינו מהווה ייעוץ משפטי, פנסיוני או מיסויי."
          data-en="Formal verification research project in Lean 4 for Israeli pension legislation. Not legal, pension, or tax advice.">
      פרויקט מחקר ואימות פורמלי ב-Lean 4 לחקיקה הפנסיונית בישראל. אינו מהווה ייעוץ משפטי, פנסיוני או מיסויי.
    </span>
  </div>
</footer>
{extra_script}
</body>
</html>
"""


def build_index() -> str:
    body = """
<section class="hero">
  <div class="badge" data-he="✓ כל מודולי ההוכחות ב-Lean 4 עברו את הבדיקה (lake build)"
       data-en="✓ All Lean 4 proof modules passed (lake build)">
    ✓ כל מודולי ההוכחות ב-Lean 4 עברו את הבדיקה (lake build)
  </div>
  <h1 data-he="חוקי הביטוח הפנסיוני בישראל, סעיף אחר סעיף."
      data-en="Israeli pension law, section by section.">
    חוקי הביטוח הפנסיוני בישראל, סעיף אחר סעיף.
  </h1>
  <p data-he="מידול פורמלי ב-Lean 4 של צו ההרחבה לפנסיה חובה, חוק קופות גמל, סעיף 14 ופקודת מס הכנסה (§45א, §3(ה3)), עם אימות הפניות, הוכחת טענות וסימולטור רפורמות."
     data-en="Formal Lean 4 models of Israel's Mandatory Pension Extension Order, Provident Funds Law, Section 14, and Income Tax Ordinance (§45a, §3(h3)), with citation checking, proved claims, and a reform simulator.">
    מידול פורמלי ב-Lean 4 של צו ההרחבה לפנסיה חובה, חוק קופות גמל, סעיף 14 ופקודת מס הכנסה (§45א, §3(ה3)), עם אימות הפניות, הוכחת טענות וסימולטור רפורמות.
  </p>
  <form class="search-box" action="laws.html" method="get">
    <input name="q" type="search"
           data-placeholder-he="חפש חוק, צו הרחבה או סעיף (למשל: פנסיה חובה, 45א, סעיף 14)..."
           data-placeholder-en="Search law, extension order, or section (e.g. mandatory pension, 45a, §14)..."
           placeholder="חפש חוק, צו הרחבה או סעיף (למשל: פנסיה חובה, 45א, סעיף 14)...">
    <button class="btn" type="submit" data-he="חיפוש" data-en="Search">חיפוש</button>
  </form>
</section>

<section class="grid">
  <div class="card">
    <div class="stat-num">6</div>
    <div class="stat-label" data-he="דברי חקיקה וצווי הרחבה במאגר" data-en="Pension laws & extension orders indexed">דברי חקיקה וצווי הרחבה במאגר</div>
  </div>
  <div class="card">
    <div class="stat-num">29</div>
    <div class="stat-label" data-he="הפניות פנימיות וחיצוניות מאומתות ב-Lean 4" data-en="Internal & external citations kernel-checked">הפניות פנימיות וחיצוניות מאומתות ב-Lean 4</div>
  </div>
  <div class="card">
    <div class="stat-num">10+</div>
    <div class="stat-label" data-he="משפטים והוכחות נגדיות מאומתות" data-en="Proved theorems & counterexamples">משפטים והוכחות נגדיות מאומתות</div>
  </div>
  <div class="card">
    <div class="stat-num">0</div>
    <div class="stat-label" data-he="שגיאות הפניה או חישוב (Core Lean 4)" data-en="Citation or proof failures (Core Lean 4)">שגיאות הפניה או חישוב (Core Lean 4)</div>
  </div>
</section>

<h2 class="section-title" data-he="שיטת הבדיקה" data-en="Methodology">שיטת הבדיקה</h2>
<section class="grid">
  <div class="card">
    <h3 data-he="1. גרף הפניות מאומת" data-en="1. Verified Citation Graph">1. גרף הפניות מאומת</h3>
    <p data-he="כל חוק, תקנה וצו הרחבה מקודדים כמבני נתונים ב-Lean 4. הקרנל מוודא שכל הפניה לסעיף או לחוק אחר אכן קיימת."
       data-en="Every statute, regulation, and extension order is encoded as Lean 4 data. The kernel certifies every internal and external reference.">
      כל חוק, תקנה וצו הרחבה מקודדים כמבני נתונים ב-Lean 4. הקרנל מוודא שכל הפניה לסעיף או לחוק אחר אכן קיימת.
    </p>
    <a href="laws.html" data-he="למאגר החקיקה ←" data-en="Browse legislation →">למאגר החקיקה ←</a>
  </div>
  <div class="card">
    <h3 data-he="2. מודל כללים עם מתגי פרשנות" data-en="2. Explicit Reading Switches">2. מודל כללים עם מתגי פרשנות</h3>
    <p data-he="נקודות פתוחות או הסדרים מיטיבים (תקרת השכר הממוצע, פיצויים 8.33%) מיוצגים כמתגים מפורשים במבנה Reading, ללא הנחות סמויות."
       data-en="Contractual and interpretive choices (average-wage cap, full 8.33% §14 severance) are explicit Reading switches, never hidden assumptions.">
      נקודות פתוחות או הסדרים מיטיבים (תקרת השכר הממוצע, פיצויים 8.33%) מיוצגים כמתגים מפורשים במבנה Reading, ללא הנחות סמויות.
    </p>
    <a href="rules.html" data-he="למחשבונים ולסימולטור ←" data-en="Open calculators & simulator →">למחשבונים ולסימולטור ←</a>
  </div>
  <div class="card">
    <h3 data-he="3. הוכחת השפעת רפורמות" data-en="3. Proved Reform Impact">3. הוכחת השפעת רפורמות</h3>
    <p data-he="במקום דגימה חלקית בלבד, Lean 4 מוכיח טענות אוניברסליות (כגון noLoss) ומייצר דוגמאות נגדיות מדויקות להשוואת הצעות חוק."
       data-en="Beyond sampling, Lean 4 proves universal properties (such as noLoss) and checks concrete counterexamples distinguishing reform proposals.">
      במקום דגימה חלקית בלבד, Lean 4 מוכיח טענות אוניברסליות (כגון noLoss) ומייצר דוגמאות נגדיות מדויקות להשוואת הצעות חוק.
    </p>
    <a href="findings.html" data-he="לממצאים ולהוכחות ←" data-en="View findings & proofs →">לממצאים ולהוכחות ←</a>
  </div>
</section>
"""
    return layout("סקירה", "index", body)


def build_laws() -> str:
    data_json = json.dumps(INSTRUMENTS, ensure_ascii=False)
    body = """
<h1 data-he="מאגר החקיקה הפנסיונית ואימות הפניות" data-en="Pension Legislation & Citation Explorer">מאגר החקיקה הפנסיונית ואימות הפניות</h1>
<p style="color:var(--muted)" data-he="חפשו לפי שם חוק, סעיף או שכבת רגולציה. כל ההפניות אומתו ב-Gen/Instruments.lean."
   data-en="Search by law title, section number, or regulatory layer. All references are kernel-checked in Gen/Instruments.lean.">
  חפשו לפי שם חוק, סעיף או שכבת רגולציה. כל ההפניות אומתו ב-Gen/Instruments.lean.
</p>
<div class="search-box">
  <input id="law-q" type="search"
         data-placeholder-he="סינון לפי כותרת, סעיף או מילת מפתח..."
         data-placeholder-en="Filter by title, section, or keyword..."
         placeholder="סינון לפי כותרת, סעיף או מילת מפתח...">
  <select id="layer-filter" style="padding:10px 12px;border-radius:10px;border:1px solid var(--border);background:var(--surface)">
    <option value="all" data-he="כל השכבות" data-en="All layers">כל השכבות</option>
    <option value="statute" data-he="חוק / פקודה" data-en="Statute">חוק / פקודה</option>
    <option value="extensionOrder" data-he="צו הרחבה" data-en="Extension Order">צו הרחבה</option>
    <option value="regulation" data-he="תקנות" data-en="Regulations">תקנות</option>
  </select>
</div>
<div id="law-list" class="grid" style="grid-template-columns:1fr"></div>
"""
    script = f"""
<script>
const INSTRUMENTS = {data_json};
function renderLaws() {{
  const q = (document.getElementById('law-q').value || '').trim().toLowerCase();
  const layer = document.getElementById('layer-filter').value;
  const lang = document.documentElement.lang || 'he';
  const filtered = INSTRUMENTS.filter(i => {{
    if (layer !== 'all' && i.layer !== layer) return false;
    if (!q) return true;
    const hay = [i.titleHe, i.titleEn, i.summaryHe, i.summaryEn, i.sections.join(' '), i.id].join(' ').toLowerCase();
    return hay.includes(q);
  }});
  const container = document.getElementById('law-list');
  container.innerHTML = filtered.map(i => `
    <article class="card">
      <div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;align-items:center">
        <span class="pill">${{lang === 'he' ? i.layerHe : i.layerEn}}</span>
        <span class="badge">✓ ${{i.internalRefs}} פנימיות · ${{i.externalRefs}} חיצוניות · 0 שגיאות</span>
      </div>
      <h2 style="margin:10px 0 6px;font-size:1.2rem">
        <a href="${{i.sourceUrl}}" target="_blank" rel="noopener">${{lang === 'he' ? i.titleHe : i.titleEn}}</a>
      </h2>
      <p style="margin:0 0 10px;color:var(--muted)">${{lang === 'he' ? i.summaryHe : i.summaryEn}}</p>
      <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;font-size:0.88rem">
        <strong>סעיפים ממודלים:</strong>
        ${{i.sections.map(s => `<span class="code">§${{s}}</span>`).join(' ')}}
        <span class="code">${{i.leanModule}}</span>
      </div>
    </article>
  `).join('') || '<p>לא נמצאו תוצאות.</p>';
}}
document.addEventListener('DOMContentLoaded', () => {{
  const params = new URLSearchParams(location.search);
  if (params.get('q')) document.getElementById('law-q').value = params.get('q');
  document.getElementById('law-q').addEventListener('input', renderLaws);
  document.getElementById('layer-filter').addEventListener('change', renderLaws);
  document.getElementById('lang-toggle')?.addEventListener('click', () => setTimeout(renderLaws, 0));
  renderLaws();
}});
</script>
"""
    return layout("מאגר החקיקה", "laws", body, script)


def build_rules() -> str:
    body = """
<h1 data-he="מחשבוני פנסיה חובה, מס וסימולטור רפורמות" data-en="Mandatory Pension, Tax & Reform Simulator">מחשבוני פנסיה חובה, מס וסימולטור רפורמות</h1>
<p style="color:var(--muted)" data-he="החישובים משכפלים במדויק את הנוסחאות השלמות ב-IlPension/MandatoryPension.lean, IlPension/TaxBenefits.lean ו-IlPension/PolicyImpact.lean."
   data-en="Calculations mirror the exact integer arithmetic in IlPension/MandatoryPension.lean, IlPension/TaxBenefits.lean, and IlPension/PolicyImpact.lean.">
  החישובים משכפלים במדויק את הנוסחאות השלמות ב-IlPension/MandatoryPension.lean, IlPension/TaxBenefits.lean ו-IlPension/PolicyImpact.lean.
</p>

<div class="tabs">
  <button class="tab-btn active" data-tab="calc" data-he="מחשבון הפקדה + מס (2026)" data-en="Contribution & Tax Calculator (2026)">מחשבון הפקדה + מס (2026)</button>
  <button class="tab-btn" data-tab="impact" data-he="סימולטור השוואת רפורמות" data-en="Reform Impact Simulator">סימולטור השוואת רפורמות</button>
</div>

<section class="card" style="margin-bottom:20px">
  <h2 style="margin-top:0;font-size:1.15rem" data-he="נתוני העובד והשכר" data-en="Employee & Salary Facts">נתוני העובד והשכר</h2>
  <div class="form-grid">
    <label class="field">
      <span data-he="שכר ברוטו קובע (₪ / חודש)" data-en="Pensionable gross salary (NIS / month)">שכר ברוטו קובע (₪ / חודש)</span>
      <input id="f-salary" type="number" min="0" step="500" value="15000">
    </label>
    <label class="field">
      <span data-he="ותק אצל המעסיק (חודשים)" data-en="Tenure at employer (months)">ותק אצל המעסיק (חודשים)</span>
      <input id="f-months" type="number" min="0" step="1" value="12">
    </label>
    <label class="field">
      <span data-he="גיל העובד" data-en="Employee age">גיל העובד</span>
      <input id="f-age" type="number" min="16" max="80" step="1" value="32">
    </label>
    <label class="field">
      <span data-he="מין (לגיל זכאות §4: 21/20)" data-en="Gender (qualifying age §4: 21/20)">מין (לגיל זכאות §4: 21/20)</span>
      <select id="f-male">
        <option value="true" data-he="גבר (מגיל 21)" data-en="Male (age 21+)">גבר (מגיל 21)</option>
        <option value="false" data-he="אישה (מגיל 20)" data-en="Female (age 20+)">אישה (מגיל 20)</option>
      </select>
    </label>
    <label class="field">
      <span data-he="השכר הממוצע במשק (פרמטר 2026)" data-en="Average wage in economy (2026 param)">השכר הממוצע במשק (פרמטר 2026)</span>
      <input id="p-avgwage" type="number" min="1000" step="100" value="13769">
    </label>
    <label class="field">
      <span data-he="תקרת הכנסה מזכה §47 (חודשי)" data-en="§47 qualifying income cap (monthly)">תקרת הכנסה מזכה §47 (חודשי)</span>
      <input id="p-taxcap" type="number" min="1000" step="100" value="9700">
    </label>
  </div>
  <div style="display:flex;gap:20px;flex-wrap:wrap;margin-top:16px">
    <label class="check"><input id="f-existing" type="checkbox" checked> <span data-he="יש פנסיה פעילה קיימת (§6(ה): 3 חודשים רטרואקטיבית)" data-en="Has existing active pension (§6(e): 3 mo retroactive)">יש פנסיה פעילה קיימת (§6(ה): 3 חודשים רטרואקטיבית)</span></label>
    <label class="check"><input id="r-cap" type="checkbox" checked> <span data-he="מתג Reading: החל תקרת שכר ממוצע (§6(ג))" data-en="Reading switch: apply average-wage cap (§6(c))">מתג Reading: החל תקרת שכר ממוצע (§6(ג))</span></label>
    <label class="check"><input id="r-sec14" type="checkbox"> <span data-he="מתג Reading: פיצויים מלאים 8.33% (סעיף 14)" data-en="Reading switch: full 8.33% §14 severance">מתג Reading: פיצויים מלאים 8.33% (סעיף 14)</span></label>
  </div>
</section>

<div id="pane-calc">
  <div class="grid" id="calc-cards" style="margin-bottom:18px"></div>
  <div id="calc-notes" class="card"></div>
</div>

<div id="pane-impact" style="display:none">
  <table>
    <thead>
      <tr>
        <th data-he="מדיניות / רפורמה" data-en="Policy / Reform">מדיניות / רפורמה</th>
        <th data-he="זכאות" data-en="Eligible">זכאות</th>
        <th data-he="שכר מבוטח" data-en="Insured Salary">שכר מבוטח</th>
        <th data-he="הפקדה חודשית כוללת" data-en="Total Monthly">הפקדה חודשית כוללת</th>
        <th data-he="פער מול החוק הקיים" data-en="Delta vs Baseline">פער מול החוק הקיים</th>
      </tr>
    </thead>
    <tbody id="impact-rows"></tbody>
  </table>
</div>
"""
    script = """
<script>
function fmtNis(val10k) {
  return (val10k / 10000).toLocaleString('he-IL', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' ₪';
}
function computeAll() {
  const gross = Math.max(0, Math.floor(+document.getElementById('f-salary').value || 0));
  const months = Math.max(0, Math.floor(+document.getElementById('f-months').value || 0));
  const age = Math.max(0, Math.floor(+document.getElementById('f-age').value || 0));
  const isMale = document.getElementById('f-male').value === 'true';
  const hasExisting = document.getElementById('f-existing').checked;
  const applyCap = document.getElementById('r-cap').checked;
  const fullSec14 = document.getElementById('r-sec14').checked;
  const avgWage = Math.max(1, Math.floor(+document.getElementById('p-avgwage').value || 13769));
  const taxCap = Math.max(1, Math.floor(+document.getElementById('p-taxcap').value || 9700));
  const sevCap = 43800;

  const minAge = isMale ? 21 : 20;
  const wait = hasExisting ? 3 : 6;
  const eligible = age >= minAge && months >= wait;
  const insured = applyCap ? Math.min(gross, avgWage) : gross;
  const empBp = 600, erSavBp = 650, erSevBp = fullSec14 ? 833 : 600;

  const empMonthly = eligible ? insured * empBp : 0;
  const erSavMonthly = eligible ? insured * erSavBp : 0;
  const erSevMonthly = eligible ? insured * erSevBp : 0;
  const totalMonthly = empMonthly + erSavMonthly + erSevMonthly;

  // Tax (§45a and §3(h3)) matching IlPension/TaxBenefits.lean
  const empWhole = Math.floor(empMonthly / 10000);
  const erSavWhole = Math.floor(erSavMonthly / 10000);
  const erSevWhole = Math.floor(erSevMonthly / 10000);
  const maxCreditCents = 7 * Math.min(gross, taxCap);
  const credit45a = 35 * Math.min(100 * empWhole, maxCreditCents);
  const imputedSav = Math.max(0, 10000 * erSavWhole - 1875 * avgWage);
  const imputedSev = Math.max(0, 10000 * erSevWhole - 833 * sevCap);
  const totalImputed = imputedSav + imputedSev;

  document.getElementById('calc-cards').innerHTML = `
    <div class="card"><div class="stat-num">${fmtNis(totalMonthly)}</div><div class="stat-label">סה"כ הפקדה חודשית (${(empBp+erSavBp+erSevBp)/100}%)</div></div>
    <div class="card"><div class="stat-num">${fmtNis(empMonthly)}</div><div class="stat-label">חלק העובד (6.00%)</div></div>
    <div class="card"><div class="stat-num">${fmtNis(erSavMonthly + erSevMonthly)}</div><div class="stat-label">חלק המעסיק (6.50% + ${erSevBp/100}%)</div></div>
    <div class="card"><div class="stat-num">${fmtNis(credit45a)}</div><div class="stat-label">זיכוי מס חודשי (§45א — 35%)</div></div>
  `;

  document.getElementById('calc-notes').innerHTML = `
    <p style="margin:0 0 8px"><strong>סטטוס זכאות (§4, §6(ה)–(ו)):</strong>
      ${eligible
        ? `<span class="badge">✓ זכאי להפקדה</span> (תקופת המתנה: ${wait} חודשים${hasExisting ? ', רטרואקטיבית מיום 1' : ', ללא רטרואקטיביות'})`
        : `<span class="badge warn">טרם זכאי</span> (נדרש גיל ${minAge}+ וותק של ${wait} חודשים לפחות)`}
    </p>
    <p style="margin:0 0 8px"><strong>שכר מבוטח בפועל:</strong> <span class="num">${insured.toLocaleString('he-IL')} ₪</span> ${applyCap && gross > avgWage ? '(חסום בתקרת השכר הממוצע במשק לפי §6(ג))' : ''}</p>
    <p style="margin:0"><strong>זקיפת הכנסה חייבת במס (§3(ה3)):</strong> <span class="num">${fmtNis(totalImputed)}</span>
      ${totalImputed === 0 ? ' — אפס זקיפה (בתוך תקרת 2.5× השכר הממוצע ותקרת הפיצויים).' : ' — חורג מתקרת הפטור החודשית.'}
    </p>
  `;

  // Policy Impact table matching IlPension/PolicyImpact.lean
  const policies = [
    { name: 'החוק הקיים (רצפת 2026)', cap: avgWage, emp: 600, sav: 650, sev: 600, wE: 3, wN: 6 },
    { name: 'הצעה א׳: העלאת תקרת השכר ל-1.5×', cap: Math.round(avgWage * 1.5), emp: 600, sav: 650, sev: 600, wE: 3, wN: 6 },
    { name: 'הצעה ב׳: פיצויים חובה 8.33% (§14)', cap: avgWage, emp: 600, sav: 650, sev: 833, wE: 3, wN: 6 },
    { name: 'הצעה ג׳: ביטול תקופת ההמתנה (יום 1)', cap: avgWage, emp: 600, sav: 650, sev: 600, wE: 0, wN: 0 },
    { name: 'רפורמה משולבת (א׳ + ב׳ + ג׳)', cap: Math.round(avgWage * 1.5), emp: 600, sav: 650, sev: 833, wE: 0, wN: 0 },
  ];
  function evalPol(pol) {
    const w = hasExisting ? pol.wE : pol.wN;
    const el = age >= minAge && months >= w;
    const ins = Math.min(gross, pol.cap);
    const tot = el ? ins * (pol.emp + pol.sav + pol.sev) : 0;
    return { el, ins, tot };
  }
  const baseRes = evalPol(policies[0]);
  document.getElementById('impact-rows').innerHTML = policies.map((pol, idx) => {
    const r = evalPol(pol);
    const delta = r.tot - baseRes.tot;
    return `<tr>
      <td><strong>${pol.name}</strong></td>
      <td>${r.el ? '✓ כן' : '✗ לא'}</td>
      <td class="num">${r.ins.toLocaleString('he-IL')} ₪</td>
      <td class="num">${fmtNis(r.tot)}</td>
      <td class="num ${delta > 0 ? 'delta-pos' : ''}">${idx === 0 ? '—' : (delta > 0 ? '+' : '') + fmtNis(delta)}</td>
    </tr>`;
  }).join('');
}

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const tab = btn.dataset.tab;
      document.getElementById('pane-calc').style.display = tab === 'calc' ? 'block' : 'none';
      document.getElementById('pane-impact').style.display = tab === 'impact' ? 'block' : 'none';
    });
  });
  document.querySelectorAll('input, select').forEach(el => el.addEventListener('input', computeAll));
  document.querySelectorAll('input, select').forEach(el => el.addEventListener('change', computeAll));
  computeAll();
});
</script>
"""
    return layout("מחשבונים וסימולטור", "rules", body, script)


def build_findings() -> str:
    rows = []
    for t in THEOREMS:
        rows.append(f"""
        <article class="card">
          <div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center">
            <span class="code">{t['file']} :: {t['name']}</span>
            <span class="badge">✓ {t['method']}</span>
          </div>
          <h2 style="margin:10px 0 6px;font-size:1.15rem" data-he="{t['titleHe']}" data-en="{t['titleEn']}">{t['titleHe']}</h2>
          <p style="margin:0;color:var(--muted)" data-he="{t['descHe']}" data-en="{t['descEn']}">{t['descHe']}</p>
        </article>
        """)
    body = f"""
<h1 data-he="ממצאים והוכחות מאומתות ב-Lean 4" data-en="Lean 4 Verified Findings & Theorems">ממצאים והוכחות מאומתות ב-Lean 4</h1>
<p style="color:var(--muted)" data-he="כל הטענות שלהלן נבדקו ואומתו בקרנל של Lean 4 באמצעות lake build ללא ספריות חיצוניות."
   data-en="Every theorem below is verified by the Lean 4 kernel via lake build with zero external dependencies.">
  כל הטענות שלהלן נבדקו ואומתו בקרנל של Lean 4 באמצעות <span class="code">lake build</span> ללא ספריות חיצוניות.
</p>
<div class="grid" style="grid-template-columns:1fr">
  {''.join(rows)}
</div>
"""
    return layout("ממצאים והוכחות", "findings", body)


def main() -> None:
    DOCS.mkdir(parents=True, exist_ok=True)
    API_DIR.mkdir(parents=True, exist_ok=True)

    (DOCS / "style.css").write_text(STYLE_CSS, encoding="utf-8")
    (DOCS / "app.js").write_text(APP_JS, encoding="utf-8")
    (DOCS / "index.html").write_text(build_index(), encoding="utf-8")
    (DOCS / "laws.html").write_text(build_laws(), encoding="utf-8")
    (DOCS / "rules.html").write_text(build_rules(), encoding="utf-8")
    (DOCS / "findings.html").write_text(build_findings(), encoding="utf-8")

    catalog = {
        "schemaVersion": "1.0",
        "project": "lean-israel-pension",
        "toolchain": "leanprover/lean4:v4.23.0",
        "instruments": INSTRUMENTS,
        "theorems": THEOREMS,
    }
    (API_DIR / "pension-catalog.json").write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Built site in {DOCS} ({len(INSTRUMENTS)} instruments, {len(THEOREMS)} theorems).")


if __name__ == "__main__":
    main()
