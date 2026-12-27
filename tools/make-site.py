#!/usr/bin/env python3
"""
Build the static bilingual (Hebrew RTL / English) open-source retirement
optimization app in `docs/` from the Lean 4 formalisation metadata.
"""

from __future__ import annotations
import hashlib
import json
import re
import sys
from html import escape
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import seo_pages

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
API_DIR = DOCS / "api" / "v1"
BASE_URL = "https://assafch.github.io/lean-israel-pension"

FAVICON_SVG = """\
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="14" fill="#0f1c2e"/>
  <text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle" fill="#ffffff" font-family="Heebo, sans-serif" font-weight="800" font-size="38">פ</text>
</svg>
"""

INSTRUMENTS = [
    {
        "id": "provident-funds-2005",
        "titleHe": 'חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס"ה-2005',
        "titleEn": "Control of Financial Services (Provident Funds) Law, 5765-2005",
        "layer": "statute",
        "layerHe": "חוק / פקודה",
        "layerEn": "Statute",
        "sourceUrl": "https://he.wikisource.org/wiki/חוק_הפיקוח_על_שירותים_פיננסיים_(קופות_גמל)",
        "sections": ["1", "13", "20", "21", "23", "26", "32"],
        "internalRefs": 5,
        "externalRefs": 4,
        "faults": 0,
        "leanModule": "Gen.Instruments.providentFundsLaw",
        "summaryHe": "מסגרת הפיקוח, בחירת קופה (סעיף 20), ניוד כספים, כללי משיכה (§23) ודמי ניהול (§32).",
        "summaryEn": "Supervision framework, employee fund choice (§20), portability, withdrawal rules (§23), and fees (§32).",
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
        "externalRefs": 3,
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
        "summaryHe": 'העלאת שיעורי ההפקדה המינימליים ל-6% עובד, 6.5% תגמולי מעסיק ו-6% פיצויים (סה"כ 18.5%).',
        "summaryEn": "Raises minimum rates to 6% employee, 6.5% employer savings, and 6% severance (18.5% total).",
    },
    {
        "id": "income-tax-pension",
        "titleHe": "פקודת מס הכנסה [נוסח חדש]: סעיפי פנסיה, גמל ורווחי הון",
        "titleEn": "Income Tax Ordinance [New Version]: Pension & Capital Gains Provisions",
        "layer": "statute",
        "layerHe": "חוק / פקודה",
        "layerEn": "Statute",
        "sourceUrl": "https://he.wikisource.org/wiki/פקודת_מס_הכנסה",
        "sections": ["3(ה)", "3(ה3)", "8(ג)", "9(5)", "9(7א)", "9(16א)", "9א", "17(5א)", "32(9)", "45א", "47", "88", "91", "100א", "121ב", "125ג", "125ד"],
        "internalRefs": 7,
        "externalRefs": 3,
        "faults": 0,
        "leanModule": "Gen.Instruments.incomeTaxOrdinancePension",
        "summaryHe": "קה\"ש (§3(ה), §9(16א), §17(5א)), זיכוי 35% (§45א), ניכוי (§47), 161ד (§9א), פריסה (§8(ג)), בעל שליטה (§32(9)), מט\"ח כמדד (§88/91), מס יציאה (§100א), יסף (§121ב), תיקון 190 (§125ג) ו-§125ד.",
        "summaryEn": "Hishtalmut (§3(e), §9(16a), §17(5a)), 35% credit (§45a), deduction (§47), Form 161d (§9a), spreading (§8(c)), owner cap (§32(9)), FX indexation (§88/91), exit tax (§100a), surtax (§121b), Amendment 190 (§125c), and §125d.",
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
        "externalRefs": 2,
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
        "sections": ["1", "19", "34", "34(ב)(2)", "38", "38א"],
        "internalRefs": 3,
        "externalRefs": 2,
        "faults": 0,
        "leanModule": "Gen.Instruments.providentFundRegulations",
        "summaryHe": "כללי ניהול קופות גמל, מועדי הפקדה (תקנה 19), משיכה פטורה במצבי קצה ומיעוט הכנסות (תקנה 34(ב)(2) / טופס 159א) וקופות קטנות (תקנה 38א).",
        "summaryEn": "Fund administration, deposit deadlines (Reg. 19), hardship & low-income exemptions (Reg. 34(b)(2) / Form 159a), and small funds (Reg. 38a).",
    },
    {
        "id": "national-insurance-1995",
        "titleHe": 'חוק הביטוח הלאומי [נוסח משולב], התשנ"ה-1995',
        "titleEn": "National Insurance Law [Consolidated Version], 5755-1995",
        "layer": "statute",
        "layerHe": "חוק / פקודה",
        "layerEn": "Statute",
        "sourceUrl": "https://he.wikisource.org/wiki/חוק_הביטוח_הלאומי",
        "sections": ["244", "245", "248", "249", "345"],
        "internalRefs": 3,
        "externalRefs": 2,
        "faults": 0,
        "leanModule": "Gen.Instruments.nationalInsuranceLaw",
        "summaryHe": "קצבת אזרח ותיק (§244), מבחן הכנסות בגיל 67–70 (§245(ב)), תוספת ותק (§248), תוספת דחייה 5% לשנה (§249) ודמי ביטוח לאומי לעצמאים (§345).",
        "summaryEn": "Old-age pension (§244), ages 67–70 earnings test (§245(b)), seniority bonus (§248), 5%/yr deferral bonus (§249), and self-employed NI (§345).",
    },
    {
        "id": "self-employed-pension-2016",
        "titleHe": 'חוק ההתייעלות הכלכלית (2017–2018), התשע"ז-2016 — פרק ב\' (פנסיה חובה לעצמאים)',
        "titleEn": "Economic Efficiency Law (2017–2018), Chapter B — Mandatory Pension for Self-Employed",
        "layer": "statute",
        "layerHe": "חוק / פקודה",
        "layerEn": "Statute",
        "sourceUrl": "https://www.nevo.co.il/law_html/law01/501_577.htm",
        "sections": ["3", "4", "7", "14"],
        "internalRefs": 3,
        "externalRefs": 3,
        "faults": 0,
        "leanModule": "Gen.Instruments.selfEmployedMandatoryPensionLaw",
        "summaryHe": "חובת הפקדה לפנסיה לעצמאים (4.45% עד מחצית השכר הממוצע + 12.55% עד השכר הממוצע), מנגנון סיוע במצב אבטלה וקנס אי-הפקדה.",
        "summaryEn": "Mandatory self-employed pension rates (4.45% up to half average wage + 12.55% up to average wage), unemployment tier, and non-compliance fine.",
    },
    {
        "id": "retirement-age-2004",
        "titleHe": 'חוק גיל פרישה, התשס"ד-2004',
        "titleEn": "Retirement Age Law, 5764-2004 (incl. Women's 62→65 Schedule)",
        "layer": "statute",
        "layerHe": "חוק / פקודה",
        "layerEn": "Statute",
        "sourceUrl": "https://he.wikisource.org/wiki/חוק_גיל_פרישה",
        "sections": ["3", "4", "5", "sch1:1"],
        "internalRefs": 3,
        "externalRefs": 1,
        "faults": 0,
        "leanModule": "Gen.Instruments.retirementAgeLaw",
        "summaryHe": "גיל פרישה חוקי (67 גברים, מדרג 62–65 נשים בתוספת א'), גיל פרישת חובה (67, §4) וגיל פרישה מוקדמת (60, §5).",
        "summaryEn": "Statutory retirement age (67 men, phased 62–65 women in Schedule 1), mandatory retirement (67, §4), and early retirement (60, §5).",
    },
    {
        "id": "pension-advice-clearinghouse-2005",
        "titleHe": 'חוק הפיקוח על שירותים פיננסיים (ייעוץ, שיווק ומערכת סליקה פנסיונית), התשס"ה-2005',
        "titleEn": "Control of Financial Services (Pension Advice, Marketing & Clearinghouse) Law, 5765-2005",
        "layer": "statute",
        "layerHe": "חוק / פקודה",
        "layerEn": "Statute",
        "sourceUrl": "https://he.wikisource.org/wiki/חוק_הפיקוח_על_שירותים_פיננסיים_(ייעוץ,_שיווק_ומערכת_סליקה_פנסיונית)",
        "sections": ["1", "11", "16", "19א"],
        "internalRefs": 3,
        "externalRefs": 2,
        "faults": 0,
        "leanModule": "Gen.Instruments.pensionAdviceClearinghouseLaw",
        "summaryHe": "המקור החוקי של המסלקה הפנסיונית (§19א), ההפרדה בין יועץ פנסיוני בלתי תלוי לסוכן/משווק (§11) וחובות גילוי ואיסור ניגוד עניינים (§16).",
        "summaryEn": "Statutory basis of the Pension Clearinghouse (§19a), separation between independent advisor and marketing agent (§11), and conflict-of-interest rules (§16).",
    },
    {
        "id": "insurance-supervision-1981",
        "titleHe": 'חוק הפיקוח על שירותים פיננסיים (ביטוח), התשמ"א-1981',
        "titleEn": "Control of Financial Services (Insurance) Law, 5741-1981 — Old Funds & Yield Guarantee",
        "layer": "statute",
        "layerHe": "חוק / פקודה",
        "layerEn": "Statute",
        "sourceUrl": "https://he.wikisource.org/wiki/חוק_הפיקוח_על_שירותים_פיננסיים_(ביטוח)",
        "sections": ["78א", "78ו", "78ט"],
        "internalRefs": 2,
        "externalRefs": 1,
        "faults": 0,
        "leanModule": "Gen.Instruments.insuranceSupervisionLaw",
        "summaryHe": "הסדר קרנות הפנסיה הוותיקות (תקרת 70% לאחר 35 שנות ותק) ומנגנון הבטחת התשואה הריאלית (5.15% על 30% מהנכסים).",
        "summaryEn": "Old pension funds arrangement (70% ceiling after 35 years) and the 5.15% real yield guarantee mechanism on 30% of assets.",
    },
    {
        "id": "management-fees-2012",
        "titleHe": 'תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (דמי ניהול), התשע"ב-2012',
        "titleEn": "Provident Funds (Management Fees) Regulations, 5772-2012",
        "layer": "regulation",
        "layerHe": "תקנות",
        "layerEn": "Regulations",
        "sourceUrl": "https://www.nevo.co.il/law_html/law01/500_645.htm",
        "sections": ["2", "3", "4"],
        "internalRefs": 2,
        "externalRefs": 2,
        "faults": 0,
        "leanModule": "Gen.Instruments.managementFeesRegulations",
        "summaryHe": "תקרות דמי הניהול המרביים (פנסיה 0.5%/6%, גמל ומנהלים 1.05%/4%, קה\"ש 2%) וכללי דמי ניהול בחשבונות לא פעילים.",
        "summaryEn": "Statutory management fee ceilings (pension 0.5%/6%, provident/managers 1.05%/4%, Hishtalmut 2%) and dormant account fee rules.",
    },
    {
        "id": "investment-rules-ira-2012",
        "titleHe": 'תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (כללי השקעה החלים על גופים מוסדיים), התשע"ב-2012',
        "titleEn": "Institutional Investors Investment Rules Regulations, 5772-2012 — Chapter E (IRA)",
        "layer": "regulation",
        "layerHe": "תקנות",
        "layerEn": "Regulations",
        "sourceUrl": "https://www.nevo.co.il/law_html/law01/500_664.htm",
        "sections": ["41א", "41ב", "41ג", "41ד"],
        "internalRefs": 3,
        "externalRefs": 2,
        "faults": 0,
        "leanModule": "Gen.Instruments.investmentRulesIraRegulations",
        "summaryHe": "כללי קופת גמל וקרן השתלמות בניהול אישי (IRA): מגבלת 10% לנייר בודד, איסור השקעה אקטיבית מתחת לקצבה מזערית ותקרת צבירה.",
        "summaryEn": "Self-directed IRA provident & Hishtalmut rules: 10% single-security cap, passive-only below minimal pension, and accumulation ceiling.",
    },
    {
        "id": "fund-portability-2008",
        "titleHe": 'תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (העברת כספים בין קופות גמל), התשס"ח-2008',
        "titleEn": "Provident Funds (Transfer of Funds / Portability) Regulations, 5768-2008",
        "layer": "regulation",
        "layerHe": "תקנות",
        "layerEn": "Regulations",
        "sourceUrl": "https://www.nevo.co.il/law_html/law01/999_914.htm",
        "sections": ["2", "5", "8"],
        "internalRefs": 2,
        "externalRefs": 2,
        "faults": 0,
        "leanModule": "Gen.Instruments.fundPortabilityRegulations",
        "summaryHe": "זכות הניוד החופשי בין קרנות פנסיה, קופות גמל, ביטוחי מנהלים ו-IRA ללא אירוע מס, שמירת ותק בקה\"ש ולוחות זמנים (10 ימי עסקים).",
        "summaryEn": "Tax-free portability across pension, provident, managers insurance, and IRA accounts, seniority preservation, and 10-business-day SLA.",
    },
    {
        "id": "direct-expenses-2008",
        "titleHe": 'תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (הוצאות ישירות בשל ביצוע עסקאות), התשס"ח-2008',
        "titleEn": "Provident Funds (Direct Transaction Expenses Cap) Regulations, 5768-2008",
        "layer": "regulation",
        "layerHe": "תקנות",
        "layerEn": "Regulations",
        "sourceUrl": "https://www.nevo.co.il/law_html/law01/999_908.htm",
        "sections": ["1", "2", "3"],
        "internalRefs": 2,
        "externalRefs": 1,
        "faults": 0,
        "leanModule": "Gen.Instruments.directExpensesRegulations",
        "summaryHe": "תקרת הוצאות ניהול השקעות ישירות (0.25% ומסלולים ללא מגבלה) — המקור החוקי לבחינת \"דמי הניהול הכפולים\".",
        "summaryEn": "Cap on direct investment transaction expenses (0.25% vs uncapped tracks) — the legal basis for auditing indirect fee drag.",
    },
    {
        "id": "section-14-general-approval-1998",
        "titleHe": 'האישור הכללי בדבר תשלומי מעבידים לקרן פנסיה ולקופת ביטוח במקום פיצויי פיטורים, התשנ"ח-1998',
        "titleEn": "General Approval under Section 14 of the Severance Pay Law, 5758-1998",
        "layer": "extensionOrder",
        "layerHe": "צו הרחבה / אישור כללי",
        "layerEn": "Extension Order / General Approval",
        "sourceUrl": "https://www.gov.il/he/pages/general-approval-section-14",
        "sections": ["1", "2", "3"],
        "internalRefs": 2,
        "externalRefs": 1,
        "faults": 0,
        "leanModule": "Gen.Instruments.section14GeneralApproval",
        "summaryHe": "תנאי החלת סעיף 14 המלא (8.33% פיצויים, ויתור המעסיק על משיכת הכספים ומועד חתימה עד 3 חודשים מתחילת עבודה).",
        "summaryEn": "Operative terms of full Section 14 (8.33% severance, employer waiver of clawback, and 3-month signing window).",
    },
    {
        "id": "cma-default-pension-2024",
        "titleHe": 'חוזר רשות שוק ההון — בחירת קרנות פנסיה נבחרות (ברירת מחדל), 2024–2029',
        "titleEn": "CMA Circular — Selected Default Pension Funds Tender (2024–2029)",
        "layer": "circular",
        "layerHe": "חוזר רשות שוק ההון",
        "layerEn": "CMA Circular",
        "sourceUrl": "https://www.gov.il/he/departments/topics/default_pension_funds",
        "sections": ["1", "2", "3"],
        "internalRefs": 2,
        "externalRefs": 2,
        "faults": 0,
        "leanModule": "Gen.Instruments.defaultPensionFundsCircular",
        "summaryHe": "תקרת דמי הניהול בקרנות הנבחרות (מיטב, אלטשולר שחם, מור, אינפיניטי): 0.22% מהצבירה ו-1% מההפקדה.",
        "summaryEn": "Selected pension-fund fee cap (Meitav, Altshuler Shaham, More, Infinity): 0.22% of accumulation and 1% of deposits.",
    },
    {
        "id": "cma-standard-bylaws-2018",
        "titleHe": "תקנון תקני לקרן פנסיה חדשה מקיפה (חוזר רשות שוק ההון, 2018)",
        "titleEn": "CMA Standard Bylaws for Comprehensive New Pension Funds (2018)",
        "layer": "circular",
        "layerHe": "חוזר רשות שוק ההון",
        "layerEn": "CMA Circular",
        "sourceUrl": "https://www.gov.il/he/pages/pension_standard_bylaws",
        "sections": ["1", "23", "33", "47"],
        "internalRefs": 3,
        "externalRefs": 2,
        "faults": 0,
        "leanModule": "Gen.Instruments.standardPensionBylawsCircular",
        "summaryHe": "כיסוי נכות (75% + 133% בסיעוד, 90 יום המתנה), קצבת שארים (60%+40%), ויתור שארים לרווקים כל 24 חודש, איזון אקטוארי ומסלולי פרישה.",
        "summaryEn": "Disability cover (75% + 133% nursing, 90-day wait), survivors cover (60%+40%), single-member waiver every 24m, actuarial balance, and payout tracks.",
    },
    {
        "id": "cma-investment-tracks-2024",
        "titleHe": 'חוזר רשות שוק ההון — מסלולי השקעה בקופות גמל (מודל חכ"ם ורפורמת המסלולים 2024)',
        "titleEn": "CMA Circular — Provident Fund Investment Tracks (Age-Based Model & 2024 Reform)",
        "layer": "circular",
        "layerHe": "חוזר רשות שוק ההון",
        "layerEn": "CMA Circular",
        "sourceUrl": "https://www.gov.il/he/pages/investment_tracks_reform",
        "sections": ["1", "2", "4"],
        "internalRefs": 2,
        "externalRefs": 2,
        "faults": 0,
        "leanModule": "Gen.Instruments.investmentTracksCircular",
        "summaryHe": "מסלולי ברירת המחדל תלויי הגיל (חכ\"ם) ורפורמת האחדת המסלולים מיולי 2024 (מחקה מדד S&P 500, עוקב מדדים גמיש ומסלולים מתמחים).",
        "summaryEn": "Chilean age-based default tracks and the July 2024 track standardization reform (S&P 500, flexible index-tracking, and specialist tracks).",
    },
    {
        "id": "cma-mislaka-xml-interface",
        "titleHe": "חוזר רשות שוק ההון — ממשק אחזקות (מבנה XML של המסלקה הפנסיונית)",
        "titleEn": "CMA Circular — Pension Clearinghouse (Mislaka) Holdings XML Interface",
        "layer": "circular",
        "layerHe": "חוזר רשות שוק ההון",
        "layerEn": "CMA Circular",
        "sourceUrl": "https://www.gov.il/he/pages/mislaka_xml_interface",
        "sections": ["1", "2", "3"],
        "internalRefs": 2,
        "externalRefs": 2,
        "faults": 0,
        "leanModule": "Gen.Instruments.mislakaXmlInterfaceCircular",
        "summaryHe": "תקן קובצי ה-XML של המסלקה הפנסיונית (YeshutYatzran, Mutzar, יתרות תגמולים ופיצויים, דמי ניהול מצבירה ומהפקדה) המשמש את מפענח המסלקה המקומי.",
        "summaryEn": "Official XML schema for Mislaka holdings files (balances, severance, accumulation & deposit fees) powering the local browser parser.",
    },
]

# Single Source of Truth: feeds BOTH docs/api/v1/*.json AND docs/optimize.html JS.
TAX_PARAMS_HISTORY = {
    "schemaVersion": "1.0",
    "sourceNote": "Official Israel Tax Authority, National Insurance Institute, and CMA ceilings (2025–2026) + frozen Hishtalmut employee cap erosion tracker.",
    "frozenCapsAlert": {
        "employeeHishtalmutSalaryCapMonthly": 15712,
        "employeeHishtalmutAnnualDepositCap": 18854,
        "frozenSinceYear": 2004,
        "estimatedRealErosionPct": 49,
        "legalRef": "פקודת מס הכנסה §3(ה)",
    },
    "years": {
        "2025": {
            "avgWageMonthly": 13316,
            "qualifyingPensionCap9a": 9430,
            "form161dExemptPct": 57.0,
            "form161dFullBasket": 967518,
            "minimalPensionThreshold": 5183,
            "amendment190LockedTier": 38412,
            "investmentProvidentAnnualCap": 81711,
            "selfEmployedHishtalmutCap": 20566,
            "selfEmployedPensionEligibleProfitCap": 232800,
            "selfEmployedOptimalPensionDeposit16_5": 38412,
            "ownerSeveranceCap32_9": 13750,
            "minWageMonthly": 6247,
        },
        "2026": {
            "avgWageMonthly": 13769,
            "qualifyingPensionCap9a": 9430,
            "form161dExemptPct": 57.5,
            "form161dFullBasket": 976005,
            "minimalPensionThreshold": 5306,
            "amendment190LockedTier": 38412,
            "investmentProvidentAnnualCap": 81711,
            "conversionFactor": 200,
            "oldAgeBaseMonthly": 2600,
            "selfEmployedHishtalmutCap": 20566,
            "selfEmployedHishtalmutDeductIncomeCap": 293397,
            "selfEmployedPensionEligibleProfitCap": 232800,
            "selfEmployedOptimalPensionDeposit16_5": 38412,
            "ownerSeveranceCap32_9": 13750,
            "taxCap45a47Monthly": 9700,
            "minWageMonthly": 6247,
            "defaultPensionAccumFeeBenchmarkPct": 0.22,
            "defaultPensionDepositFeeBenchmarkPct": 1.00,
            "dormantMaxAccumFeePct": 0.50,
            "directExpensesCapPct": 0.25,
        },
    },
}

MARGINAL_TAX_MATRIX_2026 = {
    "schemaVersion": "1.0",
    "year": 2026,
    "legalRefs": ["פקודת מס הכנסה §121, §121ב", "חוק הביטוח הלאומי §345"],
    "notesHe": "מדרגות מס הכנסה מוקפאות + דמי ביטוח לאומי ומס בריאות + מס יסף (3% פירותי + 2% הוני מעל התקרה). כבר בשכר ~19,000 ₪ המס השולי המצרפי קופץ ל-43%, ומגיע עד 59% במרבי.",
    "employeeBracketsMonthlyNis": [
        {"from": 0, "to": 7010, "incomeTaxPct": 10, "niAndHealthPct": 3.5, "combinedPct": 13.5},
        {"from": 7011, "to": 7522, "incomeTaxPct": 14, "niAndHealthPct": 3.5, "combinedPct": 17.5},
        {"from": 7523, "to": 10060, "incomeTaxPct": 14, "niAndHealthPct": 12.0, "combinedPct": 26.0},
        {"from": 10061, "to": 16150, "incomeTaxPct": 20, "niAndHealthPct": 12.0, "combinedPct": 32.0},
        {"from": 16151, "to": 22440, "incomeTaxPct": 31, "niAndHealthPct": 12.0, "combinedPct": 43.0},
        {"from": 22441, "to": 46690, "incomeTaxPct": 35, "niAndHealthPct": 12.0, "combinedPct": 47.0},
        {"from": 46691, "to": 50695, "incomeTaxPct": 47, "niAndHealthPct": 12.0, "combinedPct": 59.0},
        {"from": 50696, "to": 60130, "incomeTaxPct": 47, "niAndHealthPct": 0.0, "combinedPct": 47.0},
        {"from": 60131, "to": None, "incomeTaxPct": 50, "niAndHealthPct": 0.0, "combinedPct": 50.0, "surtaxNote": "כולל 3% מס יסף פירותי (+2% הוני על רווחי הון/דיבידנד)"},
    ],
    "selfEmployedNiRates": {
        "reducedUpTo60PctAvgWagePct": 5.97,
        "fullAbove60PctAvgWagePct": 16.23,
        "deductibleNiSharePct": 52,
    },
}

THEOREMS = [
    {"name": "allInternalRefsValid", "file": "Gen/Instruments.lean", "method": "decide +kernel", "titleHe": "כל ההפניות הפנימיות ב-20 דברי החקיקה והחוזרים תקינות", "titleEn": "All internal section references across all 20 instruments resolve cleanly", "descHe": "הקרנל של Lean 4 מאמת שכל 57 ההפניות הפנימיות מצביעות לסעיף קיים באותו הקשר.", "descEn": "Lean 4 kernel verifies all 57 internal references point to an existing section."},
    {"name": "allExternalRefsValid", "file": "Gen/Instruments.lean", "method": "decide +kernel", "titleHe": "כל ההפניות החיצוניות בין 20 חוקים, תקנות, צווים וחוזרים תקינות", "titleEn": "All external cross-references across all 20 instruments resolve against the index", "descHe": "אימות מלא של 41 הפניות בין חוקים ראשיים, תקנות דמי ניהול ו-IRA, צווי הרחבה וחוזרי רשות שוק ההון.", "descEn": "Verifies all 41 cross-instrument references across statutes, regulations, extension orders, and CMA circulars."},
    {"name": "allFourLayersCovered", "file": "Gen/Instruments.lean", "method": "decide +kernel", "titleHe": "כיסוי מלא של כל 4 השכבות הרגולטוריות בפנסיה בישראל", "titleEn": "All 4 regulatory layers (statute, regulation, extension order, CMA circular) are covered", "descHe": "מוכיח כי קטלוג החקיקה מכסה חוקים ראשיים, תקנות, צווי הרחבה ואישור כללי, וחוזרי רשות שוק ההון.", "descEn": "Proves the catalog includes primary statutes, secondary regulations, extension orders, and CMA circulars."},
    {"name": "equivGrossExceedsTaxSaved", "file": "IlPension/YearEndRoi.lean", "method": "omega", "titleHe": "הפקדת סוף שנה לעצמאים: התשואה המקבילה בבורסה גבוהה תמיד מהחיסכון הנומינלי במס", "titleEn": "Self-employed year-end deposit: equivalent pre-tax market gain strictly exceeds nominal tax saved", "descHe": "מוכיח כי בשל מס רווחי הון 25%, כל חיסכון מס נטו שקול לרווח בורסה ברוטו של פי 4/3 (ללא סיכון שוק).", "descEn": "Proves 25% capital gains tax implies net tax savings equal 4/3 gross market gain."},
    {"name": "selfEmployed2026TopBracketCheck", "file": "IlPension/YearEndRoi.lean", "method": "decide +kernel", "titleHe": "אימות קרנל 2026: הפקדת 45,060 ₪ במדרגת 47% שקולה ל-48.87% תשואה ברוטו בבורסה", "titleEn": "2026 kernel check: NIS 45,060 self-employed deposit at 47% bracket equals 48.87% equivalent gross return", "descHe": "מאמת כי חיסכון של 16,517 ₪ במס הכנסה שקול לרווח ברוטו של 22,022 ₪ (4,887 נקודות בסיס) לפני חיסכון בט\"ל.", "descEn": "Kernel-checked equivalent gross return of 4,887 bps before National Insurance savings."},
    {"name": "niSavingsStrictlyAdds", "file": "IlPension/YearEndRoi.lean", "method": "omega", "titleHe": "חיסכון ביטוח לאומי (§345) מגדיל ממשית את החזר הפקדת סוף השנה לעצמאי", "titleEn": "National Insurance §345 deduction strictly increases self-employed year-end savings", "descHe": "מוכיח כי ניכוי 11% מההכנסה החייבת בדמי ביטוח לאומי מוסיף חיסכון חיובי מעבר למס ההכנסה.", "descEn": "Proves the 11% deductible portion adds strictly positive NI savings."},
    {"name": "upgrade6To7SavesTax", "file": "IlPension/YearEndRoi.lean", "method": "omega", "titleHe": "הגדלת הפקדת שכיר מ-6% ל-7% מזכה אוטומטית בזיכוי מס 35% (§45א)", "titleEn": "Upgrading employee pension deposit from 6% to 7% yields a strictly positive §45a credit", "descHe": "מוכיח לכל שכר מבוטח מעל 1,000 ₪ כי תוספת 1% הפקדה מניבה זיכוי מס שנתי חיובי.", "descEn": "Proves upgrading employee savings from 6% to 7% strictly saves tax."},
    {"name": "form159aZeroPenaltyBeats35Pct", "file": "IlPension/YearEndRoi.lean", "method": "omega", "titleHe": "תקנה 34(ב)(2) (טופס 159א): משיכת מיעוט הכנסות חוסכת קנס של 35%", "titleEn": "Reg. 34(b)(2) (Form 159a): low-income withdrawal strictly beats the 35% penalty", "descHe": "מוכיח כי כאשר הכנסת משק הבית נמוכה מתקרת שכר המינימום, טופס 159א חוסך את קנס המשיכה המוקדמת.", "descEn": "Proves Form 159a saves 35% penalty whenever household income is below the statutory threshold."},
    {"name": "defaultFundBeatsDormantMaxFee", "file": "IlPension/FeeCompounding.lean", "method": "omega", "titleHe": "איחוד קופה לא פעילה (0.50%) לקרן ברירת מחדל (0.22%) מקטין ישירות את השחיקה", "titleEn": "Consolidating a dormant fund (0.50% max) into a default fund (0.22%) strictly lowers annual drag", "descHe": "מוכיח לכל יתרה מעל 10,000 ₪ כי מעבר מקופה רדומה לקרן נבחרת חוסך דמי ניהול שנתיים.", "descEn": "Proves default pension fund ceiling strictly dominates dormant 0.50% max fee."},
    {"name": "lowerTotalFeesReducesDrag", "file": "IlPension/FeeCompounding.lean", "method": "Nat.add_le_add", "titleHe": "הוזלת דמי ניהול מצבירה, מהפקדה או מהוצאות ישירות מקטינה את העלות הכוללת", "titleEn": "Reducing accumulation, deposit, or direct investment fees reduces total annual fee drag", "descHe": "מוכיח מונוטוניות של מודל העלות המשולב (תקנות דמי ניהול 2012 + תקנות הוצאות ישירות 2008).", "descEn": "Proves monotonicity of combined fee drag across all three fee components."},
    {"name": "maxVsDefaultExample", "file": "IlPension/FeeCompounding.lean", "method": "decide +kernel", "titleHe": "דוגמת קרנל: תקרה מקסימלית (0.5%/6%/0.25%) = 3,300 ₪/שנה מול ברירת מחדל = 1,040 ₪/שנה", "titleEn": "Kernel example: statutory max fees cost NIS 3,300/yr vs default fund NIS 1,040/yr", "descHe": "בדיקת קרנל מדויקת על יתרה של 200,000 ₪ והפקדה של 30,000 ₪/שנה (חיסכון 2,260 ₪/שנה).", "descEn": "Exact kernel check saving NIS 2,260/yr on NIS 200k balance + NIS 30k/yr deposit."},
    {"name": "equityInExemptDominates", "file": "IlPension/AssetLocation.lean", "method": "omega +calc", "titleHe": "מיקום נכסים בישראל (תיק אחד): מניות במעטפה פטורה ואג\"ח בחייב שולטים על הסידור ההפוך", "titleEn": "Israeli Asset Location: equities in exempt wrapper + bonds in taxable strictly dominates", "descHe": "מוכיח אוניברסלית לכל תיק חיובי שבו 5×תשואת מניות > 3×תשואת אג\"ח כי הצבת מניות בקה\"ש/פנסיה מניבה נטו גבוה יותר.", "descEn": "Proves universally for any positive sleeve with 5*rEq > 3*rBond that placing equities in exempt accounts strictly dominates."},
    {"name": "equityInExemptWhenEqBeatsBond", "file": "IlPension/AssetLocation.lean", "method": "corollary", "titleHe": "מסקנת תיק אחד: בכל תשואת מניות גבוהה או שווה לאג\"ח — המניות שייכות לקה\"ש ולפנסיה", "titleEn": "Corollary: whenever equity return >= bond return, equities belong in exempt wrappers", "descHe": "מסקנה ישירה ממיסוי ישראלי (25% ריאלי על מניות מול 15% נומינלי על אג\"ח — הפוך מארה\"ב).", "descEn": "Direct corollary of Israeli tax rates (25% real equity vs 15% nominal bond — opposite of the US)."},
    {"name": "haSolidit300kExample", "file": "IlPension/AssetLocation.lean", "method": "decide +kernel", "titleHe": "דוגמת קרנל (300,000 ₪, 50/50): מיקום נכסים אופטימלי חוסך 2,175 ₪ כבר בשנה הראשונה", "titleEn": "Kernel example (NIS 300k 50/50): optimal Asset Location saves NIS 2,175 in year 1 alone", "descHe": "אימות מדויק של 150K ₪ מניות ב-7% ו-150K ₪ אג\"ח ב-2% — פער שמצטבר לכ-13% לאורך 20 שנה.", "descEn": "Exact check on NIS 150k equity at 7% + NIS 150k bond at 2% before 20-year compounding."},
    {"name": "expenseCutSaves300xCapital", "file": "IlPension/FireBridge.lean", "method": "Nat.add_mul", "titleHe": "כלל ה-300× (FIRE 4%): כל קיצוץ של 1,000 ₪ בהוצאה חודשית חוסך 300,000 ₪ בצבירה", "titleEn": "300x FIRE rule: every NIS 1,000/mo expense cut saves NIS 300,000 in target capital", "descHe": "הוכחה אוניברסלית לכל הוצאה חודשית וקיצוץ במסגרת כלל המשיכה של 4%.", "descEn": "Universal proof of the 300x capital reduction under the 4% safe withdrawal rule."},
    {"name": "baristaIncomeReducesBridgeNeed", "file": "IlPension/FireBridge.lean", "method": "omega +mul", "titleHe": "פרישה חלקית (Barista FIRE): הכנסה חלקית מקטינה ממשית את הון הגשר עד גיל 60", "titleEn": "Partial / Barista FIRE: part-time income strictly lowers the pre-60 liquid bridge", "descHe": "מוכיח כי במודל פרישה דו-שלבי, כל הכנסה אקטיבית חלקית מקטינה ישירות את ההון הנזיל הנדרש עד כניסת הפנסיה.", "descEn": "Proves part-time income strictly lowers required liquid bridge capital until age 60."},
    {"name": "survivorsOffsetReducesPrivateLifeInsurance", "file": "IlPension/FireBridge.lean", "method": "omega", "titleHe": "חפיפת ביטוח ופנסיה (תקנון תקני §33): קיזוז קצבת שארים מונע כפל בביטוח חיים פרטי", "titleEn": "CMA Bylaws §33: accounting for pension survivors cover strictly reduces private life insurance gap", "descHe": "מוכיח כי שקלול קצבת שארים של 60% לכל החיים מקטין ישירות את סכום ביטוח הריסק הפרטי הנדרש.", "descEn": "Proves offsetting 60% spouse survivors pension reduces redundant private term life cover."},
    {"name": "swr400Exceeds300By100x", "file": "IlPension/FireBridge.lean", "method": "omega", "titleHe": "השוואת כלל 3% (400×) מול כלל 4% (300×): פער מדויק של 100 חודשי מחייה", "titleEn": "3% SWR (400x) vs 4% SWR (300x): exact difference of 100 months of expenses", "descHe": "הוכחת הפער המתמטי המדויק בין יעד פרישה שמרני (3%) ליעד קלאסי (4%).", "descEn": "Exact difference between conservative 3% and standard 4% withdrawal targets."},
    {"name": "fireAndInsurance2026Check", "file": "IlPension/FireBridge.lean", "method": "decide +kernel", "titleHe": "אימות קרנל (שכר 15,000 ₪): 11,250 ₪ אכ\"ע, 45,000 ₪ כרית 90 יום ו-2.7M ₪ ערך שארים", "titleEn": "Kernel check (NIS 15k salary): NIS 11,250 disability, NIS 45k 90-day cushion, NIS 2.7M survivors value", "descHe": "אימות מדויק של כלל 300× ושלושת רכיבי הביטוח בתקנון התקני של קרן הפנסיה.", "descEn": "Exact kernel verification of the 300x rule and CMA standard bylaws insurance benefits."},
    {"name": "switchBeatsHoldWhenHorizonLongEnough", "file": "IlPension/AdvancedTax.lean", "method": "omega", "titleHe": "מלכודת מס בהחלפת קרן יקרה: מכירה ותשלום 25% מס עדיפים כשהחיסכון בדמי ניהול עולה על המס", "titleEn": "Fund switch break-even: paying 25% tax today beats holding when cumulative fee savings exceed tax", "descHe": "מוכיח את תנאי האיזון המדויק להחלפת קרן מחקה שהעלתה דמי ניהול.", "descEn": "Proves the exact break-even condition for switching out of an expensive fund."},
    {"name": "switchBreakEvenExample", "file": "IlPension/AdvancedTax.lean", "method": "decide +kernel", "titleHe": "דוגמת קרנל (300K ₪, רווח 60K ₪, חיסכון 0.70%): החלפת קרן משתלמת תוך 8 שנים", "titleEn": "Kernel check (NIS 300k, NIS 60k gain, 0.70% fee cut): switching breaks even in 8 years", "descHe": "אימות מדויק: 15,000 ₪ מס רווחי הון מוחזרים ע\"י 2,100 ₪/שנה חיסכון דמי ניהול (16,800 ₪ ב-8 שנים).", "descEn": "Exact kernel check of 8-year switch break-even."},
    {"name": "exitTaxBoundedByQuarterOfGain", "file": "IlPension/AdvancedTax.lean", "method": "omega", "titleHe": "מס יציאה בניתוק תושבות (§100א): חסם עליון של 25% מהרווח הריאלי (לפני מס יסף)", "titleEn": "Exit tax §100a on residency severance: bounded above by 25% of accumulated real gain", "descHe": "מוכיח את חסם חבות המס הרעיונית בעת ניתוק תושבות מישראל לפי סעיף 100א.", "descEn": "Proves the upper bound on §100a deemed-disposition exit tax."},
    {"name": "sec125dSavesPositiveTax", "file": "IlPension/AdvancedTax.lean", "method": "omega", "titleHe": "סעיף 125ד (ילידי 1948 ומטה): פטור שנתי ממס רווחי הון חוסך מס ודאי בכל רווח ריאלי", "titleEn": "Section 125d (born <= 1948): annual capital gains exemption strictly saves tax", "descHe": "מוכיח חיסכון מס חיובי מוחלט בפוליסות חיסכון ופיקדונות לילידי 1948 ומטה.", "descEn": "Proves strictly positive annual tax savings under §125d."},
    {"name": "frozenCapLosesRealValue", "file": "IlPension/AdvancedTax.lean", "method": "Nat.mul_lt_mul", "titleHe": "שחיקת תקרות קפואות (Bracket Creep): כל אינפלציה חיובית שוחקת ריאלית תקרה מוקפאת", "titleEn": "Frozen statutory caps strictly lose real purchasing power under any positive inflation", "descHe": "הוכחה אוניברסלית לשחיקה הריאלית של תקרות שאינן מוצמדות למדד (כגון תקרת קה\"ש שכיר 18,854 ₪).", "descEn": "Universal proof that non-indexed tax caps erode in real terms."},
    {"name": "bracketCreepAndCrash2026Check", "file": "IlPension/AdvancedTax.lean", "method": "decide +kernel", "titleHe": "אימות קרנל 2026: תקרת קה\"ש (18,854 ₪) נשחקה ל-12,653 ₪ ריאלי; מפולת 50% ב-54% מניות = -270K ₪", "titleEn": "2026 kernel check: frozen Hishtalmut cap eroded to NIS 12,653 real; 50% crash at 54% equity = -27% drawdown", "descHe": "אימות מדויק של שחיקת 49% בתקרת קה\"ש ומבחן לחץ מפולת 50% על תיק של מיליון ₪.", "descEn": "Kernel check of 49% cap erosion and 50% equity crash stress test."},
    {"name": "insuredSalaryBoundedByCap", "file": "IlPension/MandatoryPension.lean", "method": "omega", "titleHe": "השכר המבוטח לפי רצפת החוק אינו עולה על השכר הממוצע במשק", "titleEn": "Insured salary under the statutory floor never exceeds the average wage", "descHe": "לכל שכר ברוטו ולכל פרמטר שכר ממוצע, סעיף 6(ג) חוסם את השכר המבוטח בתקרה.", "descEn": "For every gross salary and average wage parameter, §6(c) caps insured salary."},
    {"name": "fullSection14DominatesFloor", "file": "IlPension/MandatoryPension.lean", "method": "omega", "titleHe": "הסדר סעיף 14 מלא (8.33%) עדיף חלש על רצפת 6% לכל עובד", "titleEn": "Full §14 severance (8.33%) weakly dominates the 6% statutory floor", "descHe": "הוכחה אוניברסלית לכל שכר, ותק וגיל שההפקדה החודשית הכוללת אינה קטנה תחת 8.33%.", "descEn": "Universal proof across all wages, tenures, and ages."},
    {"name": "existingPensionAdvantage", "file": "IlPension/MandatoryPension.lean", "method": "decide +kernel", "titleHe": "עובד עם פנסיה קיימת נהנה מתקופת המתנה קצרה יותר והפקדה רטרואקטיבית", "titleEn": "Existing pension gives shorter waiting period and retroactive coverage", "descHe": "3 חודשים רטרואקטיבית מיום 1 לעומת 6 חודשים ללא רטרואקטיביות (סעיף 6(ה) ו-(ו)).", "descEn": "3 months retroactive from day 1 vs. 6 months non-retroactive."},
    {"name": "section45aCreditUpperBound", "file": "IlPension/TaxBenefits.lean", "method": "omega", "titleHe": "חסם עליון מתמטי לזיכוי מס לפי סעיף 45א", "titleEn": "Strict upper bound on §45a monthly pension tax credit", "descHe": "זיכוי המס החודשי לעולם אינו עולה על 35% מתוך 7% מתקרת ההכנסה המזכה.", "descEn": "Monthly tax credit never exceeds 35% of 7% of the qualifying income cap."},
    {"name": "zeroImputedSavingsWithinCap", "file": "IlPension/TaxBenefits.lean", "method": "omega", "titleHe": "אפס זקיפת הכנסה לפי סעיף 3(ה3) בתוך תקרת 2.5× השכר הממוצע", "titleEn": "Zero §3(h3) imputed income within 7.5% of 2.5x average wage", "descHe": "מוכיח כי כל הפקדת תגמולי מעסיק עד התקרה פטורה לחלוטין מזקיפת הכנסה חודשית.", "descEn": "Proves employer savings deposits within the statutory ceiling incur zero imputed income."},
    {"name": "allReformsNoLoss", "file": "IlPension/PensionClaims.lean", "method": "noLoss + decide", "titleHe": "אף אחת משלוש הצעות הרפורמה אינה מקטינה הפקדה לאף עובד", "titleEn": "None of the three pension reform proposals reduces any worker's deposit", "descHe": "מוכח לכל עובד אפשרי באמצעות משפט השליטה הכללי Covers.", "descEn": "Proved universally for all possible workers via the general noLoss theorem."},
    {"name": "capAndSec14Incomparable", "file": "IlPension/PensionClaims.lean", "method": "decide +kernel", "titleHe": "דוגמה נגדית: העלאת תקרת השכר והשלמת 8.33% פיצויים אינן שקולות", "titleEn": "Counterexample: wage cap raise and 8.33% severance are incomparable", "descHe": "לבעל שכר 22,000 ₪ העלאת התקרה מניבה יותר; לבעל שכר 10,000 ₪ השלמת הפיצויים מניבה יותר.", "descEn": "For NIS 22,000 earners, raising the cap pays more; for NIS 10,000 earners, 8.33% severance pays more."},
    {"name": "dayOneHelpsNewHire", "file": "IlPension/PensionClaims.lean", "method": "decide +kernel", "titleHe": "דוגמה נגדית: רק ביטול תקופת ההמתנה מסייע לעובד חדש בחודש השני", "titleEn": "Counterexample: only Day-1 enrollment helps a new hire in month 2", "descHe": "העלאת תקרה והשלמת 8.33% משאירות הפקדה של 0 ₪ בחודש השני; ביטול ההמתנה מניב 1,850 ₪.", "descEn": "Cap raise and 8.33% severance yield NIS 0 in month 2; Day-1 enrollment yields NIS 1,850."},
    {"name": "severanceClawbackExceedsNominal", "file": "IlPension/RetirementOpt.lean", "method": "omega", "titleHe": "מלכודת ה-1.35× בטופס 161ד (§9א): משיכת פיצויים פטורים שורפת יותר פטור משוויים", "titleEn": "Form 161d 1.35x clawback trap: exempt severance burns more basket than its nominal value", "descHe": "מוכיח שלכל סכום פיצויים פטור חיובי, הפגיעה בסל הפטור (1.35×) גדולה ממשית מהסכום שנמשך.", "descEn": "Proves the 1.35x basket reduction strictly exceeds the exempt severance withdrawn."},
    {"name": "spreadingSavesWhenPostRateLower", "file": "IlPension/RetirementOpt.lean", "method": "omega", "titleHe": "פריסת מס על פיצויים (§8(ג)) חוסכת מס בכל ירידה במדרגת המס בפרישה", "titleEn": "§8(c) severance tax spreading strictly saves tax when post-retirement rate is lower", "descHe": "מוכיח חיסכון מס חיובי מוחלט כאשר מדרגת המס בשנות הפרישה נמוכה מהמדרגה הנוכחית.", "descEn": "Proves strictly positive tax savings whenever post-retirement tax rate is lower."},
    {"name": "amendment190BeatsRealTaxWhenLowInflation", "file": "IlPension/RetirementOpt.lean", "method": "omega", "titleHe": "נקודת האיזון של תיקון 190: 15% נומינלי עדיף על 25% ריאלי כשהאינפלציה מתחת ל-40% מהתשואה", "titleEn": "Amendment 190 break-even: 15% nominal beats 25% real when inflation is below 40% of gain", "descHe": "מוכיח את התנאי המדויק 3×nominalGain < 5×realGain שבגינו תיקון 190 זול ממס רווחי הון רגיל.", "descEn": "Proves 3*nominalGain < 5*realGain makes Amendment 190 strictly cheaper than 25% real tax."},
    {"name": "lowerFeeReducesDrag", "file": "IlPension/Mislaka.lean", "method": "Nat.mul_le_mul_left", "titleHe": "הוזלת דמי ניהול מצבירה בקופה מהמסלקה מקטינה ישירות את השחיקה השנתית", "titleEn": "Lowering accumulation fee on any Mislaka holding reduces annual fee drag", "descHe": "מוכיח לכל קופה מהמסלקה כי הפחתת שיעור דמי הניהול מצבירה מקטינה את עלות דמי הניהול השנתית.", "descEn": "Proves reducing accumulation fee never increases annual fee cost."},
    {"name": "sampleExcessFeeCheck", "file": "IlPension/Mislaka.lean", "method": "decide +kernel", "titleHe": "אימות חישוב עודף דמי ניהול (0.50% מול 0.22% על מיליון ₪ = 2,800 ₪ בשנה)", "titleEn": "Verified excess fee check (0.50% vs 0.22% on NIS 1M = NIS 2,800/yr)", "descHe": "בדיקת קרנל מדויקת של נוסחת חישוב עודף דמי הניהול השנתיים מעל תקרת קרן ברירת מחדל.", "descEn": "Kernel-checked calculation of annual excess management fee above the selected-funds fee cap."},
    {"name": "coupleDoubles161dBasket", "file": "IlPension/CouplesOpt.lean", "method": "omega", "titleHe": "לזוג נשוי סל פטור כפול ב-161ד (1,935,036 ₪ ב-2025, לכל בן זוג בנפרד)", "titleEn": "Married couples have double the §9a Form 161d exemption basket", "descHe": "מוכיח כי תקרת הפטור בסעיף 9א אישית לכל בן זוג ומכפילה את סל הפטור המשפחתי.", "descEn": "Proves that the §9a exemption basket applies individually to each spouse."},
    {"name": "coupleDoublesGmlCap", "file": "IlPension/CouplesOpt.lean", "method": "omega", "titleHe": "פיצול קופת גמל להשקעה בין בני זוג מכפיל את התקרה השנתית ל-163,422 ₪", "titleEn": "Splitting Investment Provident Fund across both spouses doubles annual cap to NIS 163,422", "descHe": "מוכיח שלכל אופק הפקדה חיובי, ניצול שתי תקרות אישיות מגדיל ממשית את המקלט הפטור ממס.", "descEn": "Proves using both spouses' annual caps strictly increases tax-free shelter capacity."},
    {"name": "splittingToLowerTaxSpouseSaves", "file": "IlPension/CouplesOpt.lean", "method": "omega", "titleHe": "ניתוב הכנסה חייבת לבן הזוג במדרגת המס הנמוכה יותר חוסך מס מובטח", "titleEn": "Routing taxable income to the lower-bracket spouse guarantees tax savings", "descHe": "מוכיח חיסכון מס חיובי מוחלט בכל פער מדרגות מס בין בני הזוג בפרישה.", "descEn": "Proves strictly positive household tax savings whenever brackets differ."},
    {"name": "drawTaxableBeforeHishtalmutDominates", "file": "IlPension/DrawdownOrder.lean", "method": "omega", "titleHe": "סדר משיכת נכסים: משיכת תיק חייב במס לפני קרן השתלמות (§9(16א)) תמיד עדיפה", "titleEn": "Drawdown order: withdrawing taxable assets before Keren Hishtalmut strictly dominates", "descHe": "מוכיח לכל סכום משיכה ותשואה כי השארת קרן ההשתלמות הפטורה ממס לצבירה אחרונה מגדילה את ההון הנותר.", "descEn": "Proves keeping tax-exempt Keren Hishtalmut compounding last strictly increases ending net wealth."},
    {"name": "hishtalmutDrawdownExample", "file": "IlPension/DrawdownOrder.lean", "method": "decide +kernel", "titleHe": "דוגמה מאומתת: משיכת 300,000 ₪ מהתיק החייב במקום מהשתלמות חוסכת 4,500 ₪ בשנה הראשונה", "titleEn": "Verified example: drawing NIS 300k from taxable before Hishtalmut saves NIS 4,500 in year 1", "descHe": "בדיקת קרנל מדויקת של הפער W × (rExempt - rTaxable) בשנה אחת בלבד.", "descEn": "Kernel-checked single-year advantage before multi-year compounding."},
    {"name": "companyPensionBeatsDividend", "file": "IlPension/OwnerOpt.lean", "method": "omega", "titleHe": "בעל שליטה: הפקדה מוכרת מהחברה לפנסיה עדיפה על דיבידנד בכל מדרגת פרישה מתחת ל-46.1%", "titleEn": "Controlling shareholder: deductible company pension beats dividend below 46.1% retirement tax", "descHe": "מוכיח כי מס חברות 23% ודיבידנד 30% משאירים 53.9% נטו בלבד, ולכן הפקדה מוכרת עדיפה מתמטית.", "descEn": "Proves 23% corporate plus 30% dividend tax leaves 53.9% net, so deductible company pension wins."},
    {"name": "ownerPensionVsDividendExample", "file": "IlPension/OwnerOpt.lean", "method": "decide +kernel", "titleHe": "דוגמת בעל שליטה: 50,000 ₪ רווח חברה מניבים 40,000 ₪ בפנסיה מול 26,950 ₪ בדיבידנד", "titleEn": "Owner example: NIS 50k company profit yields NIS 40k via pension vs NIS 26,950 via dividend", "descHe": "אימות קרנל מדויק לחיסכון של 13,050 ₪ על כל 50,000 ₪ רווח חברה.", "descEn": "Kernel-checked exact net comparison saving NIS 13,050 per NIS 50,000 profit."},
    {"name": "scheduleMonotone2025to2028", "file": "IlPension/Form161dSchedule.lean", "method": "decide +kernel", "titleHe": "מתווה סעיף 9א עולה ממש בכל שנה: 57% (2025) ל-57.5% (2026), 62.5% (2027) ו-67% (2028)", "titleEn": "§9a statutory exemption rises strictly each year from 57% (2025) to 67% (2028)", "descHe": "מוכיח את העלייה ההדרגתית של אחוז הפטור על הקצבה המזכה עד 2028.", "descEn": "Verifies the strict year-by-year statutory ramp-up through 2028."},
    {"name": "futureTrancheFrom2026Exact", "file": "IlPension/Form161dSchedule.lean", "method": "decide +kernel", "titleHe": "שווי הפעימות העתידיות מ-2026 עד 2028 בטופס 161ד: תוספת של 161,253 ₪ לאדם", "titleEn": "Exact future §9a tranches from 2026 to 2028: +NIS 161,253 per person", "descHe": "אימות קרנל מדויק של תוספת סל הפטור בין 2026 (57.5%) ל-2028 (67%) שניתן לשריין לקצבה או להיוון.", "descEn": "Kernel-checked exact additional exemption basket unlocked between 2026 and 2028."},
    {"name": "pre2008ExemptAt60", "file": "IlPension/EdgeReleases.lean", "method": "simp", "titleHe": "כספים הוניים לפני 2008 (תיקון 3): פטור מלא (0%) מגיל 60 וללא פגיעה בסל 161ד", "titleEn": "Pre-2008 lump-sum funds: 0% tax at age 60+ with zero Form 161d clawback", "descHe": "מוכיח שמשיכת תגמולים שהופקדו לפני 1.1.2008 בגיל 60+ פטורה ממס ואינה מקטינה את סל הפטור.", "descEn": "Proves pre-2008 deposits withdrawn at 60+ incur 0% tax and 0 clawback."},
    {"name": "lowerFactorGivesHigherPension", "file": "IlPension/EdgeReleases.lean", "method": "Nat.div_le_div_left", "titleHe": "ביטוח מנהלים עם מקדם מובטח: מקדם נמוך יותר (155 מול 200) מניב קצבה גבוהה יותר", "titleEn": "Guaranteed conversion factor: lower factor (155 vs 200) yields higher monthly pension", "descHe": "מוכיח מתמטית את יתרון המקדם המובטח (6,451 ₪ מול 5,000 ₪ על מיליון ₪) לפני החלטת ניוד.", "descEn": "Proves the lifetime monthly pension advantage of a lower guaranteed factor."},
    {"name": "sec9_5UnlocksFullCommutation", "file": "IlPension/EdgeReleases.lean", "method": "rfl", "titleHe": "שילוב פטור נכות §9(5) עם 161ד משחרר 100% מסל הפטור להיוון חד-פעמי פטור ממס", "titleEn": "§9(5) disability exemption unlocks 100% of the Form 161d basket for commutation", "descHe": "מאחר שהקצבה החודשית פטורה תחת §9(5), ניתן להפנות את כל סל הפטור למשיכה הונית פטורה.", "descEn": "Since monthly pension is exempt under §9(5), 100% of the basket can be commuted tax-free."},
    {"name": "bestSpreadNeverWorse", "file": "IlPension/EdgeReleases.lean", "method": "omega", "titleHe": "פריסת פיצויים §8(ג): השוואת פריסה אחורה, קדימה וללא פריסה בוחרת תמיד את המס המינימלי", "titleEn": "§8(c) severance spreading: choosing min(current, forward, backward) guarantees minimal tax", "descHe": "מוכיח שהשוואת פריסה אחורה (6 שנים) מול פריסה קדימה (6 שנים) משיגה תמיד את שיעור המס הנמוך ביותר.", "descEn": "Proves comparing backward vs forward spreading always achieves the lowest effective tax rate."},
]

STYLE_CSS = """\
:root {
  --bg: #F6F5F1;
  --surface: #FFFFFF;
  --surface-tint: #F3F2ED;
  --ink: #121826;
  --muted: #3E4757;
  --accent: #1E46B4;
  --accent-hover: #142F7A;
  --accent-soft: #EEF1F8;
  --ok: #157347;
  --ok-soft: #E8F5EE;
  --warn: #92400E;
  --warn-soft: #FEF3C7;
  --border: #E3E1DA;
  --border-input: #C9C6BC;
  --divider: #ECEAE3;
  --radius: 14px;
  --radius-sm: 10px;
  --text-h2: 1.45rem;
  --text-body: 1.02rem;
  --text-sm: 0.9rem;
  --font-serif: "Frank Ruhl Libre", "David", Georgia, serif;
  --font-sans: "Assistant", "Segoe UI", Arial, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, monospace;
  --ease: cubic-bezier(0.22, 1, 0.36, 1);
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; overflow-x: clip; }
body {
  margin: 0;
  overflow-x: clip;
  font-family: var(--font-sans);
  background: var(--bg);
  color: var(--ink);
  font-size: var(--text-body);
  line-height: 1.6;
  font-variant-numeric: tabular-nums;
  -webkit-font-smoothing: antialiased;
}
:focus-visible {
  outline: 3px solid var(--accent);
  outline-offset: 2px;
}
:target, [id] { scroll-margin-top: 84px; }
.skip-link {
  position: absolute;
  inset-inline-start: 12px;
  top: -60px;
  background: var(--ink);
  color: #FFFFFF;
  padding: 10px 16px;
  border-radius: 8px;
  font-weight: 700;
  z-index: 100;
}
.skip-link:focus, .skip-link:hover { top: 12px; text-decoration: none; color: #FFFFFF; }
button, a, input, select, summary { touch-action: manipulation; }
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  *, *::before, *::after { transition-duration: 0.01ms !important; animation-duration: 0.01ms !important; }
}
::selection {
  background: var(--accent-soft);
  color: var(--ink);
}
input, textarea, select { caret-color: var(--accent); }
a { color: var(--accent); text-decoration: none; text-underline-offset: 3px; }
a:hover { color: var(--accent-hover); text-decoration: underline; }
.wrap { max-width: 1120px; margin: 0 auto; padding: 0 28px; }

/* Header: verified legal document masthead */
header.top {
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  position: sticky;
  top: 0;
  z-index: 30;
}
.bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  min-height: 72px;
  min-width: 0;
}
.brand {
  font-weight: 700;
  font-size: 1.125rem;
  color: var(--ink);
  display: inline-flex;
  align-items: center;
  gap: 12px;
  white-space: nowrap;
}
.brand:hover { text-decoration: none; color: var(--ink); }
.brand-mark {
  width: 34px;
  height: 34px;
  border-radius: 8px;
  background: var(--ink);
  color: #FFFFFF;
  display: inline-grid;
  place-items: center;
  font-family: var(--font-serif);
  font-weight: 700;
  font-size: 1.15rem;
}
nav { display: flex; gap: 4px; align-items: center; overflow-x: auto; min-width: 0; max-width: 100%; }
nav a {
  padding: 10px 14px;
  border-radius: 8px;
  color: #4A5364;
  font-weight: 600;
  font-size: 0.96rem;
  white-space: nowrap;
  transition: background-color 140ms var(--ease), color 140ms var(--ease);
}
nav a:hover {
  background: var(--surface-tint);
  color: var(--ink);
  text-decoration: none;
}
nav a[aria-current="page"] {
  background: var(--accent-soft);
  color: var(--ink);
  font-weight: 700;
}
.lang-btn {
  border: 1px solid #D3D0C6;
  background: var(--surface);
  color: var(--ink);
  min-height: 44px;
  padding: 0 16px;
  border-radius: 8px;
  cursor: pointer;
  font-family: inherit;
  font-size: 0.94rem;
  font-weight: 600;
  white-space: nowrap;
  transition: background-color 140ms var(--ease), border-color 140ms var(--ease);
}
.lang-btn:hover { background: var(--surface-tint); border-color: var(--accent); }

/* Inner page warm paper header band */
.page-hero {
  background: var(--bg);
  color: var(--ink);
  border-bottom: 1px solid var(--border);
  margin: -40px calc(50% - 50vw) 36px;
  padding: 52px 0 36px;
}
.page-hero-inner {
  max-width: 1120px;
  margin: 0 auto;
  padding: 0 28px;
}
.page-hero h1 {
  font-family: var(--font-serif);
  color: var(--ink);
  font-size: clamp(2rem, 3.8vw, 2.75rem);
  font-weight: 700;
  line-height: 1.18;
  text-wrap: balance;
  margin: 0 0 12px;
}
.page-hero p {
  color: var(--muted);
  margin: 0;
  max-width: 68ch;
  font-size: 1.06rem;
}
.page-hero a { color: var(--accent); }

/* Main typography */
/* main.wrap, not main: .wrap sets `padding` and would reset these to 0. */
main.wrap { padding-top: 40px; padding-bottom: 72px; }
h1 {
  font-family: var(--font-serif);
  font-size: clamp(2.1rem, 4.4vw, 3.1rem);
  font-weight: 700;
  line-height: 1.15;
  margin: 0 0 14px;
  color: var(--ink);
}
h2 {
  font-family: var(--font-serif);
  font-size: var(--text-h2);
  font-weight: 700;
  line-height: 1.25;
  margin: 0 0 12px;
  color: var(--ink);
}
h3 {
  font-family: var(--font-sans);
  font-size: 1.06rem;
  font-weight: 700;
  margin: 0 0 6px;
  color: var(--ink);
}
p { margin: 0 0 14px; max-width: 66ch; }
.muted { color: var(--muted); }
.small { font-size: var(--text-sm); color: var(--muted); }
.section-title { margin: 40px 0 16px; }
code, pre { font-family: var(--font-mono); }

/* Landing Hero: 2-column aligned editorial fintech stage */
.hero-band {
  background: var(--bg);
  color: var(--ink);
  border-bottom: 1px solid var(--border);
  margin: -40px calc(50% - 50vw) 48px;
  padding: 52px 0 56px;
}
.hero-inner {
  max-width: 1120px;
  margin: 0 auto;
  padding: 0 28px;
  display: grid;
  grid-template-columns: minmax(0, 1.12fr) minmax(0, 0.88fr);
  gap: 44px;
  align-items: center;
  text-align: start;
}
.hero-copy { min-width: 0; }
.hero-band h1 {
  font-family: var(--font-serif);
  color: var(--ink);
  max-width: 18ch;
  margin: 0 0 16px;
  font-size: clamp(2.25rem, 4.2vw, 3.35rem);
  line-height: 1.1;
}
.hero-band .hero-sub {
  color: var(--muted);
  max-width: 48ch;
  margin: 0 0 26px;
  font-size: 1.12rem;
  line-height: 1.55;
}
.hero-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  align-items: center;
  margin-bottom: 26px;
}
.hero-metrics {
  display: flex;
  gap: 28px;
  flex-wrap: wrap;
  padding-top: 20px;
  border-top: 1px solid var(--border);
}
.hero-metric-val {
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--ink);
  line-height: 1.2;
}
.hero-metric-lbl {
  font-size: 0.86rem;
  color: var(--muted);
}
.teaser-box {
  width: 100%;
  margin: 0;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 26px 28px;
  text-align: start;
}
.teaser-title {
  font-family: var(--font-serif);
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--ink);
  margin: 0 0 14px;
}
.teaser-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 12px;
  margin-bottom: 12px;
  color: var(--muted);
  font-size: 0.95rem;
  font-weight: 600;
}
.teaser-val {
  font-family: var(--font-sans);
  font-variant-numeric: tabular-nums;
  font-size: 1.45rem;
  font-weight: 700;
  color: var(--accent);
  white-space: nowrap;
}
.teaser-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
  margin-top: 20px;
  padding-top: 18px;
  border-top: 1px solid var(--divider);
}
.teaser-stat { padding: 0; }
.teaser-num {
  font-family: var(--font-sans);
  font-variant-numeric: tabular-nums;
  font-size: 1.65rem;
  font-weight: 700;
  line-height: 1.15;
}
.teaser-num.amber { color: var(--warn); }
.teaser-num.emerald { color: var(--ok); }
.teaser-lbl { font-size: 0.88rem; color: var(--muted); margin-top: 4px; line-height: 1.4; }
.btn.btn-emerald {
  background: var(--accent);
  border-color: var(--accent);
  color: #FFFFFF;
  font-weight: 700;
  min-height: 48px;
  padding: 12px 26px;
  font-size: 1.02rem;
}
.btn.btn-emerald:hover { background: var(--accent-hover); border-color: var(--accent-hover); color: #FFFFFF; }
@media (max-width: 900px) {
  .hero-inner { grid-template-columns: 1fr; gap: 28px; }
}

/* Buttons */
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  background: var(--accent);
  color: #FFFFFF;
  border: 1px solid var(--accent);
  min-height: 46px;
  padding: 10px 22px;
  border-radius: var(--radius-sm);
  font-family: inherit;
  font-weight: 700;
  cursor: pointer;
  font-size: 1rem;
  transition: background-color 140ms var(--ease);
}
.btn:hover { background: var(--accent-hover); text-decoration: none; color: #FFFFFF; }
.btn.secondary {
  background: var(--surface);
  color: var(--ink);
  border: 1px solid var(--border-input);
}
.btn.secondary:hover { background: var(--surface-tint); border-color: var(--accent); color: var(--ink); }
.btn.sm { min-height: 40px; padding: 6px 14px; font-size: var(--text-sm); }

/* Connected Segmented Controls */
.seg-group {
  display: inline-flex;
  flex-wrap: wrap;
  background: var(--surface-tint);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 3px;
  gap: 3px;
}
.seg-btn {
  border: 1px solid transparent;
  background: transparent;
  color: var(--muted);
  min-height: 40px;
  padding: 7px 14px;
  border-radius: 7px;
  font-family: inherit;
  font-size: var(--text-sm);
  font-weight: 600;
  cursor: pointer;
  transition: background-color 140ms var(--ease), color 140ms var(--ease);
}
.seg-btn:hover { color: var(--ink); }
.seg-btn.active {
  background: var(--surface);
  color: var(--accent);
  border-color: var(--border);
}

/* Interactive toggle switches */
.toggle-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 8px;
}
.toggle-item {
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 46px;
  padding: 10px 14px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  cursor: pointer;
  font-size: var(--text-sm);
  font-weight: 600;
  transition: border-color 140ms var(--ease), background-color 140ms var(--ease);
}
.toggle-item:hover { border-color: var(--accent); }
.toggle-item.active { border-color: var(--accent); background: var(--accent-soft); color: var(--ink); }
.toggle-item input { accent-color: var(--accent); width: 18px; height: 18px; margin: 0; }

/* Surfaces & Layout */
.surface {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 28px;
}
.grid { display: grid; gap: 20px; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); }
.split-3 { display: grid; gap: 28px; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); }
.divider-list > * {
  padding: 20px 0;
  border-bottom: 1px solid var(--divider);
}
.divider-list > *:last-child { border-bottom: none; }

/* Wizard rows */
.wiz-row {
  padding: 18px 0;
  border-bottom: 1px solid var(--divider);
}
.wiz-row:first-child { padding-top: 0; }
.wiz-row:last-child { border-bottom: none; padding-bottom: 0; }
.wiz-label {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  margin-bottom: 10px;
  font-weight: 700;
}
.age-readout {
  font-family: var(--font-mono);
  font-size: var(--text-h2);
  font-weight: 600;
  color: var(--accent);
}

/* KPI Strip inside Optimizer Results */
.kpi-strip {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1px;
  background: var(--border);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
  margin-bottom: 32px;
}
.kpi-cell {
  background: var(--surface);
  padding: 22px;
}
.kpi-num {
  font-family: var(--font-sans);
  font-variant-numeric: tabular-nums;
  font-size: 1.75rem;
  font-weight: 700;
  line-height: 1.15;
  color: var(--ink);
}
.kpi-num.positive { color: var(--ok); }
.kpi-label { font-size: var(--text-sm); color: var(--muted); margin-top: 6px; }

/* Action Plan Rows (white sheet with hairline dividers) */
#opt-plan {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 0 24px;
}
.action-item {
  background: transparent;
  border: none;
  border-bottom: 1px solid var(--divider);
  border-radius: 0;
  padding: 20px 0;
  margin: 0;
}
.action-item:last-child { border-bottom: none; }
.action-item.done { opacity: 0.6; }
.action-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 14px;
  flex-wrap: wrap;
}
.action-check-wrap {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  flex: 1 1 0%;
  min-width: 0;
  max-width: 100%;
}
.action-check-wrap > div { min-width: 0; flex: 1; }
.action-check-wrap input[type="checkbox"] {
  width: 20px;
  height: 20px;
  margin-top: 3px;
  flex-shrink: 0;
  accent-color: var(--accent);
  cursor: pointer;
}
.action-impact {
  font-family: var(--font-sans);
  font-variant-numeric: tabular-nums;
  font-weight: 700;
  color: var(--ok);
  font-size: 1.12rem;
  white-space: nowrap;
  flex-shrink: 0;
}
.action-impact.warn { color: var(--warn); }
.action-meta {
  font-size: var(--text-sm);
  color: var(--muted);
  margin: 4px 0 8px;
  overflow-wrap: anywhere;
  word-break: break-word;
}
.exec-box {
  margin-top: 12px;
  padding-inline-start: 32px;
}
.exec-box summary {
  cursor: pointer;
  font-weight: 700;
  font-size: var(--text-sm);
  color: var(--accent);
  list-style: none;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 36px;
}
.exec-box summary::after { content: "▾"; font-size: 0.85em; }
.exec-box[open] summary::after { content: "▴"; }
.exec-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 12px;
  margin: 12px 0;
  font-size: var(--text-sm);
}
.letter-box {
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 14px 16px;
  font-size: var(--text-sm);
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  margin: 10px 0;
  color: var(--ink);
}

/* Forms & Tables */
.form-grid {
  display: grid;
  gap: 16px;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
}
label.field {
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: var(--text-sm);
  font-weight: 600;
}
label.field input[type="number"], label.field select, .search-box input {
  min-height: 48px;
  padding: 0 12px;
  border: 1px solid var(--border-input);
  border-radius: var(--radius-sm);
  font-family: inherit;
  font-size: 1.05rem;
  background: var(--surface);
  color: var(--ink);
}
.search-box { display: flex; gap: 12px; width: 100%; margin: 0 0 24px; flex-wrap: wrap; }
.search-box input { flex: 1 1 320px; }
.search-box select {
  min-height: 48px;
  padding: 0 14px;
  border: 1px solid var(--border-input);
  border-radius: var(--radius-sm);
  font-family: inherit;
  font-size: 0.98rem;
  background: var(--surface);
  color: var(--ink);
}
.law-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
}
.law-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 22px 24px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.law-card-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.law-badge {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 6px;
  background: var(--accent-soft);
  color: var(--accent);
  font-size: 0.82rem;
  font-weight: 700;
}
.law-sections {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: auto;
  padding-top: 8px;
  border-top: 1px solid var(--divider);
}
.sec-chip {
  font-size: 0.82rem;
  color: var(--muted);
  background: var(--surface-tint);
  border: 1px solid var(--border);
  border-radius: 5px;
  padding: 2px 8px;
  direction: ltr;
}
@media (max-width: 780px) {
  .law-grid { grid-template-columns: 1fr; }
}
table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
}
th, td {
  padding: 14px 18px;
  border-bottom: 1px solid var(--divider);
  text-align: start;
  font-size: 0.96rem;
}
tbody tr:last-child td, tbody tr:last-child th { border-bottom: none; }
th { background: var(--surface-tint); font-weight: 700; font-size: var(--text-sm); color: var(--muted); }
.num { font-family: var(--font-sans); font-variant-numeric: tabular-nums; font-weight: 700; text-align: start; white-space: nowrap; }
.delta-pos { color: var(--ok); }
.status-ok { color: var(--ok); font-weight: 700; }
.status-warn { color: var(--warn); font-weight: 700; }

/* Drawers */
details.drawer {
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--surface);
  margin-bottom: 14px;
}
details.drawer > summary {
  list-style: none;
  cursor: pointer;
  min-height: 54px;
  padding: 16px 22px;
  font-weight: 700;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}
details.drawer > summary::after {
  content: "▾";
  color: var(--muted);
  font-size: 0.9rem;
  flex-shrink: 0;
}
details.drawer[open] > summary {
  border-bottom: 1px solid var(--divider);
  color: var(--accent);
}
details.drawer[open] > summary::after { content: "▴"; color: var(--accent); }
.drawer-body { padding: 20px 22px; }

/* SEO/GEO Blog, Flowcharts & Share Bar */
.tldr-box {
  background: var(--accent-soft);
  border: 1px solid #D3DCF0;
  border-radius: var(--radius);
  padding: 22px 24px;
  margin: 20px 0 32px;
}
.flowchart {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 18px;
  align-items: stretch;
  margin: 18px 0 32px;
}
.flow-step {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 20px;
}
.flow-num {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: var(--accent-soft);
  color: var(--accent);
  font-family: var(--font-sans);
  font-variant-numeric: tabular-nums;
  font-size: 0.9rem;
  font-weight: 700;
  margin-bottom: 10px;
}
.flow-arrow { display: none; }
@media (max-width: 780px) {
  .flowchart { grid-template-columns: 1fr; gap: 14px; }
}
.blog-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 24px;
}
.blog-card {
  display: flex;
  flex-direction: column;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
}
.blog-thumb-link img {
  display: block;
  width: 100%;
  height: auto;
  aspect-ratio: 16 / 9;
  object-fit: cover;
  border-bottom: 1px solid var(--border);
}
.blog-card-body {
  padding: 18px 20px 20px;
  min-width: 0;
  display: flex;
  flex-direction: column;
  flex: 1;
}
@media (max-width: 860px) {
  .blog-grid { grid-template-columns: 1fr; }
}
.article-hero {
  display: block;
  width: 100%;
  height: auto;
  aspect-ratio: 16 / 9;
  object-fit: cover;
  border-radius: var(--radius);
  border: 1px solid var(--border);
  margin: 16px 0 22px;
}
.share-bar {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  align-items: center;
  margin: 24px 0;
}
.cluster-links {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 8px 16px;
  font-size: var(--text-sm);
  font-weight: 600;
}
.cluster-links a {
  padding: 8px 0;
  border-bottom: 1px solid var(--divider);
}
.cluster-links a:hover { color: var(--accent-hover); }

footer {
  background: var(--surface);
  border-top: 1px solid var(--border);
  padding: 32px 0;
  color: var(--muted);
  font-size: var(--text-sm);
}
footer a { color: var(--accent); }
.footer-row {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
  align-items: center;
}
.footer-links { display: flex; gap: 16px; flex-wrap: wrap; }

@media (max-width: 640px) {
  .wrap { padding: 0 16px; }
  .bar { flex-wrap: wrap; padding: 10px 16px; gap: 8px; }
  .bar nav { order: 3; width: 100%; min-width: 0; max-width: 100%; border-top: 1px solid var(--border); padding-top: 8px; justify-content: flex-start; }
  main.wrap { padding-top: 24px; padding-bottom: 48px; }
  .surface { padding: 18px; }
  #opt-plan, .blog-grid { padding: 0 16px; }
  .hero-band, .page-hero { margin: -24px calc(50% - 50vw) 28px; padding: 28px 0 30px; }
  .hero-inner, .page-hero-inner { padding: 0 16px; }
  .teaser-box { padding: 18px; }
  .teaser-grid { grid-template-columns: 1fr; gap: 12px; }
  .kpi-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .kpi-cell { padding: 14px; }
  .kpi-num { font-size: 1.35rem; }
  .action-item { padding: 16px 0; }
  .action-head { flex-direction: column; align-items: stretch; gap: 8px; }
  .action-impact { padding-inline-start: 32px; }
  .exec-box { padding-inline-start: 0; }
  .blog-card { grid-template-columns: 1fr; gap: 12px; }
  th, td { padding: 10px 12px; }
}
/* Share + embed. Cloudflare Web Analytics drops query strings, so each share
   channel is a real path under /r/<channel>.html and each embedding host is
   recorded as /e/<host> (hostname only). */
[hidden] { display: none !important; }
.virality {
  margin-top: 18px;
  max-width: 100%;
  min-width: 0;
}
.virality-label { font-weight: 700; flex: 1 1 100%; }
.page-hero .virality-label { color: var(--ink); }
.share-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  max-width: 100%;
}
.share-actions .btn {
  max-width: 100%;
  white-space: normal;
  text-align: center;
}
a.share-wa, button.share-wa {
  background: var(--accent);
  border-color: var(--accent);
  color: #ffffff;
  font-weight: 700;
}
a.share-wa:hover, button.share-wa:hover { background: var(--accent-hover); color: #ffffff; text-decoration: none; }
.page-hero a.btn { text-decoration: none; }
.page-hero a.btn.share-wa { color: #ffffff; }
.page-hero a.btn.secondary { color: var(--ink); }
.page-hero a.btn.btn-emerald,
.page-hero button.btn.btn-emerald { color: #ffffff; }
.btn.embed-cta { padding: 10px 16px; }
.embed-panel {
  background: var(--surface-tint);
  color: var(--ink);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 14px;
  margin-top: 12px;
  max-width: 100%;
  min-width: 0;
}
.page-hero .embed-panel p { color: var(--muted); max-width: none; }
.embed-code {
  max-width: 100%;
  min-width: 0;
  overflow-x: auto;
  word-break: break-word;
}
.embed-fallback-credit { display: none; }
html.is-embed .embed-fallback-credit {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 12px;
  align-items: baseline;
  justify-content: space-between;
  background: #071324;
  color: #e2e8f0;
  border-radius: 10px;
  padding: 10px 12px;
  margin-bottom: 12px;
  font-size: var(--text-sm);
}
html.is-embed .embed-fallback-credit a { color: #34d399; font-weight: 700; }
html.is-embed header.site-nav { display: none; }
html.is-embed .embed-drawer { display: none; }
html.is-embed .page-hero {
  margin: 0 0 20px;
  padding: 8px 0 16px;
  background: transparent;
  color: var(--ink);
}
html.is-embed .page-hero-inner { padding: 0; }
html.is-embed .page-hero h1 { color: var(--ink); font-size: clamp(1.45rem, 4vw, 2rem); }
html.is-embed .page-hero p { color: var(--muted); }
html.is-embed .page-hero .virality-label { color: var(--ink); }
html.is-embed main.wrap { padding-top: 16px; }
header.embed-top .bar { flex-wrap: wrap; }
header.embed-top .embed-note {
  color: var(--muted);
  font-size: 0.8125rem;
  line-height: 1.35;
  flex: 1 1 200px;
  min-width: 0;
  overflow-wrap: anywhere;
}
@media (max-width: 640px) {
  header.embed-top .embed-note { order: 3; flex-basis: 100%; }
}
.not-found-panel { display: none; padding: 48px 0 24px; }
html.is-not-found .not-found-panel { display: block; }
html.is-not-found .embed-app,
html.is-not-found header.top,
html.is-not-found footer { display: none !important; }

@media (prefers-reduced-motion: reduce) {
  * { transition: none !important; scroll-behavior: auto !important; }
}
@media print {
  header.top, #quick-wizard, details.drawer, .no-print, footer { display: none !important; }
  body { background: #fff; }
  .action-item { break-inside: avoid; border: 1px solid #999; }
}

.atzmai-calc { max-width: 100%; min-width: 0; overflow-wrap: anywhere; }
.atzmai-calc h1 { font-size: clamp(1.55rem, 7vw, 2.35rem); overflow-wrap: anywhere; }
.atzmai-calc p { max-width: none; }
.atzmai-disclaimer {
  background: var(--warn-soft);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 14px 16px;
  margin: 0 0 16px;
}
.atzmai-disclaimer p { margin: 0; }
.atzmai-fields { display: grid; grid-template-columns: 1fr; gap: 14px; }
.atzmai-calc label.field input {
  width: 100%;
  max-width: 100%;
  min-height: 48px;
  padding: 0 12px;
  border: 1px solid var(--border-input);
  border-radius: var(--radius-sm);
  font-family: inherit;
  font-size: 1.05rem;
  background: var(--surface);
  color: var(--ink);
}
.atzmai-check {
  display: flex;
  gap: 10px;
  align-items: flex-start;
  min-height: 44px;
  width: 100%;
  font-weight: 600;
}
.atzmai-check input { width: 22px; height: 22px; margin-top: 2px; flex: 0 0 auto; }
.atzmai-chips { display: flex; flex-direction: column; gap: 8px; }
.atzmai-chips button {
  min-height: 44px;
  width: 100%;
  max-width: 100%;
  white-space: normal;
  text-align: start;
  justify-content: flex-start;
}
.atzmai-error { color: var(--warn); font-weight: 600; margin: 4px 0 0; }
.atzmai-error:empty { display: none; }
.atzmai-banner {
  background: var(--warn-soft);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 12px 14px;
  margin: 0 0 12px;
}
.atzmai-banner p { margin: 0 0 8px; }
.atzmai-banner p:last-child { margin: 0; }
.atzmai-cards { display: grid; grid-template-columns: 1fr; gap: 16px; }
.atzmai-stat { margin: 0 0 12px; }
.atzmai-stat-label { color: var(--muted); font-size: var(--text-sm); font-weight: 600; }
.atzmai-stat-value, .atzmai-big {
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  overflow-wrap: anywhere;
  margin: 0;
}
.atzmai-stat-value { font-size: 1.35rem; }
.atzmai-big { font-size: clamp(1.8rem, 8vw, 2.5rem); line-height: 1.15; }
.atzmai-share .share-actions .btn { flex: 1 1 100%; max-width: 100%; }
.atzmai-calc pre, .atzmai-calc .embed-code, .atzmai-calc .embed-panel {
  max-width: 100%;
  min-width: 0;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  word-break: break-word;
}
.atzmai-links { display: flex; flex-direction: column; gap: 10px; }
.atzmai-links a { overflow-wrap: anywhere; }
.self-employed-card .btn { max-width: 100%; white-space: normal; }
html.atzmai-embed header.top,
html.atzmai-embed footer,
html.atzmai-embed .atzmai-share,
html.atzmai-embed .skip-link { display: none !important; }
html.atzmai-embed main { padding-top: 8px; padding-bottom: 24px; }
@media (min-width: 800px) {
  .atzmai-cards { grid-template-columns: 1fr 1fr; }
  .atzmai-chips { flex-direction: row; flex-wrap: wrap; }
  .atzmai-chips button { width: auto; }
  .atzmai-share .share-actions .btn { flex: 1 1 auto; }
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


CF_ANALYTICS_SNIPPET = (
    "<!-- Cloudflare Web Analytics -->"
    "<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' "
    "data-cf-beacon='{\"token\": \"dd04ce94819943d6a9aff1bab0f6ae6a\"}'></script>"
    "<!-- End Cloudflare Web Analytics -->"
)

# Cloudflare Web Analytics stores the path only (query strings are stripped).
# Share links therefore land on /r/<channel>.html, and embeds stamp the parent
# hostname into /e/<host> via history.pushState, which the beacon's SPA
# tracking records. utm_* and ref stay on the URL for any tool that keeps them.
SHARE_TEXT_HE = (
    "מחשבון פרישה חינמי וקוד פתוח: טופס 161ד, תיקון 190 ופנסיה חובה. "
    "בלי פרטים מזהים, רץ אצלך בדפדפן."
)
SHARE_TEXT_EN = (
    "Free open-source Israeli retirement calculator. "
    "No personal data — it runs in your browser. Not personal advice."
)
SHARE_CHANNELS = ("whatsapp", "x", "linkedin", "telegram", "copy", "native")


def channel_url(channel: str) -> str:
    return (
        f"{BASE_URL}/r/{channel}.html"
        f"?utm_source={channel}&utm_medium=share&utm_campaign=optimize&ref={channel}"
    )


EMBED_PAGE_URL = f"{BASE_URL}/embed.html"
EMBED_BACKLINK = f"{BASE_URL}/optimize.html?utm_source=embed&utm_medium=referral&ref=embed"


def embed_snippet(
    page_url: str | None = None,
    title: str = "פנסיה פתוחה — מחשבון פרישה וטופס 161ד",
    backlink: str | None = None,
    credit: str = "מחשבון קוד פתוח וחינמי למידע בלבד, לא ייעוץ פנסיוני אישי",
    height: str = "900",
) -> str:
    src = page_url or EMBED_PAGE_URL
    link = backlink or EMBED_BACKLINK
    return (
        f'<iframe src="{src}" '
        f'title="{title}" '
        f'width="100%" height="{height}" '
        'style="border:1px solid #d0d7de;border-radius:12px;max-width:100%" '
        'loading="lazy" referrerpolicy="origin"></iframe>\n'
        '<p style="font-size:13px;margin:8px 0 0">'
        f"{credit}: "
        f'<a href="{link}" target="_blank" rel="noopener">פנסיה פתוחה</a>'
        "</p>"
    )


def _share_href(channel: str, url: str, text: str) -> str:
    if channel == "whatsapp":
        return "https://wa.me/?text=" + quote(text + " " + url, safe="")
    if channel == "x":
        return "https://twitter.com/intent/tweet?text=" + quote(text, safe="") + "&url=" + quote(url, safe="")
    if channel == "linkedin":
        return "https://www.linkedin.com/sharing/share-offsite/?url=" + quote(url, safe="")
    if channel == "telegram":
        return "https://t.me/share/url?url=" + quote(url, safe="") + "&text=" + quote(text, safe="")
    return url


def render_virality_bar(*, include_panel: bool) -> str:
    text_he = escape(SHARE_TEXT_HE, quote=True)
    text_en = escape(SHARE_TEXT_EN, quote=True)
    buttons = []

    def btn(channel: str, klass: str, he: str, en: str, *, hidden: bool = False) -> str:
        url = channel_url(channel)
        href = _share_href(channel, url, SHARE_TEXT_HE)
        hidden_attr = " hidden" if hidden else ""
        common = (
            f'data-channel="{channel}" data-url="{escape(url, quote=True)}"'
            f' data-he="{escape(he, quote=True)}" data-en="{escape(en, quote=True)}"'
        )
        if channel in ("copy", "native"):
            tag = "button"
            extra = f' type="button"{hidden_attr}'
            href_attr = ""
        else:
            tag = "a"
            extra = f' href="{escape(href, quote=True)}" target="_blank" rel="noopener"'
            href_attr = ""
        return (
            f'<{tag} class="{klass}" {common}{extra}{href_attr}>{escape(he)}</{tag}>'
        )

    buttons.append(btn("whatsapp", "btn share-wa", "שתף בוואטסאפ", "Share on WhatsApp"))
    if include_panel:
        buttons.append(
            '<button type="button" class="btn btn-emerald embed-cta" data-embed-open '
            'aria-expanded="false" data-he="הטמע את המחשבון" data-en="Embed this calculator">'
            "הטמע את המחשבון</button>"
        )
    buttons.append(btn("native", "btn secondary sm", "שיתוף", "Share", hidden=True))
    buttons.append(btn("copy", "btn secondary sm", "העתקת קישור", "Copy link"))
    buttons.append(btn("x", "btn secondary sm", "X", "X"))
    buttons.append(btn("linkedin", "btn secondary sm", "לינקדאין", "LinkedIn"))
    buttons.append(btn("telegram", "btn secondary sm", "טלגרם", "Telegram"))

    panel = ""
    if include_panel:
        panel_he = "הדביקו את הקוד באתר, בבלוג או בפורטל. ההטמעה חינמית, בלי הרשמה ובלי איסוף פרטים. הכלי הוא קוד פתוח למידע וחישוב בלבד ואינו ייעוץ פנסיוני או מיסויי אישי. קישור הקרדיט לאתר כבר כלול."
        panel_en = "Paste this into a site, blog, or portal. Free, no signup, no personal data. Open-source information only, not personal pension or tax advice. The attribution link is included."
        panel = f"""
  <div class="embed-panel" data-embed-panel hidden>
    <p class="small" style="margin-top:0" data-he="{escape(panel_he, quote=True)}" data-en="{escape(panel_en, quote=True)}">{escape(panel_he)}</p>
    <pre class="letter-box embed-code" data-embed-code dir="ltr">{escape(embed_snippet())}</pre>
    <button type="button" class="btn secondary sm" data-embed-copy data-he="העתקת קוד ההטמעה" data-en="Copy embed code">העתקת קוד ההטמעה</button>
  </div>"""
    return f"""
<div class="virality no-print" data-share-root data-text-he="{text_he}" data-text-en="{text_en}">
  <div class="share-actions">
    <span class="virality-label" data-he="שתפו את המחשבון החינמי" data-en="Share this free calculator">שתפו את המחשבון החינמי</span>
    {''.join(buttons)}
  </div>{panel}
</div>
"""


EMBED_BOOTSTRAP = r"""<script>
(function () {
  try {
    var path = location.pathname;
    var q = new URLSearchParams(location.search);
    var embedFile = /(?:^|\/)embed\.html$/.test(path);
    var host = "";
    var marker = "/e/";
    var idx = path.indexOf(marker);
    if (idx >= 0) {
      host = decodeURIComponent(path.slice(idx + marker.length).replace(/\/+$/, "").split("/")[0] || "");
      host = host.toLowerCase().replace(/\.+$/, "");
    }
    var hostOk = false;
    if (host && host.length <= 253 && host.indexOf("..") < 0 && !/^\d{1,3}(\.\d{1,3}){3}$/.test(host)) {
      var labels = host.split(".");
      var tld = labels[labels.length - 1];
      hostOk = labels.length >= 2 && /^[a-z]{2,63}$/.test(tld) && labels.every(function (label) {
        return /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/.test(label);
      });
    }
    if (host === "assafch.github.io" || host === "localhost" || /\.localhost$/.test(host) || /\.local$/.test(host)) {
      hostOk = false;
    }
    if (q.get("embed") === "1" || embedFile || hostOk) document.documentElement.classList.add("is-embed");
    var notFoundDoc = document.documentElement.getAttribute("data-not-found") === "1";
    if (notFoundDoc && !hostOk) document.documentElement.classList.add("is-not-found");
    if (notFoundDoc || hostOk) {
      var onProject = path === "/lean-israel-pension" || path.indexOf("/lean-israel-pension/") === 0;
      var base = document.createElement("base");
      base.href = onProject ? "/lean-israel-pension/" : "/";
      document.head.appendChild(base);
    }
  } catch (e) {}
})();
</script>
"""

SHARE_JS = r"""(function () {
  function enc(s) { return encodeURIComponent(s); }

  function currentText(root) {
    var en = document.documentElement.lang === "en";
    return (en ? root.getAttribute("data-text-en") : root.getAttribute("data-text-he")) || "";
  }

  function applyRoot(root) {
    var text = currentText(root);
    root.querySelectorAll("[data-channel]").forEach(function (el) {
      var channel = el.getAttribute("data-channel");
      var url = el.getAttribute("data-url");
      if (!url || el.tagName !== "A") return;
      if (channel === "whatsapp") el.href = "https://wa.me/?text=" + enc(text + " " + url);
      else if (channel === "x") el.href = "https://twitter.com/intent/tweet?text=" + enc(text) + "&url=" + enc(url);
      else if (channel === "linkedin") el.href = "https://www.linkedin.com/sharing/share-offsite/?url=" + enc(url);
      else if (channel === "telegram") el.href = "https://t.me/share/url?url=" + enc(url) + "&text=" + enc(text);
    });
  }

  function applyAll() {
    document.querySelectorAll("[data-share-root]").forEach(applyRoot);
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.inset = "0 auto auto 0";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      try {
        var ok = document.execCommand("copy");
        document.body.removeChild(ta);
        if (ok) resolve();
        else reject(new Error("copy"));
      } catch (err) {
        document.body.removeChild(ta);
        reject(err);
      }
    });
  }

  function flash(btn, message) {
    var original = btn.getAttribute("data-label") || btn.textContent;
    btn.setAttribute("data-label", original);
    btn.textContent = message;
    setTimeout(function () { btn.textContent = original; }, 1600);
  }

  function targetEl(event) {
    var el = event.target;
    if (el && el.nodeType !== 1) el = el.parentElement;
    return el;
  }

  document.addEventListener("DOMContentLoaded", function () {
    applyAll();
    document.querySelectorAll("[data-channel='native']").forEach(function (btn) {
      if (navigator.share) btn.hidden = false;
    });
    document.addEventListener("click", function (event) {
      var el = targetEl(event);
      if (!el || !el.closest) return;
      var nativeBtn = el.closest("[data-channel='native']");
      if (nativeBtn) {
        event.preventDefault();
        var root = nativeBtn.closest("[data-share-root]");
        var url = nativeBtn.getAttribute("data-url") || "";
        var text = root ? currentText(root) : "";
        if (navigator.share) {
          navigator.share({ title: "פנסיה פתוחה", text: text, url: url }).catch(function () {});
        }
        return;
      }
      var copyBtn = el.closest("[data-channel='copy']");
      if (copyBtn) {
        event.preventDefault();
        var link = copyBtn.getAttribute("data-url") || "";
        var done = document.documentElement.lang === "en" ? "Copied" : "הועתק";
        copyText(link).then(function () { flash(copyBtn, done); }).catch(function () {
          flash(copyBtn, document.documentElement.lang === "en" ? "Copy manually" : "העתיקו ידנית");
        });
        return;
      }
      var openBtn = el.closest("[data-embed-open]");
      if (openBtn) {
        var panelRoot = openBtn.closest("[data-share-root]") || openBtn.parentElement;
        var panel = panelRoot && panelRoot.querySelector("[data-embed-panel]");
        if (panel) {
          panel.hidden = !panel.hidden;
          openBtn.setAttribute("aria-expanded", panel.hidden ? "false" : "true");
        }
        return;
      }
      var embedCopy = el.closest("[data-embed-copy]");
      if (embedCopy) {
        var boxRoot = embedCopy.closest("[data-embed-panel]") || embedCopy.parentElement;
        var box = boxRoot && boxRoot.querySelector("[data-embed-code]");
        if (!box) return;
        var copied = document.documentElement.lang === "en" ? "Copied" : "הועתק ✓";
        copyText((box.textContent || "").trim()).then(function () { flash(embedCopy, copied); }).catch(function () {
          flash(embedCopy, document.documentElement.lang === "en" ? "Copy manually" : "העתיקו ידנית");
        });
      }
    });
    var langBtn = document.getElementById("lang-toggle");
    if (langBtn) langBtn.addEventListener("click", function () { applyAll(); });
  });
})();
"""

EMBED_HOST_JS = r"""/* Hostname-only embed attribution. No cookies, no storage, no path or query from the parent. */
function sanitizeEmbedHost(referrer) {
  if (!referrer || typeof referrer !== "string") return "";
  var hostname;
  try {
    hostname = new URL(referrer).hostname;
  } catch (e) {
    return "";
  }
  if (!hostname) return "";
  hostname = hostname.toLowerCase().replace(/\.$/, "");
  if (!hostname || hostname.length > 253 || hostname.indexOf("..") !== -1) return "";
  if (/^\d{1,3}(\.\d{1,3}){3}$/.test(hostname)) return "";
  if (hostname.indexOf(":") !== -1 || hostname.indexOf("[") !== -1) return "";
  var labels = hostname.split(".");
  if (labels.length < 2) return "";
  var i;
  for (i = 0; i < labels.length; i++) {
    var label = labels[i];
    if (!label || label.length > 63) return "";
    if (!/^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/.test(label)) return "";
  }
  if (!/^[a-z]{2,63}$/.test(labels[labels.length - 1])) return "";
  if (hostname === "assafch.github.io" || hostname === "localhost") return "";
  if (hostname.endsWith(".localhost") || hostname.endsWith(".local")) return "";
  return hostname;
}

function sitePrefix() {
  var path = location.pathname;
  if (path === "/lean-israel-pension" || path.indexOf("/lean-israel-pension/") === 0) {
    return "/lean-israel-pension";
  }
  return "";
}

function hostFromPath(pathname) {
  var marker = "/e/";
  var idx = pathname.indexOf(marker);
  if (idx < 0) return "";
  var raw = pathname.slice(idx + marker.length).replace(/\/+$/, "").split("/")[0] || "";
  try { raw = decodeURIComponent(raw); } catch (e) { return ""; }
  return sanitizeEmbedHost("https://" + raw + "/");
}

function isEmbedDocument() {
  if (document.documentElement.classList.contains("is-embed")) return true;
  if (/(?:^|\/)embed\.html$/.test(location.pathname)) return true;
  if (hostFromPath(location.pathname)) return true;
  return false;
}

function stampEmbedHost() {
  if (typeof document === "undefined" || !isEmbedDocument()) return;
  var prefix = sitePrefix();
  var params = new URLSearchParams(location.search);
  var host = hostFromPath(location.pathname) || sanitizeEmbedHost(document.referrer);
  if (!host) {
    if (!params.get("ref")) {
      params.set("ref", "embed");
      params.set("utm_source", "embed");
      params.set("utm_medium", "embed");
      history.replaceState({ embed: 1 }, "", location.pathname + "?" + params.toString() + location.hash);
    }
    return;
  }
  params.set("ref", "embed");
  params.set("utm_source", "embed");
  params.set("utm_medium", "embed");
  params.set("host", host);
  var path = prefix + "/e/" + host;
  var next = path + "?" + params.toString();
  var here = location.pathname.replace(/\/+$/, "");
  if (here === path) {
    if ((location.search || "") !== "?" + params.toString()) {
      history.replaceState({ embedHost: host }, "", next + location.hash);
    }
    return;
  }
  history.pushState({ embedHost: host }, "", next);
}

if (typeof document !== "undefined") stampEmbedHost();
"""


def layout(
    title_he: str,
    active: str,
    body_html: str,
    extra_script: str = "",
    *,
    seo_title: str = "",
    description: str = "",
    canonical_path: str = "",
    json_ld: dict | list | None = None,
    asset_prefix: str = "",
    og_image: str = "",
    robots: str = "index, follow",
    extra_head: str = "",
    og_url: str = "",
    embed: bool = False,
    not_found: bool = False,
    include_share: bool = False,
    include_embed_host: bool = False,
    embed_fallback: bool = False,
) -> str:
    def nav_item(href: str, key: str, he: str, en: str) -> str:
        cur = ' aria-current="page"' if active == key else ""
        return f'<a href="{asset_prefix}{href}"{cur} data-he="{he}" data-en="{en}">{he}</a>'

    full_title = seo_title or f"{title_he} | פנסיה פתוחה"
    meta_desc = description or "כלי קוד פתוח וחינמי לתכנון פרישה, קיבוע זכויות (טופס 161ד), תיקון 190, פריסת מס וייבוא מקומי מהמסלקה הפנסיונית בישראל."
    canonical = f"{BASE_URL}/{canonical_path}" if canonical_path else f"{BASE_URL}/"
    social_url = og_url or canonical
    og_img = og_image or f"{BASE_URL}/assets/blog-161d.jpg"
    ld_tag = ""
    if json_ld is not None:
        ld_json = json.dumps(json_ld, ensure_ascii=False, separators=(",", ":"))
        ld_tag = f'  <script type="application/ld+json">{ld_json}</script>\n'
    # Leading LRM keeps a plus sign on the left of its digits inside RTL text.
    body_html = re.sub(r'(?<=[\s(>"])\+(?=\d)', "&lrm;+", body_html)
    html_attr = "lang=\"he\" dir=\"rtl\""
    if not_found:
        html_attr += " data-not-found=\"1\""
    elif embed:
        html_attr += " class=\"is-embed\""
    share_tag = f'  <script src="{asset_prefix}share.js" defer></script>\n' if include_share else ""
    embed_host_tag = (
        f'<script type="module" src="{asset_prefix}embed-host.js"></script>\n'
        if include_embed_host else ""
    )
    if embed or not_found:
        header_html = f"""<header class="top embed-top">
  <div class="wrap bar">
    <a class="brand" href="{EMBED_BACKLINK}">
      <span class="brand-mark" aria-hidden="true">פ</span>
      <span data-he="פנסיה פתוחה" data-en="Open Pension IL">פנסיה פתוחה</span>
    </a>
    <span class="embed-note" data-he="מחשבון חינמי בקוד פתוח · 100% בדפדפן · למידע וחישוב בלבד, לא ייעוץ פנסיוני או מיסויי אישי" data-en="Free open-source calculator · 100% in your browser · Information only, not personal pension or tax advice">מחשבון חינמי בקוד פתוח · 100% בדפדפן · למידע וחישוב בלבד, לא ייעוץ פנסיוני או מיסויי אישי</span>
    <button id="lang-toggle" class="lang-btn" type="button">English</button>
  </div>
</header>"""
        fallback_credit = ""
    elif embed_fallback:
        header_html = f"""<header class="top site-nav">
  <div class="wrap bar">
    <a class="brand" href="{asset_prefix}index.html">
      <span class="brand-mark" aria-hidden="true">פ</span>
      <span data-he="פנסיה פתוחה" data-en="Open Pension IL">פנסיה פתוחה</span>
    </a>
    <nav aria-label="ניווט ראשי">
      {nav_item("optimize.html", "optimize", "אופטימייזר פרישה", "Optimizer")}
      {nav_item("blog.html", "blog", "בלוג ומדריכים", "Blog & Guides")}
      {nav_item("rules.html", "rules", "מחשבון הפקדה ומס", "Calculators")}
      {nav_item("laws.html", "laws", "מאגר החקיקה", "Laws")}
      {nav_item("findings.html", "findings", "איך זה נבדק", "How It's Verified")}
      {nav_item("mahshevon-atzmaim-sof-shana.html", "atzmai", "מחשבון עצמאים", "Self-employed")}
    </nav>
    <button id="lang-toggle" class="lang-btn" type="button">English</button>
  </div>
</header>"""
        fallback_credit = f"""<div class="embed-fallback-credit no-print">
  <a class="brand" href="{EMBED_BACKLINK}">
    <span class="brand-mark" aria-hidden="true">פ</span>
    <span>פנסיה פתוחה</span>
  </a>
  <span data-he="מחשבון חינמי בקוד פתוח · למידע בלבד, לא ייעוץ אישי" data-en="Free open-source calculator · information only, not personal advice">מחשבון חינמי בקוד פתוח · למידע בלבד, לא ייעוץ אישי</span>
</div>
"""
    else:
        header_html = f"""<header class="top">
  <div class="wrap bar">
    <a class="brand" href="{asset_prefix}index.html">
      <span class="brand-mark" aria-hidden="true">פ</span>
      <span data-he="פנסיה פתוחה" data-en="Open Pension IL">פנסיה פתוחה</span>
    </a>
    <nav aria-label="ניווט ראשי">
      {nav_item("optimize.html", "optimize", "אופטימייזר פרישה", "Optimizer")}
      {nav_item("blog.html", "blog", "בלוג ומדריכים", "Blog & Guides")}
      {nav_item("rules.html", "rules", "מחשבון הפקדה ומס", "Calculators")}
      {nav_item("laws.html", "laws", "מאגר החקיקה", "Laws")}
      {nav_item("findings.html", "findings", "איך זה נבדק", "How It's Verified")}
      {nav_item("mahshevon-atzmaim-sof-shana.html", "atzmai", "מחשבון עצמאים", "Self-employed")}
    </nav>
    <button id="lang-toggle" class="lang-btn" type="button">English</button>
  </div>
</header>"""
        fallback_credit = ""
    not_found_block = ""
    if not_found:
        not_found_block = f"""<section class="not-found-panel">
  <div class="wrap">
    <h1>העמוד לא נמצא</h1>
    <p>הקישור אינו פעיל. המחשבון החינמי נשאר זמין, בלי פרטים מזהים ובלי ייעוץ אישי.</p>
    <p><a class="btn" href="{BASE_URL}/optimize.html">למחשבון הפרישה</a></p>
  </div>
</section>
"""
    main_class = "wrap embed-app" if not_found else "wrap"

    return f"""<!DOCTYPE html>
<html {html_attr}>
<head>
{extra_head}  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{full_title}</title>
  <meta name="description" content="{meta_desc}">
  <meta name="robots" content="{robots}">
  <meta name="theme-color" content="#121826">
  <link rel="canonical" href="{canonical}">
  <link rel="icon" href="{asset_prefix}favicon.svg" type="image/svg+xml">
  <link rel="alternate" type="application/rss+xml" title="פנסיה פתוחה RSS" href="{BASE_URL}/feed.xml">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="he_IL">
  <meta property="og:locale:alternate" content="en_US">
  <meta property="og:site_name" content="פנסיה פתוחה">
  <meta property="og:title" content="{full_title}">
  <meta property="og:description" content="{meta_desc}">
  <meta property="og:url" content="{social_url}">
  <meta property="og:image" content="{og_img}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{full_title}">
  <meta name="twitter:description" content="{meta_desc}">
  <meta name="twitter:image" content="{og_img}">
{ld_tag}  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Frank+Ruhl+Libre:wght@500;700&family=Assistant:wght@400;600;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{asset_prefix}style.css?v={hashlib.sha256(STYLE_CSS.encode('utf-8')).hexdigest()[:8]}">
  <script src="{asset_prefix}app.js" defer></script>
{share_tag}</head>
<body>
<a class="skip-link" href="#main-content">דלג לתוכן הראשי</a>
{not_found_block}{header_html}
<main id="main-content" class="{main_class}">
{fallback_credit}{body_html}
</main>
<footer>
  <div class="wrap footer-row">
    <span data-he="פנסיה פתוחה · קוד פתוח וחינמי · מידע וחישוב בלבד, אינו ייעוץ פנסיוני או מיסויי אישי."
          data-en="Open Pension IL · Free & open-source · Information and calculations only, not personal advice.">
      פנסיה פתוחה · קוד פתוח וחינמי · מידע וחישוב בלבד, אינו ייעוץ פנסיוני או מיסויי אישי.
    </span>
    <div class="footer-links">
      <a href="{asset_prefix}optimize.html">אופטימייזר</a>
      <a href="{asset_prefix}mahshevon-atzmaim-sof-shana.html">מחשבון עצמאים</a>
      <a href="{asset_prefix}blog.html">בלוג</a>
      <a href="{asset_prefix}findings.html">איך זה נבדק</a>
      <a href="{asset_prefix}feed.xml">RSS</a>
      <a href="https://github.com/assafch/lean-israel-pension" target="_blank" rel="noopener">GitHub</a>
    </div>
  </div>
</footer>
{extra_script}
{CF_ANALYTICS_SNIPPET}
{embed_host_tag}</body>
</html>
"""


def build_faq_section(items: list[tuple[str, str]]) -> str:
    faq_html = "".join(
        f'<div class="faq-item"><h3>{escape(q)}</h3><p class="muted" style="margin:0">{escape(a)}</p></div>'
        for q, a in items
    )
    return f"""
<section class="surface" style="margin-top:28px">
  <h2>שאלות נפוצות</h2>
  <div class="divider-list">{faq_html}</div>
</section>
"""


def build_faq_ld(items: list[tuple[str, str]]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in items
        ],
    }


def build_index(posts: list[dict]) -> str:
    n_instr = len(INSTRUMENTS)
    n_refs = sum(i["internalRefs"] + i["externalRefs"] for i in INSTRUMENTS)
    n_theorems = len(THEOREMS)
    featured_cards = []
    for post in posts[:3]:
        featured_cards.append(f"""
        <article class="blog-card">
          <a href="blog/{post['slug']}.html" class="blog-thumb-link">
            <img src="{post['image']}" alt="{post.get('imageAlt', post['title'])}" loading="lazy" width="640" height="360">
          </a>
          <div class="blog-card-body">
            <h3 style="margin:0 0 8px"><a href="blog/{post['slug']}.html">{post['title']}</a></h3>
            <p class="small" style="margin:0 0 10px">{post['description']}</p>
            <a href="blog/{post['slug']}.html" style="font-weight:700;font-size:var(--text-sm)">קרא את המדריך ←</a>
          </div>
        </article>
        """)
    body = f"""
<section class="hero-band">
  <div class="hero-inner">
    <div class="hero-copy">
      <h1 data-he="הטעות של 100,000 ₪ שכמעט כל ישראלי עושה רגע לפני הפרישה."
          data-en="The 100,000 NIS mistake most Israelis make right before retirement.">
        הטעות של 100,000 ₪ שכמעט כל ישראלי עושה רגע לפני הפרישה.
      </h1>
      <p class="hero-sub" data-he="בדוק בחינם ובלי להשאיר טלפון כמה מס מיותר אפשר לחסוך ב-161ד, תיקון 190 והמסלקה הפנסיונית."
         data-en="Check for free, with zero personal details, how much unnecessary retirement tax you can legally avoid.">
        בדוק בחינם ובלי להשאיר טלפון כמה מס מיותר אפשר לחסוך ב-161ד, תיקון 190 והמסלקה הפנסיונית.
      </p>
      <div class="hero-actions">
        <a class="btn btn-emerald" href="optimize.html" data-he="בדוק את כל 14 מנופי החיסכון שלך" data-en="Run full retirement check">בדוק את כל 14 מנופי החיסכון שלך</a>
        <a class="btn secondary" href="rules.html" data-he="מחשבון הפקדה ומס" data-en="Deposit & tax calculator">מחשבון הפקדה ומס</a>
      </div>
      <div class="hero-metrics">
        <div>
          <div class="hero-metric-val">{n_theorems}</div>
          <div class="hero-metric-lbl">נוסחאות מאומתות</div>
        </div>
        <div>
          <div class="hero-metric-val">{n_instr}</div>
          <div class="hero-metric-lbl">חוקים וצווים</div>
        </div>
        <div>
          <div class="hero-metric-val">0 ₪</div>
          <div class="hero-metric-lbl">קוד פתוח · ללא פרסומות</div>
        </div>
      </div>
    </div>
    <div class="teaser-box">
      <div class="teaser-title">בדיקת מלכודת ה-1.35× בטופס 161ד</div>
      <div class="teaser-head">
        <span>סכום הפיצויים הפטורים הצפוי שלך:</span>
        <span class="teaser-val" id="hero-sev-val">220,000 ₪</span>
      </div>
      <input id="hero-sev" type="range" min="50000" max="500000" step="10000" value="220000" aria-label="סכום פיצויים" style="width:100%;accent-color:var(--accent)">
      <div class="teaser-grid">
        <div class="teaser-stat">
          <div class="teaser-num amber" id="hero-burn">297,000 ₪</div>
          <div class="teaser-lbl">סל פטור שיישרף במשיכה לא נכונה (1.35×)</div>
        </div>
        <div class="teaser-stat">
          <div class="teaser-num emerald" id="hero-save">+59,400 ₪</div>
          <div class="teaser-lbl">מס מיותר שאפשר לחסוך ב-161ד</div>
        </div>
      </div>
    </div>
  </div>
</section>

<h2 style="margin-bottom:18px" data-he="המדריכים הכי חשובים לפני פרישה" data-en="Top Pre-Retirement Guides">המדריכים הכי חשובים לפני פרישה</h2>
<section class="blog-grid" style="margin-bottom:44px">
  {''.join(featured_cards)}
</section>

<section id="home-core-links" aria-labelledby="home-core-links-title" style="margin-bottom:44px">
  <h2 id="home-core-links-title" style="margin-bottom:6px">מחשבונים ומדריכים מרכזיים</h2>
  <p class="muted" style="margin:0 0 14px">קישורים ישירים למחשבונים ולמדריכים המרכזיים באתר.</p>
  <h3 style="margin:0 0 10px;font-size:1.05rem">מחשבונים</h3>
  <div class="grid" style="margin-bottom:18px">
    <a class="surface" href="optimize.html" style="padding:14px 16px;text-decoration:none;font-weight:700">אופטימייזר פרישה: 14 מנופי חיסכון במס</a>
    <a class="surface" href="mahshevon-atzmaim-sof-shana.html" style="padding:14px 16px;text-decoration:none;font-weight:700">מחשבון הפקדה לעצמאים לפני סוף השנה</a>
    <a class="surface" href="161d.html" style="padding:14px 16px;text-decoration:none;font-weight:700">טופס 161ד: מלכודת ה-1.35×</a>
    <a class="surface" href="mislaka.html" style="padding:14px 16px;text-decoration:none;font-weight:700">פענוח קובץ המסלקה הפנסיונית</a>
  </div>
  <h3 style="margin:0 0 10px;font-size:1.05rem">מדריכים</h3>
  <div class="grid">
    <a class="surface" href="atzmai-sof-shana-2026.html" style="padding:14px 16px;text-decoration:none;font-weight:700">הפקדת סוף שנה לעצמאים 2026</a>
    <a class="surface" href="dmei-nihul-pensia.html" style="padding:14px 16px;text-decoration:none;font-weight:700">דמי ניהול בקרן פנסיה</a>
    <a class="surface" href="kitzba-mezaka-mukeret.html" style="padding:14px 16px;text-decoration:none;font-weight:700">קצבה מזכה מול קצבה מוכרת</a>
    <a class="surface" href="keren-hishtalmut-prisha.html" style="padding:14px 16px;text-decoration:none;font-weight:700">קרן השתלמות בפרישה</a>
    <a class="surface" href="kibua-zchuyot.html" style="padding:14px 16px;text-decoration:none;font-weight:700">קיבוע זכויות (טופס 161ד)</a>
    <a class="surface" href="tikun-190.html" style="padding:14px 16px;text-decoration:none;font-weight:700">תיקון 190: קצבה מוכרת ומשיכה הונית</a>
  </div>
</section>

<section class="split-3" style="margin-bottom:44px">
  <div>
    <h2 data-he="בלי פרטים מזהים" data-en="No personal details">בלי פרטים מזהים</h2>
    <p class="muted" data-he="בלי שם, בלי טלפון ובלי נציג מכירות שחוזר אליך."
       data-en="No name, no phone number, and no sales callbacks.">
      בלי שם, בלי טלפון ובלי נציג מכירות שחוזר אליך.
    </p>
  </div>
  <div>
    <h2 data-he="נוסחאות בדוקות מול החוק" data-en="Formulas checked against the law">נוסחאות בדוקות מול החוק</h2>
    <p class="muted" data-he="{n_theorems} בדיקות ו-{n_refs} הפניות ב-{n_instr} חוקים וצווים מאמתות שהחישובים תואמים לסעיפי החוק."
       data-en="{n_theorems} formal checks and {n_refs} citations across {n_instr} Israeli statutes verify every calculation.">
      {n_theorems} בדיקות ו-{n_refs} הפניות ב-{n_instr} חוקים וצווים מאמתות שהחישובים תואמים לסעיפי החוק.
    </p>
  </div>
  <div>
    <h2 data-he="טפסים ונוסחים מוכנים לשליחה" data-en="Ready-to-send forms & letters">טפסים ונוסחים מוכנים לשליחה</h2>
    <p class="muted" data-he="מקבלים את שם הטופס המדויק (161ד, 116ג, תשלומים פטורים) ונוסח מייל מוכן להעתקה."
       data-en="Get exact form numbers (161d, 116g) and personalized letters ready to copy and send.">
      מקבלים את שם הטופס המדויק (161ד, 116ג, תשלומים פטורים) ונוסח מייל מוכן להעתקה.
    </p>
  </div>
</section>
"""
    index_faq = [
        (
            "האם השימוש בפנסיה פתוחה עולה כסף או דורש השארת פרטים מזהים?",
            "לא. פנסיה פתוחה היא כלי קוד פתוח וחינמי לחלוטין (0 ₪), ללא פרסומות, ללא שם, ללא טלפון וללא נציגי מכירות. החישובים מתבצעים בדפדפן שלך.",
        ),
        (
            "מהי מלכודת ה-1.35× בטופס 161ד שמוצגת בדף הבית?",
            "משיכה לא נכונה של פיצויים פטורים לפני פרישה שורפת סל פטור בקיבוע זכויות (טופס 161ד) במכפיל 1.35×. תכנון נכון בטופס 161ד מאפשר להימנע ממס מיותר בפרישה.",
        ),
        (
            "על מה מבוססים החישובים באתר?",
            f"החישובים מבוססים על {n_theorems} נוסחאות מאומתות ו-{n_refs} הפניות ב-{n_instr} חוקים וצווים בישראל, ומפיקים שמות טפסים מדויקים (כגון 161ד ו-116ג) ונוסחים מוכנים להעתקה.",
        ),
        (
            "האם האתר מחליף ייעוץ פנסיוני או מיסויי אישי?",
            "לא. פנסיה פתוחה מיועדת למידע וחישוב בלבד ואינה ייעוץ פנסיוני או מיסויי אישי. לפני קבלת החלטה או הגשת טפסים מומלץ להתייעץ עם בעל רישיון מתאים.",
        ),
    ]
    body += build_faq_section(index_faq)
    hero_script = """
<script>
document.addEventListener('DOMContentLoaded', () => {
  const sl = document.getElementById('hero-sev');
  if (!sl) return;
  const upd = () => {
    const v = Number(sl.value || 220000);
    const burn = Math.min(976005, Math.round(v * 1.35));
    const save = Math.round(burn * 0.20);
    document.getElementById('hero-sev-val').textContent = v.toLocaleString('he-IL') + ' ₪';
    document.getElementById('hero-burn').textContent = burn.toLocaleString('he-IL') + ' ₪';
    document.getElementById('hero-save').textContent = '\\u200e+' + save.toLocaleString('he-IL') + ' ₪';
  };
  sl.addEventListener('input', upd);
  upd();
});
</script>
"""
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": "פנסיה פתוחה",
            "alternateName": "Lean Israel Pension",
            "url": f"{BASE_URL}/",
            "inLanguage": ["he", "en"],
        },
        {
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": "פנסיה פתוחה: אופטימייזר פרישה ומקלטי מס בישראל",
            "applicationCategory": "FinanceApplication",
            "operatingSystem": "Web",
            "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "ILS"},
            "url": f"{BASE_URL}/optimize.html",
        },
        build_faq_ld(index_faq),
    ]
    return layout(
        "דף הבית",
        "index",
        body,
        hero_script,
        seo_title="מחשבון פנסיה חינמי 2026: 161ד, מסלקה ועצמאים | פנסיה פתוחה",
        description="כלי קוד פתוח חינמי (0 ₪, ללא הרשמה): חישוב טופס 161ד וקיבוע זכויות, מפענח מסלקה פנסיונית בדפדפן, תיקון 190 ומחשבון הפקדה לעצמאים לשנת 2026–2027.",
        canonical_path="",
        json_ld=ld,
    )


def build_laws() -> str:
    data_json = json.dumps(INSTRUMENTS, ensure_ascii=False)
    n_instr = len(INSTRUMENTS)
    n_refs = sum(i["internalRefs"] + i["externalRefs"] for i in INSTRUMENTS)
    body = f"""
<section class="page-hero">
  <div class="page-hero-inner">
    <h1 data-he="מאגר החקיקה הפנסיונית" data-en="Pension Legislation Catalog">מאגר החקיקה הפנסיונית</h1>
    <p data-he="כל {n_refs} ההפניות בין {n_instr} חוקים, תקנות, צווי הרחבה וחוזרי רשות שוק ההון מאומתות ומקושרות למקור הרשמי."
       data-en="All {n_refs} citations across {n_instr} Israeli pension statutes, regulations, extension orders, and CMA circulars are verified and linked to official sources.">
      כל {n_refs} ההפניות בין {n_instr} חוקים, תקנות, צווי הרחבה וחוזרי רשות שוק ההון מאומתות ומקושרות למקור הרשמי.
    </p>
  </div>
</section>
<div class="search-box">
  <input id="law-q" type="search"
         data-placeholder-he="סינון לפי שם חוק, סעיף או מילת מפתח..."
         data-placeholder-en="Filter by law title, section, or keyword..."
         placeholder="סינון לפי שם חוק, סעיף או מילת מפתח...">
  <select id="layer-filter" aria-label="סינון לפי שכבת חקיקה">
    <option value="all" data-he="כל השכבות ({n_instr})" data-en="All layers ({n_instr})">כל השכבות ({n_instr})</option>
    <option value="statute" data-he="חוק / פקודה" data-en="Statute">חוק / פקודה</option>
    <option value="regulation" data-he="תקנות" data-en="Regulations">תקנות</option>
    <option value="extensionOrder" data-he="צו הרחבה / אישור כללי" data-en="Extension Order / General Approval">צו הרחבה / אישור כללי</option>
    <option value="circular" data-he="חוזר רשות שוק ההון" data-en="CMA Circular">חוזר רשות שוק ההון</option>
  </select>
</div>
<div id="law-list" class="law-grid"></div>
"""
    laws_faq = [
        (
            "אילו שכבות חקיקה כלולות במאגר החקיקה הפנסיונית?",
            f"המאגר כולל {n_instr} מקורות מ-4 שכבות רגולטוריות: חוקים ופקודות (חוק ראשי), תקנות, צווי הרחבה ואישור כללי (כגון סעיף 14), וחוזרי רשות שוק ההון.",
        ),
        (
            "כמה הפניות מאומתות יש במאגר ואיך הן נבדקות?",
            f"במאגר מתועדות {n_refs} הפניות פנימיות וחיצוניות בין החוקים, התקנות, הצווים והחוזרים, וכל מקור מקושר ישירות לנוסח הרשמי ומאומת במודל Lean 4.",
        ),
        (
            "איך ניתן לחפש חוק או סעיף ספציפי במאגר?",
            "אפשר להקליד בתיבת החיפוש שם חוק, מספר סעיף או מילת מפתח, ולסנן לפי שכבת החקיקה (חוק/פקודה, תקנות, צו הרחבה או חוזר רשות שוק ההון).",
        ),
    ]
    body += build_faq_section(laws_faq)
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
    <article class="law-card">
      <div class="law-card-top">
        <span class="law-badge">${{lang === 'he' ? i.layerHe : i.layerEn}}</span>
        <span class="small status-ok">${{i.internalRefs + i.externalRefs}} הפניות מאומתות</span>
      </div>
      <h2 style="margin:0;font-size:1.22rem"><a href="${{i.sourceUrl}}" target="_blank" rel="noopener">${{lang === 'he' ? i.titleHe : i.titleEn}}</a></h2>
      <p class="muted" style="margin:0;font-size:0.95rem">${{lang === 'he' ? i.summaryHe : i.summaryEn}}</p>
      <div class="law-sections">${{i.sections.map(s => `<span class="sec-chip">§${{s}}</span>`).join('')}}</div>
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
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "פנסיה פתוחה", "item": f"{BASE_URL}/"},
                {"@type": "ListItem", "position": 2, "name": "מאגר החקיקה הפנסיונית", "item": f"{BASE_URL}/laws.html"},
            ],
        },
        build_faq_ld(laws_faq),
    ]
    return layout(
        "מאגר החקיקה",
        "laws",
        body,
        script,
        seo_title="מאגר חוקי ביטוח פנסיוני בישראל: קופות גמל, צו הרחבה ופקודת מס הכנסה | פנסיה פתוחה",
        description="חיפוש בחקיקה הפנסיונית בישראל: חוק הפיקוח על קופות גמל, צווי ההרחבה לפנסיה חובה, פקודת מס הכנסה, סעיף 14 ותקנות קופות הגמל עם אימות הפניות ב-Lean 4.",
        canonical_path="laws.html",
        json_ld=ld,
    )


def build_rules() -> str:
    body = """
<section class="page-hero">
  <div class="page-hero-inner">
    <h1 data-he="מחשבון פנסיה חובה, מס וסימולטור רפורמות" data-en="Mandatory Pension, Tax & Reform Simulator">מחשבון פנסיה חובה, מס וסימולטור רפורמות</h1>
    <p data-he="חישוב הפקדות חובה, זיכוי מס (§45א), זקיפת הכנסה (§3(ה3)) וסימולטור רפורמות לפי נתוני 2026."
       data-en="Mandatory pension deposits, §45a tax credit, §3(h3) imputed income, and reform simulator for 2026.">
      חישוב הפקדות חובה, זיכוי מס (§45א), זקיפת הכנסה (§3(ה3)) וסימולטור רפורמות לפי נתוני 2026.
    </p>
  </div>
</section>

<div class="seg-group" style="margin-bottom:20px">
  <button class="seg-btn active" data-tab="calc" data-he="מחשבון הפקדה ומס (2026)" data-en="Contribution & Tax (2026)">מחשבון הפקדה ומס (2026)</button>
  <button class="seg-btn" data-tab="impact" data-he="השוואת רפורמות" data-en="Reform Comparison">השוואת רפורמות</button>
</div>

<section class="surface" style="margin-bottom:20px">
  <h2 data-he="נתוני העובד והשכר" data-en="Employee & Salary Facts">נתוני העובד והשכר</h2>
  <div class="form-grid">
    <label class="field">
      <span data-he="שכר ברוטו קובע (₪ בחודש)" data-en="Gross salary (NIS/mo)">שכר ברוטו קובע (₪ בחודש)</span>
      <input id="f-salary" type="number" min="0" step="500" value="15000">
    </label>
    <label class="field">
      <span data-he="ותק אצל המעסיק (חודשים)" data-en="Tenure (months)">ותק אצל המעסיק (חודשים)</span>
      <input id="f-months" type="number" min="0" step="1" value="12">
    </label>
    <label class="field">
      <span data-he="גיל העובד" data-en="Employee age">גיל העובד</span>
      <input id="f-age" type="number" min="16" max="80" step="1" value="32">
    </label>
    <label class="field">
      <span data-he="מין (לגיל זכאות §4: 21/20)" data-en="Gender (§4: 21/20)">מין (לגיל זכאות §4: 21/20)</span>
      <select id="f-male">
        <option value="true">גבר (מגיל 21)</option>
        <option value="false">אישה (מגיל 20)</option>
      </select>
    </label>
    <label class="field">
      <span data-he="השכר הממוצע במשק (2026)" data-en="Average wage (2026)">השכר הממוצע במשק (2026)</span>
      <input id="p-avgwage" type="number" min="1000" step="100" value="13769">
    </label>
    <label class="field">
      <span data-he="תקרת הכנסה מזכה §47" data-en="§47 qualifying cap">תקרת הכנסה מזכה §47</span>
      <input id="p-taxcap" type="number" min="1000" step="100" value="9700">
    </label>
  </div>
  <div class="toggle-grid" style="margin-top:16px">
    <label class="toggle-item active"><input id="f-existing" type="checkbox" checked> <span>פנסיה פעילה קיימת (3 חודשים רטרואקטיבית)</span></label>
    <label class="toggle-item active"><input id="r-cap" type="checkbox" checked> <span>מתג Reading: תקרת שכר ממוצע (§6(ג))</span></label>
    <label class="toggle-item"><input id="r-sec14" type="checkbox"> <span>מתג Reading: פיצויים 8.33% (סעיף 14)</span></label>
  </div>
</section>

<div id="pane-calc">
  <div class="kpi-strip" id="calc-cards"></div>
  <div id="calc-notes" class="surface"></div>
</div>

<div id="pane-impact" style="display:none">
  <table>
    <thead>
      <tr>
        <th>מדיניות / רפורמה</th>
        <th>זכאות</th>
        <th>שכר מבוטח</th>
        <th>הפקדה חודשית כוללת</th>
        <th>פער מול החוק הקיים</th>
      </tr>
    </thead>
    <tbody id="impact-rows"></tbody>
  </table>
</div>
"""
    rules_faq = [
        (
            "מהם שיעורי ההפקדה החודשיים בפנסיה חובה לפי החוק הקיים?",
            "רצפת הפנסיה החובה היא 6% חלק העובד, 6.5% תגמולי מעסיק ו-6% פיצויי מעסיק (ובמסגרת סעיף 14 מלא — 8.33% לפיצויים), עד תקרת השכר הממוצע במשק לפי סעיף 6(ג).",
        ),
        (
            "ממתי עובד זכאי להפקדות לפנסיה חובה (סעיפים 4 ו-6)?",
            "הזכאות מתחילה מגיל 21 לגבר ומגיל 20 לאישה. לעובד עם חיסכון פנסיוני קיים תקופת ההמתנה היא 3 חודשים (רטרואקטיבית מיום 1), ולעובד ללא חיסכון קיים — 6 חודשים ללא רטרואקטיביות.",
        ),
        (
            "איך מחושב זיכוי המס לפי סעיף 45א ומהי זקיפת הכנסה לפי סעיף 3(ה3)?",
            "סעיף 45א מעניק זיכוי מס בשיעור 35% על הפקדת העובד (עד 7% מהכנסה מזכה לפי תקרת סעיף 47). סעיף 3(ה3) מחייב בזקיפת הכנסה חייבת במס כאשר הפקדות המעסיק חורגות מתקרת הפטור החודשית (2.5× השכר הממוצע ותקרת הפיצויים).",
        ),
        (
            "מה מאפשרת לשונית השוואת הרפורמות במחשבון?",
            "לשונית השוואת הרפורמות משווה את החוק הקיים (רצפת 2026) מול העלאת תקרת השכר ל-1.5×, העלאת פיצויים ל-8.33% (סעיף 14), ביטול תקופת ההמתנה (יום 1) ורפורמה משולבת.",
        ),
    ]
    body += build_faq_section(rules_faq)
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

  const empWhole = Math.floor(empMonthly / 10000);
  const erSavWhole = Math.floor(erSavMonthly / 10000);
  const erSevWhole = Math.floor(erSevMonthly / 10000);
  const maxCreditCents = 7 * Math.min(gross, taxCap);
  const credit45a = 35 * Math.min(100 * empWhole, maxCreditCents);
  const imputedSav = Math.max(0, 10000 * erSavWhole - 1875 * avgWage);
  const imputedSev = Math.max(0, 10000 * erSevWhole - 833 * sevCap);
  const totalImputed = imputedSav + imputedSev;

  document.getElementById('calc-cards').innerHTML = `
    <div class="kpi-cell"><div class="kpi-num">${fmtNis(totalMonthly)}</div><div class="kpi-label">סה"כ הפקדה חודשית (${(empBp+erSavBp+erSevBp)/100}%)</div></div>
    <div class="kpi-cell"><div class="kpi-num">${fmtNis(empMonthly)}</div><div class="kpi-label">חלק העובד (6.00%)</div></div>
    <div class="kpi-cell"><div class="kpi-num">${fmtNis(erSavMonthly + erSevMonthly)}</div><div class="kpi-label">חלק המעסיק (6.50% + ${erSevBp/100}%)</div></div>
    <div class="kpi-cell"><div class="kpi-num positive">${fmtNis(credit45a)}</div><div class="kpi-label">זיכוי מס חודשי (§45א, 35%)</div></div>
  `;

  document.getElementById('calc-notes').innerHTML = `
    <p><strong>סטטוס זכאות (§4, §6):</strong>
      ${eligible
        ? `<span class="status-ok">זכאי להפקדה</span> (תקופת המתנה: ${wait} חודשים${hasExisting ? ', רטרואקטיבית מיום 1' : ', ללא רטרואקטיביות'})`
        : `<span class="status-warn">טרם זכאי</span> (נדרש גיל ${minAge}+ וותק של ${wait} חודשים לפחות)`}
    </p>
    <p><strong>שכר מבוטח בפועל:</strong> <span class="num">${insured.toLocaleString('he-IL')} ₪</span> ${applyCap && gross > avgWage ? '(חסום בתקרת השכר הממוצע במשק לפי §6(ג))' : ''}</p>
    <p style="margin:0"><strong>זקיפת הכנסה חייבת במס (§3(ה3)):</strong> <span class="num">${fmtNis(totalImputed)}</span>
      ${totalImputed === 0 ? ' (אפס זקיפה בתוך תקרת 2.5× השכר הממוצע ותקרת הפיצויים)' : ' (חורג מתקרת הפטור החודשית)'}
    </p>
  `;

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
      <td>${r.el ? 'כן' : 'לא'}</td>
      <td class="num">${r.ins.toLocaleString('he-IL')} ₪</td>
      <td class="num">${fmtNis(r.tot)}</td>
      <td class="num ${delta > 0 ? 'delta-pos' : ''}">${idx === 0 ? '0 ₪' : (delta > 0 ? '\\u200e+' : '') + fmtNis(delta)}</td>
    </tr>`;
  }).join('');
}

document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.seg-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.seg-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const tab = btn.dataset.tab;
      document.getElementById('pane-calc').style.display = tab === 'calc' ? 'block' : 'none';
      document.getElementById('pane-impact').style.display = tab === 'impact' ? 'block' : 'none';
    });
  });
  document.querySelectorAll('input, select').forEach(el => {
    el.addEventListener('input', computeAll);
    el.addEventListener('change', computeAll);
  });
  computeAll();
});
</script>
"""
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "פנסיה פתוחה", "item": f"{BASE_URL}/"},
                {"@type": "ListItem", "position": 2, "name": "מחשבון פנסיה חובה ומס", "item": f"{BASE_URL}/rules.html"},
            ],
        },
        build_faq_ld(rules_faq),
    ]
    return layout(
        "מחשבון הפקדה ומס",
        "rules",
        body,
        script,
        seo_title="מחשבון פנסיה חובה 2026, זיכוי מס סעיף 45א וזקיפת שווי 3(ה3) | פנסיה פתוחה",
        description="מחשבון מדויק להפרשות פנסיה חובה (6%, 6.5%, 6% או 8.33% סעיף 14), תקרת השכר הממוצע, זיכוי מס 35% לפי סעיף 45א, זקיפת הכנסה 3(ה3) והשוואת רפורמות.",
        canonical_path="rules.html",
        json_ld=ld,
    )


# 2026 vs 2027 comparison table copied verbatim from Ori's render_geo_year_table (tools/seo_pages.py, 7425f68).
YEAR_COMPARE_OPTIMIZE_HTML = """
<section class="surface" style="margin-top:28px" id="compare-2026-2027">
  <h2>2026 מול 2027 — מה משתנה במספרי Lean 4 המאומתים</h2>
  <p class="muted" style="margin-top:0">הטבלה מרכזת את מספרי סעיף 9א וטופס 161ד לפי שנה.</p>
  <div style="overflow-x:auto;max-width:100%;-webkit-overflow-scrolling:touch">
    <table style="width:100%;table-layout:fixed">
      <thead><tr><th style="padding:8px 6px;font-size:0.86rem;white-space:normal">נתון</th><th style="padding:8px 6px;font-size:0.86rem;white-space:normal">2026</th><th style="padding:8px 6px;font-size:0.86rem;white-space:normal">2027</th><th style="padding:8px 6px;font-size:0.86rem;white-space:normal">מ-2028</th></tr></thead>
      <tbody><tr><th scope="row" style="padding:8px 6px;font-size:0.86rem;white-space:normal">שיעור הפטור על הקצבה המזכה (§9א)</th><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">57.5%</td><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">62.5%</td><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">67.0%</td></tr><tr><th scope="row" style="padding:8px 6px;font-size:0.86rem;white-space:normal">סל הפטור המלא, ליחיד</th><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">976,005 ₪</td><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">1,060,875 ₪</td><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">1,137,258 ₪</td></tr><tr><th scope="row" style="padding:8px 6px;font-size:0.86rem;white-space:normal">סל הפטור המלא, לזוג נשוי</th><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">1,952,010 ₪</td><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">—</td><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">2,274,516 ₪</td></tr><tr><th scope="row" style="padding:8px 6px;font-size:0.86rem;white-space:normal">פטור חודשי מקסימלי מקצבה מזכה של 9,430 ₪</th><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">כ-5,422 ₪</td><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">כ-5,893 ₪</td><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">כ-6,318 ₪</td></tr></tbody>
    </table>
  </div>
  <p class="small" style="margin-top:12px">תקרות סטטוטוריות מאומתות לשנת 2026 ב-Lean 4: קופת גמל להשקעה 81,711 ₪ לאדם (163,422 ₪ לזוג), תקרת הפקדה מוטבת לקרן השתלמות לפי סעיף 9(16א)/(16ב) 20,566 ₪, רובד נעול בתיקון 190 38,412 ₪, וקצבה מזערית 5,306 ₪. עדכונים לשנת 2027 בתקרות האלה נבדקים רק לאחר פרסום רשמי של רשות המסים.</p>
  <p class="small">פנסיה פתוחה הוא כלי חישוב חינמי בקוד פתוח, למידע בלבד, ואינו ייעוץ פנסיוני או מס אישי.</p>
</section>
"""
YEAR_COMPARE_ATZMAI_HTML = """
<section class="surface" style="margin-top:28px" id="compare-2026-2027">
  <h2>2026 מול 2027 — מה משתנה במספרי Lean 4 המאומתים</h2>
  <p class="muted" style="margin-top:0">לעצמאים: הטבלה מרכזת את התקרות המאומתות של 2026 ואת שינוי הפטור על הקצבה ב-2027.</p>
  <div style="overflow-x:auto;max-width:100%;-webkit-overflow-scrolling:touch">
    <table style="width:100%;table-layout:fixed">
      <thead><tr><th style="padding:8px 6px;font-size:0.86rem;white-space:normal">נתון</th><th style="padding:8px 6px;font-size:0.86rem;white-space:normal">2026</th><th style="padding:8px 6px;font-size:0.86rem;white-space:normal">2027</th><th style="padding:8px 6px;font-size:0.86rem;white-space:normal">מ-2028</th></tr></thead>
      <tbody><tr><th scope="row" style="padding:8px 6px;font-size:0.86rem;white-space:normal">שיעור הפטור על הקצבה המזכה (§9א)</th><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">57.5%</td><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">62.5%</td><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">67.0%</td></tr><tr><th scope="row" style="padding:8px 6px;font-size:0.86rem;white-space:normal">סל הפטור המלא, ליחיד</th><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">976,005 ₪</td><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">1,060,875 ₪</td><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">1,137,258 ₪</td></tr><tr><th scope="row" style="padding:8px 6px;font-size:0.86rem;white-space:normal">סל הפטור המלא, לזוג נשוי</th><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">1,952,010 ₪</td><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">—</td><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">2,274,516 ₪</td></tr><tr><th scope="row" style="padding:8px 6px;font-size:0.86rem;white-space:normal">פטור חודשי מקסימלי מקצבה מזכה של 9,430 ₪</th><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">כ-5,422 ₪</td><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">כ-5,893 ₪</td><td style="padding:8px 6px;font-size:0.86rem;white-space:normal">כ-6,318 ₪</td></tr></tbody>
    </table>
  </div>
  <p class="small" style="margin-top:12px">תקרות סטטוטוריות מאומתות לשנת 2026 ב-Lean 4: קופת גמל להשקעה 81,711 ₪ לאדם (163,422 ₪ לזוג), תקרת הפקדה מוטבת לקרן השתלמות לפי סעיף 9(16א)/(16ב) 20,566 ₪, רובד נעול בתיקון 190 38,412 ₪, וקצבה מזערית 5,306 ₪. עדכונים לשנת 2027 בתקרות האלה נבדקים רק לאחר פרסום רשמי של רשות המסים.</p>
  <p class="small">פנסיה פתוחה הוא כלי חישוב חינמי בקוד פתוח, למידע בלבד, ואינו ייעוץ פנסיוני או מס אישי.</p>
</section>
"""


def build_optimize(*, embed: bool = False, channel: str | None = None, not_found: bool = False) -> str:
    body = """
<section class="page-hero">
  <div class="page-hero-inner">
    <h1 data-he="כמה מס מיותר אפשר לחסוך לפני הפרישה?" data-en="How Much Retirement Tax Can You Legally Save?">כמה מס מיותר אפשר לחסוך לפני הפרישה?</h1>
    <p data-he="ענה על 5 שאלות כלליות (בלי שם ובלי טלפון) וקבל תוכנית פעולה מדורגת עם טפסים ונוסחי פניה מוכנים."
       data-en="Answer 5 anonymous questions to get a ranked action plan with exact tax forms and ready-to-send letters.">
      ענה על 5 שאלות כלליות (בלי שם ובלי טלפון) וקבל תוכנית פעולה מדורגת עם טפסים ונוסחי פניה מוכנים.
    </p>
@@VIRALITY_TOP@@
  </div>
</section>

<section class="surface" id="quick-wizard" style="margin-bottom:28px">
  <div class="wiz-row">
    <div class="wiz-label"><span data-he="שלב חיים (2 מצבים):" data-en="Life stage (2 modes):">שלב חיים (2 מצבים):</span></div>
    <div class="seg-group" role="group" aria-label="שלב חיים">
      <button type="button" class="seg-btn" id="stage-acc" onclick="setLifeStage('accumulator')" data-he="צובר / FIRE (גיל 22–49)" data-en="Accumulator / FIRE (Age 22–49)">צובר / FIRE (גיל 22–49)</button>
      <button type="button" class="seg-btn active" id="stage-pre" onclick="setLifeStage('preretire')" data-he="לקראת פרישה (גיל 50+)" data-en="Pre-Retirement (Age 50+)">לקראת פרישה (גיל 50+)</button>
    </div>
  </div>

  <div class="wiz-row">
    <div class="wiz-label">
      <span data-he="1. מה הגיל שלך?" data-en="1. What is your age?">1. מה הגיל שלך?</span>
      <span class="age-readout" id="wiz-age-badge">62</span>
    </div>
    <input id="wiz-age" type="range" min="22" max="72" value="62" aria-label="גיל" style="width:100%;accent-color:var(--accent)">
  </div>

  <div class="wiz-row">
    <div class="wiz-label"><span data-he="2. מצב משפחתי ומעמד" data-en="2. Household & work status">2. מצב משפחתי ומעמד</span></div>
    <div style="display:flex;gap:12px;flex-wrap:wrap">
      <div class="seg-group" role="group" aria-label="מצב משפחתי">
        <button type="button" class="seg-btn active" id="mode-single" onclick="setCoupleMode(false)" data-he="יחיד" data-en="Single">יחיד</button>
        <button type="button" class="seg-btn" id="mode-couple" onclick="setCoupleMode(true)" data-he="זוג נשוי" data-en="Married Couple">זוג נשוי</button>
      </div>
      <div class="seg-group" role="group" aria-label="מעמד תעסוקתי">
        <button type="button" class="seg-btn active" id="status-employee" onclick="setWorkStatus('employee')" data-he="שכיר" data-en="Employee">שכיר</button>
        <button type="button" class="seg-btn" id="status-self" onclick="setWorkStatus('self')" data-he="עצמאי" data-en="Self-Employed">עצמאי</button>
        <button type="button" class="seg-btn" id="status-owner" onclick="setWorkStatus('owner')" data-he="בעל שליטה (חברה בע״מ)" data-en="Controlling Shareholder">בעל שליטה (חברה בע״מ)</button>
      </div>
    </div>
  </div>

  <div class="wiz-row">
    <div class="wiz-label"><span data-he="3. טווח הכנסה חודשית ברוטו" data-en="3. Gross monthly income range">3. טווח הכנסה חודשית ברוטו</span></div>
    <div class="seg-group" id="wiz-income-row" role="group" aria-label="טווח הכנסה">
      <button type="button" class="seg-btn" data-inc="low" onclick="setWizIncome('low')">עד 12,000 ₪</button>
      <button type="button" class="seg-btn" data-inc="mid" onclick="setWizIncome('mid')">12K עד 22K ₪</button>
      <button type="button" class="seg-btn active" data-inc="high" onclick="setWizIncome('high')">22K עד 35K ₪</button>
      <button type="button" class="seg-btn" data-inc="top" onclick="setWizIncome('top')">מעל 35,000 ₪</button>
    </div>
  </div>

  <div class="wiz-row" id="wiz-sev-wrap">
    <div class="wiz-label"><span data-he="4. סדר גודל פיצויים או מענקי פרישה צפויים" data-en="4. Expected severance / retirement grant">4. סדר גודל פיצויים או מענקי פרישה צפויים</span></div>
    <div class="seg-group" id="wiz-sev-row" role="group" aria-label="פיצויים">
      <button type="button" class="seg-btn" data-sev="none" onclick="setWizSev('none')">אין / מעט</button>
      <button type="button" class="seg-btn active" data-sev="mid" onclick="setWizSev('mid')">100K עד 300K ₪</button>
      <button type="button" class="seg-btn" data-sev="high" onclick="setWizSev('high')">מעל 300,000 ₪</button>
    </div>
  </div>

  <div class="wiz-row">
    <div class="wiz-label"><span data-he="5. סמן מה קיים אצלך (בלי להקליד סכומים)" data-en="5. Check what applies to you">5. סמן מה קיים אצלך (בלי להקליד סכומים)</span></div>
    <div class="toggle-grid" id="wiz-flags-row">
      <label class="toggle-item active"><input type="checkbox" checked data-flag="hishtalmut" onchange="toggleWizFlag(this)"><span>קרן השתלמות</span></label>
      <label class="toggle-item active"><input type="checkbox" checked data-flag="liquid" onchange="toggleWizFlag(this)"><span>הון פנוי מעל 200K ₪</span></label>
      <label class="toggle-item pre-only-flag"><input type="checkbox" data-flag="gf" onchange="toggleWizFlag(this)"><span>ביטוח מנהלים לפני 2013</span></label>
      <label class="toggle-item pre-only-flag"><input type="checkbox" data-flag="pre2008" onchange="toggleWizFlag(this)"><span>כספים לפני 2008</span></label>
      <label class="toggle-item pre-only-flag"><input type="checkbox" data-flag="sec95" onchange="toggleWizFlag(this)"><span>פטור נכות רפואית §9(5)</span></label>
      <label class="toggle-item pre-only-flag"><input type="checkbox" data-flag="niwork" onchange="toggleWizFlag(this)"><span>עבודה חלקית בגיל 67 עד 70</span></label>
    </div>
  </div>
</section>

<section class="surface self-employed-card" id="self-employed-year-end" style="margin-bottom:28px">
  <h2>עצמאי</h2>
  <p>הפקדת סוף שנה לפנסיה (עד 16.5%) ולקרן השתלמות: כמה להפקיד, כמה הטבת מס מוערכת, וכמה עוד חסר.</p>
  <p><strong>סוף שנת המס מתקרב — ודאו מועד הפקדה מול הקופה.</strong></p>
  <p><a class="btn btn-emerald" href="@@ASSET@@mahshevon-atzmaim-sof-shana.html">בדקו עכשיו כמה להפקיד: מחשבון הפקדה לעצמאים</a></p>
</section>

<section class="kpi-strip" id="opt-kpis"></section>

@@VIRALITY_MID@@
<div style="display:flex;justify-content:space-between;align-items:baseline;gap:12px;flex-wrap:wrap;margin:8px 0 14px">
  <h2 style="margin:0" data-he="תוכנית הפעולה שלך: מה עושים בפועל" data-en="Your Action Plan: What to Do Next">תוכנית הפעולה שלך: מה עושים בפועל</h2>
  <div style="display:flex;gap:8px;flex-wrap:wrap" class="no-print">
    <button type="button" class="btn secondary sm" onclick="window.print()" data-he="הדפס או שמור PDF" data-en="Print or Save PDF">הדפס או שמור PDF</button>
  </div>
</div>
<p class="small" style="margin-bottom:16px" data-he="סמן V ליד כל פעולה שביצעת. פתח כל כרטיס כדי לראות למי פונים, איזה טופס מגישים, ונוסח הודעה מוכן להעתקה."
   data-en="Check off completed steps. Open any item to see who to contact, the exact form number, and a copyable letter.">
  סמן V ליד כל פעולה שביצעת. פתח כל כרטיס כדי לראות למי פונים, איזה טופס מגישים, ונוסח הודעה מוכן להעתקה.
</p>
<div id="opt-plan" style="margin-bottom:32px"></div>

<h2 class="section-title" data-he="השוואה: ללא תכנון מול אסטרטגיה ממוטבת" data-en="Baseline vs. Optimized Strategy">השוואה: ללא תכנון מול אסטרטגיה ממוטבת</h2>
<div style="overflow-x:auto;margin-bottom:32px">
<table>
  <thead>
    <tr>
      <th data-he="מדד" data-en="Metric">מדד</th>
      <th data-he="ללא תכנון" data-en="Baseline">ללא תכנון</th>
      <th data-he="אסטרטגיה ממוטבת" data-en="Optimized">אסטרטגיה ממוטבת</th>
      <th data-he="שיפור נטו" data-en="Net Gain">שיפור נטו</th>
    </tr>
  </thead>
  <tbody id="opt-compare"></tbody>
</table>
</div>

<details class="drawer" id="mislaka-drawer">
  <summary>
    <span data-he="דיוק עד השקל: העלאת קובץ ZIP או XML מהמסלקה הפנסיונית" data-en="Exact Precision: Load Mislaka ZIP / XML">דיוק עד השקל: העלאת קובץ ZIP או XML מהמסלקה הפנסיונית</span>
  </summary>
  <div class="drawer-body">
    <p class="muted" style="margin-bottom:14px">הקובץ מפוענח 100% בדפדפן שלך. אפשר אפילו לנתק את האינטרנט לפני ההעלאה.</p>
    <p class="small" style="margin:0 0 14px">0.22% = תקרת דמי הניהול בקרנות הנבחרות. 0.50% ו-0.60% הם ערכי השוואה של הכלי, בלי מקור רשמי.</p>
    <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:14px">
      <label class="btn" style="cursor:pointer">
        <span>בחר קובץ ZIP / XML</span>
        <input id="mislaka-file" type="file" accept=".zip,.xml" multiple style="display:none">
      </label>
      <button type="button" class="btn secondary" id="mislaka-sample-btn">טען קובץ מסלקה לדוגמה</button>
    </div>
    <div id="mislaka-status" class="small" style="margin-bottom:12px"></div>
    <details style="margin-bottom:14px">
      <summary style="cursor:pointer;font-weight:600;color:var(--accent);font-size:var(--text-sm)">איך מפיקים קובץ מהמסלקה הפנסיונית ב-6 צעדים?</summary>
      <ol style="margin:10px 0 8px;padding-inline-start:20px;font-size:var(--text-sm)">
        <li>היכנס לאתר <a href="https://www.swiftness.co.il" target="_blank" rel="noopener"><strong>swiftness.co.il</strong></a>.</li>
        <li>הזדהה עם תעודת זהות וכרטיס אשראי (תשלום חד-פעמי של כ-14 ₪).</li>
        <li>הזמן <strong>"בקשת מידע מלאה על כל המוצרים הפנסיוניים"</strong>.</li>
        <li>המתן להודעת SMS או מייל שהדוח מוכן (לרוב תוך שעות, עד 3 ימי עסקים).</li>
        <li>הורד מהאזור האישי את קובץ ה-<strong>ZIP</strong> (אין צורך לחלץ אותו).</li>
        <li>העלה אותו כאן כדי לזהות אוטומטית את כל הקופות, הפיצויים ודמי הניהול.</li>
      </ol>
      <p class="small" style="margin:0">אתר <a href="https://itur.mof.gov.il" target="_blank" rel="noopener">הר הכסף</a> חינמי אך מציג רק שמות חברות ללא סכומים ודמי ניהול.</p>
    </details>
    <div id="mislaka-holdings-wrap" style="display:none;overflow-x:auto">
      <table>
        <thead>
          <tr>
            <th>יצרן</th>
            <th>מוצר ותכנית</th>
            <th>תגמולים</th>
            <th>פיצויים</th>
            <th>דמי ניהול מצבירה</th>
            <th>עודף דמי ניהול בשנה</th>
          </tr>
        </thead>
        <tbody id="mislaka-rows"></tbody>
      </table>
    </div>
  </div>
</details>

<details class="drawer" id="advanced-drawer">
  <summary>
    <span data-he="מצב מתקדם: עריכת כל השדות המדויקים, זוגות, עצמאים, Drawdown, מתווה 161ד ו-10 תקנות הקצה" data-en="Advanced Mode: Fine-Tune All Exact Fields, Couples, Owner, Drawdown, 161d & 10 Edge Rules">מצב מתקדם: עריכת כל השדות המדויקים, זוגות, עצמאים, Drawdown, מתווה 161ד ו-10 תקנות הקצה</span>
  </summary>
  <div class="drawer-body divider-list">
    <div>
      <h3>פרופילים מוכנים לבדיקה</h3>
      <div class="seg-group">
        <button type="button" class="seg-btn" onclick="applyPreset('salaried62')">שכיר בן 62 (פיצויים גבוהים)</button>
        <button type="button" class="seg-btn" onclick="applyPreset('exec58')">מנהל בן 58 (הון פנוי)</button>
        <button type="button" class="seg-btn" onclick="applyPreset('couple62')">זוג בני 62 ו-60 (800K ₪)</button>
        <button type="button" class="seg-btn" onclick="applyPreset('owner60')">בעל שליטה בחברה בע״מ בן 60</button>
      </div>
    </div>

    <div>
      <h3>נתוני הפורש והצבירות</h3>
      <div class="form-grid">
        <label class="field"><span>גיל נוכחי</span><input id="o-age" type="number" min="22" max="75" value="62"></label>
        <label class="field"><span>גיל פרישה מתוכנן</span><input id="o-retire" type="number" min="60" max="75" value="67"></label>
        <label class="field"><span>שכר ברוטו חודשי (₪)</span><input id="o-salary" type="number" min="0" step="1000" value="26000"></label>
        <label class="field"><span>רכיבי שכר לא מבוטחים בחודש (₪)</span><input id="o-uninsured" type="number" min="0" step="500" value="3000"></label>
        <label class="field"><span>מס שולי נוכחי (%) <small id="curtax-auto-hint" style="color:var(--accent)"></small></span><input id="o-curtax" type="number" min="0" max="50" step="1" value="35"></label>
        <label class="field"><span>מס שולי צפוי בפרישה (%)</span><input id="o-posttax" type="number" min="0" max="50" step="1" value="20"></label>
        <label class="field"><span>צבירה נוכחית בקרן הפנסיה (₪)</span><input id="o-pension" type="number" min="0" step="50000" value="1750000"></label>
        <label class="field"><span>פיצויים פטורים ממס (§9(7א), ₪)</span><input id="o-sev-exempt" type="number" min="0" step="10000" value="180000"></label>
        <label class="field"><span>פיצויים חייבים במס (₪)</span><input id="o-sev-taxable" type="number" min="0" step="10000" value="80000"></label>
        <label class="field"><span>הון פנוי למקלטי מס (₪)</span><input id="o-liquid" type="number" min="0" step="25000" value="450000"></label>
        <label class="field"><span>תשואה נומינלית שנתית (%)</span><input id="o-return" type="number" min="0" max="12" step="0.5" value="5.5"></label>
        <label class="field"><span>אינפלציה שנתית (%)</span><input id="o-infl" type="number" min="0" max="8" step="0.5" value="2.5"></label>
      </div>
    </div>

    <div id="spouse-b-card" style="display:none">
      <h3>נתוני בן/בת הזוג (פיצול מקלטי מס)</h3>
      <div class="form-grid">
        <label class="field"><span>גיל בן/בת הזוג</span><input id="b-age" type="number" min="40" max="75" value="60"></label>
        <label class="field"><span>גיל פרישה של בן/בת הזוג</span><input id="b-retire" type="number" min="60" max="75" value="65"></label>
        <label class="field"><span>צבירה פנסיונית של בן/בת הזוג (₪)</span><input id="b-pension" type="number" min="0" step="50000" value="1100000"></label>
        <label class="field"><span>מס שולי בפרישה של בן/בת הזוג (%)</span><input id="b-posttax" type="number" min="0" max="50" step="1" value="10"></label>
        <label class="field"><span>פיצויים פטורים של בן/בת הזוג (₪)</span><input id="b-sev-exempt" type="number" min="0" step="10000" value="120000"></label>
      </div>
    </div>

    <div id="owner-self-card" style="display:none">
      <h3>עצמאי: 16.5% פנסיה וקרן השתלמות (§17(5א))</h3>
      <div class="form-grid">
        <label class="field"><span>רווח שנתי חייב במס (₪)</span><input id="s-profit" type="number" min="0" step="10000" value="290000"></label>
      </div>
      <div id="self-summary" class="small" style="margin-top:10px"></div>
      <p class="small" style="margin-top:8px"><a href="@@ASSET@@mahshevon-atzmaim-sof-shana.html">מחשבון הפקדה לעצמאים לפני סוף השנה</a></p>
    </div>

    <div id="owner-ltd-card" style="display:none">
      <h3>בעל שליטה (חברה בע״מ): פנסיה מול דיבידנד ותקרת §32(9)</h3>
      <div class="form-grid">
        <label class="field"><span>רווח חברה לפני מס לניתוב שנתי (₪)</span><input id="w-profit" type="number" min="0" step="10000" value="60000"></label>
        <label class="field"><span>פיצויים שנתיים מהחברה לבעל שליטה (תקרה 13,750 ₪)</span><input id="w-sev" type="number" min="0" step="1000" value="18000"></label>
        <label class="toggle-item" style="align-self:end"><input id="w-surtax" type="checkbox"><span>חל מס יסף הוני (+5% על דיבידנד)</span></label>
      </div>
      <div id="owner-summary" class="small" style="margin-top:10px"></div>
    </div>

    <div>
      <h3>קרן השתלמות וסדר משיכת נכסים בפרישה (Drawdown Order)</h3>
      <div class="form-grid">
        <label class="field"><span>יתרת קרן השתלמות (0% מס, ₪)</span><input id="d-hishtalmut" type="number" min="0" step="10000" value="310000"></label>
        <label class="field"><span>תיק השקעות חייב במס (25% ריאלי, ₪)</span><input id="d-taxable" type="number" min="0" step="10000" value="300000"></label>
        <label class="field"><span>פיקדונות ומזומן (15% נומינלי, ₪)</span><input id="d-cash" type="number" min="0" step="10000" value="150000"></label>
        <label class="field"><span>משיכה חודשית מההון בפרישה (₪)</span><input id="d-monthly" type="number" min="0" step="500" value="4500"></label>
        <label class="field"><span>אופק משיכה בפרישה (שנים)</span><input id="d-years" type="number" min="1" max="30" step="1" value="15"></label>
      </div>
      <div id="drawdown-summary" class="small" style="margin-top:12px"></div>
    </div>

    <div>
      <h3>תיק השקעות אחד: אופטימיזציית מיקום נכסים (Asset Location בישראל)</h3>
      <div class="form-grid">
        <label class="field"><span>יעד מניות כולל בתיק (%)</span><input id="al-target-eq" type="number" min="0" max="100" step="5" value="60"></label>
        <label class="field"><span>אחוז מניות נוכחי בקה״ש / מעטפה פטורה (%)</span><input id="al-exempt-eq" type="number" min="0" max="100" step="5" value="40"></label>
        <label class="field"><span>אופק צבירה (שנים)</span><input id="al-horizon" type="number" min="1" max="35" step="1" value="20"></label>
      </div>
      <div id="al-summary" class="small" style="margin-top:10px"></div>
    </div>

    <div>
      <h3>גשר FIRE דו-שלבי (עד גיל 60), שווי נקי נזיל וחפיפת ביטוחי פנסיה</h3>
      <div class="form-grid">
        <label class="field"><span>הוצאה חודשית צפויה בפרישה (₪)</span><input id="fb-expenses" type="number" min="2000" step="500" value="12000"></label>
        <label class="field"><span>גיל פרישה מוקדמת / חלקית מתוכנן</span><input id="fb-fire-age" type="number" min="30" max="60" step="1" value="50"></label>
        <label class="field"><span>הכנסה חודשית מעבודה חלקית בגשר (Barista FIRE, ₪)</span><input id="fb-parttime" type="number" min="0" step="500" value="4000"></label>
        <label class="field"><span>ביטוח חיים פרטי קיים (ריסק, ₪)</span><input id="fb-private-life" type="number" min="0" step="100000" value="1500000"></label>
      </div>
      <div id="fb-summary" class="small" style="margin-top:10px"></div>
    </div>

    <div>
      <h3>מבחן לחץ (מפולת 50%), החלפת קרן יקרה, מס יציאה (§100א) וסעיף 125ד</h3>
      <div class="form-grid">
        <label class="field"><span>חשיפה מנייתית בפנסיה ובתיק למבחן לחץ (%)</span><input id="s4-crash-eq" type="number" min="0" max="100" step="5" value="54"></label>
        <label class="field"><span>יתרת קרן מחקה שהעלתה דמי ניהול (₪)</span><input id="s4-fund-bal" type="number" min="0" step="25000" value="0"></label>
        <label class="field"><span>רווח ריאלי צבור בקרן היקרה (₪)</span><input id="s4-fund-gain" type="number" min="0" step="10000" value="0"></label>
        <label class="field"><span>פער דמי ניהול שנתי שניתן לחסוך (%)</span><input id="s4-fee-diff" type="number" min="0" max="2" step="0.1" value="0.7"></label>
        <label class="field"><span>רווח ריאלי בתיק נזיל לתכנון רילוקיישן (§100א, ₪)</span><input id="s4-exit-gain" type="number" min="0" step="25000" value="0"></label>
        <label class="toggle-item" style="align-self:end"><input id="s4-born1948" type="checkbox"><span>יליד/ת 1948 ומטה (זכאות לפטור §125ד)</span></label>
      </div>
      <div id="s4-summary" class="small" style="margin-top:10px"></div>
    </div>

    <div>
      <h3>מתווה העלאת הפטור ב-161ד (2025 עד 2028) ושריון פעימות</h3>
      <div class="form-grid" style="margin-bottom:12px">
        <label class="field">
          <span>שנת הגשת טופס 161ד</span>
          <select id="s161-year">
            <option value="2025">2025 (57.0%)</option>
            <option value="2026" selected>2026 (57.5%)</option>
            <option value="2027">2027 (62.5%)</option>
            <option value="2028">2028+ (67.0%)</option>
          </select>
        </label>
        <label class="field">
          <span>ייעוד הפעימות העתידיות (בטופס 161ד)</span>
          <select id="s161-alloc">
            <option value="auto">אוטומטי (לפי גובה הקצבה)</option>
            <option value="pension">שריון להגדלת הקצבה החודשית</option>
            <option value="lumpsum">שריון להיוון חד-פעמי פטור</option>
          </select>
        </label>
      </div>
      <table style="margin-bottom:10px">
        <thead>
          <tr><th>שנה</th><th>אחוז פטור</th><th>תקרה חודשית פטורה</th><th>סל מלא (לאדם)</th><th>תוספת עד 2028</th></tr>
        </thead>
        <tbody id="s161-rows"></tbody>
      </table>
      <div id="s161-rec" class="small"></div>
    </div>

    <div>
      <h3>10 תקנות קצה ומוצרים מיוחדים</h3>
      <div class="form-grid">
        <label class="field"><span>כספים הוניים לפני 2008 (0% מס, ₪)</span><input id="e-pre2008" type="number" min="0" step="10000" value="0"></label>
        <label class="field"><span>צבירת קצבה מוכרת / תשלומים פטורים (₪)</span><input id="e-recognized" type="number" min="0" step="10000" value="0"></label>
        <label class="field"><span>ביטוח מנהלים עם מקדם מובטח: יתרה (₪)</span><input id="e-gf-bal" type="number" min="0" step="25000" value="0"></label>
        <label class="field"><span>מקדם המרה מובטח בפוליסה</span><input id="e-gf-factor" type="number" min="100" max="260" step="1" value="155"></label>
        <label class="field"><span>דמי ניהול מצבירה בפוליסה (%)</span><input id="e-gf-fee" type="number" min="0" max="3" step="0.05" value="1.05"></label>
        <label class="field"><span>ותק בקרן פנסיה ותיקה (שנים)</span><input id="e-oldfund-years" type="number" min="0" max="50" step="1" value="0"></label>
        <label class="field"><span>קופות קטנות / תקנה 38א (₪)</span><input id="e-small-fund" type="number" min="0" step="1000" value="0"></label>
        <label class="field"><span>מס שולי ממוצע ב-6 השנים האחרונות (%)</span><input id="e-bwd-tax" type="number" min="0" max="50" step="1" value="35"></label>
        <label class="field">
          <span>מסלול פרישה בקרן הפנסיה</span>
          <select id="e-track">
            <option value="0.96" selected>60% לבן זוג + 60 חודשי הבטחה</option>
            <option value="0.88">100% לבן זוג + 240 חודשי הבטחה</option>
            <option value="1.08">רווק / ללא שאירים + 0 חודשי הבטחה</option>
          </select>
        </label>
      </div>
      <div class="toggle-grid" style="margin-top:12px">
        <label class="toggle-item"><input id="e-sec9-5" type="checkbox"><span>פטור נכות רפואית §9(5)</span></label>
        <label class="toggle-item"><input id="e-reg34" type="checkbox"><span>עמידה בתנאי תקנה 34 (0% קנס)</span></label>
        <label class="toggle-item"><input id="e-ni-work" type="checkbox"><span>עבודה חלקית בגיל 67 עד 70 (§245(ב))</span></label>
      </div>
      <div id="edge-summary" class="small" style="margin-top:10px"></div>
    </div>
  </div>
</details>

<details class="drawer no-print embed-drawer" style="margin-top:14px">
  <summary>
    <div>
      <strong data-he="הטמע את המחשבון" data-en="Embed this calculator">הטמע את המחשבון</strong>
      <div class="small" data-he="חינם, בלי הרשמה ובלי איסוף פרטים. למידע בלבד, לא ייעוץ אישי." data-en="Free, no signup, no personal data. Information only, not personal advice.">חינם, בלי הרשמה ובלי איסוף פרטים. למידע בלבד, לא ייעוץ אישי.</div>
    </div>
  </summary>
  <div class="drawer-body" data-embed-panel>
    <p class="small" style="margin-top:0" data-he="הדביקו את הקוד באתר, בבלוג או בפורטל. קישור הקרדיט לאתר כבר כלול. הכלי הוא קוד פתוח למידע וחישוב בלבד ואינו ייעוץ פנסיוני או מיסויי אישי." data-en="Paste this into a site, blog, or portal. The attribution link is included. Open-source information only, not personal pension or tax advice.">הדביקו את הקוד באתר, בבלוג או בפורטל. קישור הקרדיט לאתר כבר כלול. הכלי הוא קוד פתוח למידע וחישוב בלבד ואינו ייעוץ פנסיוני או מיסויי אישי.</p>
    <pre class="letter-box embed-code" data-embed-code dir="ltr">@@EMBED_SNIPPET@@</pre>
    <button type="button" class="btn secondary sm" data-embed-copy data-he="העתקת קוד ההטמעה" data-en="Copy embed code">העתקת קוד ההטמעה</button>
  </div>
</details>
"""
    script = """
<script src="@@ASSET@@mislaka.js"></script>
<script>
let MISLAKA_STATE = { excessAnnualFee: 0, hishtalmutBalance: 0, holdingsCount: 0, annualFeeInvoice: 0, dormantCount: 0, dormantExcessFee: 0, compoundDrag25y: 0 };
let COUPLE_MODE = false;
let WORK_STATUS = 'employee';
let LIFE_STAGE = 'preretire';
let DONE_MAP = JSON.parse(localStorage.getItem('open_pension_done') || '{}');

const RAW_PARAMS_2026 = @@PARAMS_2026_JSON@@;
const MARGINAL_MATRIX_2026 = @@MARGINAL_MATRIX_JSON@@;
const PARAMS_2026 = {
  qualifyingPensionCap: RAW_PARAMS_2026.qualifyingPensionCap9a,
  minimalPensionThreshold: RAW_PARAMS_2026.minimalPensionThreshold,
  amendment190LockedTier: RAW_PARAMS_2026.amendment190LockedTier,
  investmentProvidentAnnualCap: RAW_PARAMS_2026.investmentProvidentAnnualCap,
  conversionFactor: RAW_PARAMS_2026.conversionFactor,
  avgWage: RAW_PARAMS_2026.avgWageMonthly,
  taxCap47: RAW_PARAMS_2026.taxCap45a47Monthly,
  oldAgeBaseMonthly: RAW_PARAMS_2026.oldAgeBaseMonthly,
};
let CURTAX_MANUAL_OVERRIDE = false;

function deriveMarginalFromMatrix(monthlyGross) {
  const g = Math.max(0, Number(monthlyGross) || 0);
  const rows = MARGINAL_MATRIX_2026.employeeBracketsMonthlyNis || [];
  for (const r of rows) {
    if (r.to === null || g <= r.to) return r;
  }
  return rows[rows.length - 1] || { incomeTaxPct: 35, niAndHealthPct: 12, combinedPct: 47 };
}

function syncAutoMarginalTax() {
  const monthlyIncome = WORK_STATUS === 'self'
    ? Math.max(0, numVal('s-profit', 290000)) / 12
    : Math.max(0, numVal('o-salary', 26000));
  const br = deriveMarginalFromMatrix(monthlyIncome);
  if (!CURTAX_MANUAL_OVERRIDE) {
    const el = document.getElementById('o-curtax');
    if (el) el.value = br.incomeTaxPct;
  }
  const hint = document.getElementById('curtax-auto-hint');
  if (hint) {
    hint.textContent = `(אוטומטי: ${br.incomeTaxPct}% · מצרפי כולל בט״ל: ${br.combinedPct}%)`;
  }
}

function fmt(n) {
  return Math.round(n).toLocaleString('he-IL') + ' ₪';
}

// The leading LRM keeps the plus on the left of the digits inside RTL text.
function fmtGain(n) {
  return Math.round(n) < 0 ? fmt(n) : '\\u200e+' + fmt(n);
}

function escapeHtml(s) {
  return String(s ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function numVal(id, fallback) {
  const el = document.getElementById(id);
  if (!el || el.value === '' || el.value === null) return fallback;
  const n = Number(el.value);
  return Number.isFinite(n) ? n : fallback;
}

function toggleActionDone(id, checked) {
  DONE_MAP[id] = !!checked;
  localStorage.setItem('open_pension_done', JSON.stringify(DONE_MAP));
  const el = document.querySelector(`[data-action-id="${id}"]`);
  if (el) el.classList.toggle('done', !!checked);
}

function copyLetter(btn, encodedText) {
  const text = decodeURIComponent(encodedText);
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(() => {
      const orig = btn.textContent;
      btn.textContent = 'הועתק ללוח';
      setTimeout(() => { btn.textContent = orig; }, 1600);
    });
  }
}

function setLifeStage(stage, skipAgeSync) {
  LIFE_STAGE = stage === 'accumulator' ? 'accumulator' : 'preretire';
  const accBtn = document.getElementById('stage-acc');
  const preBtn = document.getElementById('stage-pre');
  if (accBtn) accBtn.classList.toggle('active', LIFE_STAGE === 'accumulator');
  if (preBtn) preBtn.classList.toggle('active', LIFE_STAGE === 'preretire');
  const sevWrap = document.getElementById('wiz-sev-wrap');
  if (sevWrap) sevWrap.style.display = LIFE_STAGE === 'accumulator' ? 'none' : '';
  document.querySelectorAll('.pre-only-flag').forEach(el => {
    el.style.display = LIFE_STAGE === 'accumulator' ? 'none' : '';
  });
  if (!skipAgeSync) {
    const curAge = numVal('o-age', 62);
    const nextAge = LIFE_STAGE === 'accumulator' ? (curAge >= 50 ? 34 : curAge) : (curAge < 50 ? 62 : curAge);
    document.getElementById('o-age').value = nextAge;
    document.getElementById('wiz-age').value = nextAge;
    document.getElementById('wiz-age-badge').textContent = nextAge;
    if (LIFE_STAGE === 'accumulator') {
      document.getElementById('o-pension').value = 320000;
      document.getElementById('o-sev-exempt').value = 0;
      document.getElementById('o-sev-taxable').value = 0;
      document.getElementById('o-liquid').value = 220000;
    } else if (curAge < 50) {
      document.getElementById('o-pension').value = 1750000;
      document.getElementById('o-sev-exempt').value = 180000;
      document.getElementById('o-sev-taxable').value = 80000;
      document.getElementById('o-liquid').value = 450000;
    }
  }
  runOptimizer();
}

function setCoupleMode(enabled) {
  COUPLE_MODE = !!enabled;
  document.getElementById('mode-single').classList.toggle('active', !COUPLE_MODE);
  document.getElementById('mode-couple').classList.toggle('active', COUPLE_MODE);
  document.getElementById('spouse-b-card').style.display = COUPLE_MODE ? 'block' : 'none';
  runOptimizer();
}

function setWorkStatus(st) {
  WORK_STATUS = st;
  ['employee', 'self', 'owner'].forEach(k => {
    document.getElementById('status-' + k).classList.toggle('active', k === st);
  });
  document.getElementById('owner-self-card').style.display = st === 'self' ? 'block' : 'none';
  document.getElementById('owner-ltd-card').style.display = st === 'owner' ? 'block' : 'none';
  runOptimizer();
}

function setWizIncome(tier) {
  document.querySelectorAll('#wiz-income-row .seg-btn').forEach(b => b.classList.toggle('active', b.dataset.inc === tier));
  const map = {
    low:  { sal: 10000, unins: 0,    cur: 14, post: 10, pen: 850000,  sProf: 120000, wProf: 25000 },
    mid:  { sal: 18000, unins: 1500, cur: 31, post: 14, pen: 1350000, sProf: 210000, wProf: 40000 },
    high: { sal: 26000, unins: 3000, cur: 35, post: 20, pen: 1750000, sProf: 290000, wProf: 60000 },
    top:  { sal: 40000, unins: 6000, cur: 47, post: 20, pen: 2450000, sProf: 450000, wProf: 90000 },
  };
  const m = map[tier];
  if (!m) return;
  document.getElementById('o-salary').value = m.sal;
  document.getElementById('o-uninsured').value = m.unins;
  document.getElementById('o-curtax').value = m.cur;
  document.getElementById('o-posttax').value = m.post;
  document.getElementById('o-pension').value = m.pen;
  document.getElementById('s-profit').value = m.sProf;
  document.getElementById('w-profit').value = m.wProf;
  runOptimizer();
}

function setWizSev(tier) {
  document.querySelectorAll('#wiz-sev-row .seg-btn').forEach(b => b.classList.toggle('active', b.dataset.sev === tier));
  const map = {
    none: { ex: 0,      tax: 0 },
    mid:  { ex: 180000, tax: 80000 },
    high: { ex: 240000, tax: 200000 },
  };
  const m = map[tier];
  if (!m) return;
  document.getElementById('o-sev-exempt').value = m.ex;
  document.getElementById('o-sev-taxable').value = m.tax;
  runOptimizer();
}

function toggleWizFlag(cb) {
  const on = cb.checked;
  cb.closest('.toggle-item').classList.toggle('active', on);
  const flag = cb.dataset.flag;
  if (flag === 'hishtalmut') document.getElementById('d-hishtalmut').value = on ? 310000 : 0;
  if (flag === 'liquid') {
    document.getElementById('o-liquid').value = on ? 450000 : 0;
    document.getElementById('d-taxable').value = on ? 300000 : 0;
  }
  if (flag === 'gf') document.getElementById('e-gf-bal').value = on ? 450000 : 0;
  if (flag === 'pre2008') document.getElementById('e-pre2008').value = on ? 120000 : 0;
  if (flag === 'sec95') document.getElementById('e-sec9-5').checked = on;
  if (flag === 'niwork') document.getElementById('e-ni-work').checked = on;
  runOptimizer();
}

function applyPreset(key) {
  const presets = {
    salaried62: { age: 62, retire: 67, salary: 24000, uninsured: 3000, curtax: 35, posttax: 20, pension: 1600000, sevEx: 200000, sevTax: 150000, liquid: 400000, ret: 5.5, infl: 2.5 },
    exec58:     { age: 58, retire: 67, salary: 36000, uninsured: 6000, curtax: 47, posttax: 20, pension: 2300000, sevEx: 250000, sevTax: 300000, liquid: 850000, ret: 6.0, infl: 2.5 },
    couple62:   { age: 62, retire: 67, salary: 28000, uninsured: 4000, curtax: 35, posttax: 20, pension: 1700000, sevEx: 200000, sevTax: 160000, liquid: 800000, ret: 5.5, infl: 2.5, couple: true, bAge: 60, bRetire: 65, bPension: 1150000, bPostTax: 10, bSevEx: 120000 },
    owner60:    { age: 60, retire: 67, salary: 32000, uninsured: 0, curtax: 47, posttax: 20, pension: 2100000, sevEx: 150000, sevTax: 120000, liquid: 700000, ret: 5.5, infl: 2.5, status: 'owner', wProfit: 60000, wSev: 20000 },
  };
  const p = presets[key];
  if (!p) return;
  MISLAKA_STATE = { excessAnnualFee: 0, hishtalmutBalance: 0, holdingsCount: 0 };
  document.getElementById('mislaka-status').innerHTML = '';
  document.getElementById('mislaka-holdings-wrap').style.display = 'none';
  if (p.couple) {
    document.getElementById('b-age').value = p.bAge;
    document.getElementById('b-retire').value = p.bRetire;
    document.getElementById('b-pension').value = p.bPension;
    document.getElementById('b-posttax').value = p.bPostTax;
    document.getElementById('b-sev-exempt').value = p.bSevEx;
    setCoupleMode(true);
  } else {
    setCoupleMode(false);
  }
  if (p.status === 'owner') {
    document.getElementById('w-profit').value = p.wProfit;
    document.getElementById('w-sev').value = p.wSev;
    setWorkStatus('owner');
  } else {
    setWorkStatus('employee');
  }
  document.getElementById('o-age').value = p.age;
  document.getElementById('wiz-age').value = p.age;
  document.getElementById('wiz-age-badge').textContent = p.age;
  document.getElementById('o-retire').value = p.retire;
  document.getElementById('o-salary').value = p.salary;
  document.getElementById('o-uninsured').value = p.uninsured;
  document.getElementById('o-curtax').value = p.curtax;
  document.getElementById('o-posttax').value = p.posttax;
  document.getElementById('o-pension').value = p.pension;
  document.getElementById('o-sev-exempt').value = p.sevEx;
  document.getElementById('o-sev-taxable').value = p.sevTax;
  document.getElementById('o-liquid').value = p.liquid;
  document.getElementById('o-return').value = p.ret;
  document.getElementById('o-infl').value = p.infl;
  runOptimizer();
}

function runOptimizer() {
  syncAutoMarginalTax();
  const age = Math.max(22, numVal('o-age', 62));
  const isAccumulator = LIFE_STAGE === 'accumulator' || age < 50;
  const retireAge = Math.max(age, numVal('o-retire', 67));
  const yearsToRetire = Math.max(0, retireAge - age);
  const depositYears = Math.max(1, yearsToRetire);
  const salary = Math.max(0, numVal('o-salary', 0));
  const uninsured = Math.max(0, numVal('o-uninsured', 0));
  const curTax = Math.min(50, Math.max(0, numVal('o-curtax', 0))) / 100;
  const postTax = Math.min(50, Math.max(0, numVal('o-posttax', 0))) / 100;
  const pensionBal = Math.max(0, numVal('o-pension', 0));
  const sevExempt = Math.max(0, numVal('o-sev-exempt', 0));
  const sevTaxable = Math.max(0, numVal('o-sev-taxable', 0));
  const liquid = Math.max(0, numVal('o-liquid', 0));
  const nomRet = Math.max(0, numVal('o-return', 5.5)) / 100;
  const infl = Math.max(0, numVal('o-infl', 2.5)) / 100;

  const annualMandatory = Math.min(salary, PARAMS_2026.avgWage) * 0.185 * 12;
  let projPension = pensionBal;
  for (let y = 0; y < yearsToRetire; y++) {
    projPension = projPension * (1 + nomRet) + annualMandatory;
  }
  const baseMonthlyPension = projPension / PARAMS_2026.conversionFactor;

  const actions = [];
  const s161Year = numVal('s161-year', 2026);
  const schedule = [
    { y: 2025, pct: 57.0 },
    { y: 2026, pct: 57.5 },
    { y: 2027, pct: 62.5 },
    { y: 2028, pct: 67.0 },
  ];
  const curRow = schedule.find(r => r.y === s161Year) || schedule[1];
  const fullBasket = (180 * curRow.pct * PARAMS_2026.qualifyingPensionCap) / 100;
  const clawbackBurn = Math.min(fullBasket, 1.35 * sevExempt);
  const remainingNaive = Math.max(0, fullBasket - clawbackBurn);
  const basketTaxValue = clawbackBurn * postTax;
  const monthly161dBoost = (clawbackBurn / 180) * postTax;

  // 1. Form 161d + Continuum (Pre-retirement 50+ mode)
  if (!isAccumulator && sevExempt > 0) {
    actions.push({
      id: '161d',
      law: 'סעיף 9א (טופס 161ד) ורצף קצבה',
      leanProof: 'IlPension.RetirementOpt.severanceClawbackExceedsNominal',
      title: 'השאר את הפיצויים הפטורים ברצף קצבה כדי לא לשרוף את סל הפטור',
      impactNis: basketTaxValue,
      monthlyBoost: monthly161dBoost + (sevExempt / PARAMS_2026.conversionFactor),
      severity: 'high',
      detail: `משיכת ${fmt(sevExempt)} פיצויים פטורים מקטינה את סל הפטור ב-${fmt(clawbackBurn)} (נוסחת 1.35×). שמירת הסל חוסכת ${fmt(basketTaxValue)} במס על הקצבה.`,
      who: 'מחלקת שכר אצל המעסיק + פקיד שומה (אזור אישי gov.il)',
      form: 'טופס 161 חדש (חלק ב׳: סימון רצף קצבה) + טופס 161ד בפרישה',
      letter: `שלום רב,\\nלקראת סיום ההעסקה, אבקש לסמן בחלק ב׳ של טופס 161 בחירה ב"רצף קצבה" עבור מלוא כספי הפיצויים (${fmt(sevExempt)}) ולא למשוך פיצויים פטורים במזומן, על מנת לשמר את מלוא סל הפטור לפי סעיף 9א (טופס 161ד).\\nאודה לאישורכם ולשליחת טופס 161 חתום.`,
    });
  }

  // 2. §8(c) Spreading (Pre-retirement 50+ mode)
  const spreadSavings = !isAccumulator && sevTaxable > 0 && curTax > postTax ? sevTaxable * (curTax - postTax) : 0;
  if (spreadSavings > 0) {
    actions.push({
      id: 'spread8c',
      law: 'סעיף 8(ג) לפקודת מס הכנסה (פריסת מס קדימה)',
      leanProof: 'IlPension.RetirementOpt.spreadingSavesWhenPostRateLower',
      title: 'פרוס את המס על הפיצויים החייבים קדימה לשנות הפרישה',
      impactNis: spreadSavings,
      monthlyBoost: 0,
      severity: 'high',
      detail: `במקום לשלם ${Math.round(curTax*100)}% מס היום על ${fmt(sevTaxable)}, פריסה למדרגת הפרישה (${Math.round(postTax*100)}%) חוסכת ${fmt(spreadSavings)} נטו במזומן.`,
      who: 'רשות המסים (מערכת פניות לציבור באזור האישי gov.il)',
      form: 'טופס 116ג (בקשה לפריסת מענק פרישה) + טופס 161',
      letter: `לכבוד פקיד השומה,\\nמצורף טופס 116ג בצירוף טופס 161 לבקשת פריסת מס קדימה לפי סעיף 8(ג) לפקודת מס הכנסה על חלק הפיצויים החייב במס בסך ${fmt(sevTaxable)}.\\nאודה להפקת אישור ניכוי מס במקור לקופה ולמעסיק.`,
    });
  }

  // 3. Investment Provident Fund
  const gmlMultiplier = COUPLE_MODE ? 2 : 1;
  const gmlCapTotal = Math.min(liquid, PARAMS_2026.investmentProvidentAnnualCap * gmlMultiplier * depositYears);
  const gmlCapSingle = Math.min(liquid, PARAMS_2026.investmentProvidentAnnualCap * depositYears);
  const gmlExtraFromCouple = Math.max(0, gmlCapTotal - gmlCapSingle);
  const horizon = Math.max(depositYears, 5);
  const gmlFinal = gmlCapTotal * Math.pow(1 + nomRet, horizon);
  const gmlNomGain = Math.max(0, gmlFinal - gmlCapTotal);
  const gmlInflPart = gmlCapTotal * (Math.pow(1 + infl, horizon) - 1);
  const gmlRealGain = Math.max(0, gmlNomGain - gmlInflPart);
  const gmlTaxSaved = gmlRealGain * 0.25;
  const gmlMonthlyAnnuity = gmlFinal / PARAMS_2026.conversionFactor;
  if (gmlCapTotal > 0) {
    actions.push({
      id: 'gml21',
      law: COUPLE_MODE ? 'תיקון 21: קופת גמל להשקעה לזוג (163,422 ₪ בשנה)' : 'תיקון 21: קופת גמל להשקעה (81,711 ₪ בשנה)',
      leanProof: COUPLE_MODE ? 'IlPension.CouplesOpt.coupleDoublesGmlCap' : 'IlPension.RetirementOpt.recognizedAnnuityZeroTax',
      title: COUPLE_MODE ? `פתח קופת גמל להשקעה לשני בני הזוג (${fmt(gmlCapTotal)})` : `הפקד לקופת גמל להשקעה (${fmt(gmlCapTotal)}) והמר לקצבה פטורה מגיל 60`,
      impactNis: gmlTaxSaved,
      monthlyBoost: gmlMonthlyAnnuity,
      severity: 'medium',
      detail: `הפקדה של ${fmt(gmlCapTotal)}${COUPLE_MODE && gmlExtraFromCouple > 0 ? ' (כולל ' + fmt(gmlExtraFromCouple) + ' בתקרה הכפולה)' : ''} ומשיכה כקצבה מגיל 60 פטורות ממס רווחי הון (חיסכון משוער ${fmt(gmlTaxSaved)}).`,
      who: 'בית השקעות לבחירתך (פתיחה דיגיטלית ב-5 דקות)',
      form: 'טופס הצטרפות לקופת גמל להשקעה (בגיל 60+: בקשת ניוד לקרן פנסיה כקצבה מוכרת)',
      letter: `שלום רב,\\nאבקש לפתוח קופת גמל להשקעה במסלול מחקה מדד/כללי בדמי ניהול מצבירה של עד 0.60% (ערך השוואה של הכלי, בלי מקור רשמי)${COUPLE_MODE ? ' (חשבון נפרד לכל אחד מבני הזוג לניצול תקרה שנתית של 81,711 ₪ לכל אחד)' : ' לניצול התקרה השנתית של 81,711 ₪'}.`,
    });
  }

  // 3b. Couple-specific levers
  let spouseBClawbackBurn = 0;
  if (COUPLE_MODE) {
    const bAge = Math.max(40, numVal('b-age', 60));
    const bRetire = Math.max(bAge, numVal('b-retire', 65));
    const bYears = Math.max(0, bRetire - bAge);
    const bPensionBal = Math.max(0, numVal('b-pension', 0));
    const bPostTax = Math.min(50, Math.max(0, numVal('b-posttax', 10))) / 100;
    const bSevEx = Math.max(0, numVal('b-sev-exempt', 0));
    const bMonthlyPension = (bPensionBal * Math.pow(1 + nomRet, bYears)) / PARAMS_2026.conversionFactor;

    spouseBClawbackBurn = Math.min(fullBasket, 1.35 * bSevEx);
    const bBasketTaxSaved = spouseBClawbackBurn * bPostTax;
    if (bSevEx > 0) {
      actions.push({
        id: 'couple-161d',
        law: 'סעיף 9א לזוג: סל פטור כפול',
        leanProof: 'IlPension.CouplesOpt.coupleDoubles161dBasket',
        title: `שמור גם את סל הפטור של בן/בת הזוג (סל משפחתי מלא: ${fmt(2 * fullBasket)})`,
        impactNis: bBasketTaxSaved,
        monthlyBoost: (spouseBClawbackBurn / 180) * bPostTax + (bSevEx / PARAMS_2026.conversionFactor),
        severity: 'high',
        detail: `הימנעות ממשיכת ${fmt(bSevEx)} פיצויים פטורים אצל בן/בת הזוג מונעת שריפת ${fmt(spouseBClawbackBurn)} מהסל השני.`,
        who: 'מחלקת שכר של בן/בת הזוג + פקיד שומה',
        form: 'טופס 161 (רצף קצבה) + טופס 161ד נפרד לבן/בת הזוג',
        letter: `שלום רב,\\nאבקש לסמן בחלק ב׳ של טופס 161 רצף קצבה על הפיצויים הפטורים (${fmt(bSevEx)}) לשמירת סל הפטור האישי המלא לפי סעיף 9א.`,
      });
    }
    const rateDiff = Math.abs(postTax - bPostTax);
    if (rateDiff > 0.01) {
      const lowerName = bPostTax < postTax ? 'בן/בת הזוג (ב׳)' : 'בן הזוג הראשי (א׳)';
      const lowRate = Math.min(postTax, bPostTax);
      const highRate = Math.max(postTax, bPostTax);
      const arbSavings15y = Math.max(24000, Math.min(liquid, 300000) * nomRet) * rateDiff * 15;
      actions.push({
        id: 'couple-arbitrage',
        law: 'פיצול מקלטי מס בין בני זוג',
        leanProof: 'IlPension.CouplesOpt.splittingToLowerTaxSpouseSaves',
        title: `נתב הפקדות והכנסות חייבות ל${lowerName} (מדרגת ${Math.round(lowRate*100)}% במקום ${Math.round(highRate*100)}%)`,
        impactNis: arbSavings15y,
        monthlyBoost: arbSavings15y / 180,
        severity: 'high',
        detail: `פער של ${Math.round(rateDiff*100)}% במדרגת המס בפרישה חוסך כ-${fmt(arbSavings15y)} על פני 15 שנה.${bRetire >= 60 && bMonthlyPension >= PARAMS_2026.minimalPensionThreshold ? ' בן/בת הזוג עומד/ת גם בתנאי תיקון 190.' : ''}`,
        who: 'בתי ההשקעות / הבנק (פתיחת חשבון על שם בן הזוג במדרגה הנמוכה)',
        form: 'הפקדות גמל להשקעה / תיקון 190 על שם בן הזוג בעל שיעור המס הנמוך',
        letter: `הנחיה לביצוע: בעת פתיחת קופת גמל להשקעה או הפקדה לתיקון 190, יש לרשום את החשבון על שם ${lowerName} כדי ליהנות ממדרגת מס של ${Math.round(lowRate*100)}% בפרישה.`,
      });
    }
  }

  // 4. Amendment 190 (Pre-retirement 50+ mode)
  const remLiquid = Math.max(0, liquid - gmlCapTotal);
  const eligible190 = retireAge >= 60 && baseMonthlyPension >= PARAMS_2026.minimalPensionThreshold;
  if (!isAccumulator && remLiquid > PARAMS_2026.amendment190LockedTier) {
    const amFinal = remLiquid * Math.pow(1 + nomRet, horizon);
    const amNomGain = Math.max(0, amFinal - remLiquid);
    const amInflPart = remLiquid * (Math.pow(1 + infl, horizon) - 1);
    const amRealGain = Math.max(0, amNomGain - amInflPart);
    const tax190Lump = amNomGain * 0.15;
    const taxStdReal = amRealGain * 0.25;
    const lowInflBeats = 3 * amNomGain < 5 * amRealGain;
    actions.push({
      id: 'am190',
      law: 'תיקון 190 (סעיפים 9א ו-125ג(ג))',
      leanProof: 'IlPension.RetirementOpt.amendment190BeatsRealTaxWhenLowInflation',
      title: eligible190 ? `הפקד ${fmt(remLiquid)} לתיקון 190 (${lowInflBeats ? '15% נומינלי או 0% כקצבה' : '0% מס כקצבה מוכרת'})` : `תיקון 190 (נדרשת קצבה מזערית של ${fmt(PARAMS_2026.minimalPensionThreshold)})`,
      impactNis: eligible190 ? taxStdReal : 0,
      monthlyBoost: eligible190 ? (amFinal / PARAMS_2026.conversionFactor) : 0,
      severity: eligible190 ? 'high' : 'warn',
      detail: eligible190
        ? `במשיכה הונית: 15% נומינלי = ${fmt(tax190Lump)} מול 25% ריאלי = ${fmt(taxStdReal)}. בהמרה לקצבה מוכרת: 0% מס לכל החיים. זכור: ${fmt(PARAMS_2026.amendment190LockedTier)} ראשונים נעולים לקצבה.`
        : `הקצבה הצפויה (${fmt(baseMonthlyPension)}) נמוכה מהקצבה המזערית (${fmt(PARAMS_2026.minimalPensionThreshold)}).`,
      who: 'בית השקעות (פתיחת קופת גמל במעמד עצמאי לפי תיקון 190)',
      form: 'טופס הצטרפות לקופת גמל + אישור קבלת קצבה מזערית (3 תלושי קצבה אחרונים בעת משיכה)',
      letter: `שלום רב,\\nאבקש לפתוח קופת גמל להפקדה חד-פעמית לפי תיקון 190 בסך ${fmt(remLiquid)} בדמי ניהול מצבירה של עד 0.60% (ערך השוואה של הכלי, בלי מקור רשמי).\\nאודה לקבלת טפסי ההצטרפות והאישור כי הכספים יסווגו כ"תשלומים פטורים" לקצבה מוכרת.`,
    });
  }

  // 5. §45a / §47 Uninsured salary
  const annualUninsured = Math.min(uninsured, PARAMS_2026.taxCap47) * 12;
  const maxSelfDeposit = annualUninsured * 0.16;
  const annualTaxSave47 = (annualUninsured * 0.05 * 0.35) + (annualUninsured * 0.11 * curTax);
  const totalTaxSave47 = annualTaxSave47 * depositYears;
  if (uninsured > 0 && curTax > 0) {
    actions.push({
      id: 'sec47',
      law: 'סעיפים 45א ו-47 (עמית מוטב על שכר לא מבוטח)',
      leanProof: 'IlPension.TaxBenefits.section45aCreditUpperBound',
      title: `בצע הפקדה עצמאית של ${fmt(maxSelfDeposit)} בדרך כלל עד סוף השנה, ודאו מול הקופה`,
      impactNis: totalTaxSave47,
      monthlyBoost: (maxSelfDeposit * depositYears) / PARAMS_2026.conversionFactor,
      severity: 'medium',
      detail: `ניצול זיכוי 35% וניכוי במדרגת ${Math.round(curTax*100)}% על שכר לא מבוטח חוסך ${fmt(annualTaxSave47)} בכל שנה.`,
      who: 'קרן הפנסיה שלך + רשות המסים (דוח שנתי או תיאום מס)',
      form: 'אישור שנתי (טופס 867 / אישור הפקדה לפי §47) + דוח להחזר מס (טופס 135)',
      letter: `שלום רב,\\nאבקש לבצע הפקדה עצמאית במעמד עמית מוטב בסך ${fmt(maxSelfDeposit)} (בדרך כלל עד סוף השנה, ודאו מול הקופה) עבור רכיבי שכר לא מבוטחים, ולקבל אישור מס לפי סעיפים 45א ו-47 להגשה למס הכנסה.`,
    });
  }

  // 5b. Accumulator (Age 22-49) Lean-verified levers
  if (isAccumulator && WORK_STATUS === 'employee' && salary >= 1000) {
    const insured45a = Math.min(salary, PARAMS_2026.taxCap47);
    const extraAnnual6To7 = insured45a * 12 * 0.01;
    const annualCredit6To7 = extraAnnual6To7 * 0.35;
    const horizonAcc = Math.min(25, Math.max(1, yearsToRetire));
    actions.push({
      id: 'acc-6to7',
      law: 'סעיף 45א: הגדלת הפקדת עובד מ-6% ל-7%',
      leanProof: 'IlPension.YearEndRoi.upgrade6To7SavesTax',
      title: `הגדל הפקדת עובד מ-6% ל-7% וקבל זיכוי מס אוטומטי של ${fmt(annualCredit6To7)} בשנה`,
      impactNis: annualCredit6To7 * horizonAcc,
      monthlyBoost: (extraAnnual6To7 * horizonAcc) / PARAMS_2026.conversionFactor,
      severity: 'high',
      detail: `תוספת של ${fmt(extraAnnual6To7 / 12)} בחודש בלבד מגדילה את הצבירה הפנסיונית ומזכה ב-35% זיכוי מס מיידי בתלוש (חיסכון של ${fmt(annualCredit6To7 * horizonAcc)} ל-${horizonAcc} שנה).`,
      who: 'מחלקת שכר / משאבי אנוש אצל המעסיק',
      form: 'בקשה בכתב לעדכון ניכוי תגמולי עובד ל-7%',
      letter: `שלום רב,\\nאבקש להגדיל את שיעור הפקדת תגמולי העובד שלי לקרן הפנסיה מ-6% ל-7% החל מהמשכורת הקרובה, לניצול מלא של זיכוי המס לפי סעיף 45א לפקודת מס הכנסה.`,
    });
  }
  if (isAccumulator && !COUPLE_MODE) {
    actions.push({
      id: 'acc-survivors-waiver',
      law: 'תקנון תקני לקרן פנסיה (חוזר רשות שוק ההון, §33)',
      leanProof: 'Gen.Instruments.allFourLayersCovered',
      title: 'רווק/ה ללא ילדים? ויתור על ביטוח שארים (כל 24 חודש) מגדיל ישירות את הצבירה',
      impactNis: Math.round(salary * 0.008 * 12 * Math.min(10, depositYears)),
      monthlyBoost: 0,
      severity: 'medium',
      detail: 'ברירת המחדל בקרן פנסיה גובה עלות ביטוח שארים גם מרווקים ללא תלויים. הצהרה דיגיטלית דו-שנתית מעבירה 100% מעלות הכיסוי ישירות לחיסכון.',
      who: 'האזור האישי של קרן הפנסיה',
      form: 'טופס הצהרת ויתור על כיסוי שארים לרווק/ה (תוקף ל-24 חודשים)',
      letter: `שלום רב,\\nבהיותי רווק/ה ללא ילדים תלויים, אבקש לעדכן ויתור על כיסוי ביטוח שארים בקרן הפנסיה שלי בהתאם לתקנון התקני, כך שמלוא הסכום יופנה לצבירת החיסכון.`,
    });
  }

  // 6. Mislaka Fee Optimization (Accumulation + Deposit + Dormant Funds)
  if (MISLAKA_STATE.excessAnnualFee > 0) {
    const feeSavingsHorizon = isAccumulator && MISLAKA_STATE.compoundDrag25y > 0
      ? MISLAKA_STATE.compoundDrag25y
      : MISLAKA_STATE.excessAnnualFee * depositYears;
    actions.push({
      id: 'mislaka-fees',
      law: 'תקנות דמי ניהול 2012 + חוזר קרנות נבחרות 2024–2029',
      leanProof: MISLAKA_STATE.dormantCount > 0 ? 'IlPension.FeeCompounding.defaultFundBeatsDormantMaxFee' : 'IlPension.FeeCompounding.lowerTotalFeesReducesDrag',
      title: MISLAKA_STATE.dormantCount > 0
        ? `אחד ${MISLAKA_STATE.dormantCount} קופות לא פעילות והוזל דמי ניהול — חיסכון של ${fmt(MISLAKA_STATE.excessAnnualFee)} בשנה`
        : `הוזל דמי ניהול (צבירה + הפקדה) וחסוך ${fmt(MISLAKA_STATE.excessAnnualFee)} בכל שנה`,
      impactNis: feeSavingsHorizon,
      monthlyBoost: feeSavingsHorizon / PARAMS_2026.conversionFactor,
      severity: 'high',
      detail: `חשבונית דמי הניהול השנתית שלך: ${fmt(MISLAKA_STATE.annualFeeInvoice || MISLAKA_STATE.excessAnnualFee)}. שחיקה מצטברת ל-25 שנה (בריבית דריבית 5.5%): ${fmt(MISLAKA_STATE.compoundDrag25y || feeSavingsHorizon)}. 0.22% = תקרת דמי הניהול בקרנות הנבחרות (1% מההפקדה). 0.50% ו-0.60% הם ערכי השוואה של הכלי, בלי מקור רשמי.`,
      who: 'מחלקת שימור לקוחות של קרן הפנסיה / בית ההשקעות',
      form: 'בקשת עדכון דמי ניהול בכתב + טופס איחוד קופות לא פעילות (תקנות העברת כספים 2008)',
      letter: `שלום רב,\\nאבקש לעדכן את דמי הניהול בקרן הפנסיה לתקרת דמי הניהול בקרנות הנבחרות: 0.22% מהצבירה ו-1% מההפקדה.\\n0.50% ו-0.60% הם ערכי השוואה של הכלי, בלי מקור רשמי. אבקש הצעה בכתב גם בשאר הקופות, ולאחד קופות לא פעילות בתוך 5 ימי עסקים, אחרת אעביר בקשת ניוד.`,
    });
  }

  // 6b. Drawdown Order Simulator
  function simulateDrawdown(order, initCash, initTaxable, initHish, annualNeed, years, rNom, rInfl) {
    let cash = initCash, taxBal = initTaxable, taxBasis = initTaxable, hish = initHish;
    const cashRate = Math.max(0.015, rInfl + 0.005);
    let totalTaxPaid = 0;
    for (let y = 0; y < years; y++) {
      const cashGain = cash * cashRate;
      const cashTax = cashGain * 0.15;
      cash += cashGain - cashTax;
      totalTaxPaid += cashTax;
      taxBal = taxBal * (1 + rNom);
      taxBasis = taxBasis * (1 + rInfl);
      hish = hish * (1 + rNom);
      let need = annualNeed;
      for (const b of order) {
        if (need <= 0) break;
        if (b === 'cash' && cash > 0) {
          const take = Math.min(cash, need); cash -= take; need -= take;
        } else if (b === 'taxable' && taxBal > 0) {
          const realGainRatio = Math.max(0, (taxBal - taxBasis) / taxBal);
          const effTaxRate = 0.25 * realGainRatio;
          const grossTake = Math.min(taxBal, need / Math.max(0.5, 1 - effTaxRate));
          const taxHere = grossTake * effTaxRate;
          taxBasis = taxBasis * ((taxBal - grossTake) / taxBal);
          taxBal -= grossTake; totalTaxPaid += taxHere; need -= (grossTake - taxHere);
        } else if (b === 'hishtalmut' && hish > 0) {
          const take = Math.min(hish, need); hish -= take; need -= take;
        }
      }
    }
    return { endingWealth: cash + taxBal + hish, totalTaxPaid };
  }

  const dHish = Math.max(0, numVal('d-hishtalmut', 0));
  const dTaxable = Math.max(0, numVal('d-taxable', 0));
  const dCash = Math.max(0, numVal('d-cash', 0));
  const dAnnualNeed = Math.max(0, numVal('d-monthly', 0) * 12);
  const dYears = Math.max(1, numVal('d-years', 15));
  const simOpt = simulateDrawdown(['cash', 'taxable', 'hishtalmut'], dCash, dTaxable, dHish, dAnnualNeed, dYears, nomRet, infl);
  const simNaive = simulateDrawdown(['hishtalmut', 'cash', 'taxable'], dCash, dTaxable, dHish, dAnnualNeed, dYears, nomRet, infl);
  const drawdownNetGain = Math.max(0, simOpt.endingWealth - simNaive.endingWealth);
  const drawdownTaxSaved = Math.max(0, simNaive.totalTaxPaid - simOpt.totalTaxPaid);

  document.getElementById('drawdown-summary').innerHTML =
    `סדר ממוטב: הון נותר <strong>${fmt(simOpt.endingWealth)}</strong> · משיכת השתלמות קודם: <strong>${fmt(simNaive.endingWealth)}</strong> · <span class="status-ok">רווח נטו: ${fmtGain(drawdownNetGain)}</span> (חיסכון מס: ${fmt(drawdownTaxSaved)}).`;

  if (dHish > 0 && drawdownNetGain > 0) {
    actions.push({
      id: 'drawdown-order',
      law: 'סעיף 9(16א): סדר משיכת נכסים בפרישה',
      leanProof: 'IlPension.DrawdownOrder.drawTaxableBeforeHishtalmutDominates',
      title: `משוך פיקדונות ותיק חייב במס קודם, ושמור את קרן ההשתלמות (${fmt(dHish)}) אחרונה`,
      impactNis: drawdownNetGain,
      monthlyBoost: drawdownNetGain / (dYears * 12),
      severity: 'high',
      detail: `לאורך ${dYears} שנות משיכה, השארת קרן ההשתלמות לצבירה פטורה מוסיפה ${fmt(drawdownNetGain)} להון הנותר וחוסכת ${fmt(drawdownTaxSaved)} במס.`,
      who: 'הוראה עצמית בניהול החשבון שלך',
      form: 'אין צורך בטופס. משוך לפי הסדר: 1. פיקדונות, 2. תיק השקעות חייב במס, 3. קרן השתלמות בסוף.',
      letter: `כלל עבודה לפרישה:\\n1. שלב ראשון: משיכה מפיקדונות ומזומן (${fmt(dCash)}).\\n2. שלב שני: מימוש הדרגתי מתיק ההשקעות החייב במס (${fmt(dTaxable)}).\\n3. שלב אחרון בלבד: משיכה מקרן ההשתלמות הפטורה ממס רווחי הון (${fmt(dHish)}).`,
    });
  }

  // 6b2. Whole-Portfolio Asset Location Optimizer (Israeli One-Portfolio Rule)
  const alTargetEq = Math.min(100, Math.max(0, numVal('al-target-eq', 60))) / 100;
  const alCurExemptEq = Math.min(100, Math.max(0, numVal('al-exempt-eq', 40))) / 100;
  const alHorizon = Math.max(1, numVal('al-horizon', 20));
  const alExemptPool = dHish;
  const alTaxablePool = dTaxable + dCash;
  const alMisplaced = Math.min(alExemptPool * Math.max(0, 1 - alCurExemptEq), alTaxablePool * alTargetEq);
  if (alExemptPool > 0 && alTaxablePool > 0) {
    const rEq = Math.max(nomRet + 0.015, 0.07);
    const rBond = Math.max(infl, 0.02);
    // Compare 20y net wealth of optimal placement (equities in exempt, bonds in taxable) vs inverted
    const eqExemptEnd = alMisplaced * Math.pow(1 + rEq, alHorizon);
    const bondTaxableGain = alMisplaced * (Math.pow(1 + rBond, alHorizon) - 1);
    const bondTaxableEnd = alMisplaced + bondTaxableGain * 0.85;
    const optPairEnd = eqExemptEnd + bondTaxableEnd;

    const bondExemptEnd = alMisplaced * Math.pow(1 + rBond, alHorizon);
    const eqTaxableNomGain = alMisplaced * (Math.pow(1 + rEq, alHorizon) - 1);
    const eqTaxableInfl = alMisplaced * (Math.pow(1 + infl, alHorizon) - 1);
    const eqTaxableRealGain = Math.max(0, eqTaxableNomGain - eqTaxableInfl);
    const eqTaxableEnd = alMisplaced + eqTaxableNomGain - eqTaxableRealGain * 0.25;
    const invPairEnd = bondExemptEnd + eqTaxableEnd;

    const alNetAdvantage = Math.max(0, optPairEnd - invPairEnd);
    const optExemptEqPct = Math.round(Math.min(1, ((alExemptPool + alTaxablePool) * alTargetEq) / alExemptPool) * 100);
    const alSummaryEl = document.getElementById('al-summary');
    if (alSummaryEl) {
      alSummaryEl.innerHTML = alMisplaced > 5000
        ? `זוהתה הטיה ("טעות בתיה"): כ-${fmt(alMisplaced)} של אג״ח/סולידי יושבים במעטפה הפטורה במקום מניות. העברת המניות לקה״ש (${optExemptEqPct}% מניות) ואג״ח לתיק החייב מוסיפה <span class="status-ok">${fmtGain(alNetAdvantage)} נטו</span> ל-${alHorizon} שנה. <em>(אזהרה: לעולם לא להחזיק קרן נאמנות חייבת בתוך חשבון פטור; ב-IRA להעדיף קרן אירית צוברת על ETF אמריקני מחלק.)</em>`
        : `<span class="status-ok">מיקום הנכסים שלך מיטבי:</span> המניות מרוכזות במעטפה הפטורה (0% מס) והאג״ח בתיק החייב (15% נומינלי).`;
    }
    if (alMisplaced > 5000 && alNetAdvantage > 1000) {
      actions.push({
        id: 'asset-location',
        law: 'עיקרון "תיק השקעות אחד" (§9(16א) מול §91 ו-§125ג)',
        leanProof: 'IlPension.AssetLocation.equityInExemptDominates',
        title: `העבר את קרן ההשתלמות למסלול מנייתי (${optExemptEqPct}%) ורכז אג״ח בתיק החייב (${fmtGain(alNetAdvantage)})`,
        impactNis: alNetAdvantage,
        monthlyBoost: alNetAdvantage / (alHorizon * 12),
        severity: 'high',
        detail: `בישראל מניות ממוסות ב-25% ריאלי ואג״ח ב-15% נומינלי. הצבת ${fmt(alMisplaced)} מניות במעטפה פטורה במקום בתיק חייב מוסיפה ${fmt(alNetAdvantage)} נטו על פני ${alHorizon} שנה (מבלי לשנות את רמת הסיכון הכוללת של התיק!).`,
        who: 'האזור האישי של קרן ההשתלמות (שינוי מסלול ללא אירוע מס)',
        form: 'בקשת מעבר מסלול למסלול מחקה מדד מניות (ללא אירוע מס וללא פגיעה בוותק)',
        letter: `שלום רב,\\nאבקש להעביר את מלוא היתרה וההפקדות העתידיות בקרן ההשתלמות שלי למסלול מחקה מדד מניות עולמי / S&P 500 בדמי ניהול של עד 0.50% (ערך השוואה של הכלי, בלי מקור רשמי), ללא אירוע מס ותוך שמירת הוותק הקיים.`,
      });
    }
  }

  // 6b3. Two-Stage FIRE Bridge, Liquid Net Worth & Pension Insurance Overlap (CMA Bylaws §23/§33)
  const fbExpenses = Math.max(1000, numVal('fb-expenses', 12000));
  const fbFireAge = Math.min(60, Math.max(age, numVal('fb-fire-age', 50)));
  const fbPartTime = Math.max(0, numVal('fb-parttime', 4000));
  const fbPrivateLife = Math.max(0, numVal('fb-private-life', 1500000));
  const liquidNetWorth = dHish + dTaxable + dCash;
  const totalNetWorth = liquidNetWorth + pensionBal;
  const liquidMonths = Math.round((liquidNetWorth / fbExpenses) * 10) / 10;
  const totalMonths = Math.round((totalNetWorth / fbExpenses) * 10) / 10;
  const bridgeYears = Math.max(0, 60 - fbFireAge);
  const bridgeMonthlyGap = Math.max(0, fbExpenses - fbPartTime);
  const bridgeNeeded = bridgeMonthlyGap * bridgeYears * 12;
  const bridgeSavedByBarista = Math.min(fbExpenses, fbPartTime) * bridgeYears * 12;
  const insuredSalEst = Math.min(salary, PARAMS_2026.avgWage * 2);
  const disabilityCover = Math.round(insuredSalEst * 0.75);
  const cushion90d = Math.round(salary * 3);
  const survivorsCapVal = Math.round(insuredSalEst * 0.60 * 300);
  const replacementRatioPct = salary > 0 ? Math.round((baseMonthlyPension / salary) * 100) : 0;

  const fbSummaryEl = document.getElementById('fb-summary');
  if (fbSummaryEl) {
    fbSummaryEl.innerHTML =
      `שווי נקי כולל: <strong>${fmt(totalNetWorth)}</strong> (${totalMonths} חודשי מחייה) · <strong>שווי נקי נזיל: ${fmt(liquidNetWorth)} (${liquidMonths} חודשי מחייה)</strong> · ` +
      (bridgeYears > 0 ? `גשר נזיל לגיל 60 (${bridgeYears} שנים): ${fmt(bridgeNeeded)} (עבודה חלקית חוסכת ${fmt(bridgeSavedByBarista)}). ` : '') +
      `ביטוח בפנסיה: אכ״ע ${fmt(disabilityCover)}/חודש (כרית 90 יום נדרשת: ${fmt(cushion90d)}), ערך שארים מהוון: ${fmt(survivorsCapVal)}, שיעור תחלופה צפוי: <strong>${replacementRatioPct}%</strong>.`;
  }
  if (isAccumulator && bridgeYears > 0 && bridgeSavedByBarista > 0) {
    actions.push({
      id: 'fire-bridge',
      law: 'פרישה דו-שלבית (FIRE Bridge) וכלל 300×',
      leanProof: 'IlPension.FireBridge.baristaIncomeReducesBridgeNeed',
      title: `גשר נזיל לגיל 60: נדרשים ${fmt(bridgeNeeded)} (הון נזיל נוכחי: ${liquidMonths} חודשי מחייה)`,
      impactNis: bridgeSavedByBarista,
      monthlyBoost: fbPartTime,
      severity: 'medium',
      detail: `שלב א׳ (גיל ${fbFireAge} עד 60) ממומן מהון נזיל בלבד (${fmt(liquidNetWorth)}); שלב ב׳ (60+) ממומן מהפנסיה וביטוח לאומי. הכנסה חלקית של ${fmt(fbPartTime)}/חודש מקטינה את הון הגשר ב-${fmt(bridgeSavedByBarista)}. זכור: כל 1,000 ₪ קיצוץ בהוצאה חוסך 300,000 ₪ ביעד ה-FIRE.`,
      who: 'תכנון תזרים אישי (הפרדת תיק נזיל מהפנסיה)',
      form: 'אין צורך בטופס — בניית כרית נזילה (קה״ש + תיק חייב) לצד מסלול מנייתי בפנסיה',
      letter: `תוכנית פרישה דו-שלבית:\\n- שווי נקי נזיל נוכחי: ${fmt(liquidNetWorth)} (${liquidMonths} חודשי מחייה).\\n- יעד גשר עד גיל 60: ${fmt(bridgeNeeded)} (עם הכנסה חלקית של ${fmt(fbPartTime)}/חודש).\\n- כרית חירום ל-90 ימי המתנה באכ״ע: ${fmt(cushion90d)}.`,
    });
  }
  if (COUPLE_MODE && fbPrivateLife > 0 && survivorsCapVal > 0 && (survivorsCapVal + fbPrivateLife) > fbExpenses * 300) {
    const redundantCover = Math.min(fbPrivateLife, Math.max(0, (survivorsCapVal + fbPrivateLife) - fbExpenses * 300));
    const estAnnualPremiumSaved = Math.round((redundantCover / 100000) * 180);
    if (redundantCover >= 200000) {
      actions.push({
        id: 'insurance-overlap',
        law: 'תקנון תקני לקרן פנסיה (§23 נכות, §33 שארים)',
        leanProof: 'IlPension.FireBridge.survivorsOffsetReducesPrivateLifeInsurance',
        title: `בדוק כפל ביטוח חיים: קצבת השארים בפנסיה שווה ~${fmt(survivorsCapVal)} (עודף של ~${fmt(redundantCover)})`,
        impactNis: estAnnualPremiumSaved * Math.min(15, depositYears),
        monthlyBoost: estAnnualPremiumSaved / 12,
        severity: 'medium',
        detail: `קרן הפנסיה כבר כוללת קצבת שארים של 60% לאלמן/ה לכל החיים (\\u200e+40% לילדים עד 21), בשווי מהוון של ~${fmt(survivorsCapVal)}. קיזוז הכיסוי הקיים מול ביטוח הריסק הפרטי (${fmt(fbPrivateLife)}) מונע ביטוח יתר ופרמיה מיותרת של ~${fmt(estAnnualPremiumSaved)}/שנה.`,
        who: 'חברת הביטוח שבה מנוהל ביטוח החיים הפרטי (ריסק)',
        form: 'בדיקת דוח הר הביטוח + בקשת התאמת סכום ביטוח חיים פרטי',
        letter: `שלום רב,\\nלאחר שקלול קצבת השארים הקיימת בקרן הפנסיה שלי (שווי מהוון ~${fmt(survivorsCapVal)}), אבקש לבחון הקטנת סכום ביטוח החיים הפרטי (ריסק) בהתאם לפער הכיסוי האמיתי בלבד.`,
      });
    }
  }

  // 6b4. Sprint 4: 50% Crash Stress Test, Switch Break-Even, Exit Tax §100a & §125d
  const s4CrashEq = Math.min(100, Math.max(0, numVal('s4-crash-eq', 54)));
  const s4FundBal = Math.max(0, numVal('s4-fund-bal', 0));
  const s4FundGain = Math.max(0, numVal('s4-fund-gain', 0));
  const s4FeeDiff = Math.max(0, numVal('s4-fee-diff', 0.7)) / 100;
  const s4ExitGain = Math.max(0, numVal('s4-exit-gain', 0));
  const s4Born1948 = document.getElementById('s4-born1948') && document.getElementById('s4-born1948').checked;
  const crashDropNis = Math.round((totalNetWorth * s4CrashEq) / 200);
  const crashDropPct = Math.round((s4CrashEq / 2) * 10) / 10;
  const s4Notes = [
    `מבחן לחץ (מפולת 50% במניות בחשיפה ${s4CrashEq}%): ירידה צפויה של <strong class="status-warn">\\u200e-${fmt(crashDropNis)} (\\u200e-${crashDropPct}%)</strong> מהשווי הכולל.`,
    `שחיקת תקרה קפואה: תקרת קה״ש שכיר (18,854 ₪ מוקפאת מ-2004) שווה כיום ~12,653 ₪ ריאלית (\\u200e-49%).`
  ];
  if (s4FundBal > 0 && s4FeeDiff > 0) {
    const swTaxCost = Math.round(s4FundGain * 0.25);
    const swAnnualSave = Math.round(s4FundBal * s4FeeDiff);
    const swBreakEvenYrs = swAnnualSave > 0 ? Math.ceil(swTaxCost / swAnnualSave) : 99;
    const swHorizon = Math.max(10, depositYears);
    const swNetGain = swAnnualSave * swHorizon - swTaxCost;
    s4Notes.push(`החלפת קרן יקרה: מס מכירה ${fmt(swTaxCost)} מול חיסכון ${fmt(swAnnualSave)}/שנה → נקודת איזון: <strong>${swBreakEvenYrs} שנים</strong>.`);
    if (swNetGain > 0) {
      actions.push({
        id: 's4-switch-fund',
        law: 'נקודת איזון להחלפת קרן יקרה (§91 מול דמי ניהול)',
        leanProof: 'IlPension.AdvancedTax.switchBeatsHoldWhenHorizonLongEnough',
        title: `החלף את הקרן שהעלתה דמי ניהול — החזר מס המכירה תוך ${swBreakEvenYrs} שנים (${fmtGain(swNetGain)})`,
        impactNis: swNetGain,
        monthlyBoost: swAnnualSave / 12,
        severity: 'medium',
        detail: `תשלום ${fmt(swTaxCost)} מס רווחי הון היום נמחק ע״י חיסכון של ${fmt(swAnnualSave)}/שנה בדמי ניהול תוך ${swBreakEvenYrs} שנים, ומניב רווח נטו של ${fmt(swNetGain)} ל-${swHorizon} שנה.`,
        who: 'חשבון המסחר / הבנק שלך',
        form: 'מכירת הקרן היקרה ורכישת קרן מחקה זולה (מומלץ לקזז מול הפסדי הון קיימים באותה שנה)',
        letter: `הנחיית ביצוע: מכירת ${fmt(s4FundBal)} מהקרן היקרה (מס משוער ${fmt(swTaxCost)}) וניוד לקרן מחקה מדד זולה יותר ב-${(s4FeeDiff*100).toFixed(2)}% לשנה.`,
      });
    }
  }
  if (s4ExitGain > 0) {
    const exitTaxEst = Math.round(s4ExitGain * 0.25);
    s4Notes.push(`מס יציאה (§100א): אומדן חבות מכר רעיוני = <strong class="status-warn">${fmt(exitTaxEst)}</strong> (ניתן לבחור דחייה למועד המכירה בפועל).`);
    actions.push({
      id: 's4-exit-tax',
      law: 'סעיף 100א לפקודת מס הכנסה (מס יציאה בניתוק תושבות)',
      leanProof: 'IlPension.AdvancedTax.exitTaxBoundedByQuarterOfGain',
      title: `תכנון רילוקיישן (§100א): היערך לחבות מס יציאה של ~${fmt(exitTaxEst)} או דחייה למימוש`,
      impactNis: exitTaxEst,
      monthlyBoost: 0,
      severity: 'warn',
      detail: `בעת ניתוק תושבות מישראל חל "מכר רעיוני" על התיק הנזיל (${fmt(s4ExitGain)} רווח ריאלי → ~${fmt(exitTaxEst)} מס). ניתן לבחור בדחיית תשלום המס למועד המכירה בפועל בכפוף לדיווח.`,
      who: 'רואה חשבון / מומחה מיסוי בינלאומי + רשות המסים',
      form: 'טופס 1348 (הצהרת תושבות) + בחירת מסלול תשלום/דחייה לפי §100א',
      letter: `שלום לרואה החשבון,\\nלקראת ניתוק תושבות מס, אבקש לבחון את אופן הדיווח והבחירה בדחיית תשלום מס היציאה לפי סעיף 100א על רווח ריאלי צבור של ~${fmt(s4ExitGain)}.`,
    });
  }
  if (s4Born1948) {
    const cap125d = COUPLE_MODE ? 18360 : 15000;
    const annual125dSave = Math.round(cap125d * 0.25);
    s4Notes.push(`פטור §125ד (ילידי 1948 ומטה): פטור שנתי על רווח של ${fmt(cap125d)} = חיסכון של <span class="status-ok">${fmt(annual125dSave)}/שנה</span>.`);
    actions.push({
      id: 's4-sec125d',
      law: 'סעיף 125ד לפקודת מס הכנסה (פטור רווחי הון לילידי 1948 ומטה)',
      leanProof: 'IlPension.AdvancedTax.sec125dSavesPositiveTax',
      title: `בצע "מכירה רעיונית" שנתית בפוליסת חיסכון/פיקדון וחסוך ${fmt(annual125dSave)} במס (§125ד)`,
      impactNis: annual125dSave * 10,
      monthlyBoost: annual125dSave / 12,
      severity: 'high',
      detail: `ילידי 1948 ומטה זכאים לפטור שנתי ממס רווחי הון עד ${fmt(cap125d)} (${COUPLE_MODE ? 'זוג' : 'יחיד'}) ללא תלות בקצבה. נדרש מימוש/אישור שנתי והגשת דוח (טופס 135 — ניתן גם עד 6 שנים אחורה בתוספת 4% ריבית פטורה).`,
      who: 'חברת הביטוח / הבנק + רשות המסים',
      form: 'אישור 867 + טופס 135 להחזר מס (עד 6 שנים אחורה)',
      letter: `שלום רב,\\nבהיותי זכאי/ת להטבת סעיף 125ד (יליד/ת 1948 ומטה), אבקש לבצע מימוש רעיוני שנתי לצורך ניצול תקרת הפטור השנתית (${fmt(cap125d)}) ולהנפיק אישור 867 מתאים.`,
    });
  }
  const s4SummaryEl = document.getElementById('s4-summary');
  if (s4SummaryEl) s4SummaryEl.innerHTML = s4Notes.join(' · ');

  // 6c. Self-Employed & Owner (with Lean-verified Year-End Equivalent Market Return & NI savings)
  if (WORK_STATUS === 'self') {
    const sProfit = Math.max(0, numVal('s-profit', 0));
    const halfAvg = 165228 / 2;
    const mandatory = Math.min(sProfit, halfAvg) * 0.0445 + Math.max(0, Math.min(sProfit, 165228) - halfAvg) * 0.1255;
    const eligPen = Math.min(sProfit, 232800);
    const optDeposit = eligPen * 0.165;
    const annualPenIncomeTaxSave = eligPen * (0.055 * 0.35 + 0.11 * curTax);
    // National Insurance §345 saving on the 11% deductible portion (16.23% above 60% avg wage, 5.97% below)
    const niRate = sProfit > 99137 ? 0.1623 : 0.0597;
    const annualNiSave = (eligPen * 0.11) * niRate;
    const annualPenTotalSave = annualPenIncomeTaxSave + annualNiSave;
    const equivGrossGain = (4 * annualPenTotalSave) / 3;
    const equivReturnPct = optDeposit > 0 ? Math.round((equivGrossGain / optDeposit) * 1000) / 10 : 0;
    const hishDeduct = Math.min(sProfit, 293397) * 0.045;
    const annualHishTaxSave = hishDeduct * curTax;
    const annualTotalAll = annualPenTotalSave + annualHishTaxSave;
    const totalSelfTaxSave = annualTotalAll * depositYears;
    document.getElementById('self-summary').innerHTML =
      `חובת הפקדה: ${fmt(mandatory)} · אופטימלי 16.5%: ${fmt(optDeposit)} · חיסכון שנתי (מס + בט״ל): <span class="status-ok">${fmt(annualTotalAll)}</span> · תשואה מקבילה בבורסה (ללא סיכון): <strong class="delta-pos">${equivReturnPct}% ברוטו</strong>`;
    actions.push({
      id: 'self-opt',
      law: 'עצמאי: סעיפים 45א, 47, 17(5א) וביטוח לאומי §345',
      leanProof: 'IlPension.YearEndRoi.equivGrossExceedsTaxSaved',
      title: `הפקד ${fmt(optDeposit)} לפנסיה (שקול ל-${equivReturnPct}% תשואה ברוטו בבורסה!) + 20,566 ₪ לקה״ש בדרך כלל עד סוף השנה, ודאו מול הקופה`,
      impactNis: totalSelfTaxSave,
      monthlyBoost: (optDeposit * depositYears) / PARAMS_2026.conversionFactor,
      severity: 'high',
      detail: `חיסכון מיידי של ${fmt(annualPenIncomeTaxSave)} במס הכנסה + ${fmt(annualNiSave)} בביטוח לאומי + ${fmt(annualHishTaxSave)} בקה״ש = ${fmt(annualTotalAll)} בשנה. כדי להשיג סכום נטו זהה בבורסה אחרי 25% מס רווחי הון נדרש רווח ברוטו של ${fmt(equivGrossGain)} (${equivReturnPct}% ללא סיכון שוק).`,
      who: 'רואה החשבון שלך + קרן הפנסיה וקרן ההשתלמות',
      form: 'אישורי הפקדה שנתיים לדוח השנתי (טופס 1301) — בדרך כלל עד סוף השנה, ודאו מול הקופה',
      letter: `שלום לרואה החשבון,\\nלקראת סוף שנת המס אבקש לאשר סופית את סכום ההפקדה האופטימלי לפנסיה (${fmt(optDeposit)}) לפי הרווח הצפוי של ${fmt(sProfit)}, למיצוי מלא של ניכוי 11%, זיכוי 5.5% וחיסכון ביטוח לאומי (§345), ולקרן השתלמות עד תקרת הפקדה מוטבת 9(16א)/(16ב) (20,566 ₪).`,
    });
  }

  if (WORK_STATUS === 'owner') {
    const wProfit = Math.max(0, numVal('w-profit', 0));
    const wSev = Math.max(0, numVal('w-sev', 0));
    const surtax = document.getElementById('w-surtax').checked;
    const divNetRate = surtax ? 0.5005 : 0.5390;
    const divEffTax = Math.round((1 - divNetRate) * 10000) / 100;
    const netDiv = wProfit * divNetRate;
    const netPen = wProfit * (1 - postTax);
    const annualAdv = Math.max(0, netPen - netDiv);
    const totalAdv = annualAdv * depositYears;
    const excessSev = Math.max(0, wSev - 13750);
    const excessSevPenalty = excessSev * 0.23;
    document.getElementById('owner-summary').innerHTML = `דיבידנד (${divEffTax}% מס): ${fmt(netDiv)} מול פנסיה מוכרת: <span class="status-ok">${fmt(netPen)}</span> · חריגת פיצויים §32(9): ${excessSev > 0 ? '<span class="status-warn">' + fmt(excessSev) + '</span>' : '<span class="status-ok">אין</span>'}`;
    if (annualAdv > 0) {
      actions.push({
        id: 'owner-pension-vs-div',
        law: 'בעל שליטה: פנסיה מוכרת מול דיבידנד',
        leanProof: 'IlPension.OwnerOpt.companyPensionBeatsDividend',
        title: `נתב ${fmt(wProfit)} בשנה מהחברה לפנסיה מוכרת במקום דיבידנד`,
        impactNis: totalAdv,
        monthlyBoost: (wProfit * depositYears) / PARAMS_2026.conversionFactor,
        severity: 'high',
        detail: `דיבידנד עולה ${divEffTax}% מס אפקטיבי. הפקדה מוכרת מהחברה חוסכת ${fmt(annualAdv)} נטו בכל שנה.`,
        who: 'רואה החשבון של החברה + חשב שכר',
        form: 'החלטת דירקטוריון / עדכון תלוש בעל שליטה להפקדת תגמולי מעסיק (עד 7.5%) וקרן השתלמות (4.5%)',
        letter: `שלום לרואה החשבון,\\nאבקש לעדכן את הפקדות החברה עבורי כבעל שליטה לתקרת תגמולי המעסיק המוכרים וקרן ההשתלמות (4.5% מעסיק + 1.5% עובד), ולהגביל את הפקדת הפיצויים ל-13,750 ₪ בשנה לפי סעיף 32(9).`,
      });
    }
    if (excessSev > 0) {
      actions.push({
        id: 'owner-sev-cap',
        law: 'סעיף 32(9): תקרת פיצויים לבעל שליטה (13,750 ₪ בשנה)',
        leanProof: 'IlPension.OwnerOpt.ownerSeveranceWithinCapZeroExcess',
        title: `הגבל את הפקדת הפיצויים מהחברה ל-13,750 ₪ בשנה`,
        impactNis: excessSevPenalty * depositYears,
        monthlyBoost: 0,
        severity: 'warn',
        detail: `חריגה של ${fmt(excessSev)} מייצרת הוצאה עודפת ומס חברות מיותר של ${fmt(excessSevPenalty)} בכל שנה.`,
        who: 'חשב שכר / רואה חשבון של החברה',
        form: 'התאמת שיעור הפקדת פיצויים בתלוש בעל השליטה',
        letter: `שלום לחשב השכר,\\nאבקש להגביל את הפקדת הפיצויים השנתית מהחברה עבורי לתקרה המוכרת של 13,750 ₪ בשנה לפי סעיף 32(9) ולהעביר את היתרה לתגמולי מעסיק מוכרים.`,
      });
    }
  }

  // 6d. Form 161d 2025-2028 Schedule
  const s161AllocPref = document.getElementById('s161-alloc').value || 'auto';
  const cap9a = PARAMS_2026.qualifyingPensionCap;
  const basket2028 = 180 * 0.67 * cap9a;
  const curMonthlyExemptCap = (curRow.pct / 100) * cap9a;
  const futureTrancheSingle = Math.max(0, basket2028 - fullBasket);
  const futureTrancheTotal = futureTrancheSingle * (COUPLE_MODE ? 2 : 1);
  const futureMonthlyBoost = futureTrancheSingle / 180;
  const chosenAlloc = s161AllocPref === 'auto' ? (baseMonthlyPension > curMonthlyExemptCap ? 'pension' : 'lumpsum') : s161AllocPref;

  document.getElementById('s161-rows').innerHTML = schedule.map(r => {
    const mCap = (r.pct / 100) * cap9a;
    const bsk = 180 * mCap;
    const fut = Math.max(0, basket2028 - bsk);
    const active = r.y === s161Year ? ' style="background:var(--accent-soft);font-weight:700"' : '';
    return `<tr${active}><td>${r.y}${r.y === 2028 ? '+' : ''}</td><td class="num">${r.pct.toFixed(1)}%</td><td class="num">${fmt(mCap)}</td><td class="num">${fmt(bsk)}</td><td class="num ${fut > 0 ? 'delta-pos' : ''}">${fut > 0 ? fmtGain(fut) : 'שיא'}</td></tr>`;
  }).join('');

  document.getElementById('s161-rec').innerHTML = futureTrancheSingle > 0
    ? `תוספת פעימות ${s161Year} עד 2028: <strong class="delta-pos">${fmtGain(futureTrancheTotal)}</strong>. מומלץ לשריין ${chosenAlloc === 'pension' ? 'להגדלת הקצבה החודשית' : 'להיוון חד-פעמי פטור'}.`
    : `משנת 2028 הפטור עומד על שיא המתווה (67.0%, סל מלא של ${fmt(basket2028)}).`;

  if (!isAccumulator && futureTrancheTotal > 0) {
    actions.push({
      id: 'form161d-tranches',
      law: `סעיף 9א (טופס 161ד): שריון פעימות ${s161Year} עד 2028`,
      leanProof: 'IlPension.Form161dSchedule.futureTrancheFrom2026Exact',
      title: chosenAlloc === 'pension'
        ? `סמן בטופס 161ד שריון של ${fmt(futureTrancheTotal)} להגדלת הקצבה`
        : `סמן בטופס 161ד שריון של ${fmt(futureTrancheTotal)} להיוון חד-פעמי פטור`,
      impactNis: futureTrancheTotal * postTax,
      monthlyBoost: chosenAlloc === 'pension' ? (futureMonthlyBoost * postTax) : 0,
      severity: 'medium',
      detail: `אחוז הפטור עולה ל-67% ב-2028. שריון נכון בטופס 161ד חוסך כ-${fmt(futureTrancheTotal * postTax)} במס ללא צורך בהגשה מחדש.`,
      who: 'פקיד שומה (אזור אישי רשות המסים gov.il)',
      form: 'טופס 161ד (בקשה להגדלת פטור עתידית)',
      letter: `הנחיה למילוי טופס 161ד:\\nיש לסמן כי תוספות הפטור העתידיות (פעימות 2027 ו-2028 בסך ${fmt(futureTrancheSingle)} לאדם) ייועדו לטובת ${chosenAlloc === 'pension' ? 'הגדלת שיעור הפטור על הקצבה החודשית המזכה' : 'היוון קצבה פטור ממס'}.`,
    });
  }

  // 6e. All 10 Edge-Case Releases
  const ePre2008 = Math.max(0, numVal('e-pre2008', 0));
  const eRecognized = Math.max(0, numVal('e-recognized', 0));
  const eGfBal = Math.max(0, numVal('e-gf-bal', 0));
  const eGfFactor = Math.max(100, numVal('e-gf-factor', 155));
  const eGfFee = Math.max(0, numVal('e-gf-fee', 1.05)) / 100;
  const eOldFundYears = Math.max(0, numVal('e-oldfund-years', 0));
  const eSmallFund = Math.max(0, numVal('e-small-fund', 0));
  const eBwdTax = Math.min(50, Math.max(0, numVal('e-bwd-tax', 35))) / 100;
  const eTrackFactor = Number(document.getElementById('e-track').value || 0.96);
  const eSec9_5 = document.getElementById('e-sec9-5').checked;
  const eReg34 = document.getElementById('e-reg34').checked;
  const eNiWork = document.getElementById('e-ni-work').checked;
  const edgeNotes = [];

  if (ePre2008 > 0) {
    edgeNotes.push(`כספים לפני 2008: ${fmt(ePre2008)} פטורים ממס מלא מחוץ ל-161ד.`);
    actions.push({
      id: 'edge-pre2008',
      law: 'תיקון 3: כספים הוניים לפני 1.1.2008',
      leanProof: 'IlPension.EdgeReleases.pre2008ExemptAt60',
      title: `שחרר ${fmt(ePre2008)} כספים הוניים (לפני 2008) ב-0% מס מחוץ ל-161ד`,
      impactNis: ePre2008 * postTax,
      monthlyBoost: 0,
      severity: 'high',
      detail: 'תגמולים שהופקדו לפני 2008 פטורים ממס מגיל 60 ואינם פוגעים בסל הפטור של 161ד.',
      who: 'הגוף המנהל של קופת הגמל / ביטוח המנהלים',
      form: 'טופס בקשת משיכת כספים הוניים (תגמולים עד 31.12.2007)',
      letter: `שלום רב,\\nאבקש למשוך את כספי התגמולים ההוניים שהופקדו בקופתי לפני 1.1.2008 (${fmt(ePre2008)}) בפטור מלא ממס בהתאם לגיל 60+, ללא המרה לקצבה.`,
    });
  }
  if (eRecognized > 0) {
    const monthlyRec = eRecognized / PARAMS_2026.conversionFactor;
    const saved15y = monthlyRec * postTax * 180;
    edgeNotes.push(`קצבה מוכרת: ${fmt(monthlyRec)} בחודש פטורה ממס מחוץ ל-161ד.`);
    actions.push({
      id: 'edge-recognized',
      law: 'סעיף 9א: קצבה מוכרת (מניעת מס כפול)',
      leanProof: 'IlPension.EdgeReleases.filingExemptPaymentsSavesTax',
      title: `הגש "הודעה על תשלומים פטורים" על ${fmt(eRecognized)}`,
      impactNis: saved15y,
      monthlyBoost: monthlyRec * postTax,
      severity: 'high',
      detail: `מונע מס כפול על כספים שכבר מוסו בהפקדה וחוסך ${fmt(saved15y)} על פני 15 שנה.`,
      who: 'קרן הפנסיה המשלמת את הקצבה',
      form: 'טופס הודעה על תשלומים פטורים + טופסי 106 מהשנים הרלוונטיות',
      letter: `שלום רב,\\nמצורפת בקשה להכרה ב"תשלומים פטורים" בסך ${fmt(eRecognized)} כקצבה מוכרת פטורה ממס בהתאם לסעיף 9א לפקודת מס הכנסה.`,
    });
  }
  if (eGfBal > 0) {
    const keepMonthly = (eGfBal * Math.pow(1 + Math.max(0, nomRet - eGfFee), yearsToRetire)) / eGfFactor;
    const portMonthly = (eGfBal * Math.pow(1 + Math.max(0, nomRet - 0.0022), yearsToRetire)) / PARAMS_2026.conversionFactor;
    const keepWins = keepMonthly >= portMonthly;
    const diff15y = Math.abs(keepMonthly - portMonthly) * 180;
    edgeNotes.push(keepWins ? `ביטוח מנהלים (מקדם ${eGfFactor}): השאר בפוליסה (${fmtGain(keepMonthly - portMonthly)} בחודש).` : `ביטוח מנהלים: דמי הניהול שוחקים את המקדם.`);
    actions.push({
      id: 'edge-gf',
      law: 'ביטוח מנהלים ותיק: מקדם מובטח מול דמי ניהול',
      leanProof: 'IlPension.EdgeReleases.lowerFactorGivesHigherPension',
      title: keepWins ? `אל תנייד את ביטוח המנהלים! המקדם (${eGfFactor}) שווה ${fmtGain(keepMonthly - portMonthly)} בחודש` : `בדוק ניוד של ביטוח המנהלים עקב דמי ניהול גבוהים`,
      impactNis: diff15y,
      monthlyBoost: Math.abs(keepMonthly - portMonthly),
      severity: keepWins ? 'high' : 'warn',
      detail: `הישארות בפוליסה: ~${fmt(keepMonthly)} בחודש מול ~${fmt(portMonthly)} בחודש בקרן פנסיה (פער של ${fmt(diff15y)} ל-15 שנה).`,
      who: 'חברת הביטוח המנהלת את הפוליסה',
      form: 'בקשת אישור כתוב על גובה מקדם ההמרה המובטח וטבלת תוחלת החיים בפוליסה',
      letter: `שלום רב,\\nאבקש לקבל בכתב אישור מעודכן על מקדם ההמרה המובטח בפוליסת ביטוח המנהלים שלי, כולל תנאי ההצמדה ומסלולי הפרישה, לפני קבלת החלטה על המשך החיסכון.`,
    });
  }
  if (eOldFundYears > 35) {
    const excessYrs = eOldFundYears - 35;
    edgeNotes.push(`קרן פנסיה ותיקה: ${excessYrs} שנים מעל תקרת 70%.`);
    actions.push({
      id: 'edge-oldfund',
      law: 'קרן פנסיה ותיקה: תקרת 70% (35 שנות ותק)',
      leanProof: 'IlPension.EdgeReleases.oldFundCappedAt70Pct',
      title: `בדוק מענק שנים עודפות והפניית הפקדות שוטפות לקופה חדשה (${excessYrs} שנים עודפות)`,
      impactNis: salary * 0.185 * 12 * excessYrs * 0.25,
      monthlyBoost: 0,
      severity: 'warn',
      detail: 'מעבר ל-35 שנות ותק אחוז הזכויות נעצר ב-70%. בדוק זכאות למענק שנים עודפות.',
      who: 'קרן הפנסיה הוותיקה (עמיתים) + מחלקת שכר',
      form: 'בקשת סימולציית מענק שנים עודפות + טופס בחירת קופה חדשה להפקדות שוטפות',
      letter: `שלום רב,\\nמאחר שצברתי מעל 35 שנות ותק (70% זכויות), אבקש לקבל חישוב מדויק של מענק השנים העודפות ולוודא כי הפקדות שוטפות מעבר לתקרה מופנות לקופת גמל/פנסיה חדשה.`,
    });
  }
  if (eSmallFund > 0 && (eSmallFund <= 8000 || (retireAge >= 60 && eSmallFund <= 108000))) {
    const saved35 = eSmallFund * 0.35;
    edgeNotes.push(`תקנה 38א: קופה קטנה (${fmt(eSmallFund)}) פטורה ממס.`);
    actions.push({
      id: 'edge-reg38a',
      law: 'תקנה 38א: משיכת קופות קטנות בפטור מלא',
      leanProof: 'IlPension.EdgeReleases.eligibleReg38aSmallTotal',
      title: `משוך את הקופה הקטנה (${fmt(eSmallFund)}) ב-0% מס ללא 161ד`,
      impactNis: saved35,
      monthlyBoost: 0,
      severity: 'medium',
      detail: `חוסך קנס משיכה של 35% (${fmt(saved35)}) בלי לפגוע בסל 161ד.`,
      who: 'הגוף המנהל של הקופה הקטנה',
      form: 'טופס בקשת משיכה לפי תקנה 38א (הוראת משיכת חשבונות קטנים)',
      letter: `שלום רב,\\nאבקש למשוך את יתרת החשבון (${fmt(eSmallFund)}) בפטור מלא ממס בהתאם לתקנה 38א / הוראת משיכת חשבונות קטנים.`,
    });
  }
  if (eSec9_5) {
    const taxVal = fullBasket * Math.max(postTax, 0.25);
    edgeNotes.push(`פטור נכות §9(5): הפנה 100% מסל 161ד להיוון פטור.`);
    actions.push({
      id: 'edge-sec9-5',
      law: 'סעיף 9(5) וטופס 161ד',
      leanProof: 'IlPension.EdgeReleases.sec9_5UnlocksFullCommutation',
      title: `הפנה 100% מסל הפטור של 161ד (${fmt(fullBasket)}) להיוון חד-פעמי פטור`,
      impactNis: taxVal,
      monthlyBoost: 0,
      severity: 'high',
      detail: 'הקצבה החודשית פטורה תחת §9(5), ולכן כדאי לנצל את כל סל 161ד למשיכה הונית פטורה.',
      who: 'פקיד שומה (אזור אישי gov.il)',
      form: 'אישור פטור נכות §9(5) + טופס 161ד (ייעוד 100% להיוון קצבה)',
      letter: `לכבוד פקיד השומה,\\nמצורף אישור פטור לפי סעיף 9(5) וטופס 161ד. מאחר שקצבת הפנסיה פטורה במסגרת סעיף 9(5), אבקש להקצות את מלוא יתרת ההון הפטורה להיוון קצבה פטור ממס.`,
    });
  }
  if (eReg34) {
    edgeNotes.push('תקנה 34: פטור מקנס 35% במשיכת תגמולים.');
    actions.push({
      id: 'edge-reg34',
      law: 'תקנה 34 לתקנות קופות גמל',
      leanProof: 'IlPension.EdgeReleases.reg34Saves35PctPenalty',
      title: 'נצל פטור תקנה 34 למשיכת תגמולים ללא קנס 35%',
      impactNis: Math.min(pensionBal, 100000) * 0.35,
      monthlyBoost: 0,
      severity: 'high',
      detail: 'בנכות 75%, הוצאות רפואיות חריגות או הכנסה נמוכה ניתן למשוך תגמולים ב-0% מס.',
      who: 'פקיד שומה (אישור פטור) + הגוף המנהל',
      form: 'טופס 159 (בקשה למשיכת תגמולים בפטור לפי תקנה 34)',
      letter: `לכבוד פקיד השומה,\\nמצורף טופס 159 והאסמכתאות הרלוונטיות לקבלת אישור משיכת תגמולים בפטור ממס לפי תקנה 34.`,
    });
  }
  if (sevTaxable > 0 && eBwdTax < Math.min(curTax, postTax)) {
    const extraBwdSave = sevTaxable * (Math.min(curTax, postTax) - eBwdTax);
    edgeNotes.push(`פריסה אחורה (§8(ג)) חוסכת עוד ${fmt(extraBwdSave)}.`);
    actions.push({
      id: 'edge-bwd-spread',
      law: 'סעיף 8(ג): פריסת מס אחורה (עד 6 שנים)',
      leanProof: 'IlPension.EdgeReleases.bestSpreadNeverWorse',
      title: `בצע פריסה אחורה (${Math.round(eBwdTax*100)}%) במקום קדימה (${Math.round(postTax*100)}%)`,
      impactNis: extraBwdSave,
      monthlyBoost: 0,
      severity: 'high',
      detail: `מדרגת המס ב-6 השנים האחרונות נמוכה ממדרגת הפרישה וחוסכת עוד ${fmt(extraBwdSave)}.`,
      who: 'פקיד שומה',
      form: 'טופס 116ג (סימון פריסה אחורה)',
      letter: `לכבוד פקיד השומה,\\nמצורף טופס 116ג לבקשת פריסת מס אחורה לפי סעיף 8(ג) על הפיצויים החייבים במס בסך ${fmt(sevTaxable)}.`,
    });
  }
  if (eTrackFactor > 0.96) {
    const trackDiffMonthly = baseMonthlyPension * (eTrackFactor - 0.96);
    const trackDiff15y = trackDiffMonthly * 180;
    edgeNotes.push(`מסלול ללא שאירים: ${fmtGain(trackDiffMonthly)} בחודש.`);
    actions.push({
      id: 'edge-track',
      law: 'תקנון קרן הפנסיה: בחירת מסלול פרישה',
      leanProof: 'IlPension.EdgeReleases.higherTrackFactorIncreasesPayout',
      title: `בחר מסלול ללא שאירים והגדל קצבה ב-${fmtGain(trackDiffMonthly)} בחודש`,
      impactNis: trackDiff15y,
      monthlyBoost: trackDiffMonthly,
      severity: 'high',
      detail: `לרווק, אלמן או כשהכיסוי מיותר, ויתור על שאירים משפר את הקצבה ב-${fmt(trackDiff15y)} ל-15 שנה.`,
      who: 'קרן הפנסיה שלך',
      form: 'טופס הצהרת ויתור על כיסוי שאירים (יש לחדש כל שנתיים לפני פרישה) + בחירת מסלול בפרישה',
      letter: `שלום רב,\\nאבקש לעדכן את הפוליסה למסלול ללא כיסוי שאירים (ללא בן/בת זוג תלויים) ולשלוח אישור על שיפור צפי הקצבה.`,
    });
  }
  if (eNiWork) {
    const defer3yMonthly = PARAMS_2026.oldAgeBaseMonthly * 0.15;
    const defer3y15y = defer3yMonthly * 180;
    edgeNotes.push(`ביטוח לאומי בגיל 67 עד 70: דחייה ל-70 מוסיפה ${fmtGain(defer3yMonthly)} בחודש.`);
    actions.push({
      id: 'edge-ni-work',
      law: 'סעיף 245(ב) ו-§249 לחוק הביטוח הלאומי',
      leanProof: 'IlPension.EdgeReleases.niDeferralCappedAt25Pct',
      title: `דחה קצבת אזרח ותיק לגיל 70 בזמן עבודה חלקית (\\u200e+15% לכל החיים)`,
      impactNis: defer3y15y,
      monthlyBoost: defer3yMonthly,
      severity: 'medium',
      detail: `קצבת פנסיה אינה פוגעת במבחן ההכנסות (§245(ב)), אבל שכר עבודה כן. דחייה ל-70 מוסיפה ${fmt(defer3yMonthly)} בחודש לכל החיים.`,
      who: 'המוסד לביטוח לאומי (אזור אישי)',
      form: 'תביעה לקצבת אזרח ותיק (טופס בל/480) עם בקשת דחייה לשנות העבודה',
      letter: `הנחיה: אם שכר העבודה בגיל 67 עד 70 חורג מתקרת מבחן ההכנסות, המתן עם הגשת התביעה לקצבת אזרח ותיק עד גיל 70 לצבירת תוספת דחייה של 5% לכל שנה.`,
    });
  }
  document.getElementById('edge-summary').innerHTML = edgeNotes.join(' · ') || 'הזן נתונים או סמן מתגים לבדיקת 10 תקנות הקצה.';

  // 7. Deferral (+1 year)
  const deferMonthly = PARAMS_2026.oldAgeBaseMonthly * 0.05 + baseMonthlyPension * 0.03;
  actions.push({
    id: 'defer',
    law: 'סעיף 249 לחוק הביטוח הלאומי ומקדם המרה',
    leanProof: 'IlPension.MandatoryPension.insuredSalaryMono',
    title: 'שקול דחיית פרישה בשנה אחת (תוספת 5% בביטוח לאומי ושיפור מקדם)',
    impactNis: deferMonthly * 180,
    monthlyBoost: deferMonthly,
    severity: 'info',
    detail: `דחיית פרישה בשנה מוסיפה כ-${fmt(deferMonthly)} בחודש לכל החיים (~${fmt(deferMonthly * 180)} ל-15 שנה).`,
    who: 'קרן הפנסיה + ביטוח לאומי',
    form: 'בקשת דחיית קבלת קצבה עד למועד הפרישה בפועל',
    letter: 'אין צורך בפעולה מיידית. לפני גיל הפרישה בקש מקרן הפנסיה סימולציה של דחיית קצבה ב-12 חודשים והשווה מול המשך עבודה.',
  });

  actions.sort((a, b) => b.impactNis - a.impactNis);

  const totalTaxSaved = actions.filter(a => a.id !== 'defer').reduce((s, a) => s + a.impactNis, 0);
  const actionableCount = actions.filter(a => a.impactNis > 0).length;
  const displayedBasket = COUPLE_MODE ? 2 * fullBasket : fullBasket;
  const displayedNaiveBasket = COUPLE_MODE ? (remainingNaive + Math.max(0, fullBasket - spouseBClawbackBurn)) : remainingNaive;

  const naiveNetPension = baseMonthlyPension * (1 - postTax) + (remainingNaive / 180) * postTax;
  const extraMonthlyExcluding161d = actions
    .filter(a => a.id !== 'defer' && a.id !== '161d' && a.id !== 'drawdown-order')
    .reduce((s, a) => s + a.monthlyBoost, 0);
  const optNetPension = baseMonthlyPension * (1 - postTax) + (fullBasket / 180) * postTax +
    (sevExempt > 0 ? sevExempt / PARAMS_2026.conversionFactor : 0) + extraMonthlyExcluding161d;
  const netMonthlyGain = Math.max(0, optNetPension - naiveNetPension);

  document.getElementById('opt-kpis').innerHTML = `
    <div class="kpi-cell"><div class="kpi-num positive">${fmt(totalTaxSaved)}</div><div class="kpi-label">פוטנציאל חיסכון מס נטו</div></div>
    <div class="kpi-cell"><div class="kpi-num positive">${fmtGain(netMonthlyGain)}</div><div class="kpi-label">תוספת משוערת בחודש נטו</div></div>
    <div class="kpi-cell"><div class="kpi-num">${fmt(displayedBasket)}</div><div class="kpi-label">${COUPLE_MODE ? 'סל פטור זוגי (161ד)' : 'סל פטור שמור (161ד)'}</div></div>
    <div class="kpi-cell"><div class="kpi-num">${actionableCount}</div><div class="kpi-label">פעולות מומלצות לביצוע</div></div>
  `;

  document.getElementById('opt-plan').innerHTML = actions.map((a, idx) => {
    const isDone = !!DONE_MAP[a.id];
    const encoded = encodeURIComponent(a.letter || '');
    return `
      <article class="action-item ${isDone ? 'done' : ''}" data-action-id="${a.id}">
        <div class="action-head">
          <div class="action-check-wrap">
            <input type="checkbox" ${isDone ? 'checked' : ''} onchange="toggleActionDone('${a.id}', this.checked)" aria-label="סמן כבוצע">
            <div>
              <h3>${idx + 1}. ${escapeHtml(a.title)}</h3>
              <div class="action-meta">${escapeHtml(a.law)}</div>
              <p class="muted" style="margin:0">${escapeHtml(a.detail)}</p>
            </div>
          </div>
          <div class="action-impact ${a.severity === 'warn' ? 'warn' : ''}">
            ${a.impactNis > 0 ? fmtGain(a.impactNis) : 'בדיקת זכאות'}
          </div>
        </div>
        <details class="exec-box">
          <summary>מה עושים בפועל</summary>
          <div class="exec-grid">
            <div><strong>למי פונים:</strong><br>${escapeHtml(a.who)}</div>
            <div><strong>טופס נדרש:</strong><br>${escapeHtml(a.form)}</div>
          </div>
          <div class="letter-box">${escapeHtml(a.letter)}</div>
          <button type="button" class="btn secondary sm no-print" onclick="copyLetter(this, '${encoded}')">העתק נוסח פניה</button>
        </details>
      </article>
    `;
  }).join('');

  const naiveSevTax = sevTaxable * curTax;
  const optSevTax = sevTaxable * Math.min(curTax, postTax);

  document.getElementById('opt-compare').innerHTML = `
    <tr>
      <td><strong>${COUPLE_MODE ? 'סל פטור זוגי בטופס 161ד' : 'סל פטור בטופס 161ד'}</strong></td>
      <td class="num">${fmt(displayedNaiveBasket)}</td>
      <td class="num">${fmt(displayedBasket)}</td>
      <td class="num delta-pos">${fmtGain(displayedBasket - displayedNaiveBasket)}</td>
    </tr>
    <tr>
      <td><strong>מס על פיצויים חייבים (§8(ג))</strong></td>
      <td class="num">${fmt(naiveSevTax)}</td>
      <td class="num">${fmt(optSevTax)}</td>
      <td class="num delta-pos">חיסכון ${fmt(naiveSevTax - optSevTax)}</td>
    </tr>
    <tr>
      <td><strong>קצבה חודשית נטו משוערת</strong></td>
      <td class="num">${fmt(naiveNetPension)}</td>
      <td class="num">${fmt(optNetPension)}</td>
      <td class="num delta-pos">${fmtGain(netMonthlyGain)} בחודש</td>
    </tr>
    <tr>
      <td><strong>פוטנציאל חיסכון מס כולל</strong></td>
      <td class="num">0 ₪</td>
      <td class="num">${fmt(totalTaxSaved)}</td>
      <td class="num delta-pos">${fmtGain(totalTaxSaved)}</td>
    </tr>
  `;
}

function applyMislakaResult(res) {
  MISLAKA_STATE = {
    excessAnnualFee: res.totals.excessAnnualFee,
    hishtalmutBalance: res.totals.hishtalmut,
    holdingsCount: res.holdings.length,
    annualFeeInvoice: res.totals.annualFeeInvoice || 0,
    dormantCount: res.totals.dormantCount || 0,
    dormantExcessFee: res.totals.dormantExcessFee || 0,
    compoundDrag25y: res.totals.compoundDrag25y || 0,
  };
  if (res.detectedAge) {
    document.getElementById('o-age').value = res.detectedAge;
    document.getElementById('wiz-age').value = res.detectedAge;
    document.getElementById('wiz-age-badge').textContent = res.detectedAge;
    setLifeStage(res.detectedAge < 50 ? 'accumulator' : 'preretire', true);
  }
  if (res.detectedSalary > 0) document.getElementById('o-salary').value = res.detectedSalary;
  if (res.totals.pensionSavings > 0) document.getElementById('o-pension').value = res.totals.pensionSavings;
  document.getElementById('o-sev-exempt').value = res.totals.exemptSeverance;
  document.getElementById('o-sev-taxable').value = res.totals.taxableSeverance;
  if (res.totals.hishtalmut > 0) document.getElementById('d-hishtalmut').value = res.totals.hishtalmut;

  document.getElementById('mislaka-status').innerHTML =
    `<span class="status-ok">נטענו ${res.holdings.length} קופות מ-${res.filesParsed} קובצי XML</span>` +
    (res.totals.hishtalmut > 0 ? ` · קרן השתלמות: ${fmt(res.totals.hishtalmut)}` : '') +
    (res.totals.dormantCount > 0 ? ` · <span class="status-warn">${res.totals.dormantCount} קופות לא פעילות</span>` : '') +
    (res.totals.excessAnnualFee > 0 ? ` · <span class="status-warn">עודף דמי ניהול: ${fmt(res.totals.excessAnnualFee)}/שנה (${fmt(res.totals.compoundDrag25y)} ל-25 שנה)</span>` : '');

  document.getElementById('mislaka-rows').innerHTML = res.holdings.map(h => `
    <tr>
      <td><strong>${escapeHtml(h.provider)}</strong></td>
      <td>${escapeHtml(h.kindLabelHe)}: ${escapeHtml(h.planName)} (${escapeHtml(h.policyId)})${h.isDormant ? ' <span class="status-warn">[לא פעילה]</span>' : ''}</td>
      <td class="num">${fmt(h.savingsBalance)}</td>
      <td class="num">${fmt(h.severanceBalance)}</td>
      <td class="num">${h.accumFeePct.toFixed(2)}%${h.depositFeePct > 0 ? ' / ' + h.depositFeePct.toFixed(1) + '% הפקדה' : ''} ${h.excessAnnualFee > 0 ? '<span class="status-warn">גבוה</span>' : '<span class="status-ok">תקין</span>'}</td>
      <td class="num ${h.excessAnnualFee > 0 ? 'status-warn' : 'status-ok'}">${h.excessAnnualFee > 0 ? fmt(h.excessAnnualFee) : '0 ₪'}</td>
    </tr>
  `).join('');
  document.getElementById('mislaka-holdings-wrap').style.display = res.holdings.length > 0 ? 'block' : 'none';
  runOptimizer();
}

document.addEventListener('DOMContentLoaded', () => {
  const wizAge = document.getElementById('wiz-age');
  wizAge.addEventListener('input', () => {
    const a = Number(wizAge.value);
    document.getElementById('wiz-age-badge').textContent = a;
    document.getElementById('o-age').value = a;
    if (Number(document.getElementById('o-retire').value) < a) {
      document.getElementById('o-retire').value = Math.max(67, a);
    }
    const targetStage = a < 50 ? 'accumulator' : 'preretire';
    if (targetStage !== LIFE_STAGE) {
      setLifeStage(targetStage, true);
      return;
    }
    runOptimizer();
  });
  document.querySelectorAll('input, select').forEach(el => {
    if (el.id === 'o-curtax') {
      el.addEventListener('input', () => { CURTAX_MANUAL_OVERRIDE = true; runOptimizer(); });
      el.addEventListener('change', () => { CURTAX_MANUAL_OVERRIDE = true; runOptimizer(); });
    } else if (el.id === 'o-salary' || el.id === 's-profit') {
      el.addEventListener('input', () => { CURTAX_MANUAL_OVERRIDE = false; runOptimizer(); });
      el.addEventListener('change', () => { CURTAX_MANUAL_OVERRIDE = false; runOptimizer(); });
    } else if (el.id !== 'mislaka-file' && el.id !== 'wiz-age' && !el.dataset.flag) {
      el.addEventListener('input', runOptimizer);
      el.addEventListener('change', runOptimizer);
    }
  });
  document.getElementById('mislaka-file').addEventListener('change', async (e) => {
    if (!e.target.files || e.target.files.length === 0) return;
    try {
      const res = await window.MislakaParser.parseMislakaFiles(e.target.files);
      applyMislakaResult(res);
    } catch (err) {
      document.getElementById('mislaka-status').innerHTML = `<span class="status-warn">שגיאה: ${escapeHtml(err.message)}</span>`;
    }
  });
  document.getElementById('mislaka-sample-btn').addEventListener('click', async () => {
    try {
      const resp = await fetch('@@ASSET@@mislaka-sample.xml');
      const text = await resp.text();
      const res = window.MislakaParser.parseMislakaXmls([{ name: 'mislaka-sample.xml', text }]);
      applyMislakaResult(res);
    } catch (err) {
      document.getElementById('mislaka-status').innerHTML = `<span class="status-warn">שגיאה בטעינת הדוגמה: ${escapeHtml(err.message)}</span>`;
    }
  });
  runOptimizer();
});
</script>
"""
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "WebApplication",
            "name": "אופטימייזר פרישה ומקלטי מס בישראל",
            "applicationCategory": "FinanceApplication",
            "operatingSystem": "Web",
            "url": f"{BASE_URL}/optimize.html",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "ILS"},
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": "מהי מלכודת ה-1.35 בטופס 161ד (קיבוע זכויות)?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "כל שקל של פיצויים פטורים ממס שנמשך ב-32 השנים שלפני הפרישה מקטין את סל הפטור על הקצבה (סעיף 9א) ב-1.35 שקל. בחירה ברצף קצבה משמרת את מלוא סל הפטור.",
                    },
                },
                {
                    "@type": "Question",
                    "name": "איך מפיקים קובץ ZIP מהמסלקה הפנסיונית?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "נכנסים לאתר swiftness.co.il, מזדהים עם תעודת זהות וכרטיס אשראי (כ-14 שקל), מזמינים בקשת מידע מלאה ומורידים את קובץ ה-ZIP לאחר קבלת הודעה. האופטימייזר מפענח את הקובץ מקומית בדפדפן.",
                    },
                },
                {
                    "@type": "Question",
                    "name": "מתי תיקון 190 עדיף על מס רווחי הון רגיל?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "במשיכה הונית בגיל 60 ומעלה (עם קצבה מזערית), 15% מס נומינלי בתיקון 190 עדיף על 25% מס ריאלי כאשר האינפלציה קטנה מ-40% מהתשואה הנומינלית. בהמרה לקצבה מוכרת המס הוא 0%.",
                    },
                },
                {
                    "@type": "Question",
                    "name": "מהו מתווה העלאת הפטור בסעיף 9א עד 2028?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "שיעור הפטור על הקצבה המזכה עולה מ-57% ב-2025 ל-57.5% ב-2026, 62.5% ב-2027 ו-67% ב-2028. בטופס 161ד ניתן לשריין את הפעימות העתידיות לקצבה חודשית או להיוון פטור.",
                    },
                },
            ],
        },
    ]
    asset_prefix = "../" if channel else ""
    slim = embed or not_found
    body = body.replace("@@VIRALITY_TOP@@", "")
    body = body.replace("@@VIRALITY_MID@@", render_virality_bar(include_panel=not slim))
    body = body.replace("@@EMBED_SNIPPET@@", escape(embed_snippet()))
    body = body.replace("@@ASSET@@", asset_prefix)
    script = script.replace("@@ASSET@@", asset_prefix)
    if not (embed or not_found or channel):
        body = body + "\n" + YEAR_COMPARE_OPTIMIZE_HTML + "\n"
    script = script.replace("@@PARAMS_2026_JSON@@", json.dumps(TAX_PARAMS_HISTORY["years"]["2026"], ensure_ascii=False))
    script = script.replace("@@MARGINAL_MATRIX_JSON@@", json.dumps(MARGINAL_TAX_MATRIX_2026, ensure_ascii=False))
    robots = "noindex, follow" if (slim or channel) else "index, follow"
    og_url = ""
    if channel:
        og_url = channel_url(channel)
    elif slim:
        og_url = EMBED_PAGE_URL
    return layout(
        "אופטימייזר פרישה",
        "optimize",
        body,
        script,
        seo_title="אופטימייזר פרישה ומחשבון טופס 161ד, תיקון 190 ופריסת מס | פנסיה פתוחה",
        description="5 שאלות ללא פרטים מזהים לתכנון פרישה בישראל: טופס 161ד ומלכודת 1.35×, פריסת מס 8(ג), תיקון 190, קופת גמל להשקעה, זוגות, בעלי שליטה וייבוא ZIP מקומי מהמסלקה הפנסיונית.",
        canonical_path="optimize.html",
        json_ld=ld,
        asset_prefix=asset_prefix,
        robots=robots,
        extra_head=EMBED_BOOTSTRAP,
        og_url=og_url,
        embed=slim,
        not_found=not_found,
        include_share=True,
        include_embed_host=True,
        embed_fallback=not slim,
    )


def build_findings() -> str:
    rows = []
    for t in THEOREMS:
        rows.append(f"""
        <article>
          <div class="small">{t['file']} :: {t['name']} · <span class="status-ok">{t['method']}</span></div>
          <h3 style="margin:6px 0" data-he="{t['titleHe']}" data-en="{t['titleEn']}">{t['titleHe']}</h3>
          <p class="muted" style="margin:0" data-he="{t['descHe']}" data-en="{t['descEn']}">{t['descHe']}</p>
        </article>
        """)
    body = f"""
<section class="page-hero">
  <div class="page-hero-inner">
    <h1 data-he="הוכחות מאומתות ב-Lean 4" data-en="Lean 4 Verified Theorems">הוכחות מאומתות ב-Lean 4</h1>
    <p data-he="כל {len(THEOREMS)} המשפטים נבדקו בקרנל של Lean 4 באמצעות lake build ללא ספריות חיצוניות."
       data-en="All {len(THEOREMS)} theorems are verified by the Lean 4 kernel via lake build with zero external dependencies.">
      כל {len(THEOREMS)} המשפטים נבדקו בקרנל של Lean 4 באמצעות lake build ללא ספריות חיצוניות.
    </p>
  </div>
</section>
<div class="surface divider-list">
  {''.join(rows)}
</div>
"""
    findings_faq = [
        (
            "מהם המשפטים המאומתים ב-Lean 4 שמוצגים בעמוד זה?",
            f"בעמוד מוצגים {len(THEOREMS)} משפטים פורמליים שנבדקו בקרנל של Lean 4 באמצעות lake build ללא ספריות חיצוניות, ומאמתים תכונות מתמטיות של חוקי הפנסיה ומיסוי הפרישה בישראל.",
        ),
        (
            "באילו תחומים עוסקות ההוכחות הפורמליות?",
            "ההוכחות מכסות את חוקי הביטוח הפנסיוני, טופס 161ד (קיבוע זכויות), תיקון 190, סדר משיכת נכסים, הפקדות סוף שנה ומיסוי בעלי שליטה בישראל.",
        ),
        (
            "למה משמש אימות בקרנל של Lean 4 בפרויקט פנסיה פתוחה?",
            "הקרנל של Lean 4 בודק באופן מכני שהטענות המתמטיות והחוקיות במודל מתקיימות בכל הקלטים הרלוונטיים, ולא רק על דוגמאות בדיקה בודדות.",
        ),
    ]
    body += build_faq_section(findings_faq)
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "פנסיה פתוחה", "item": f"{BASE_URL}/"},
                {"@type": "ListItem", "position": 2, "name": "הוכחות Lean 4", "item": f"{BASE_URL}/findings.html"},
            ],
        },
        build_faq_ld(findings_faq),
    ]
    return layout(
        "הוכחות Lean 4",
        "findings",
        body,
        seo_title="הוכחות Lean 4 לחוקי פנסיה ומיסוי פרישה בישראל | פנסיה פתוחה",
        description=f"{len(THEOREMS)} משפטים פורמליים המאומתים בקרנל של Lean 4 על חוקי הביטוח הפנסיוני, טופס 161ד, תיקון 190, סדר משיכת נכסים ומיסוי בעלי שליטה בישראל.",
        canonical_path="findings.html",
        json_ld=ld,
    )


ATZMAI_SLUG = "mahshevon-atzmaim-sof-shana.html"
ATZMAI_URL = f"{BASE_URL}/{ATZMAI_SLUG}"
ATZMAI_DISCLAIMER = (
    "המחשבון הוא כלי קוד פתוח וחינמי לחישוב ולמידע בלבד, והוא אינו תחליף לייעוץ פנסיוני או מיסויי אישי. "
    "התוצאה היא אומדן לפי הנתונים שהזנת והנחות המודל. לפני הפקדה פנה/י לרואה החשבון או ליועץ המס שלך. "
    "כל החישוב מתבצע בדפדפן שלך, ושום נתון אינו נשלח או נשמר."
)
ATZMAI_WA_BODY = (
    "עצמאים, נשארו כמה ימים לסגור את 2026: אפשר לקבל הטבת מס על הפקדה לפנסיה (עד 16.5% מההכנסה) ולקרן השתלמות. "
    "בדקתי כמה חסר לי עם מחשבון חינמי, קוד פתוח, בלי פרטים מזהים וכל החישוב בדפדפן:"
)
ATZMAI_X_BODY = (
    "עצמאים: לפני סוף השנה אפשר לתפוס הטבת מס על הפקדה לפנסיה (עד 16.5%) ולקרן השתלמות. "
    "מחשבון חינמי, קוד פתוח, 100% בדפדפן, בלי פרטים מזהים."
)
ATZMAI_BOOKLET = (
    "https://www.gov.il/BlobFolder/generalpage/income-tax-monthly-deductions-booklet/he/"
    "generalInformation_income-tax-monthly-deductions-booklet_monthly-deductions-booklet-2026.pdf"
)
ATZMAI_FAQ = [
    (
        "כמה אפשר להפקיד לפנסיה כעצמאי ב-2026 ולקבל הטבת מס?",
        "עד 16.5% מההכנסה המזכה, עד תקרת הכנסה של 232,800 ₪ (נגזר מ-9,700 ₪ לחודש, אינו מספר שנתי רשמי): "
        "5.5% מקבלים עליהן זיכוי מס של 35%, ו-11% מוכרות כניכוי לפי המס השולי שלך. "
        "המחשבון מחשב את הסכום לפי הרווח שהזנת, ומציג כמה חסר לך עד היעד.",
    ),
    (
        "כמה מפקידים לקרן השתלמות לעצמאים, ומה ההבדל בין 4.5% ל-20,566 ₪?",
        "4.5% מההכנסה החייבת (עד הכנסה של 293,397 ₪) מוכרים כהוצאה ומקטינים את המס. "
        "תקרת ההפקדה המוטבת (סעיף 9(16א)/(16ב)) היא 20,566 ₪ בשנה. "
        "זו אינה ניכוי: היא תקרה להפקדה מוטבת, ולכן אינה מקטינה את המס כמו ההוצאה המוכרת.",
    ),
    (
        "מה ההבדל בין זיכוי לניכוי, ולמה צריך להזין מס שולי?",
        "זיכוי מס מקטין את המס שלך ישירות (35% מההפקדה המזכה). ניכוי מקטין את ההכנסה החייבת, "
        "ולכן שווי החיסכון תלוי במדרגת המס השולית שלך. תוכל לקרוא אותה מדוח המס של שנה קודמת "
        "או לשאול את רואה החשבון, ואפשר לנסות כמה ערכים כדי לראות איך התוצאה משתנה.",
    ),
    (
        "עד מתי צריך להפקיד כדי שההטבה תיחשב ל-2026?",
        "בדרך כלל ההפקדה צריכה להיקלט בקרן עד סוף השנה. העברה שנקלטת בינואר נרשמת בדרך כלל לשנה הבאה. "
        "ודאו מול הקופה מתי הכסף צריך להגיע, ולא להשאיר את זה ליום האחרון.",
    ),
    (
        "האם המחשבון שומר או שולח את הנתונים שלי?",
        "לא. החישוב רץ בדפדפן שלך בלבד. אין שרת אחורי, אין שמירה ואין שליחה, "
        "והנתונים שהזנת לא נכנסים לכתובת העמוד או לטקסט השיתוף. קוד האתר פתוח, והנוסחאות מאומתות ב-Lean 4.",
    ),
    (
        "מה קורה אם הרווח שלי גבוה מהתקרות?",
        "מעל 232,800 ₪ (נגזר) הטבת הפנסיה לא גדלה, ומעל 293,397 ₪ גם ההוצאה המוכרת בקרן ההשתלמות לא גדלה. "
        "המחשבון יציג שהגעת לתקרה, כדי שלא תפקיד סכום שלא נותן הטבה נוספת.",
    ),
    (
        "למי המחשבון לא מתאים?",
        "הוא מתאים לעצמאי שהכנסתו היא מעסק או ממשלח יד בלבד. אם יש לך גם משכורת כשכיר, "
        "בעל שליטה בחברה או הכנסות אחרות, השתמש באופטימייזר המלא או בדף בעל שליטה, ובכל מקרה התייעץ עם רואה החשבון שלך.",
    ),
]


def atzmai_share_url(source: str) -> str:
    return f"{ATZMAI_URL}?utm_source={source}&utm_medium=share"


def build_atzmai_calc() -> str:
    logic_path = Path(__file__).resolve().parent / "atzmai_year_end_calc.js"
    logic = logic_path.read_text(encoding="utf-8")
    forbidden = ("fetch(", "XMLHttpRequest", "sendBeacon", "localStorage", "sessionStorage", "document.cookie")
    for token in forbidden:
        if token in logic:
            raise SystemExit(f"atzmai calc script contains {token}")
    wa_href = _share_href("whatsapp", atzmai_share_url("whatsapp"), ATZMAI_WA_BODY)
    x_href = _share_href("x", atzmai_share_url("x"), ATZMAI_X_BODY)
    tg_href = _share_href("telegram", atzmai_share_url("telegram"), ATZMAI_WA_BODY)
    snippet = embed_snippet(
        page_url=f"{ATZMAI_URL}?embed=1",
        title="פנסיה פתוחה — מחשבון הפקדה לעצמאים סוף שנה 2026",
        backlink=f"{ATZMAI_URL}?utm_source=embed&utm_medium=referral",
        credit="מחשבון קוד פתוח וחינמי לחישוב ולמידע בלבד, אינו תחליף לייעוץ פנסיוני או מיסויי אישי",
        height="900",
    )
    faq_html = "".join(
        f'<div class="faq-item"><h3>{escape(q)}</h3><p class="muted" style="margin:0">{escape(a)}</p></div>'
        for q, a in ATZMAI_FAQ
    )
    links = [
        ("atzmai-sof-shana-2026.html", "המדריך המלא להפקדת סוף שנה לעצמאים"),
        ("optimize.html", "יש לך גם משכורת? השתמש באופטימייזר המלא"),
        ("baal-shlita.html", "מנהל חברה בע״מ? דיבידנד מול פנסיה לבעל שליטה"),
        ("tikun-190.html", "הפקדה עצמאית לקופת גמל וקצבה מוכרת עם 0% מס: תיקון 190"),
        ("161d.html", "לפני שמושכים פיצויים: מלכודת 1.35× בטופס 161ד"),
        ("prisa-pitzuim.html", "קיבלת פיצויים או מענק? כך בודקים פריסת מס"),
        ("mislaka.html", "בדוק מה כבר חסכת: פענוח קובץ המסלקה בדפדפן"),
        ("keren-hishtalmut-prisha.html", "מה קורה עם קרן ההשתלמות בפרישה"),
        ("gemel-lehashkaa-2026.html", "עוד מסלול חיסכון: קופת גמל להשקעה"),
    ]
    links_html = "".join(f'<a href="{href}">{escape(label)}</a>' for href, label in links)
    disclaimer = escape(ATZMAI_DISCLAIMER)
    body = """
<article class="atzmai-calc">
  <h1>כמה מס תחזיר לך הפקדה לפני סוף השנה? מחשבון לעצמאים: פנסיה וקרן השתלמות</h1>
  <div class="atzmai-disclaimer"><p><strong>@@DISCLAIMER@@</strong></p></div>
  <p>עצמאי יכול ליהנות מהטבת מס על הפקדה לפנסיה של עד 16.5% מההכנסה (עד הכנסה של 232,800 ₪, נגזר מ-9,700 ₪ לחודש) ועל הפקדה לקרן השתלמות של 4.5% מההכנסה (עד הכנסה של 293,397 ₪). בדרך כלל ההפקדה צריכה להיקלט עד סוף השנה (ודאו מול הקופה מתי הכסף צריך להגיע). המחשבון מראה כמה להפקיד וכמה מס מוערך חוזר.</p>
  <p class="small">תקרת הכנסה מזכה לפנסיה: 232,800 ₪ לשנה (נגזר מ-9,700 ₪ לחודש, אינו מספר שנתי רשמי). תקרת הכנסה קובעת בקרן השתלמות: 293,397 ₪ (אומת). תקרת הפקדה מוטבת (סעיף 9(16א)/(16ב)): 20,566 ₪ לשנה, ואינה ניכוי.</p>

  <div id="atzmai-year-ended" hidden>
    <div class="atzmai-banner">
      <p>פרמטרי 2027 טרם אומתו ב-Lean. המחשבון יתעדכן.</p>
      <p><a href="atzmai-sof-shana-2026.html">המדריך המלא להפקדת סוף שנה לעצמאים</a></p>
      <p><a href="optimize.html">יש לך גם משכורת? השתמש באופטימייזר המלא</a></p>
    </div>
  </div>

  <div id="atzmai-live">
    <section class="surface" style="margin-bottom:16px">
      <div class="atzmai-fields">
        <label class="field" for="atzmai-profit">רווח שנתי חייב משוער ל-2026 (₪)
          <input id="atzmai-profit" type="text" inputmode="numeric" autocomplete="off" spellcheck="false" aria-describedby="err-profit">
          <span id="err-profit" class="atzmai-error" role="alert"></span>
        </label>
        <label class="field" for="atzmai-rate">שיעור מס שולי (%)
          <input id="atzmai-rate" type="text" inputmode="decimal" autocomplete="off" spellcheck="false" aria-describedby="err-rate">
          <span id="err-rate" class="atzmai-error" role="alert"></span>
        </label>
        <div class="atzmai-chips" role="group" aria-label="מדרגות מס להכנסה מיגיעה אישית, הערכה בלבד">
          <button type="button" class="btn secondary" data-rate="10">10%: עד 84,120 ₪</button>
          <button type="button" class="btn secondary" data-rate="14">14%: 84,121 עד 120,720 ₪</button>
          <button type="button" class="btn secondary" data-rate="20">20%: 120,721 עד 228,000 ₪</button>
          <button type="button" class="btn secondary" data-rate="31">31%: 228,001 עד 301,200 ₪</button>
          <button type="button" class="btn secondary" data-rate="35">35%: 301,201 עד 560,280 ₪</button>
          <button type="button" class="btn secondary" data-rate="47">47%: מעל 560,280 ₪</button>
        </div>
        <p class="small">הצ'יפ הוא הערכה לפי מדרגות מס על הכנסה מיגיעה אישית לשנת 2026. המס השולי תלוי בהכנסה החייבת אחרי ניכויים וזיכויים, ואפשר לערוך את הערך. מעל 721,560 ₪ חל גם מס יסף של 3%. חיבור 47% ו-3% הוא חישוב שלנו, לא שורה בלוח. <a href="@@BOOKLET@@" target="_blank" rel="noopener">איך מוצאים את המס השולי שלי?</a></p>
        <label class="field" for="atzmai-dep-pension">כבר הפקדתי השנה לפנסיה (₪)
          <input id="atzmai-dep-pension" type="text" inputmode="numeric" autocomplete="off" spellcheck="false" aria-describedby="err-dep-pension">
          <span class="small">אפשר להשאיר ריק (יחושב כ-0). משפיע רק על הפער, לא על הטבת המס.</span>
          <span id="err-dep-pension" class="atzmai-error" role="alert"></span>
        </label>
        <label class="field" for="atzmai-dep-hish">כבר הפקדתי השנה לקרן השתלמות (₪)
          <input id="atzmai-dep-hish" type="text" inputmode="numeric" autocomplete="off" spellcheck="false" aria-describedby="err-dep-hish">
          <span class="small">אפשר להשאיר ריק (יחושב כ-0).</span>
          <span id="err-dep-hish" class="atzmai-error" role="alert"></span>
        </label>
        <label class="atzmai-check" for="atzmai-self-only">
          <input id="atzmai-self-only" type="checkbox">
          <span>ההכנסה שלי היא מעסק או ממשלח יד בלבד (בלי משכורת כשכיר)</span>
        </label>
      </div>
    </section>

    <section class="surface" id="atzmai-countdown" style="margin-bottom:16px">
      <p id="atzmai-days" style="font-weight:700;margin-bottom:6px"></p>
      <p class="small" style="margin:0">בדרך כלל עד סוף השנה, ודאו מול הקופה מתי הכסף צריך להגיע. התאריך 31.12.2026 בספירה הוא סוף שנת המס, לא מועד קליטה מאומת בקופה.</p>
    </section>

    <div id="atzmai-output" hidden>
      <div id="atzmai-self-banner" class="atzmai-banner">
        <p>המחשבון מותאם לעצמאי בלבד.</p>
        <p><a href="optimize.html">יש לך גם משכורת? השתמש באופטימייזר המלא</a></p>
        <p><a href="baal-shlita.html">מנהל חברה בע״מ? דיבידנד מול פנסיה לבעל שליטה</a></p>
      </div>
      <p id="atzmai-pension-cap" class="atzmai-banner" hidden>הגעת לתקרת הפנסיה, הטבה נוספת לא נוצרת</p>
      <p id="atzmai-hish-cap" class="atzmai-banner" hidden>הגעת לתקרת ההוצאה המוכרת בהשתלמות</p>
      <section class="surface" style="margin-bottom:16px">
        <p id="atzmai-share-line" style="font-weight:700"></p>
        <p class="small" style="margin-bottom:4px">הטבת מס מוערכת (עד)</p>
        <p class="atzmai-big" id="out-total"></p>
        <p class="small" style="margin-bottom:4px">פער כולל להפקדה</p>
        <p class="atzmai-stat-value" id="out-gap-total"></p>
        <p id="atzmai-rate-used" class="small"></p>
        <div class="atzmai-summary-cta" style="margin-top:14px;display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px">
          <button type="button" id="share-copy-summary" class="btn btn-emerald" disabled style="max-width:100%;white-space:normal">העתק סיכום תוצאה לשיתוף</button>
          <span id="share-copy-summary-status" class="small" role="status" aria-live="polite"></span>
        </div>
        <p class="atzmai-banner" id="atzmai-year-end-reminder" style="margin:14px 0 0"><strong>סוף שנת המס מתקרב — ודאו מועד הפקדה מול הקופה.</strong></p>
      </section>
      <div class="atzmai-cards">
        <section class="surface">
          <h2>פנסיה</h2>
          <div class="atzmai-stat"><div class="atzmai-stat-label">יעד הפקדה שנתי (16.5% מההכנסה המזכה)</div><p class="atzmai-stat-value" id="out-pension-target"></p></div>
          <div class="atzmai-stat"><div class="atzmai-stat-label">זיכוי 35% על ה-5.5% (בסיס ההפקדה)</div><p class="atzmai-stat-value" id="out-credit-base"></p></div>
          <div class="atzmai-stat"><div class="atzmai-stat-label">ניכוי על ה-11% (בסיס ההפקדה)</div><p class="atzmai-stat-value" id="out-deduct-base"></p></div>
          <div class="atzmai-stat"><div class="atzmai-stat-label">הטבת מס מוערכת (עד)</div><p class="atzmai-stat-value" id="out-pension-save"></p></div>
          <div class="atzmai-stat"><div class="atzmai-stat-label">כמה חסר להפקיד</div><p class="atzmai-stat-value" id="out-gap-pension"></p></div>
        </section>
        <section class="surface">
          <h2>קרן השתלמות</h2>
          <div class="atzmai-stat"><div class="atzmai-stat-label">הפקדה מוכרת כהוצאה (4.5% עד תקרת ההכנסה)</div><p class="atzmai-stat-value" id="out-hish-deduct"></p></div>
          <div class="atzmai-stat"><div class="atzmai-stat-label">הטבת מס מוערכת (עד)</div><p class="atzmai-stat-value" id="out-hish-save"></p></div>
          <div class="atzmai-stat"><div class="atzmai-stat-label">כמה חסר להפקיד</div><p class="atzmai-stat-value" id="out-gap-hish"></p></div>
          <p class="small" style="margin:0">תקרת ההפקדה המוטבת (סעיף 9(16א)/(16ב)) היא 20,566 ₪ בשנה.</p>
        </section>
      </div>
    </div>

    <section class="atzmai-share" style="margin-top:16px">
      <label class="atzmai-check" for="atzmai-include-result">
        <input id="atzmai-include-result" type="checkbox" disabled>
        <span>כלול את התוצאה שלי בטקסט (וואטסאפ, טלגרם והעתקה). השיתוף ל-X נשאר בלי התוצאה.</span>
      </label>
      <div class="share-actions" style="margin-top:10px">
        <a id="share-whatsapp" class="btn share-wa" href="@@WA@@" target="_blank" rel="noopener">שתף בוואטסאפ</a>
        <a id="share-x" class="btn secondary" href="@@X@@" target="_blank" rel="noopener">שתף ב-X</a>
        <a id="share-telegram" class="btn secondary" href="@@TG@@" target="_blank" rel="noopener">שתף בטלגרם</a>
        <button type="button" id="share-copy" class="btn secondary">העתק טקסט</button>
        <button type="button" id="share-native" class="btn secondary" hidden>שיתוף</button>
        <button type="button" id="share-accountant" class="btn secondary" disabled>העתק הודעה לרואה החשבון</button>
      </div>
      <div class="atzmai-embed-wrap" style="margin-top:10px">
        <button type="button" class="btn secondary embed-cta" data-embed-open aria-expanded="false">הטמע את המחשבון</button>
        <div class="embed-panel" data-embed-panel hidden>
          <p class="small" style="margin-top:0">הדביקו את הקוד באתר או בבלוג. ההטמעה חינמית, בלי הרשמה ובלי איסוף פרטים. הכלי הוא קוד פתוח לחישוב ולמידע בלבד ואינו ייעוץ פנסיוני או מיסויי אישי.</p>
          <pre class="letter-box embed-code" data-embed-code dir="ltr">@@EMBED@@</pre>
          <button type="button" class="btn secondary sm" data-embed-copy>העתקת קוד ההטמעה</button>
        </div>
      </div>
    </section>
  </div>

  <section style="margin-top:28px">
    <h2>איך חישבנו</h2>
    <ul>
      <li>מס שולי אחד קבוע לכל ההפקדה. ההפקדה עשויה להוריד מדרגה, ואז האומדן גבוה במעט.</li>
      <li>ההטבה מחושבת על ההפקדה המלאה עד היעד. הטבה חלקית למי שכבר הפקיד אינה מחושבת כאן, והשדות "כבר הפקדתי" משפיעים רק על הפער.</li>
      <li>אין חישוב השפעה על ביטוח לאומי או על דמי ביטוח בריאות.</li>
      <li>הזיכוי והניכוי מוגבלים בפועל בגובה המס שאתה חייב. המחשבון מציג "עד" ו"הטבת מס מוערכת".</li>
      <li>עיגול חצי-מעלה לשקל שלם לכל כרטיס בנפרד. הסכום המוצג הוא סכום שני הכרטיסים אחרי העיגול.</li>
      <li>232,800 ₪ נגזר מ-9,700 ₪ לחודש ואינו מספר שנתי רשמי בלוח העזר. 293,397 ₪ ו-20,566 ₪ (הפקדה מוטבת, סעיף 9(16א)/(16ב), לא ניכוי) אומתו מול לוח העזר לשנת 2026.</li>
      <li>השיעורים 16.5%, 5.5%, 11%, 35% ו-4.5% תואמים את OwnerOpt.lean ומקורות משניים. הם אינם מופיעים בלוח העזר.</li>
      <li>בתקרת 232,800 ₪ (נגזר): 5.5% הם 12,804 ₪, 11% הם 25,608 ₪, ו-16.5% הם 38,412 ₪. אלה חישובים על הקבועים, לא שורות נפרדות בלוח.</li>
      <li>הטבת הפנסיה תואמת את OwnerOpt.selfEmployedOptimalTaxSave: חישוב בשלמים, בלי נקודה צפה בנוסחת הליבה.</li>
      <li>בדרך כלל עד סוף השנה, ודאו מול הקופה מתי הכסף צריך להגיע. 31.12.2026 בספירה לאחור הוא סוף שנת המס, לא מועד קליטה מאומת.</li>
    </ul>
    <p class="small"><a href="@@BOOKLET@@" target="_blank" rel="noopener">לוח העזר לחישוב מס הכנסה ממשכורת ושכר עבודה, ינואר 2026 ואילך</a></p>
  </section>

@@YEAR_COMPARE@@

  <section class="surface" style="margin-top:28px">
    <h2>שאלות נפוצות</h2>
    <div class="divider-list">@@FAQ@@</div>
  </section>

  <section style="margin-top:28px">
    <h2>מדריכים קשורים</h2>
    <div class="atzmai-links">@@LINKS@@</div>
  </section>

  <div class="atzmai-disclaimer" style="margin-top:28px"><p><strong>@@DISCLAIMER@@</strong></p></div>
</article>
"""
    body = body.replace("@@DISCLAIMER@@", disclaimer)
    body = body.replace("@@BOOKLET@@", escape(ATZMAI_BOOKLET, quote=True))
    body = body.replace("@@WA@@", escape(wa_href, quote=True))
    body = body.replace("@@X@@", escape(x_href, quote=True))
    body = body.replace("@@TG@@", escape(tg_href, quote=True))
    body = body.replace("@@EMBED@@", escape(snippet))
    body = body.replace("@@YEAR_COMPARE@@", YEAR_COMPARE_ATZMAI_HTML)
    body = body.replace("@@FAQ@@", faq_html)
    body = body.replace("@@LINKS@@", links_html)
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "FAQPage",
                "inLanguage": "he",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in ATZMAI_FAQ
                ],
            },
            {
                "@type": "WebApplication",
                "name": "מחשבון הפקדה לעצמאים – סוף שנה 2026",
                "url": ATZMAI_URL,
                "applicationCategory": "FinanceApplication",
                "operatingSystem": "Any (browser)",
                "inLanguage": "he",
                "isAccessibleForFree": True,
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "ILS"},
            },
        ],
    }
    extra_head = (
        "<script>(function(){try{var q=new URLSearchParams(location.search);"
        "if(q.get('embed')==='1')document.documentElement.classList.add('atzmai-embed');"
        "}catch(e){}})();</script>\n"
    )
    return layout(
        "מחשבון הפקדה לעצמאים",
        "atzmai",
        body,
        "<script>\n" + logic + "\n</script>\n",
        seo_title="מחשבון הפקדה לעצמאים 2026: כמה להפקיד לפני סוף השנה וכמה מס חוזר",
        description="מחשבון חינמי לעצמאים: כמה להפקיד לפנסיה ולקרן השתלמות לפני סוף השנה, כמה מס חוזר וכמה חסר לך. הכל בדפדפן, בלי פרטים מזהים.",
        canonical_path=ATZMAI_SLUG,
        json_ld=ld,
        og_image=f"{BASE_URL}/assets/blog-self-employed-year-end-deposit-2026.png",
        extra_head=extra_head,
        include_share=True,
    )


def inject_atzmai_guide_link() -> None:
    path = DOCS / "atzmai-sof-shana-2026.html"
    html = path.read_text(encoding="utf-8")
    if 'href="mahshevon-atzmaim-sof-shana.html">מחשבון הפקדה לעצמאים לפני סוף השנה' in html:
        return
    old = (
        '    <div style="margin-top:20px">\n'
        '      <a class="btn btn-emerald" href="optimize.html">חשב הטבת מס לעצמאי באופטימייזר</a>\n'
        "    </div>"
    )
    new = (
        '    <div style="margin-top:20px;display:flex;flex-wrap:wrap;gap:8px">\n'
        '      <a class="btn btn-emerald" href="optimize.html">חשב הטבת מס לעצמאי באופטימייזר</a>\n'
        '      <a class="btn" href="mahshevon-atzmaim-sof-shana.html">מחשבון הפקדה לעצמאים לפני סוף השנה</a>\n'
        "    </div>"
    )
    if html.count(old) != 1:
        raise SystemExit("could not post-process the self-employed guide CTA; calculator link left out")
    path.write_text(html.replace(old, new, 1), encoding="utf-8")


def inject_atzmai_llms() -> None:
    line = (
        f"- [מחשבון הפקדה לעצמאים – סוף שנה 2026]({ATZMAI_URL}): "
        "מחשבון בדפדפן להפקדת סוף שנה לעצמאי. פנסיה עד 16.5% מההכנסה, "
        "תקרת הכנסה 232,800 ₪ (נגזר מ-9,700 ₪ לחודש, אינו מספר שנתי רשמי). "
        "קרן השתלמות: 4.5% הוצאה מוכרת עד תקרת הכנסה קובעת 293,397 ₪. "
        "תקרת הפקדה מוטבת (סעיף 9(16א)/(16ב)): 20,566 ₪ לשנה, ואינה ניכוי. "
        "בדרך כלל עד סוף השנה, ודאו מול הקופה. כלי חינמי לחישוב ולמידע בלבד, אינו ייעוץ אישי.\n"
    )
    anchor = f"{BASE_URL}/optimize.html)\n"
    for name in ("llms.txt", "llms-full.txt"):
        path = DOCS / name
        text = path.read_text(encoding="utf-8")
        if ATZMAI_SLUG in text:
            continue
        if anchor not in text:
            raise SystemExit(f"llms anchor missing in {name}")
        path.write_text(text.replace(anchor, anchor + line, 1), encoding="utf-8")


def main() -> None:
    DOCS.mkdir(parents=True, exist_ok=True)
    API_DIR.mkdir(parents=True, exist_ok=True)

    (DOCS / "style.css").write_text(STYLE_CSS, encoding="utf-8")
    (DOCS / "app.js").write_text(APP_JS, encoding="utf-8")
    (DOCS / "share.js").write_text(SHARE_JS, encoding="utf-8")
    (DOCS / "embed-host.js").write_text(EMBED_HOST_JS, encoding="utf-8")
    (DOCS / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8")
    posts = seo_pages.load_posts(ROOT / "content" / "posts")
    (DOCS / "index.html").write_text(build_index(posts), encoding="utf-8")
    (DOCS / "optimize.html").write_text(build_optimize(), encoding="utf-8")
    (DOCS / ATZMAI_SLUG).write_text(build_atzmai_calc(), encoding="utf-8")
    (DOCS / "embed.html").write_text(build_optimize(embed=True), encoding="utf-8")
    (DOCS / "404.html").write_text(build_optimize(embed=True, not_found=True), encoding="utf-8")
    share_dir = DOCS / "r"
    share_dir.mkdir(parents=True, exist_ok=True)
    for channel in SHARE_CHANNELS:
        (share_dir / f"{channel}.html").write_text(
            build_optimize(channel=channel), encoding="utf-8"
        )
    (DOCS / "laws.html").write_text(build_laws(), encoding="utf-8")
    (DOCS / "rules.html").write_text(build_rules(), encoding="utf-8")
    (DOCS / "findings.html").write_text(build_findings(), encoding="utf-8")

    # Build 8 dedicated SEO/GEO landing pages
    for page in seo_pages.SEO_LANDING_PAGES:
        (DOCS / page["slug"]).write_text(
            seo_pages.build_landing_page(page, layout, BASE_URL), encoding="utf-8"
        )
    inject_atzmai_guide_link()

    # Build Blog Hub & Individual Illustrated Articles
    blog_dir = DOCS / "blog"
    blog_dir.mkdir(parents=True, exist_ok=True)
    (DOCS / "blog.html").write_text(
        seo_pages.build_blog_index(posts, layout, BASE_URL), encoding="utf-8"
    )
    for post in posts:
        (blog_dir / f"{post['slug']}.html").write_text(
            seo_pages.build_blog_post(post, layout, BASE_URL), encoding="utf-8"
        )

    # Build RSS 2.0 feed + AI Search GEO files (llms.txt & llms-full.txt)
    (DOCS / "feed.xml").write_text(
        seo_pages.build_rss_feed(posts, BASE_URL), encoding="utf-8"
    )
    llms_short, llms_full = seo_pages.build_llms_txt(posts, BASE_URL)
    (DOCS / "llms.txt").write_text(llms_short, encoding="utf-8")
    (DOCS / "llms-full.txt").write_text(llms_full, encoding="utf-8")
    inject_atzmai_llms()

    # Welcome both search engines and AI search crawlers (ChatGPT, Perplexity, Claude, Google AI)
    (DOCS / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\n"
        "User-agent: GPTBot\nAllow: /\n\n"
        "User-agent: OAI-SearchBot\nAllow: /\n\n"
        "User-agent: ChatGPT-User\nAllow: /\n\n"
        "User-agent: PerplexityBot\nAllow: /\n\n"
        "User-agent: ClaudeBot\nAllow: /\n\n"
        "User-agent: Google-Extended\nAllow: /\n\n"
        f"Sitemap: {BASE_URL}/sitemap.xml\n",
        encoding="utf-8",
    )
    pages = [
        ("", "1.0", "daily"),
        ("optimize.html", "1.0", "daily"),
        ("mahshevon-atzmaim-sof-shana.html", "0.9", "daily"),
        ("blog.html", "0.9", "daily"),
        ("rules.html", "0.8", "monthly"),
        ("laws.html", "0.8", "monthly"),
        ("findings.html", "0.7", "monthly"),
    ]
    for lp in seo_pages.SEO_LANDING_PAGES:
        pages.append((lp["slug"], "0.9", "weekly"))
    for post in posts:
        pages.append((f"blog/{post['slug']}.html", "0.8", "monthly"))

    urls_xml = "\n".join(
        f"  <url>\n    <loc>{BASE_URL}/{p}</loc>\n    <changefreq>{freq}</changefreq>\n    <priority>{prio}</priority>\n  </url>"
        for p, prio, freq in pages
    )
    (DOCS / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls_xml}\n</urlset>\n',
        encoding="utf-8",
    )

    sample_src = ROOT / "samples" / "mislaka-sample.xml"
    if sample_src.exists():
        (DOCS / "mislaka-sample.xml").write_text(sample_src.read_text(encoding="utf-8"), encoding="utf-8")

    # Search engine ownership & IndexNow verification files (Bing / ChatGPT / Yandex / GSC)
    (DOCS / "7f4c9a2e8b1d4e6fa03c5d7e9b2a1f48.txt").write_text(
        "7f4c9a2e8b1d4e6fa03c5d7e9b2a1f48\n", encoding="utf-8"
    )
    (DOCS / "google4196d6296d8123fa.html").write_text(
        "google-site-verification: google4196d6296d8123fa.html\n", encoding="utf-8"
    )

    catalog = {
        "schemaVersion": "1.1",
        "project": "lean-israel-pension",
        "toolchain": "leanprover/lean4:v4.23.0",
        "instruments": INSTRUMENTS,
        "theorems": THEOREMS,
    }
    (API_DIR / "pension-catalog.json").write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    (API_DIR / "tax-params-history.json").write_text(
        json.dumps(TAX_PARAMS_HISTORY, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (API_DIR / "marginal-tax-matrix-2026.json").write_text(
        json.dumps(MARGINAL_TAX_MATRIX_2026, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    asset_location_matrix = {
        "schemaVersion": "1.0",
        "leanTheorem": "IlPension.AssetLocation.equityInExemptDominates",
        "principleHe": "בישראל מניות ממוסות ב-25% ריאלי ואג\"ח שקלי ב-15% נומינלי — הפוך מארה\"ב. לכן מרכזים מניות במעטפות פטורות (קה\"ש, פנסיה, גמל) ואג\"ח בתיק החייב.",
        "wrappers": [
            {"id": "hishtalmut", "labelHe": "קרן השתלמות (עד התקרה)", "capGainsTax": "0%", "rebalanceTaxEvent": False, "idealAssets": ["מניות עולמיות (קרן אירית צוברת / מסלול מנייתי)", "REIT"]},
            {"id": "hishtalmut_ira", "labelHe": "קרן השתלמות IRA", "capGainsTax": "0% (עד התקרה)", "rebalanceTaxEvent": False, "idealAssets": ["קרן סל אירית צוברת עולמית"], "avoidAssets": ["קרן נאמנות חייבת", "ETF אמריקני מחלק (25% ניכוי דיבידנד במקור)"]},
            {"id": "pension_gemel", "labelHe": "קרן פנסיה / קופת גמל", "capGainsTax": "0% בצבירה (קצבה מגיל 60)", "rebalanceTaxEvent": False, "idealAssets": ["מסלול מחקה מדד מניות (לצעירים וצוברים)"]},
            {"id": "gml_hashkaa", "labelHe": "קופת גמל להשקעה (תיקון 21)", "capGainsTax": "25% ריאלי בהון / 0% כקצבה מגיל 60", "rebalanceTaxEvent": False, "idealAssets": ["מרחב איזון (מניות + אג\"ח) ללא אירוע מס"]},
            {"id": "amendment_190", "labelHe": "תיקון 190 (מעל 60 + קצבה מזערית)", "capGainsTax": "15% נומינלי בהון / 0% כקצבה", "rebalanceTaxEvent": False, "idealAssets": ["מניות/כללי באינפלציה נמוכה (<40% מהתשואה)"]},
            {"id": "taxable", "labelHe": "תיק השקעות חייב במס", "capGainsTax": "25% ריאלי מניות / 15% נומינלי אג\"ח שקלי", "rebalanceTaxEvent": True, "idealAssets": ["אג\"ח ממשלתי שקלי / מק\"מ / קרן כספית", "יתרת מניות לאחר מילוי המעטפות הפטורות"]},
        ],
    }
    (API_DIR / "asset-location-matrix.json").write_text(
        json.dumps(asset_location_matrix, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    tracks_benchmark = {
        "schemaVersion": "1.0",
        "legalRefs": [
            "חוזר רשות שוק ההון — בחירת קרנות פנסיה נבחרות (ברירת מחדל), 2024–2029",
            "חוזר רשות שוק ההון — מסלולי השקעה בקופות גמל (מודל חכ\"ם ורפורמת המסלולים 2024)",
            "תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (הוצאות ישירות), התשס\"ח-2008",
        ],
        "selectedDefaultPensionFunds2024_2029": [
            {"provider": "אינפיניטי", "depositFeePct": 1.00, "accumFeePct": 0.22, "retireeAccumFeePct": 0.30},
            {"provider": "אלטשולר שחם", "depositFeePct": 1.00, "accumFeePct": 0.22, "retireeAccumFeePct": 0.30},
            {"provider": "מור", "depositFeePct": 1.00, "accumFeePct": 0.22, "retireeAccumFeePct": 0.30},
            {"provider": "מיטב", "depositFeePct": 1.00, "accumFeePct": 0.22, "retireeAccumFeePct": 0.30},
        ],
        "trackTransparencyWarnings": [
            {
                "trackName": "עוקב מדדים גמיש (רפורמת 2024)",
                "warningHe": "שם זהה לחלוטין בין גופים אך מדיניות שונה דרמטית (100% מדדי ישראל מול 100% S&P 500) — חובה לבדוק הרכב נכסים רבעוני לפני בחירה.",
                "observedReturnSpreadPct": 40,
            },
            {
                "trackName": "בני 50 ומטה (מודל חכ\"ם)",
                "warningHe": "אין סטנדרטיזציה מחייבת בשיעור המניות בין הגופים (נע בין ~45% ל-75%+). חוסך צעיר המעוניין ב-100% מניות צריך לבחור מסלול מחקה מדד מניות ייעודי.",
            },
            {
                "trackName": "מחקה מדד S&P 500",
                "warningHe": "ריכוזיות לשוק האמריקאי בלבד וחשיפה לא מגודרת למט\"ח (דולר/שקל) ברוב המסלולים — לשקול פיזור עולמי וסיכון מטבעי לקראת פרישה.",
            },
        ],
        "feeBenchmarks": {
            "passiveHishtalmutTargetAccumPct": 0.50,
            "unionHishtalmutTypicalAccumPct": 0.20,
            "iraTypicalAccumPct": 0.35,
            "directExpensesStatutoryCapPct": 0.25,
            "dormantPensionStatutoryMaxAccumPct": 0.50,
            "activePensionStatutoryMaxDepositPct": 6.00,
        },
    }
    (API_DIR / "tracks-benchmark.json").write_text(
        json.dumps(tracks_benchmark, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Built site in {DOCS} ({len(INSTRUMENTS)} instruments, {len(THEOREMS)} theorems, 5 JSON API datasets).")


if __name__ == "__main__":
    main()
