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
    {
        "name": "severanceClawbackExceedsNominal",
        "file": "IlPension/RetirementOpt.lean",
        "method": "omega",
        "category": "retirement",
        "titleHe": "מלכודת ה-1.35× בטופס 161ד (§9א): משיכת פיצויים פטורים שורפת יותר פטור משוויים",
        "titleEn": "Form 161d (§9a) 1.35x clawback trap: exempt severance burns more basket than its nominal value",
        "descHe": "מוכיח שלכל סכום פיצויים פטור חיובי, הפגיעה בסל הפטור (1.35×) גדולה ממשית מהסכום שנמשך.",
        "descEn": "Proves that for any positive exempt severance withdrawal, the 1.35x basket reduction strictly exceeds the amount withdrawn.",
    },
    {
        "name": "spreadingSavesWhenPostRateLower",
        "file": "IlPension/RetirementOpt.lean",
        "method": "omega",
        "category": "retirement",
        "titleHe": "פריסת מס על פיצויים (§8(ג)) חוסכת מס בכל ירידה במדרגת המס בפרישה",
        "titleEn": "§8(c) severance tax spreading strictly saves tax whenever post-retirement rate is lower",
        "descHe": "מוכיח חיסכון מס חיובי מוחלט כאשר מדרגת המס בשנות הפרישה נמוכה מהמדרגה בשנה האחרונה לעבודה.",
        "descEn": "Proves strictly positive tax savings whenever post-retirement marginal tax rate is below the pre-retirement rate.",
    },
    {
        "name": "amendment190BeatsRealTaxWhenLowInflation",
        "file": "IlPension/RetirementOpt.lean",
        "method": "omega",
        "category": "retirement",
        "titleHe": "נקודת האיזון של תיקון 190: 15% נומינלי עדיף על 25% ריאלי כשהאינפלציה < 40% מהתשואה",
        "titleEn": "Amendment 190 break-even: 15% nominal beats 25% real whenever inflation is under 40% of nominal gain",
        "descHe": "מוכיח את התנאי המדויק 3×nominalGain < 5×realGain שבגינו משיכה הונית בתיקון 190 זולה ממס רווחי הון רגיל.",
        "descEn": "Proves the exact condition 3*nominalGain < 5*realGain under which Amendment 190 lump-sum tax strictly beats 25% real tax.",
    },
    {
        "name": "lowerFeeReducesDrag",
        "file": "IlPension/Mislaka.lean",
        "method": "Nat.mul_le_mul_left",
        "category": "mislaka",
        "titleHe": "הוזלת דמי ניהול מצבירה בקופה מהמסלקה מקטינה ישירות את השחיקה השנתית",
        "titleEn": "Lowering accumulation fee on any Mislaka holding reduces annual fee drag",
        "descHe": "מוכיח לכל קופה מהמסלקה כי הפחתת שיעור דמי הניהול מצבירה מקטינה או משמרת את עלות דמי הניהול השנתית.",
        "descEn": "Proves for every parsed Mislaka holding that reducing accumulation fee never increases annual fee cost.",
    },
    {
        "name": "sampleExcessFeeCheck",
        "file": "IlPension/Mislaka.lean",
        "method": "decide +kernel",
        "category": "mislaka",
        "titleHe": "אימות חישוב עודף דמי ניהול (0.50% מול בנצ׳מרק 0.22% על מיליון ₪ = 2,800 ₪/שנה)",
        "titleEn": "Verified excess fee check (0.50% vs 0.22% benchmark on NIS 1M = NIS 2,800/yr)",
        "descHe": "בדיקת קרנל מדויקת של נוסחת חישוב עודף דמי הניהול השנתיים מעל תקרת קרן ברירת מחדל.",
        "descEn": "Kernel-checked exact calculation of annual excess management fee above default-fund benchmark.",
    },
    {
        "name": "coupleDoubles161dBasket",
        "file": "IlPension/CouplesOpt.lean",
        "method": "omega",
        "category": "couples",
        "titleHe": "לזוג נשוי סל פטור כפול ב-161ד (1,935,036 ₪ ב-2026 — לכל בן זוג בנפרד)",
        "titleEn": "Married couples have double the §9a Form 161d exemption basket (NIS 1,935,036 in 2026)",
        "descHe": "מוכיח כי תקרת הפטור בסעיף 9א אישית לכל בן זוג ומכפילה את סל הפטור המשפחתי.",
        "descEn": "Proves that the §9a exemption basket applies individually to each spouse, doubling household exemption capacity.",
    },
    {
        "name": "coupleDoublesGmlCap",
        "file": "IlPension/CouplesOpt.lean",
        "method": "omega",
        "category": "couples",
        "titleHe": "פיצול קופת גמל להשקעה בין בני זוג מכפיל את התקרה השנתית ל-163,422 ₪",
        "titleEn": "Splitting Investment Provident Fund across both spouses doubles annual cap to NIS 163,422",
        "descHe": "מוכיח שלכל אופק הפקדה חיובי, ניצול שתי תקרות אישיות מגדיל ממשית את סכום המקלט הפטור ממס.",
        "descEn": "Proves that for any positive horizon, using both spouses' annual caps strictly increases tax-free shelter capacity.",
    },
    {
        "name": "splittingToLowerTaxSpouseSaves",
        "file": "IlPension/CouplesOpt.lean",
        "method": "omega",
        "category": "couples",
        "titleHe": "ניתוב הכנסה חייבת לבן הזוג במדרגת המס הנמוכה יותר חוסך מס מובטח",
        "titleEn": "Routing taxable income to the lower-bracket spouse guarantees positive tax savings",
        "descHe": "מוכיח חיסכון מס חיובי מוחלט בכל פער מדרגות מס בין בני הזוג בפרישה.",
        "descEn": "Proves strictly positive household tax savings whenever post-retirement marginal brackets differ.",
    },
    {
        "name": "drawTaxableBeforeHishtalmutDominates",
        "file": "IlPension/DrawdownOrder.lean",
        "method": "omega",
        "category": "drawdown",
        "titleHe": "סדר משיכת נכסים: משיכת תיק חייב במס לפני קרן השתלמות (§9(16א)) תמיד עדיפה מתמטית",
        "titleEn": "Drawdown order: withdrawing taxable assets before Keren Hishtalmut (§9(16a)) strictly dominates",
        "descHe": "מוכיח לכל סכום משיכה ותשואה כי השארת קרן ההשתלמות הפטורה ממס לצבירה אחרונה מגדילה בוודאות את ההון הנותר.",
        "descEn": "Proves universally that keeping tax-exempt Keren Hishtalmut compounding last strictly increases ending net wealth.",
    },
    {
        "name": "hishtalmutDrawdownExample",
        "file": "IlPension/DrawdownOrder.lean",
        "method": "decide +kernel",
        "category": "drawdown",
        "titleHe": "דוגמה מאומתת: משיכת 300,000 ₪ מהתיק החייב במקום מקרן השתלמות חוסכת 4,500 ₪ בשנה הראשונה בלבד",
        "titleEn": "Verified example: drawing NIS 300k from taxable before Hishtalmut saves NIS 4,500 in year 1 alone",
        "descHe": "בדיקת קרנל מדויקת של הפער W × (rExempt - rTaxable) בשנה אחת בלבד לפני אפקט הריבית דריבית.",
        "descEn": "Kernel-checked exact single-year advantage W * (rExempt - rTaxable) before multi-year compounding.",
    },
    {
        "name": "companyPensionBeatsDividend",
        "file": "IlPension/OwnerOpt.lean",
        "method": "omega",
        "category": "owner",
        "titleHe": "בעל שליטה: הפקדה מוכרת מהחברה לפנסיה עדיפה על דיבידנד בכל מדרגת פרישה מתחת ל-46.1%",
        "titleEn": "Controlling shareholder: deductible company pension strictly beats dividend whenever post-retirement tax < 46.1%",
        "descHe": "מוכיח כי מס חברות 23% + דיבידנד 30% משאירים 53.9% נטו בלבד (46.1% מס אפקטיבי), ולכן הפקדה מוכרת עדיפה מתמטית.",
        "descEn": "Proves 23% corporate + 30% dividend tax leaves only 53.9% net (46.1% effective tax), so deductible company pension strictly wins.",
    },
    {
        "name": "ownerPensionVsDividendExample",
        "file": "IlPension/OwnerOpt.lean",
        "method": "decide +kernel",
        "category": "owner",
        "titleHe": "דוגמת בעל שליטה: 50,000 ₪ רווח חברה מניבים 40,000 ₪ בפנסיה מול 26,950 ₪ בדיבידנד (חיסכון 13,050 ₪)",
        "titleEn": "Controlling shareholder example: NIS 50k company profit yields NIS 40k via pension vs NIS 26,950 via dividend",
        "descHe": "אימות קרנל מדויק לפער הנטו בין משיכת דיבידנד להפקדה פנסיונית מוכרת מהחברה.",
        "descEn": "Kernel-checked exact net comparison between dividend extraction and deductible company pension contribution.",
    },
    {
        "name": "scheduleMonotone2025to2028",
        "file": "IlPension/Form161dSchedule.lean",
        "method": "decide +kernel",
        "category": "form161d",
        "titleHe": "מתווה סעיף 9א עולה ממש בכל שנה: 57% (2025) → 57.5% (2026) → 62.5% (2027) → 67% (2028)",
        "titleEn": "§9a statutory exemption rises strictly each year: 57% (2025) → 57.5% (2026) → 62.5% (2027) → 67% (2028)",
        "descHe": "מוכיח את העלייה ההדרגתית של אחוז הפטור על הקצבה המזכה עד 2028.",
        "descEn": "Verifies the strict year-by-year statutory ramp-up of the §9a qualified pension exemption through 2028.",
    },
    {
        "name": "futureTrancheFrom2026Exact",
        "file": "IlPension/Form161dSchedule.lean",
        "method": "decide +kernel",
        "category": "form161d",
        "titleHe": "שווי הפעימות העתידיות מ-2026 עד 2028 בטופס 161ד: +161,253 ₪ לאדם (322,506 ₪ לזוג)",
        "titleEn": "Exact future §9a tranches from 2026 to 2028: +NIS 161,253 per person (NIS 322,506 per couple)",
        "descHe": "אימות קרנל מדויק של תוספת סל הפטור בין 2026 (57.5%) ל-2028 (67%) שניתן לשריין לקצבה או להיוון.",
        "descEn": "Kernel-checked exact additional exemption basket unlocked between 2026 (57.5%) and 2028 (67%).",
    },
    {
        "name": "pre2008ExemptAt60",
        "file": "IlPension/EdgeReleases.lean",
        "method": "simp",
        "category": "edge",
        "titleHe": "כספים הוניים לפני 2008 (תיקון 3): פטור מלא (0%) מגיל 60 וללא פגיעה בסל 161ד",
        "titleEn": "Pre-2008 lump-sum funds: 0% tax at age 60+ with zero Form 161d clawback",
        "descHe": "מוכיח שמשיכת תגמולים שהופקדו לפני 1.1.2008 בגיל 60+ פטורה ממס ואינה מקטינה את סל הפטור של סעיף 9א.",
        "descEn": "Proves pre-2008 provident deposits withdrawn at 60+ incur 0% tax and 0 clawback on the §9a basket.",
    },
    {
        "name": "lowerFactorGivesHigherPension",
        "file": "IlPension/EdgeReleases.lean",
        "method": "Nat.div_le_div_left",
        "category": "edge",
        "titleHe": "ביטוח מנהלים עם מקדם מובטח: מקדם נמוך יותר (למשל 155 מול 200) מניב קצבה גבוהה יותר",
        "titleEn": "Guaranteed conversion factor: lower factor (e.g. 155 vs 200) strictly yields higher monthly pension",
        "descHe": "מוכיח מתמטית את יתרון המקדם המובטח (6,451 ₪ מול 5,000 ₪ על מיליון ₪) לפני החלטת ניוד.",
        "descEn": "Proves the lifetime monthly pension advantage of a lower guaranteed factor before deciding whether to port.",
    },
    {
        "name": "sec9_5UnlocksFullCommutation",
        "file": "IlPension/EdgeReleases.lean",
        "method": "rfl",
        "category": "edge",
        "titleHe": "שילוב פטור נכות §9(5) עם 161ד משחרר 100% מסל הפטור להיוון חד-פעמי פטור ממס",
        "titleEn": "Combining §9(5) disability exemption with Form 161d unlocks 100% of the basket for tax-free commutation",
        "descHe": "מאחר שהקצבה החודשית פטורה תחת §9(5), ניתן להפנות את כל סל הפטור של 161ד למשיכה הונית פטורה.",
        "descEn": "Since monthly pension is already exempt under §9(5), 100% of the Form 161d basket can be used for lump-sum commutation.",
    },
    {
        "name": "bestSpreadNeverWorse",
        "file": "IlPension/EdgeReleases.lean",
        "method": "omega",
        "category": "edge",
        "titleHe": "פריסת פיצויים §8(ג): השוואת פריסה אחורה, קדימה וללא פריסה בוחרת תמיד את המס המינימלי",
        "titleEn": "§8(c) severance spreading: choosing min(current, forward, backward) guarantees minimal tax rate",
        "descHe": "מוכיח שהשוואת פריסה אחורה (6 שנים) מול פריסה קדימה (6 שנים) משיגה תמיד את שיעור המס הנמוך ביותר.",
        "descEn": "Proves comparing backward vs forward 6-year spreading always achieves the lowest effective tax rate.",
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
.chip-row { display: flex; gap: 8px; flex-wrap: wrap; }
.chip {
  padding: 8px 14px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--ink);
  cursor: pointer;
  font-size: 0.92rem;
  font-weight: 500;
  transition: all 0.12s ease;
}
.chip:hover { border-color: var(--accent); background: var(--accent-soft); }
.chip.active { background: var(--accent); color: #fff; border-color: var(--accent); }
.wiz-step { padding: 14px 0; border-bottom: 1px solid var(--border); }
.wiz-step:last-child { border-bottom: none; padding-bottom: 0; }
.wiz-q { font-weight: 600; margin: 0 0 10px; font-size: 0.98rem; display: flex; justify-content: space-between; align-items: center; gap: 8px; }
details.adv-drawer > summary {
  list-style: none;
  cursor: pointer;
  padding: 14px 18px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  font-weight: 600;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
details.adv-drawer[open] > summary { margin-bottom: 16px; border-color: var(--accent); background: var(--accent-soft); color: var(--accent); }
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
      {nav_item("optimize.html", "optimize", "אופטימיזציית פרישה", "Retirement Optimizer")}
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
    n_instr = len(INSTRUMENTS)
    n_refs = sum(i["internalRefs"] + i["externalRefs"] for i in INSTRUMENTS)
    n_theorems = len(THEOREMS)
    body = f"""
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
    <a class="btn secondary" href="optimize.html" data-he="לאופטימייזר הפרישה ←" data-en="Open Retirement Optimizer →">לאופטימייזר הפרישה ←</a>
  </form>
</section>

<section class="grid">
  <div class="card">
    <div class="stat-num">{n_instr}</div>
    <div class="stat-label" data-he="דברי חקיקה וצווי הרחבה במאגר" data-en="Pension laws & extension orders indexed">דברי חקיקה וצווי הרחבה במאגר</div>
  </div>
  <div class="card">
    <div class="stat-num">{n_refs}</div>
    <div class="stat-label" data-he="הפניות פנימיות וחיצוניות מאומתות ב-Lean 4" data-en="Internal & external citations kernel-checked">הפניות פנימיות וחיצוניות מאומתות ב-Lean 4</div>
  </div>
  <div class="card">
    <div class="stat-num">{n_theorems}</div>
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


def build_optimize() -> str:
    body = """
<div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
  <span class="badge" data-he="🔒 אפס פרטים מזהים · בלי שם, בלי ת״ז, 100% מקומי בדפדפן"
        data-en="🔒 Zero PII · No name, no ID, 100% local in browser">
    🔒 אפס פרטים מזהים · בלי שם, בלי ת״ז, 100% מקומי בדפדפן
  </span>
  <span class="badge" data-he="✓ מאומת ב-28 משפטים ב-Lean 4"
        data-en="✓ Verified by 28 Lean 4 theorems">
    ✓ מאומת ב-28 משפטים ב-Lean 4
  </span>
</div>
<h1 style="margin-top:12px" data-he="5 שאלות ב-45 שניות — כמה כסף אפשר לשחרר לפני הפרישה?"
    data-en="5 Questions in 45 Seconds — Maximize Your Net Retirement">
  5 שאלות ב-45 שניות — כמה כסף אפשר לשחרר לפני הפרישה?
</h1>
<p style="color:var(--muted);max-width:74ch"
   data-he="בחר טווחים כלליים בלבד וקבל מיד תוכנית פעולה מדורגת לפי חיסכון מס נטו בשקלים. רוצה לדייק עד השקל? תוכל לפתוח למטה את המצב המתקדם או לגרור קובץ מהמסלקה הפנסיונית."
   data-en="Pick rough ranges to get an instant ranked tax-saving plan in NIS. Want exact precision? Expand the advanced fields or drop a local Mislaka ZIP/XML below.">
  בחר טווחים כלליים בלבד וקבל מיד תוכנית פעולה מדורגת לפי חיסכון מס נטו בשקלים. רוצה לדייק עד השקל? תוכל לפתוח למטה את המצב המתקדם או לגרור קובץ מהמסלקה הפנסיונית.
</p>

<section class="card" id="quick-wizard" style="margin-bottom:24px;border:2px solid var(--accent)">
  <div class="wiz-step">
    <div class="wiz-q">
      <span data-he="1. מה הגיל שלך?" data-en="1. What is your age?">1. מה הגיל שלך?</span>
      <span class="pill" id="wiz-age-badge" style="font-size:1rem">62</span>
    </div>
    <input id="wiz-age" type="range" min="45" max="72" value="62" style="width:100%;accent-color:var(--accent)">
  </div>

  <div class="wiz-step">
    <div class="wiz-q"><span data-he="2. מצב משפחתי ומעמד" data-en="2. Household & work status">2. מצב משפחתי ומעמד</span></div>
    <div class="chip-row" style="margin-bottom:8px">
      <button type="button" class="chip active" id="mode-single" onclick="setCoupleMode(false)" data-he="יחיד" data-en="Single">יחיד</button>
      <button type="button" class="chip" id="mode-couple" onclick="setCoupleMode(true)" data-he="זוג נשוי (פיצול מקלטי מס)" data-en="Married Couple">זוג נשוי (פיצול מקלטי מס)</button>
    </div>
    <div class="chip-row">
      <button type="button" class="chip active" id="status-employee" onclick="setWorkStatus('employee')" data-he="שכיר" data-en="Employee">שכיר</button>
      <button type="button" class="chip" id="status-self" onclick="setWorkStatus('self')" data-he="עצמאי" data-en="Self-Employed">עצמאי</button>
      <button type="button" class="chip" id="status-owner" onclick="setWorkStatus('owner')" data-he="בעל שליטה (חברה בע״מ)" data-en="Controlling Shareholder (Ltd)">בעל שליטה (חברה בע״מ)</button>
    </div>
  </div>

  <div class="wiz-step">
    <div class="wiz-q"><span data-he="3. טווח הכנסה חודשית ברוטו (הערכה גסה)" data-en="3. Gross monthly income range">3. טווח הכנסה חודשית ברוטו (הערכה גסה)</span></div>
    <div class="chip-row" id="wiz-income-row">
      <button type="button" class="chip" data-inc="low" onclick="setWizIncome('low')">עד 12,000 ₪</button>
      <button type="button" class="chip" data-inc="mid" onclick="setWizIncome('mid')">12K–22K ₪</button>
      <button type="button" class="chip active" data-inc="high" onclick="setWizIncome('high')">22K–35K ₪</button>
      <button type="button" class="chip" data-inc="top" onclick="setWizIncome('top')">35,000+ ₪</button>
    </div>
  </div>

  <div class="wiz-step">
    <div class="wiz-q"><span data-he="4. סדר גודל פיצויים / מענקי פרישה צפויים" data-en="4. Expected severance / retirement grant">4. סדר גודל פיצויים / מענקי פרישה צפויים</span></div>
    <div class="chip-row" id="wiz-sev-row">
      <button type="button" class="chip" data-sev="none" onclick="setWizSev('none')">אין / מעט</button>
      <button type="button" class="chip active" data-sev="mid" onclick="setWizSev('mid')">100K–300K ₪</button>
      <button type="button" class="chip" data-sev="high" onclick="setWizSev('high')">300,000+ ₪</button>
    </div>
  </div>

  <div class="wiz-step">
    <div class="wiz-q"><span data-he="5. סמן מה יש לך (כן/לא בלבד, בלי סכומים)" data-en="5. Check what applies to you (no amounts needed)">5. סמן מה יש לך (כן/לא בלבד, בלי סכומים)</span></div>
    <div class="chip-row" id="wiz-flags-row">
      <button type="button" class="chip active" data-flag="hishtalmut" onclick="toggleWizFlag(this)">✓ קרן השתלמות</button>
      <button type="button" class="chip active" data-flag="liquid" onclick="toggleWizFlag(this)">✓ הון פנוי 200K+ ₪</button>
      <button type="button" class="chip" data-flag="gf" onclick="toggleWizFlag(this)">ביטוח מנהלים לפני 2013</button>
      <button type="button" class="chip" data-flag="pre2008" onclick="toggleWizFlag(this)">כספים לפני 2008</button>
      <button type="button" class="chip" data-flag="sec95" onclick="toggleWizFlag(this)">פטור נכות §9(5)</button>
      <button type="button" class="chip" data-flag="niwork" onclick="toggleWizFlag(this)">עבודה חלקית בגיל 67–70</button>
    </div>
  </div>
</section>

<section class="grid" id="opt-kpis" style="margin-bottom:24px"></section>

<h2 class="section-title" data-he="תוכנית הפעולה שלך — מדורגת לפי רווח נטו בשקלים" data-en="Your Ranked Action Plan by Net NIS Impact">
  תוכנית הפעולה שלך — מדורגת לפי רווח נטו בשקלים
</h2>
<div id="opt-plan" class="grid" style="grid-template-columns:1fr;margin-bottom:28px"></div>

<h2 class="section-title" data-he="השוואה: ללא תכנון מול אסטרטגיה ממוטבת" data-en="Comparison: Baseline vs Optimized Strategy">
  השוואה: ללא תכנון מול אסטרטגיה ממוטבת
</h2>
<table style="margin-bottom:28px">
  <thead>
    <tr>
      <th data-he="מדד" data-en="Metric">מדד</th>
      <th data-he="ברירת מחדל (ללא תכנון)" data-en="Baseline (No Planning)">ברירת מחדל (ללא תכנון)</th>
      <th data-he="אסטרטגיה ממוטבת (מאומתת Lean)" data-en="Optimized (Lean-Verified)">אסטרטגיה ממוטבת (מאומתת Lean)</th>
      <th data-he="שיפור נטו" data-en="Net Gain">שיפור נטו</th>
    </tr>
  </thead>
  <tbody id="opt-compare"></tbody>
</table>

<details class="adv-drawer" id="mislaka-drawer" style="margin-bottom:16px">
  <summary>
    <span data-he="📂 מדרגה 3: דיוק עד השקל — העלאת קובץ ZIP / XML מהמסלקה הפנסיונית (100% מקומי)" data-en="📂 Stage 3: Exact Precision — Upload Local Mislaka ZIP / XML">
      📂 מדרגה 3: דיוק עד השקל — העלאת קובץ ZIP / XML מהמסלקה הפנסיונית (100% מקומי)
    </span>
    <span class="pill" data-he="פתח / סגור" data-en="Toggle">פתח / סגור</span>
  </summary>
  <section class="card" style="margin-bottom:0;border:2px dashed var(--accent);background:#f4f8fc">
    <div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;align-items:center">
      <div>
        <h2 style="margin:0 0 4px;font-size:1.12rem" data-he="ייבוא אוטומטי מהמסלקה הפנסיונית (ZIP / XML)" data-en="Auto-Import from Israeli Pension Clearinghouse (ZIP / XML)">
          ייבוא אוטומטי מהמסלקה הפנסיונית (ZIP / XML)
        </h2>
        <p style="margin:0;color:var(--muted);font-size:0.9rem"
           data-he="העלה קובץ ZIP או XML מהמסלקה הפנסיונית (swiftness.co.il). הקובץ מפוענח 100% מקומית בדפדפן — שום מידע לא נשלח לשום שרת."
           data-en="Upload a ZIP or XML file from the Pension Clearinghouse. Parsed 100% locally in your browser — zero data leaves your device.">
          העלה קובץ ZIP או XML מהמסלקה הפנסיונית (swiftness.co.il). הקובץ מפוענח 100% מקומית בדפדפן — שום מידע לא נשלח לשום שרת.
        </p>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <label class="btn" style="cursor:pointer">
          <span data-he="בחר קובץ ZIP / XML" data-en="Choose ZIP / XML">בחר קובץ ZIP / XML</span>
          <input id="mislaka-file" type="file" accept=".zip,.xml" multiple style="display:none">
        </label>
        <button type="button" class="btn secondary" id="mislaka-sample-btn" data-he="טען קובץ מסלקה לדוגמה" data-en="Load sample Mislaka XML">טען קובץ מסלקה לדוגמה</button>
      </div>
    </div>
    <div id="mislaka-status" style="margin-top:10px;font-size:0.9rem"></div>
    <details style="margin-top:14px;background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:10px 14px">
      <summary style="cursor:pointer;font-weight:600;color:var(--accent)" data-he="❓ איך מפיקים קובץ מהמסלקה הפנסיונית? (מדריך קצר ב-6 צעדים)" data-en="❓ How to download your Mislaka ZIP file? (6-step guide)">
        ❓ איך מפיקים קובץ מהמסלקה הפנסיונית? (מדריך קצר ב-6 צעדים)
      </summary>
      <ol style="margin:10px 0 8px;padding-inline-start:20px;font-size:0.92rem;color:var(--ink)">
        <li>היכנס לאתר המסלקה הפנסיונית: <a href="https://www.swiftness.co.il" target="_blank" rel="noopener"><strong>swiftness.co.il</strong></a>.</li>
        <li>הזדהה באמצעות תעודת זהות וכרטיס אשראי (לזיהוי ותשלום חד-פעמי של כ-<strong>14 ₪</strong>).</li>
        <li>בחר ב<strong>"בקשת מידע מלאה על כל המוצרים הפנסיוניים"</strong>.</li>
        <li>המתן להודעת SMS או מייל שהדוח מוכן (לרוב תוך שעות, עד 3 ימי עסקים).</li>
        <li>הורד מהאזור האישי את קובץ ה-<strong>ZIP</strong> (אין צורך לחלץ אותו — המערכת קוראת ZIP ישירות).</li>
        <li>לחץ למעלה על <strong>"בחר קובץ ZIP / XML"</strong>. הקובץ מפוענח <strong>100% מקומית בדפדפן</strong> — אפשר אפילו לנתק אינטרנט לפני ההעלאה.</li>
      </ol>
      <p style="margin:0;font-size:0.86rem;color:var(--muted)">
        <strong>הערה:</strong> אתר <a href="https://itur.mof.gov.il" target="_blank" rel="noopener">הר הכסף</a> הוא חינמי, אבל מציג רק שמות חברות ללא סכומים ודמי ניהול. לחישוב מדויק נדרש קובץ ה-ZIP/XML מהמסלקה.
      </p>
    </details>
    <div id="mislaka-holdings-wrap" style="display:none;margin-top:14px;overflow-x:auto">
      <table>
        <thead>
          <tr>
            <th data-he="יצרן" data-en="Provider">יצרן</th>
            <th data-he="מוצר / תכנית" data-en="Product / Plan">מוצר / תכנית</th>
            <th data-he="תגמולים" data-en="Savings">תגמולים</th>
            <th data-he="פיצויים" data-en="Severance">פיצויים</th>
            <th data-he="דמי ניהול מצבירה" data-en="Accum. Fee">דמי ניהול מצבירה</th>
            <th data-he="עודף דמי ניהול/שנה" data-en="Excess Fee/yr">עודף דמי ניהול/שנה</th>
          </tr>
        </thead>
        <tbody id="mislaka-rows"></tbody>
      </table>
    </div>
  </section>
</details>

<details class="adv-drawer" id="advanced-drawer" style="margin-bottom:24px">
  <summary>
    <span data-he="⚙️ מדרגה 2: עריכת כל הנתונים המדויקים, זוגות, עצמאים/בעל שליטה, Drawdown, מתווה 161ד ו-10 תקנות הקצה" data-en="⚙️ Stage 2: Fine-Tune Exact Numbers, Couples, Owner, Drawdown, 161d & 10 Edge Rules">
      ⚙️ מדרגה 2: עריכת כל הנתונים המדויקים, זוגות, עצמאים/בעל שליטה, Drawdown, מתווה 161ד ו-10 תקנות הקצה
    </span>
    <span class="pill" data-he="פתח / סגור" data-en="Toggle">פתח / סגור</span>
  </summary>

<div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:18px;align-items:center">
  <strong style="font-size:0.9rem;color:var(--muted)" data-he="פרופילים לדוגמה:" data-en="Quick presets:">פרופילים לדוגמה:</strong>
  <button type="button" class="btn secondary" onclick="applyPreset('salaried62')" data-he="שכיר בן 62 עם פיצויים גבוהים" data-en="Salaried 62 (high severance)">שכיר בן 62 עם פיצויים גבוהים</button>
  <button type="button" class="btn secondary" onclick="applyPreset('exec58')" data-he="מנהל בן 58 עם הון פנוי" data-en="Executive 58 (liquid savings)">מנהל בן 58 עם הון פנוי</button>
  <button type="button" class="btn secondary" onclick="applyPreset('couple62')" data-he="זוג בני 62 ו-60 (הון פנוי 800K ₪)" data-en="Couple 62 & 60 (NIS 800K liquid)">זוג בני 62 ו-60 (הון פנוי 800K ₪)</button>
  <button type="button" class="btn secondary" onclick="applyPreset('owner60')" data-he="בעל שליטה בחברה בע״מ בן 60" data-en="Controlling Shareholder 60 (Ltd)">בעל שליטה בחברה בע״מ בן 60</button>
</div>

<section class="card" style="margin-bottom:22px">
  <h2 style="margin-top:0;font-size:1.15rem" data-he="נתוני הפורש והצבירות" data-en="Retiree Profile & Balances">נתוני הפורש והצבירות</h2>
  <div class="form-grid">
    <label class="field">
      <span data-he="גיל נוכחי" data-en="Current age">גיל נוכחי</span>
      <input id="o-age" type="number" min="40" max="75" value="62">
    </label>
    <label class="field">
      <span data-he="גיל פרישה מתוכנן" data-en="Target retirement age">גיל פרישה מתוכנן</span>
      <input id="o-retire" type="number" min="60" max="75" value="67">
    </label>
    <label class="field">
      <span data-he="שכר ברוטו חודשי (₪)" data-en="Gross monthly salary (NIS)">שכר ברוטו חודשי (₪)</span>
      <input id="o-salary" type="number" min="0" step="1000" value="24000">
    </label>
    <label class="field">
      <span data-he="רכיבי שכר לא מבוטחים / בונוס חודשי (₪)" data-en="Uninsured monthly pay / bonus (NIS)">רכיבי שכר לא מבוטחים / בונוס חודשי (₪)</span>
      <input id="o-uninsured" type="number" min="0" step="500" value="3000">
    </label>
    <label class="field">
      <span data-he="מס שולי נוכחי (%)" data-en="Current marginal tax (%)">מס שולי נוכחי (%)</span>
      <input id="o-curtax" type="number" min="0" max="50" step="1" value="35">
    </label>
    <label class="field">
      <span data-he="מס שולי צפוי בפרישה (%)" data-en="Expected post-retirement tax (%)">מס שולי צפוי בפרישה (%)</span>
      <input id="o-posttax" type="number" min="0" max="50" step="1" value="20">
    </label>
    <label class="field">
      <span data-he="צבירה נוכחית בקרן הפנסיה (₪)" data-en="Current pension balance (NIS)">צבירה נוכחית בקרן הפנסיה (₪)</span>
      <input id="o-pension" type="number" min="0" step="50000" value="1600000">
    </label>
    <label class="field">
      <span data-he="פיצויים פטורים ממס למשיכה (§9(7א), ₪)" data-en="Tax-exempt severance available (NIS)">פיצויים פטורים ממס למשיכה (§9(7א), ₪)</span>
      <input id="o-sev-exempt" type="number" min="0" step="10000" value="200000">
    </label>
    <label class="field">
      <span data-he="פיצויים חייבים במס (מעל התקרה, ₪)" data-en="Taxable severance above cap (NIS)">פיצויים חייבים במס (מעל התקרה, ₪)</span>
      <input id="o-sev-taxable" type="number" min="0" step="10000" value="150000">
    </label>
    <label class="field">
      <span data-he="הון פנוי להשקעה / מקלטי מס (₪)" data-en="Liquid savings for tax shelters (NIS)">הון פנוי להשקעה / מקלטי מס (₪)</span>
      <input id="o-liquid" type="number" min="0" step="25000" value="400000">
    </label>
    <label class="field">
      <span data-he="תשואה נומינלית שנתית צפויה (%)" data-en="Expected annual nominal return (%)">תשואה נומינלית שנתית צפויה (%)</span>
      <input id="o-return" type="number" min="1" max="12" step="0.5" value="5.5">
    </label>
    <label class="field">
      <span data-he="אינפלציה שנתית צפויה (%)" data-en="Expected annual inflation (%)">אינפלציה שנתית צפויה (%)</span>
      <input id="o-infl" type="number" min="0" max="8" step="0.5" value="2.5">
    </label>
  </div>
</section>

<section class="card" id="spouse-b-card" style="display:none;margin-bottom:22px;border-inline-start:4px solid var(--accent)">
  <h2 style="margin-top:0;font-size:1.12rem" data-he="נתוני בן/בת הזוג (בן זוג ב׳) — פיצול מקלטי מס" data-en="Spouse B Profile — Tax-Shelter Splitting">
    נתוני בן/בת הזוג (בן זוג ב׳) — פיצול מקלטי מס
  </h2>
  <div class="form-grid">
    <label class="field">
      <span data-he="גיל בן/בת הזוג" data-en="Spouse B age">גיל בן/בת הזוג</span>
      <input id="b-age" type="number" min="40" max="75" value="60">
    </label>
    <label class="field">
      <span data-he="גיל פרישה של בן/בת הזוג" data-en="Spouse B retirement age">גיל פרישה של בן/בת הזוג</span>
      <input id="b-retire" type="number" min="60" max="75" value="65">
    </label>
    <label class="field">
      <span data-he="צבירה פנסיונית של בן/בת הזוג (₪)" data-en="Spouse B pension balance (NIS)">צבירה פנסיונית של בן/בת הזוג (₪)</span>
      <input id="b-pension" type="number" min="0" step="50000" value="1100000">
    </label>
    <label class="field">
      <span data-he="מס שולי צפוי בפרישה — בן זוג ב׳ (%)" data-en="Spouse B post-retirement tax (%)">מס שולי צפוי בפרישה — בן זוג ב׳ (%)</span>
      <input id="b-posttax" type="number" min="0" max="50" step="1" value="10">
    </label>
    <label class="field">
      <span data-he="פיצויים פטורים למשיכה — בן זוג ב׳ (₪)" data-en="Spouse B exempt severance (NIS)">פיצויים פטורים למשיכה — בן זוג ב׳ (₪)</span>
      <input id="b-sev-exempt" type="number" min="0" step="10000" value="120000">
    </label>
  </div>
</section>

<section class="card" id="owner-self-card" style="display:none;margin-bottom:22px;border-inline-start:4px solid #7c3aed">
  <h2 style="margin-top:0;font-size:1.12rem" data-he="אופטימיזציית עצמאי — 16.5% פנסיה (§45א/§47) + קרן השתלמות (§17(5א))" data-en="Self-Employed Optimization — 16.5% Pension + Keren Hishtalmut">
    אופטימיזציית עצמאי — 16.5% פנסיה (§45א/§47) + קרן השתלמות (§17(5א))
  </h2>
  <div class="form-grid">
    <label class="field">
      <span data-he="רווח שנתי חייב במס של העצמאי (₪)" data-en="Annual taxable self-employed profit (NIS)">רווח שנתי חייב במס של העצמאי (₪)</span>
      <input id="s-profit" type="number" min="0" step="10000" value="280000">
    </label>
  </div>
  <div id="self-summary" style="margin-top:12px;font-size:0.94rem"></div>
</section>

<section class="card" id="owner-ltd-card" style="display:none;margin-bottom:22px;border-inline-start:4px solid #b45309">
  <h2 style="margin-top:0;font-size:1.12rem" data-he="אופטימיזציית בעל שליטה (חברה בע״מ) — פנסיה מוכרת מול דיבידנד ותקרת §32(9)" data-en="Controlling Shareholder (Ltd) — Company Pension vs Dividend & §32(9) Cap">
    אופטימיזציית בעל שליטה (חברה בע״מ) — פנסיה מוכרת מול דיבידנד ותקרת §32(9)
  </h2>
  <div class="form-grid">
    <label class="field">
      <span data-he="רווח חברה לפני מס לניתוב שנתי לפנסיה/דיבידנד (₪)" data-en="Annual pre-tax company profit to route (NIS)">רווח חברה לפני מס לניתוב שנתי לפנסיה/דיבידנד (₪)</span>
      <input id="w-profit" type="number" min="0" step="10000" value="50000">
    </label>
    <label class="field">
      <span data-he="הפקדת פיצויים שנתית מהחברה לבעל השליטה (תקרה 13,750 ₪)" data-en="Annual company severance for owner (cap NIS 13,750)">הפקדת פיצויים שנתית מהחברה לבעל השליטה (תקרה 13,750 ₪)</span>
      <input id="w-sev" type="number" min="0" step="1000" value="18000">
    </label>
    <label class="check" style="align-self:end;padding-bottom:8px">
      <input id="w-surtax" type="checkbox">
      <span data-he="חל מס יסף הוני (+5% מעל ~721K ₪ → 49.95% מס דיבידנד)" data-en="Capital surtax applies (+5% → 49.95% dividend tax)">חל מס יסף הוני (+5% מעל ~721K ₪ → 49.95% מס דיבידנד)</span>
    </label>
  </div>
  <div id="owner-summary" style="margin-top:12px;font-size:0.94rem"></div>
</section>

<section class="card" style="margin-bottom:22px;border-inline-start:4px solid var(--ok)">
  <div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:10px">
    <h2 style="margin:0;font-size:1.12rem" data-he="קרן השתלמות וסדר משיכת נכסים בפרישה (Drawdown Order — §9(16א))" data-en="Keren Hishtalmut & Retirement Drawdown Order (§9(16a))">
      קרן השתלמות וסדר משיכת נכסים בפרישה (Drawdown Order — §9(16א))
    </h2>
    <span class="badge" data-he="סדר ממוטב: 1. פיקדונות → 2. תיק חייב במס → 3. קרן השתלמות (0% מס)" data-en="Optimal: 1. Deposits → 2. Taxable → 3. Hishtalmut (0% tax)">
      סדר ממוטב: 1. פיקדונות → 2. תיק חייב במס → 3. קרן השתלמות (0% מס)
    </span>
  </div>
  <div class="form-grid">
    <label class="field">
      <span data-he="יתרת קרן השתלמות פטורה (0% מס, ₪)" data-en="Tax-exempt Keren Hishtalmut (0% tax, NIS)">יתרת קרן השתלמות פטורה (0% מס, ₪)</span>
      <input id="d-hishtalmut" type="number" min="0" step="10000" value="310000">
    </label>
    <label class="field">
      <span data-he="תיק השקעות חייב במס (25% ריאלי, ₪)" data-en="Taxable brokerage (25% real tax, NIS)">תיק השקעות חייב במס (25% ריאלי, ₪)</span>
      <input id="d-taxable" type="number" min="0" step="10000" value="350000">
    </label>
    <label class="field">
      <span data-he="פיקדונות / מזומן (15% נומינלי, ₪)" data-en="Deposits / cash (15% nominal tax, NIS)">פיקדונות / מזומן (15% נומינלי, ₪)</span>
      <input id="d-cash" type="number" min="0" step="10000" value="150000">
    </label>
    <label class="field">
      <span data-he="משיכה חודשית מההון בפרישה (₪)" data-en="Monthly retirement drawdown (NIS)">משיכה חודשית מההון בפרישה (₪)</span>
      <input id="d-monthly" type="number" min="0" step="500" value="4500">
    </label>
    <label class="field">
      <span data-he="אופק משיכה בפרישה (שנים)" data-en="Drawdown horizon (years)">אופק משיכה בפרישה (שנים)</span>
      <input id="d-years" type="number" min="1" max="30" step="1" value="15">
    </label>
  </div>
  <div id="drawdown-summary" style="margin-top:14px;padding-top:12px;border-top:1px solid var(--border);font-size:0.94rem"></div>
</section>

<section class="card" style="margin-bottom:22px;border-inline-start:4px solid #0f766e">
  <div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:10px">
    <h2 style="margin:0;font-size:1.12rem" data-he="מתווה העלאת הפטור ב-161ד (57% → 62.5% → 67%) ושריון פעימות עתידיות" data-en="Form 161d §9a Ramp-Up (57% → 62.5% → 67%) & Future-Tranche Reservation">
      מתווה העלאת הפטור ב-161ד (57% → 62.5% → 67%) ושריון פעימות עתידיות
    </h2>
    <span class="code">IlPension.Form161dSchedule</span>
  </div>
  <div class="form-grid" style="margin-bottom:14px">
    <label class="field">
      <span data-he="שנת הגשת טופס 161ד (קיבוע זכויות)" data-en="Form 161d filing year">שנת הגשת טופס 161ד (קיבוע זכויות)</span>
      <select id="s161-year">
        <option value="2025">2025 (57.0%)</option>
        <option value="2026" selected>2026 (57.5%)</option>
        <option value="2027">2027 (62.5%)</option>
        <option value="2028">2028+ (67.0%)</option>
      </select>
    </label>
    <label class="field">
      <span data-he="ייעוד הפעימות העתידיות (סעיף 5 בטופס 161ד)" data-en="Future tranche reservation choice">ייעוד הפעימות העתידיות (סעיף 5 בטופס 161ד)</span>
      <select id="s161-alloc">
        <option value="auto" data-he="אוטומטי (לפי גובה הקצבה שלך)" data-en="Auto (recommended for your pension)">אוטומטי (לפי גובה הקצבה שלך)</option>
        <option value="pension" data-he="שריון להגדלת הקצבה החודשית הפטורה" data-en="Reserve for monthly tax-free pension">שריון להגדלת הקצבה החודשית הפטורה</option>
        <option value="lumpsum" data-he="שריון להיוון חד-פעמי פטור ממס" data-en="Reserve for tax-free lump-sum commutation">שריון להיוון חד-פעמי פטור ממס</option>
      </select>
    </label>
  </div>
  <div style="overflow-x:auto;margin-bottom:12px">
    <table>
      <thead>
        <tr>
          <th data-he="שנה" data-en="Year">שנה</th>
          <th data-he="אחוז פטור (§9א)" data-en="Exemption %">אחוז פטור (§9א)</th>
          <th data-he="תקרת קצבה פטורה/חודש" data-en="Monthly Exempt Cap">תקרת קצבה פטורה/חודש</th>
          <th data-he="סל פטור מלא (לאדם)" data-en="Full Basket (Single)">סל פטור מלא (לאדם)</th>
          <th data-he="תוספת פעימות עד 2028" data-en="Future Tranches to 2028">תוספת פעימות עד 2028</th>
        </tr>
      </thead>
      <tbody id="s161-rows"></tbody>
    </table>
  </div>
  <div id="s161-rec" style="font-size:0.94rem"></div>
</section>

<section class="card" style="margin-bottom:22px;border-inline-start:4px solid #be185d">
  <div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:10px">
    <h2 style="margin:0;font-size:1.12rem" data-he="מקרי קצה ושחרור מוצרים מיוחדים (10 תקנות קצה)" data-en="Edge-Case Releases & Special Products (10 Statutory Rules)">
      מקרי קצה ושחרור מוצרים מיוחדים (10 תקנות קצה)
    </h2>
    <span class="code">IlPension.EdgeReleases</span>
  </div>
  <div class="form-grid">
    <label class="field">
      <span data-he="כספים הוניים לפני 1.1.2008 (0% מס, ₪)" data-en="Pre-2008 lump-sum funds (0% tax, NIS)">כספים הוניים לפני 1.1.2008 (0% מס, ₪)</span>
      <input id="e-pre2008" type="number" min="0" step="10000" value="0">
    </label>
    <label class="field">
      <span data-he="צבירת קצבה מוכרת / תשלומים פטורים (₪)" data-en="Recognized annuity / exempt payments (NIS)">צבירת קצבה מוכרת / תשלומים פטורים (₪)</span>
      <input id="e-recognized" type="number" min="0" step="10000" value="0">
    </label>
    <label class="field">
      <span data-he="ביטוח מנהלים עם מקדם מובטח — יתרה (₪)" data-en="Guaranteed-factor policy balance (NIS)">ביטוח מנהלים עם מקדם מובטח — יתרה (₪)</span>
      <input id="e-gf-bal" type="number" min="0" step="25000" value="0">
    </label>
    <label class="field">
      <span data-he="מקדם ההמרה המובטח בפוליסה (למשל 155)" data-en="Guaranteed conversion factor (e.g. 155)">מקדם ההמרה המובטח בפוליסה (למשל 155)</span>
      <input id="e-gf-factor" type="number" min="100" max="260" step="1" value="155">
    </label>
    <label class="field">
      <span data-he="דמי ניהול מצבירה בביטוח המנהלים (%)" data-en="Managers insurance accum. fee (%)">דמי ניהול מצבירה בביטוח המנהלים (%)</span>
      <input id="e-gf-fee" type="number" min="0" max="3" step="0.05" value="1.05">
    </label>
    <label class="field">
      <span data-he="ותק בקרן פנסיה ותיקה (שנים — שיא 35)" data-en="Old pension fund service years (cap 35)">ותק בקרן פנסיה ותיקה (שנים — שיא 35)</span>
      <input id="e-oldfund-years" type="number" min="0" max="50" step="1" value="0">
    </label>
    <label class="field">
      <span data-he="קופות קטנות / לא פעילות (תקנה 38א, ₪)" data-en="Small/inactive funds (Reg. 38a, NIS)">קופות קטנות / לא פעילות (תקנה 38א, ₪)</span>
      <input id="e-small-fund" type="number" min="0" step="1000" value="0">
    </label>
    <label class="field">
      <span data-he="מס שולי ממוצע ב-6 השנים האחרונות (פריסה אחורה, %)" data-en="Avg tax rate last 6 yrs (backward spread, %)">מס שולי ממוצע ב-6 השנים האחרונות (פריסה אחורה, %)</span>
      <input id="e-bwd-tax" type="number" min="0" max="50" step="1" value="35">
    </label>
    <label class="field">
      <span data-he="מסלול פרישה בקרן הפנסיה (שאירים + הבטחה)" data-en="Pension payout track (survivors + guarantee)">מסלול פרישה בקרן הפנסיה (שאירים + הבטחה)</span>
      <select id="e-track">
        <option value="0.96" selected data-he="ברירת מחדל: 60% לבן זוג + 60 ח׳ הבטחה" data-en="Default: 60% spouse + 60mo guarantee">ברירת מחדל: 60% לבן זוג + 60 ח׳ הבטחה</option>
        <option value="0.88" data-he="מלא: 100% לבן זוג + 240 ח׳ הבטחה (-8% קצבה)" data-en="Full: 100% spouse + 240mo (-8% payout)">מלא: 100% לבן זוג + 240 ח׳ הבטחה (-8% קצבה)</option>
        <option value="1.08" data-he="רווק / ללא שאירים + 0 ח׳ הבטחה (+12.5% קצבה)" data-en="Single / no survivors (+12.5% payout)">רווק / ללא שאירים + 0 ח׳ הבטחה (+12.5% קצבה)</option>
      </select>
    </label>
  </div>
  <div style="display:flex;gap:18px;flex-wrap:wrap;margin-top:14px">
    <label class="check"><input id="e-sec9-5" type="checkbox"> <span data-he="זכאות לפטור נכות רפואית §9(5) (90%/100%)" data-en="§9(5) medical disability exemption">זכאות לפטור נכות רפואית §9(5) (90%/100%)</span></label>
    <label class="check"><input id="e-reg34" type="checkbox"> <span data-he="עמידה בתנאי תקנה 34 (נכות 75% / רפואי / הכנסה נמוכה)" data-en="Reg. 34 hardship exemption (0% penalty)">עמידה בתנאי תקנה 34 (נכות 75% / רפואי / הכנסה נמוכה)</span></label>
    <label class="check"><input id="e-ni-work" type="checkbox"> <span data-he="עבודה חלקית בגיל 67–70 (§245(ב) + דחיית ביטוח לאומי)" data-en="Part-time work age 67-70 (§245(b) + NI deferral)">עבודה חלקית בגיל 67–70 (§245(ב) + דחיית ביטוח לאומי)</span></label>
  </div>
  <div id="edge-summary" style="margin-top:12px;font-size:0.93rem"></div>
</section>
</details>
"""
    script = """
<script src="mislaka.js"></script>
<script>
let MISLAKA_STATE = { excessAnnualFee: 0, hishtalmutBalance: 0, holdingsCount: 0 };
let COUPLE_MODE = false;
let WORK_STATUS = 'employee';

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
  document.querySelectorAll('#wiz-income-row .chip').forEach(b => b.classList.toggle('active', b.dataset.inc === tier));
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
  document.querySelectorAll('#wiz-sev-row .chip').forEach(b => b.classList.toggle('active', b.dataset.sev === tier));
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

function toggleWizFlag(btn) {
  const on = btn.classList.toggle('active');
  const flag = btn.dataset.flag;
  const label = btn.textContent.replace(/^✓\\s*/, '');
  btn.textContent = on ? '✓ ' + label : label;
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

const PARAMS_2026 = {
  qualifyingPensionCap: 9430,
  exemptionPct: 57,
  minimalPensionThreshold: 5306,
  amendment190LockedTier: 38412,
  investmentProvidentAnnualCap: 81711,
  conversionFactor: 200,
  avgWage: 13769,
  taxCap47: 9700,
  oldAgeBaseMonthly: 2600,
};

function fmt(n) {
  return Math.round(n).toLocaleString('he-IL') + ' ₪';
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

function applyPreset(key) {
  const presets = {
    salaried62: { age: 62, retire: 67, salary: 24000, uninsured: 3000, curtax: 35, posttax: 20, pension: 1600000, sevEx: 200000, sevTax: 150000, liquid: 400000, ret: 5.5, infl: 2.5 },
    exec58:     { age: 58, retire: 67, salary: 36000, uninsured: 6000, curtax: 47, posttax: 20, pension: 2300000, sevEx: 250000, sevTax: 300000, liquid: 850000, ret: 6.0, infl: 2.5 },
    retire66:   { age: 66, retire: 67, salary: 18000, uninsured: 1500, curtax: 31, posttax: 14, pension: 1250000, sevEx: 180000, sevTax: 90000,  liquid: 250000, ret: 5.0, infl: 2.5 },
    couple62:   { age: 62, retire: 67, salary: 28000, uninsured: 4000, curtax: 35, posttax: 20, pension: 1700000, sevEx: 200000, sevTax: 160000, liquid: 800000, ret: 5.5, infl: 2.5, couple: true, bAge: 60, bRetire: 65, bPension: 1150000, bPostTax: 10, bSevEx: 120000 },
    owner60:    { age: 60, retire: 67, salary: 32000, uninsured: 0, curtax: 47, posttax: 20, pension: 2100000, sevEx: 150000, sevTax: 120000, liquid: 700000, ret: 5.5, infl: 2.5, status: 'owner', wProfit: 60000, wSev: 20000 },
  };
  const p = presets[key];
  if (!p) return;
  // Clear any previously imported Mislaka state so stale fees never leak into presets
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
  const age = Math.max(40, numVal('o-age', 62));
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

  // Projected pension at retirement (compound + ongoing mandatory deposits)
  const annualMandatory = Math.min(salary, PARAMS_2026.avgWage) * 0.185 * 12;
  let projPension = pensionBal;
  for (let y = 0; y < yearsToRetire; y++) {
    projPension = projPension * (1 + nomRet) + annualMandatory;
  }
  const baseMonthlyPension = projPension / PARAMS_2026.conversionFactor;

  const actions = [];

  // 1. Form 161d (§9a) 1.35x Severance Clawback Trap — synced with selected s161Year schedule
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
  const basketTaxValue = clawbackBurn * postTax; // Tax saved over 180 months by NOT burning the basket
  const monthly161dBoost = (clawbackBurn / 180) * postTax;
  if (sevExempt > 0) {
    actions.push({
      id: '161d',
      law: 'סעיף 9א (טופס 161ד) + סעיף 9(7א) רצף קצבה',
      leanProof: 'IlPension.RetirementOpt.severanceClawbackExceedsNominal',
      title: 'הימנע ממשיכת פיצויים פטורים — בחר רצף קצבה ושמור את סל הפטור המלא',
      impactNis: basketTaxValue,
      monthlyBoost: monthly161dBoost + (sevExempt / PARAMS_2026.conversionFactor),
      severity: 'high',
      detail: `משיכת ${fmt(sevExempt)} פיצויים פטורים שורפת ${fmt(clawbackBurn)} מסל הפטור של 161ד (נוסחת 1.35×). שמירת הסל חוסכת כ-${fmt(basketTaxValue)} מס על הקצבה (${fmt(monthly161dBoost)}/חודש נטו), והשארת הפיצויים בקצבה מוסיפה עוד כ-${fmt(sevExempt / PARAMS_2026.conversionFactor)}/חודש.`,
    });
  }

  // 2. §8(c) Severance Tax Spreading
  const spreadSavings = sevTaxable > 0 && curTax > postTax ? sevTaxable * (curTax - postTax) : 0;
  if (spreadSavings > 0) {
    actions.push({
      id: 'spread8c',
      law: 'סעיף 8(ג) לפקודת מס הכנסה (פריסת מס קדימה עד 6 שנים)',
      leanProof: 'IlPension.RetirementOpt.spreadingSavesWhenPostRateLower',
      title: 'בצע פריסת מס קדימה על הפיצויים החייבים לשנות הפרישה',
      impactNis: spreadSavings,
      monthlyBoost: 0,
      severity: 'high',
      detail: `במקום לשלם ${Math.round(curTax*100)}% מס שולי היום על ${fmt(sevTaxable)}, פריסה לשנות הפרישה (${Math.round(postTax*100)}%) חוסכת ישירות ${fmt(spreadSavings)} נטו במזומן.`,
    });
  }

  // 3. Investment Provident Fund (קופת גמל להשקעה — §21), single or doubled for married couples
  const gmlMultiplier = COUPLE_MODE ? 2 : 1;
  const gmlCapTotal = Math.min(liquid, PARAMS_2026.investmentProvidentAnnualCap * gmlMultiplier * depositYears);
  const gmlCapSingle = Math.min(liquid, PARAMS_2026.investmentProvidentAnnualCap * depositYears);
  const gmlExtraFromCouple = Math.max(0, gmlCapTotal - gmlCapSingle);
  const horizon = Math.max(depositYears, 5);
  const gmlFinal = gmlCapTotal * Math.pow(1 + nomRet, horizon);
  const gmlNomGain = Math.max(0, gmlFinal - gmlCapTotal);
  const gmlInflPart = gmlCapTotal * (Math.pow(1 + infl, horizon) - 1);
  const gmlRealGain = Math.max(0, gmlNomGain - gmlInflPart);
  const gmlTaxSaved = gmlRealGain * 0.25; // 0% tax as annuity from age 60 vs 25% real tax
  const gmlMonthlyAnnuity = gmlFinal / PARAMS_2026.conversionFactor;
  if (gmlCapTotal > 0) {
    actions.push({
      id: 'gml21',
      law: COUPLE_MODE
        ? 'תיקון 21 — קופת גמל להשקעה לזוג (תקרה כפולה 163,422 ₪/שנה)'
        : 'תיקון 21 — קופת גמל להשקעה (תקרה שנתית 81,711 ₪)',
      leanProof: COUPLE_MODE ? 'IlPension.CouplesOpt.coupleDoublesGmlCap' : 'IlPension.RetirementOpt.recognizedAnnuityZeroTax',
      title: COUPLE_MODE
        ? `פצל קופת גמל להשקעה בין שני בני הזוג (${fmt(gmlCapTotal)} על פני ${yearsToRetire} שנים)`
        : `נצל קופת גמל להשקעה (${fmt(gmlCapTotal)} על פני ${yearsToRetire} שנים) והמר לקצבה פטורה`,
      impactNis: gmlTaxSaved,
      monthlyBoost: gmlMonthlyAnnuity,
      severity: 'medium',
      detail: `הפקדה הדרגתית של ${fmt(gmlCapTotal)}${COUPLE_MODE && gmlExtraFromCouple > 0 ? ' (מתוכם ' + fmt(gmlExtraFromCouple) + ' בזכות התקרה הכפולה של בן/בת הזוג!)' : ''} ומשיכה כקצבה מגיל 60 מעניקה פטור מלא ממס רווחי הון (חיסכון משוער של ${fmt(gmlTaxSaved)}) וקצבה חודשית פטורה ממס של כ-${fmt(gmlMonthlyAnnuity)}.`,
    });
  }

  // 3b. Couple-specific levers: Double 161d basket + Spouse B clawback + Marginal-rate arbitrage
  let coupleBasketExtra = 0;
  let spouseBClawbackBurn = 0;
  if (COUPLE_MODE) {
    const bAge = Math.max(40, numVal('b-age', 60));
    const bRetire = Math.max(bAge, numVal('b-retire', 65));
    const bYears = Math.max(0, bRetire - bAge);
    const bPensionBal = Math.max(0, numVal('b-pension', 0));
    const bPostTax = Math.min(50, Math.max(0, numVal('b-posttax', 10))) / 100;
    const bSevEx = Math.max(0, numVal('b-sev-exempt', 0));
    const bProjPension = bPensionBal * Math.pow(1 + nomRet, bYears);
    const bMonthlyPension = bProjPension / PARAMS_2026.conversionFactor;

    coupleBasketExtra = fullBasket;
    spouseBClawbackBurn = Math.min(fullBasket, 1.35 * bSevEx);
    const bBasketTaxSaved = spouseBClawbackBurn * bPostTax;

    if (bSevEx > 0) {
      actions.push({
        id: 'couple-161d',
        law: 'סעיף 9א לזוג — סל פטור כפול (1,935,036 ₪) + שמירת סל בן זוג ב׳',
        leanProof: 'IlPension.CouplesOpt.coupleDoubles161dBasket',
        title: `שמור גם את סל הפטור של בן/בת הזוג (סל משפחתי מלא: ${fmt(2 * fullBasket)})`,
        impactNis: bBasketTaxSaved,
        monthlyBoost: (spouseBClawbackBurn / 180) * bPostTax + (bSevEx / PARAMS_2026.conversionFactor),
        severity: 'high',
        detail: `לזוג נשוי יש שני סלי פטור נפרדים של ${fmt(fullBasket)} (סה"כ ${fmt(2 * fullBasket)}). הימנעות ממשיכת ${fmt(bSevEx)} פיצויים פטורים אצל בן/בת הזוג מונעת שריפת ${fmt(spouseBClawbackBurn)} מהסל השני וחוסכת ${fmt(bBasketTaxSaved)} במס.`,
      });
    }

    const rateDiff = Math.abs(postTax - bPostTax);
    if (rateDiff > 0.01) {
      const lowerName = bPostTax < postTax ? 'בן/בת הזוג (ב׳)' : 'בן הזוג הראשי (א׳)';
      const lowRate = Math.min(postTax, bPostTax);
      const highRate = Math.max(postTax, bPostTax);
      const routableAnnual = Math.max(24000, Math.min(liquid, 300000) * nomRet);
      const arbSavings15y = routableAnnual * rateDiff * 15;
      const bEligible190 = bRetire >= 60 && bMonthlyPension >= PARAMS_2026.minimalPensionThreshold;
      actions.push({
        id: 'couple-arbitrage',
        law: 'פיצול הכנסות פנסיוניות ומקלטי מס בין בני זוג',
        leanProof: 'IlPension.CouplesOpt.splittingToLowerTaxSpouseSaves',
        title: `נתב הפקדות חדשות והכנסות חייבות ל${lowerName} (מדרגת ${Math.round(lowRate*100)}% במקום ${Math.round(highRate*100)}%)`,
        impactNis: arbSavings15y,
        monthlyBoost: arbSavings15y / 180,
        severity: 'high',
        detail: `פער של ${Math.round(rateDiff*100)}% במדרגת המס בפרישה בין בני הזוג. ניתוב הפקדות והכנסות שוטפות ל${lowerName} חוסך כ-${fmt(arbSavings15y)} על פני 15 שנות פרישה (~${fmt(arbSavings15y/180)}/חודש נטו).${bEligible190 ? ' בנוסף, בן/בת הזוג עומד/ת בתנאי תיקון 190 (' + fmt(bMonthlyPension) + '/חודש ≥ ' + fmt(PARAMS_2026.minimalPensionThreshold) + ').' : ''}`,
      });
    }
  }

  // 4. Amendment 190 (§9a + §125c(c)) on remaining liquid savings
  const remLiquid = Math.max(0, liquid - gmlCapTotal);
  const eligible190 = retireAge >= 60 && baseMonthlyPension >= PARAMS_2026.minimalPensionThreshold;
  if (remLiquid > PARAMS_2026.amendment190LockedTier) {
    const amFinal = remLiquid * Math.pow(1 + nomRet, horizon);
    const amNomGain = Math.max(0, amFinal - remLiquid);
    const amInflPart = remLiquid * (Math.pow(1 + infl, horizon) - 1);
    const amRealGain = Math.max(0, amNomGain - amInflPart);
    const tax190Lump = amNomGain * 0.15;
    const taxStdReal = amRealGain * 0.25;
    const lumpAdvantage = Math.max(0, taxStdReal - tax190Lump);
    const annuityTaxSaved = taxStdReal; // 0% tax if converted to recognized annuity
    const amMonthly = amFinal / PARAMS_2026.conversionFactor;
    const lowInflBeats = 3 * amNomGain < 5 * amRealGain;
    actions.push({
      id: 'am190',
      law: 'תיקון 190 — סעיפים 9א ו-125ג(ג) לפקודת מס הכנסה',
      leanProof: 'IlPension.RetirementOpt.amendment190BeatsRealTaxWhenLowInflation',
      title: eligible190
        ? `הפקד ${fmt(remLiquid)} לתיקון 190 (${lowInflBeats ? '15% נומינלי עדיף על 25% ריאלי' : 'כדאי במיוחד כקצבה מוכרת פטורה'})`
        : `תיקון 190 (נדרשת קצבה מזערית של ${fmt(PARAMS_2026.minimalPensionThreshold)}/חודש)`,
      impactNis: eligible190 ? annuityTaxSaved : 0,
      monthlyBoost: eligible190 ? amMonthly : 0,
      severity: eligible190 ? 'high' : 'warn',
      detail: eligible190
        ? `אתה עומד בתנאי הקצבה המזערית (${fmt(baseMonthlyPension)} ≥ ${fmt(PARAMS_2026.minimalPensionThreshold)}). במשיכה הונית: 15% נומינלי = ${fmt(tax190Lump)} מול 25% ריאלי = ${fmt(taxStdReal)} (${lowInflBeats ? 'חיסכון של ' + fmt(lumpAdvantage) : '25% ריאלי זול יותר באינפלציה זו'}). בהמרה לקצבה מוכרת: 0% מס לכל החיים (חיסכון ${fmt(annuityTaxSaved)}) + ${fmt(amMonthly)}/חודש נטו. שים לב: ${fmt(PARAMS_2026.amendment190LockedTier)} ראשונים נעולים לקצבה.`
        : `הקצבה הצפויה שלך (${fmt(baseMonthlyPension)}) נמוכה מתקרת הקצבה המזערית (${fmt(PARAMS_2026.minimalPensionThreshold)}). יש להגדיל צבירה פנסיונית לפני משיכה הונית בתיקון 190.`,
    });
  }

  // 5. Unused §45a / §47 tax shelter on uninsured salary
  const annualUninsured = Math.min(uninsured, PARAMS_2026.taxCap47) * 12;
  const maxSelfDeposit = annualUninsured * 0.16; // up to 5% credit + 11% deduction
  const annualTaxSave47 = (annualUninsured * 0.05 * 0.35) + (annualUninsured * 0.11 * curTax);
  const totalTaxSave47 = annualTaxSave47 * depositYears;
  if (uninsured > 0 && curTax > 0) {
    actions.push({
      id: 'sec47',
      law: 'סעיפים 45א ו-47 לפקודת מס הכנסה (עמית מוטב — שכר לא מבוטח)',
      leanProof: 'IlPension.TaxBenefits.section45aCreditUpperBound',
      title: `הפקדה עצמאית שנתית של ${fmt(maxSelfDeposit)} על שכר לא מבוטח לפני סוף שנה`,
      impactNis: totalTaxSave47,
      monthlyBoost: (maxSelfDeposit * depositYears) / PARAMS_2026.conversionFactor,
      severity: 'medium',
      detail: `ניצול זיכוי 35% + ניכוי במס השולי (${Math.round(curTax*100)}%) על רכיבי השכר הלא מבוטחים חוסך כ-${fmt(annualTaxSave47)} בשנה (${fmt(totalTaxSave47)} עד הפרישה).`,
    });
  }

  // 6. Mislaka-derived levers: Management Fee Optimization & Keren Hishtalmut Drawdown
  if (MISLAKA_STATE.excessAnnualFee > 0) {
    const feeSavingsToRetire = MISLAKA_STATE.excessAnnualFee * yearsToRetire;
    actions.push({
      id: 'mislaka-fees',
      law: 'דמי ניהול מהמסלקה הפנסיונית (בנצ׳מרק קרן ברירת מחדל)',
      leanProof: 'IlPension.Mislaka.lowerFeeReducesDrag',
      title: `הוזל דמי ניהול בקופות היקרות — חיסכון של ${fmt(MISLAKA_STATE.excessAnnualFee)} בשנה`,
      impactNis: feeSavingsToRetire,
      monthlyBoost: feeSavingsToRetire / PARAMS_2026.conversionFactor,
      severity: 'high',
      detail: `בקבצי המסלקה זוהו קופות עם דמי ניהול מצבירה גבוהים מהבנצ׳מרק (0.22% בפנסיה, 0.50% בביטוח מנהלים, 0.60% בהשתלמות). הוזלה/ניוד חוסכים כ-${fmt(MISLAKA_STATE.excessAnnualFee)} בכל שנה (${fmt(feeSavingsToRetire)} עד הפרישה לפני ריבית דריבית).`,
    });
  }

  // 6b. Year-by-year Drawdown Order Simulator (§9(16a) Keren Hishtalmut drawn last vs first)
  function simulateDrawdown(order, initCash, initTaxable, initHish, annualNeed, years, rNom, rInfl) {
    let cash = initCash, taxBal = initTaxable, taxBasis = initTaxable, hish = initHish;
    const cashRate = Math.max(0.015, rInfl + 0.005); // deposits ~ inflation + 0.5%
    let totalTaxPaid = 0;
    let monthsFunded = 0;
    for (let y = 0; y < years; y++) {
      // Annual growth before withdrawal
      const cashGain = cash * cashRate;
      const cashTax = cashGain * 0.15;
      cash += cashGain - cashTax;
      totalTaxPaid += cashTax;

      taxBal = taxBal * (1 + rNom);
      taxBasis = taxBasis * (1 + rInfl); // CPI-indexed cost basis for 25% real tax
      hish = hish * (1 + rNom); // 0% tax compounding!

      let need = annualNeed;
      for (const b of order) {
        if (need <= 0) break;
        if (b === 'cash' && cash > 0) {
          const take = Math.min(cash, need);
          cash -= take;
          need -= take;
        } else if (b === 'taxable' && taxBal > 0) {
          const realGainRatio = Math.max(0, (taxBal - taxBasis) / taxBal);
          const effTaxRate = 0.25 * realGainRatio;
          const grossNeeded = need / Math.max(0.5, 1 - effTaxRate);
          const grossTake = Math.min(taxBal, grossNeeded);
          const taxHere = grossTake * effTaxRate;
          const netReceived = grossTake - taxHere;
          taxBasis = taxBasis * ((taxBal - grossTake) / taxBal);
          taxBal -= grossTake;
          totalTaxPaid += taxHere;
          need -= netReceived;
        } else if (b === 'hishtalmut' && hish > 0) {
          const take = Math.min(hish, need);
          hish -= take;
          need -= take;
        }
      }
      if (need <= 1) monthsFunded += 12;
      else if (annualNeed > 0) monthsFunded += Math.round(12 * ((annualNeed - need) / annualNeed));
    }
    return { endingWealth: cash + taxBal + hish, totalTaxPaid, monthsFunded, endingHish: hish };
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

  document.getElementById('drawdown-summary').innerHTML = `
    <div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(190px,1fr))">
      <div><strong>הון נותר (סדר ממוטב):</strong><div class="num" style="font-size:1.2rem;color:var(--ok)">${fmt(simOpt.endingWealth)}</div></div>
      <div><strong>הון נותר (משיכת השתלמות קודם):</strong><div class="num" style="font-size:1.2rem;color:var(--muted)">${fmt(simNaive.endingWealth)}</div></div>
      <div><strong>רווח נטו מסדר המשיכה הנכון:</strong><div class="num delta-pos" style="font-size:1.2rem">+${fmt(drawdownNetGain)}</div></div>
      <div><strong>מס שנחסך לאורך ${dYears} שנים:</strong><div class="num delta-pos" style="font-size:1.2rem">${fmt(drawdownTaxSaved)}</div></div>
    </div>
  `;

  if (dHish > 0 && drawdownNetGain > 0) {
    actions.push({
      id: 'drawdown-order',
      law: 'סעיף 9(16א) — סדר משיכת נכסים בפרישה (Drawdown Order)',
      leanProof: 'IlPension.DrawdownOrder.drawTaxableBeforeHishtalmutDominates',
      title: `משוך קודם פיקדונות ותיק חייב במס, ושמור את קרן ההשתלמות (${fmt(dHish)}) אחרונה`,
      impactNis: drawdownNetGain,
      monthlyBoost: drawdownNetGain / (dYears * 12),
      severity: 'high',
      detail: `לאורך ${dYears} שנות משיכה של ${fmt(dAnnualNeed / 12)}/חודש, שמירת קרן ההשתלמות הפטורה ממס (0%) לצבירה אחרונה מוסיפה ${fmt(drawdownNetGain)} להון הנותר וחוסכת ${fmt(drawdownTaxSaved)} במס רווחי הון לעומת משיכת קרן ההשתלמות ראשונה.`,
    });
  }

  // 6c. Self-Employed & Controlling Shareholder (OwnerOpt.lean)
  if (WORK_STATUS === 'self') {
    const sProfit = Math.max(0, numVal('s-profit', 0));
    const halfAvg = 165228 / 2;
    const mandatory = Math.min(sProfit, halfAvg) * 0.0445 + Math.max(0, Math.min(sProfit, 165228) - halfAvg) * 0.1255;
    const eligPen = Math.min(sProfit, 232800);
    const optDeposit = eligPen * 0.165;
    const annualPenTaxSave = eligPen * (0.055 * 0.35 + 0.11 * curTax);
    const hishDeduct = Math.min(sProfit, 293397) * 0.045;
    const annualHishTaxSave = hishDeduct * curTax;
    const totalSelfTaxSave = (annualPenTaxSave + annualHishTaxSave) * yearsToRetire;

    document.getElementById('self-summary').innerHTML = `
      <p style="margin:0 0 6px"><strong>חובת הפקדה שנתית לעצמאי (4.45% / 12.55%):</strong> <span class="num">${fmt(mandatory)}</span> · <strong>הפקדה ממוטבת 16.5%:</strong> <span class="num">${fmt(optDeposit)}/שנה</span></p>
      <p style="margin:0"><strong>קרן השתלמות לעצמאי (§17(5א)):</strong> הוצאה מוכרת 4.5% = <span class="num">${fmt(hishDeduct)}</span> (תקרה פטורה מלאה: <span class="num">20,566 ₪/שנה</span>) · <strong>חיסכון מס שנתי כולל:</strong> <span class="num delta-pos">${fmt(annualPenTaxSave + annualHishTaxSave)}/שנה</span></p>
    `;
    actions.push({
      id: 'self-opt',
      law: 'עצמאי — סעיפים 45א, 47 ו-17(5א) (16.5% פנסיה + 4.5% השתלמות)',
      leanProof: 'IlPension.OwnerOpt.selfEmployedTaxBenefitPositive',
      title: `נצל את מלוא תקרות העצמאי (${fmt(optDeposit)} לפנסיה + 20,566 ₪ להשתלמות בשנה)`,
      impactNis: totalSelfTaxSave,
      monthlyBoost: (optDeposit * yearsToRetire) / PARAMS_2026.conversionFactor,
      severity: 'high',
      detail: `ניצול 5.5% זיכוי + 11% ניכוי בפנסיה + 4.5% הוצאה מוכרת בקרן השתלמות חוסך ${fmt(annualPenTaxSave + annualHishTaxSave)} במס בכל שנה (${fmt(totalSelfTaxSave)} עד הפרישה).`,
    });
  }

  if (WORK_STATUS === 'owner') {
    const wProfit = Math.max(0, numVal('w-profit', 0));
    const wSev = Math.max(0, numVal('w-sev', 0));
    const surtax = document.getElementById('w-surtax').checked;
    const divNetRate = surtax ? 0.5005 : 0.5390; // 77% * 65% or 77% * 70%
    const divEffTax = Math.round((1 - divNetRate) * 10000) / 100;
    const netDiv = wProfit * divNetRate;
    const netPen = wProfit * (1 - postTax);
    const annualAdv = Math.max(0, netPen - netDiv);
    const totalAdv = annualAdv * yearsToRetire;
    const excessSev = Math.max(0, wSev - 13750);
    const excessSevPenalty = excessSev * 0.23;

    document.getElementById('owner-summary').innerHTML = `
      <p style="margin:0 0 6px"><strong>השוואת נטו על ${fmt(wProfit)} רווח חברה:</strong> בדיבידנד (${divEffTax}% מס אפקטיבי) = <span class="num">${fmt(netDiv)}</span> · בהפקדה מוכרת לפנסיה (${Math.round(postTax*100)}% מס פרישה) = <span class="num delta-pos">${fmt(netPen)}</span> (<strong>יתרון ${fmt(annualAdv)}/שנה</strong>)</p>
      <p style="margin:0"><strong>תקרת פיצויים מוכרת לבעל שליטה (§32(9) — 13,750 ₪/שנה):</strong> ${excessSev > 0 ? `<span class="badge warn">חריגה של ${fmt(excessSev)} → הוצאה עודפת (מס חברות ${fmt(excessSevPenalty)}/שנה)</span>` : '<span class="badge">✓ בתוך התקרה המוכרת (אפס הוצאה עודפת)</span>'}</p>
    `;
    if (annualAdv > 0) {
      actions.push({
        id: 'owner-pension-vs-div',
        law: 'בעל שליטה (חברה בע״מ) — פנסיה מוכרת מול דיבידנד (23%+30%)',
        leanProof: 'IlPension.OwnerOpt.companyPensionBeatsDividend',
        title: `נתב ${fmt(wProfit)}/שנה מהחברה לפנסיה/תגמולים מוכרים במקום למשוך כדיבידנד`,
        impactNis: totalAdv,
        monthlyBoost: (wProfit * yearsToRetire) / PARAMS_2026.conversionFactor,
        severity: 'high',
        detail: `משיכת דיבידנד עולה ${divEffTax}% מס אפקטיבי (מס חברות 23% + דיבידנד ${surtax ? '35% כולל יסף' : '30%'}). הפקדה מוכרת מהחברה חוסכת ${fmt(annualAdv)} נטו בכל שנה (${fmt(totalAdv)} עד הפרישה).`,
      });
    }
    if (excessSev > 0) {
      actions.push({
        id: 'owner-sev-cap',
        law: 'סעיף 32(9) לפקודת מס הכנסה — תקרת פיצויים לבעל שליטה (13,750 ₪/שנה)',
        leanProof: 'IlPension.OwnerOpt.ownerSeveranceWithinCapZeroExcess',
        title: `הגבל את הפקדת הפיצויים מהחברה ל-13,750 ₪/שנה (מניעת הוצאה עודפת של ${fmt(excessSev)})`,
        impactNis: excessSevPenalty * yearsToRetire,
        monthlyBoost: 0,
        severity: 'warn',
        detail: `הפקדת פיצויים של ${fmt(wSev)}/שנה חורגת ב-${fmt(excessSev)} מתקרת סעיף 32(9) ומייצרת מס חברות מיותר של ${fmt(excessSevPenalty)} בכל שנה (${fmt(excessSevPenalty * yearsToRetire)} עד הפרישה). העבר את העודף לתגמולי מעסיק/קרן השתלמות מוכרת.`,
      });
    }
  }

  // 6d. Form 161d (§9a) 2025-2028 Ramp-Up & Future-Tranche Reservation (Form161dSchedule.lean)
  const s161AllocPref = document.getElementById('s161-alloc').value || 'auto';
  const cap9a = PARAMS_2026.qualifyingPensionCap; // 9,430 NIS
  const basket2028 = 180 * 0.67 * cap9a; // 1,137,258 NIS
  const curMonthlyExemptCap = (curRow.pct / 100) * cap9a;
  const curBasketSingle = fullBasket;
  const futureTrancheSingle = Math.max(0, basket2028 - curBasketSingle);
  const futureTrancheTotal = futureTrancheSingle * (COUPLE_MODE ? 2 : 1);
  const futureMonthlyBoost = futureTrancheSingle / 180;
  const autoRec = baseMonthlyPension > curMonthlyExemptCap ? 'pension' : 'lumpsum';
  const chosenAlloc = s161AllocPref === 'auto' ? autoRec : s161AllocPref;

  document.getElementById('s161-rows').innerHTML = schedule.map(r => {
    const mCap = (r.pct / 100) * cap9a;
    const bsk = 180 * mCap;
    const fut = Math.max(0, basket2028 - bsk);
    const active = r.y === s161Year ? ' style="background:var(--accent-soft);font-weight:600"' : '';
    return `<tr${active}>
      <td>${r.y}${r.y === 2028 ? '+' : ''}${r.y === s161Year ? ' (נבחר)' : ''}</td>
      <td class="num">${r.pct.toFixed(1)}%</td>
      <td class="num">${fmt(mCap)}</td>
      <td class="num">${fmt(bsk)}</td>
      <td class="num ${fut > 0 ? 'delta-pos' : ''}">${fut > 0 ? '+' + fmt(fut) : 'שיא המתווה'}</td>
    </tr>`;
  }).join('');

  document.getElementById('s161-rec').innerHTML = futureTrancheSingle > 0
    ? `<strong>המלצת שריון פעימות (${s161Year} → 2028):</strong> תוספת סל פטור עתידית של <span class="num delta-pos">+${fmt(futureTrancheTotal)}</span>${COUPLE_MODE ? ' (לזוג)' : ' (לאדם)'}. ` +
      (chosenAlloc === 'pension'
        ? `<span class="badge">שריין להגדלת הקצבה החודשית</span> — הקצבה הצפויה (${fmt(baseMonthlyPension)}) גבוהה מתקרת הפטור של ${s161Year} (${fmt(curMonthlyExemptCap)}), ולכן שריון לקצבה יוסיף אוטומטית <span class="num">+${fmt(futureMonthlyBoost)}/חודש</span> פטור ממס עד 2028 (חיסכון מס של כ-${fmt(futureTrancheTotal * postTax)}).`
        : `<span class="badge">שריין להיוון חד-פעמי פטור</span> — הקצבה הצפויה (${fmt(baseMonthlyPension)}) קרובה או נמוכה מתקרת הפטור (${fmt(curMonthlyExemptCap)}), ולכן עדיף לשריין את ${fmt(futureTrancheTotal)} למשיכה הונית פטורה ממס ב-2028.`)
    : `<span class="badge">✓ משנת 2028 ואילך הפטור עומד על שיא המתווה (67.0% — סל מלא של ${fmt(basket2028)} לאדם).</span>`;

  if (futureTrancheTotal > 0) {
    actions.push({
      id: 'form161d-tranches',
      law: `סעיף 9א (טופס 161ד) — שריון פעימות העלאת הפטור (${s161Year} → 2028)`,
      leanProof: 'IlPension.Form161dSchedule.futureTrancheFrom2026Exact',
      title: chosenAlloc === 'pension'
        ? `שריין בטופס 161ד את פעימות 2027–2028 (+${fmt(futureTrancheTotal)}) להגדלת הקצבה הפטורה`
        : `שריין בטופס 161ד את פעימות 2027–2028 (+${fmt(futureTrancheTotal)}) להיוון חד-פעמי פטור`,
      impactNis: futureTrancheTotal * postTax,
      monthlyBoost: chosenAlloc === 'pension' ? (futureMonthlyBoost * postTax) : 0,
      severity: 'medium',
      detail: `אחוז הפטור עולה מ-${curRow.pct}% ב-${s161Year} ל-67.0% ב-2028 — תוספת של ${fmt(futureTrancheTotal)} לסל הפטור. סימון נכון בסעיף 5 של טופס 161ד חוסך כ-${fmt(futureTrancheTotal * postTax)} במס ללא צורך בהגשה מחדש.`,
    });
  }

  // 6e. All 10 Edge-Case Releases & Special Products (IlPension/EdgeReleases.lean)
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

  const edgeBadges = [];

  if (ePre2008 > 0) {
    const taxAvoided = ePre2008 * postTax;
    edgeBadges.push(`✓ כספים לפני 2008: ${fmt(ePre2008)} פטורים ממס מלא (0%) מחוץ ל-161ד`);
    actions.push({
      id: 'edge-pre2008',
      law: 'תיקון 3 לחוק קופות גמל — כספים הוניים לפני 1.1.2008',
      leanProof: 'IlPension.EdgeReleases.pre2008ExemptAt60',
      title: `שחרר ${fmt(ePre2008)} כספים הוניים (לפני 2008) ב-0% מס ללא פגיעה בסל 161ד`,
      impactNis: taxAvoided,
      monthlyBoost: 0,
      severity: 'high',
      detail: `תגמולים שהופקדו לפני 2008 פטורים ממס במשיכה הונית מגיל 60 ואינם שורפים שקל מסל הפטור של 161ד. אל תמיר אותם לקצבה חייבת ואל תנייד אותם לקופה שמוחקת את מעמדם ההוני.`,
    });
  }

  if (eRecognized > 0) {
    const monthlyRec = eRecognized / PARAMS_2026.conversionFactor;
    const doubleTaxSaved15y = monthlyRec * postTax * 180;
    edgeBadges.push(`✓ קצבה מוכרת: ${fmt(monthlyRec)}/חודש פטורה ממס מחוץ ל-161ד`);
    actions.push({
      id: 'edge-recognized',
      law: 'סעיף 9א + §3(ה3) — קצבה מוכרת (הודעה על תשלומים פטורים)',
      leanProof: 'IlPension.EdgeReleases.filingExemptPaymentsSavesTax',
      title: `הגש "הודעה על תשלומים פטורים" על ${fmt(eRecognized)} כדי למנוע מס כפול`,
      impactNis: doubleTaxSaved15y,
      monthlyBoost: monthlyRec * postTax,
      severity: 'high',
      detail: `כספים שכבר שולם עליהם מס בהפקדה מזכים בקצבה מוכרת של ~${fmt(monthlyRec)}/חודש ב-0% מס לכל החיים, מחוץ לסל 161ד. הגשת האישור לקרן חוסכת כ-${fmt(doubleTaxSaved15y)} במס כפול על פני 15 שנה.`,
    });
  }

  if (eGfBal > 0) {
    // Compare keeping guaranteed-factor policy (higher fee, eGfFactor) vs porting to 0.22% pension fund (factor 200)
    const keepBal = eGfBal * Math.pow(1 + Math.max(0, nomRet - eGfFee), yearsToRetire);
    const portBal = eGfBal * Math.pow(1 + Math.max(0, nomRet - 0.0022), yearsToRetire);
    const keepMonthly = keepBal / eGfFactor;
    const portMonthly = portBal / PARAMS_2026.conversionFactor;
    const keepWins = keepMonthly >= portMonthly;
    const diff15y = Math.abs(keepMonthly - portMonthly) * 180;
    edgeBadges.push(keepWins
      ? `✓ ביטוח מנהלים (מקדם ${eGfFactor}): השאר בפוליסה! (+${fmt(keepMonthly - portMonthly)}/חודש)`
      : `⚠ ביטוח מנהלים (מקדם ${eGfFactor}): דמי הניהול שוחקים את המקדם — בדוק ניוד`);
    actions.push({
      id: 'edge-gf',
      law: 'ביטוח מנהלים ותיק — נקודת איזון מקדם מובטח מול דמי ניהול',
      leanProof: 'IlPension.EdgeReleases.lowerFactorGivesHigherPension',
      title: keepWins
        ? `אל תנייד את ביטוח המנהלים! המקדם המובטח (${eGfFactor}) שווה +${fmt(keepMonthly - portMonthly)}/חודש`
        : `שקול ניוד ביטוח המנהלים — דמי הניהול (${(eGfFee*100).toFixed(2)}%) שוחקים את יתרון המקדם`,
      impactNis: diff15y,
      monthlyBoost: keepWins ? (keepMonthly - portMonthly) : (portMonthly - keepMonthly),
      severity: keepWins ? 'high' : 'warn',
      detail: `לאחר ${yearsToRetire} שנות דמי ניהול: הישארות בפוליסה תניב ~${fmt(keepMonthly)}/חודש (מקדם ${eGfFactor}) מול ~${fmt(portMonthly)}/חודש בקרן פנסיה (מקדם 200, דמי ניהול 0.22%) — פער של ${fmt(diff15y)} ל-15 שנה.`,
    });
  }

  if (eOldFundYears > 35) {
    const excessYrs = eOldFundYears - 35;
    edgeBadges.push(`⚠ קרן פנסיה ותיקה: ${excessYrs} שנים עודפות מעל תקרת 70%`);
    actions.push({
      id: 'edge-oldfund',
      law: 'קרן פנסיה ותיקה (תקנון אחיד) — תקרת 70% זכויות (35 שנות ותק)',
      leanProof: 'IlPension.EdgeReleases.oldFundCappedAt70Pct',
      title: `בדוק מענק שנים עודפות והפניית הפקדות עתידיות לקופה חדשה (${excessYrs} שנות עודף)`,
      impactNis: salary * 0.185 * 12 * excessYrs * 0.25,
      monthlyBoost: 0,
      severity: 'warn',
      detail: `צברת ${eOldFundYears} שנות ותק (מעל תקרת 35 שנה = 70% זכויות). הפקדות נוספות מעבר ל-35 שנה אינן מגדילות את אחוז הזכויות — בדוק זכאות למענק שנים עודפות והסטת הפקדות שוטפות לקופת גמל/פנסיה חדשה.`,
    });
  }

  if (eSmallFund > 0 && (eSmallFund <= 8000 || (retireAge >= 60 && eSmallFund <= 108000))) {
    const saved35 = eSmallFund * 0.35;
    edgeBadges.push(`✓ תקנה 38א: קופה קטנה (${fmt(eSmallFund)}) ניתנת למשיכה ב-0% מס`);
    actions.push({
      id: 'edge-reg38a',
      law: 'תקנה 38א לתקנות קופות גמל — משיכת קופות קטנות / לא פעילות',
      leanProof: 'IlPension.EdgeReleases.eligibleReg38aSmallTotal',
      title: `משוך את הקופה הקטנה (${fmt(eSmallFund)}) בפטור מלא ממס (0%) ללא 161ד`,
      impactNis: saved35,
      monthlyBoost: 0,
      severity: 'medium',
      detail: `${eSmallFund <= 8000 ? 'קופה לא פעילה עד 8,000 ₪' : 'צבירה כוללת מתחת לתקרת 108,000 ₪ בגיל 60+'} ניתנת למשיכה בפטור מלא ממס (חיסכון קנס 35% = ${fmt(saved35)}) ללא פגיעה בסל הפטור של 161ד.`,
    });
  }

  if (eSec9_5) {
    const unlockedComm = fullBasket * (COUPLE_MODE ? 1 : 1);
    const taxVal = unlockedComm * Math.max(postTax, 0.25);
    edgeBadges.push(`✓ פטור נכות §9(5): הפנה 100% מסל 161ד (${fmt(unlockedComm)}) להיוון פטור`);
    actions.push({
      id: 'edge-sec9-5',
      law: 'סעיף 9(5) לפקודת מס הכנסה (פטור נכות) + טופס 161ד',
      leanProof: 'IlPension.EdgeReleases.sec9_5UnlocksFullCommutation',
      title: `הפנה 100% מסל הפטור של 161ד (${fmt(unlockedComm)}) להיוון חד-פעמי פטור ממס`,
      impactNis: taxVal,
      monthlyBoost: 0,
      severity: 'high',
      detail: `מאחר שהקצבה החודשית שלך פטורה ממס תחת סעיף 9(5) (עד ~445,000 ₪/שנה), אל תבזבז את סל 161ד על הקצבה — נצל את כל ${fmt(unlockedComm)} למשיכה הונית פטורה ממס.`,
    });
  }

  if (eReg34) {
    edgeBadges.push(`✓ תקנה 34: זכאות למשיכת תגמולים ב-0% מס (חיסכון קנס 35%)`);
    actions.push({
      id: 'edge-reg34',
      law: 'תקנה 34 לתקנות קופות גמל (נכות 75% / הוצאות רפואיות / הכנסה נמוכה)',
      leanProof: 'IlPension.EdgeReleases.reg34Saves35PctPenalty',
      title: 'נצל פטור תקנה 34 למשיכת כספי תגמולים ללא קנס 35% בכל גיל',
      impactNis: Math.min(pensionBal, 100000) * 0.35,
      monthlyBoost: 0,
      severity: 'high',
      detail: 'עמידה באחד מתנאי תקנה 34 (נכות צמיתה ≥75%, הוצאות רפואיות מעל 50% מההכנסה, או הכנסה מתחת לשכר מינימום) מאפשרת משיכת תגמולים ב-0% מס במקום קנס של 35%.',
    });
  }

  if (sevTaxable > 0 && eBwdTax < Math.min(curTax, postTax)) {
    const extraBwdSave = sevTaxable * (Math.min(curTax, postTax) - eBwdTax);
    edgeBadges.push(`✓ פריסה אחורה (§8(ג)) עדיפה על פריסה קדימה (+${fmt(extraBwdSave)})`);
    actions.push({
      id: 'edge-bwd-spread',
      law: 'סעיף 8(ג) — פריסת מס אחורה (עד 6 שנים) עדיפה על פריסה קדימה',
      leanProof: 'IlPension.EdgeReleases.bestSpreadNeverWorse',
      title: `בצע פריסת מס אחורה (${Math.round(eBwdTax*100)}%) במקום קדימה (${Math.round(postTax*100)}%)`,
      impactNis: extraBwdSave,
      monthlyBoost: 0,
      severity: 'high',
      detail: `מדרגת המס הממוצעת שלך ב-6 השנים האחרונות (${Math.round(eBwdTax*100)}%) נמוכה גם ממדרגת הפרישה (${Math.round(postTax*100)}%) — פריסה אחורה חוסכת עוד ${fmt(extraBwdSave)} מעבר לפריסה קדימה.`,
    });
  }

  if (eTrackFactor !== 0.96) {
    const trackDiffMonthly = baseMonthlyPension * (eTrackFactor - 0.96);
    const trackDiff15y = Math.abs(trackDiffMonthly) * 180;
    edgeBadges.push(trackDiffMonthly > 0
      ? `✓ מסלול פרישה ללא שאירים: +${fmt(trackDiffMonthly)}/חודש (+${fmt(trackDiff15y)} ל-15 שנה)`
      : `ℹ מסלול 100% שאירים + 240 ח׳: עלות של ${fmt(Math.abs(trackDiffMonthly))}/חודש`);
    if (trackDiffMonthly > 0) {
      actions.push({
        id: 'edge-track',
        law: 'תקנון קרן הפנסיה — בחירת מסלול פרישה (שאירים ותקופת הבטחה)',
        leanProof: 'IlPension.EdgeReleases.higherTrackFactorIncreasesPayout',
        title: `בחירת מסלול ללא שאירים מגדילה את הקצבה ב-+${fmt(trackDiffMonthly)}/חודש לכל החיים`,
        impactNis: trackDiff15y,
        monthlyBoost: trackDiffMonthly,
        severity: 'high',
        detail: `ויתור על כיסוי שאירים ותקופת הבטחה (לרווק/אלמן או כשבן הזוג בעל הכנסה עצמאית) משפר את מקדם ההמרה ומוסיף ~${fmt(trackDiffMonthly)}/חודש (${fmt(trackDiff15y)} על פני 15 שנה).`,
      });
    }
  }

  if (eNiWork) {
    const defer3yMonthly = PARAMS_2026.oldAgeBaseMonthly * 0.15; // +15% for 3 years deferral (67->70)
    const defer3y15y = defer3yMonthly * 180;
    edgeBadges.push(`✓ עבודה בגיל 67–70: קצבת פנסיה פטורה ממבחן §245(ב) + דחייה ל-70 (+15% = ${fmt(defer3yMonthly)}/חודש)`);
    actions.push({
      id: 'edge-ni-work',
      law: 'סעיף 245(ב) + §249 לחוק הביטוח הלאומי (עבודה בגיל 67–70 ודחייה)',
      leanProof: 'IlPension.EdgeReleases.niDeferralCappedAt25Pct',
      title: `דחה קצבת אזרח ותיק עד גיל 70 בזמן עבודה חלקית (+15% לכל החיים = +${fmt(defer3yMonthly)}/חודש)`,
      impactNis: defer3y15y,
      monthlyBoost: defer3yMonthly,
      severity: 'medium',
      detail: `קצבת פנסיה אינה פוגעת במבחן ההכנסות של ביטוח לאומי (§245(ב)), אבל שכר עבודה מעל התקרה כן מקצץ אותה. דחיית הקצבה ל-70 מעניקה תוספת דחייה של 15% (5%/שנה) לכל החיים — שווי ~${fmt(defer3y15y)} ל-15 שנה.`,
    });
  }

  document.getElementById('edge-summary').innerHTML = edgeBadges.length > 0
    ? edgeBadges.map(b => `<div style="margin-top:4px">${b}</div>`).join('')
    : '<span style="color:var(--muted)">הזן סכומים או סמן מתגים למעלה כדי לבדוק אוטומטית את 10 תקנות הקצה.</span>';

  // 7. Deferral option (+1 year: §249 5% National Insurance + ~2.5% better conversion factor)
  const deferNiMonthly = PARAMS_2026.oldAgeBaseMonthly * 0.05;
  const deferPensionMonthly = baseMonthlyPension * 0.03;
  const defer15yValue = (deferNiMonthly + deferPensionMonthly) * 180;
  actions.push({
    id: 'defer',
    law: 'סעיף 249 לחוק הביטוח הלאומי (תוספת דחייה 5%/שנה) + מקדם המרה',
    leanProof: 'IlPension.MandatoryPension.insuredSalaryMono',
    title: 'שקול דחיית פרישה בשנה אחת (תוספת 5% בביטוח לאומי + שיפור מקדם)',
    impactNis: defer15yValue,
    monthlyBoost: deferNiMonthly + deferPensionMonthly,
    severity: 'info',
    detail: `כל שנת דחייה (עד 5 שנים) מוסיפה 5% לקצבת אזרח ותיק (~${fmt(deferNiMonthly)}/חודש) ומקטינה את מקדם ההמרה בקרן הפנסיה (~${fmt(deferPensionMonthly)}/חודש) — שווי מצטבר מוערך של ${fmt(defer15yValue)} ל-15 שנות פרישה.`,
  });

  // Sort by impactNis descending
  actions.sort((a, b) => b.impactNis - a.impactNis);

  const totalTaxSaved = actions.filter(a => a.id !== 'defer').reduce((s, a) => s + a.impactNis, 0);
  const totalMonthlyBoost = actions.filter(a => a.id !== 'defer').reduce((s, a) => s + a.monthlyBoost, 0);
  const actionableCount = actions.filter(a => a.impactNis > 0).length;

  const displayedBasket = COUPLE_MODE ? 2 * fullBasket : fullBasket;
  const displayedNaiveBasket = COUPLE_MODE ? (remainingNaive + Math.max(0, fullBasket - spouseBClawbackBurn)) : remainingNaive;

  document.getElementById('opt-kpis').innerHTML = `
    <div class="card"><div class="stat-num" style="color:var(--ok)">${fmt(totalTaxSaved)}</div><div class="stat-label">חיסכון מס כולל מוערך (ללא דחיית פרישה)</div></div>
    <div class="card"><div class="stat-num">+${fmt(totalMonthlyBoost)}</div><div class="stat-label">תוספת משוערת לקצבה החודשית נטו</div></div>
    <div class="card"><div class="stat-num">${fmt(displayedBasket)}</div><div class="stat-label">${COUPLE_MODE ? 'סל הפטור הזוגי השמור ב-161ד (2× §9א)' : 'סל הפטור המלא השמור ב-161ד (§9א)'}</div></div>
    <div class="card"><div class="stat-num">${actionableCount}</div><div class="stat-label">מהלכים חוקיים כדאיים שזוהו</div></div>
  `;

  document.getElementById('opt-plan').innerHTML = actions.map((a, idx) => `
    <article class="card">
      <div style="display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center">
        <div>
          <span class="pill">#${idx + 1} · ${a.law}</span>
          <span class="code" style="margin-inline-start:6px">${a.leanProof}</span>
        </div>
        <span class="badge ${a.severity === 'warn' ? 'warn' : ''}">
          ${a.impactNis > 0 ? 'רווח/חיסכון מוערך: ' + fmt(a.impactNis) : 'בדיקת זכאות נדרשת'}
        </span>
      </div>
      <h3 style="margin:10px 0 6px;font-size:1.12rem">${a.title}</h3>
      <p style="margin:0;color:var(--muted)">${a.detail}</p>
    </article>
  `).join('');

  // Comparison table — cleanly separate pension monthly boost without double-counting
  const naiveNetPension = baseMonthlyPension * (1 - postTax) + (remainingNaive / 180) * postTax;
  const extraMonthlyExcluding161d = actions
    .filter(a => a.id !== 'defer' && a.id !== '161d' && a.id !== 'drawdown-order')
    .reduce((s, a) => s + a.monthlyBoost, 0);
  const optNetPension = baseMonthlyPension * (1 - postTax) + (fullBasket / 180) * postTax +
    (sevExempt > 0 ? sevExempt / PARAMS_2026.conversionFactor : 0) + extraMonthlyExcluding161d;
  const naiveSevTax = sevTaxable * curTax;
  const optSevTax = sevTaxable * Math.min(curTax, postTax);

  document.getElementById('opt-compare').innerHTML = `
    <tr>
      <td><strong>${COUPLE_MODE ? 'סל פטור זוגי שמור בטופס 161ד (2× §9א)' : 'סל פטור שמור בטופס 161ד (§9א)'}</strong></td>
      <td class="num">${fmt(displayedNaiveBasket)}</td>
      <td class="num">${fmt(displayedBasket)}</td>
      <td class="num delta-pos">+${fmt(displayedBasket - displayedNaiveBasket)}</td>
    </tr>
    <tr>
      <td><strong>מס על פיצויים חייבים (§8(ג))</strong></td>
      <td class="num">${fmt(naiveSevTax)}</td>
      <td class="num">${fmt(optSevTax)}</td>
      <td class="num delta-pos">חיסכון ${fmt(naiveSevTax - optSevTax)}</td>
    </tr>
    <tr>
      <td><strong>קצבה חודשית נטו משוערת בפרישה</strong></td>
      <td class="num">${fmt(naiveNetPension)}</td>
      <td class="num">${fmt(optNetPension)}</td>
      <td class="num delta-pos">+${fmt(Math.max(0, optNetPension - naiveNetPension))} / חודש</td>
    </tr>
    <tr>
      <td><strong>סך חיסכון מס משוער מכלל המהלכים</strong></td>
      <td class="num">0 ₪</td>
      <td class="num">${fmt(totalTaxSaved)}</td>
      <td class="num delta-pos">+${fmt(totalTaxSaved)}</td>
    </tr>
  `;
}

function applyMislakaResult(res) {
  MISLAKA_STATE = {
    excessAnnualFee: res.totals.excessAnnualFee,
    hishtalmutBalance: res.totals.hishtalmut,
    holdingsCount: res.holdings.length,
  };
  if (res.detectedAge) document.getElementById('o-age').value = res.detectedAge;
  if (res.detectedSalary > 0) document.getElementById('o-salary').value = res.detectedSalary;
  if (res.totals.pensionSavings > 0) document.getElementById('o-pension').value = res.totals.pensionSavings;
  document.getElementById('o-sev-exempt').value = res.totals.exemptSeverance;
  document.getElementById('o-sev-taxable').value = res.totals.taxableSeverance;
  if (res.totals.hishtalmut > 0) document.getElementById('d-hishtalmut').value = res.totals.hishtalmut;

  document.getElementById('mislaka-status').innerHTML =
    `<span class="badge">✓ נטענו ${res.holdings.length} קופות מ-${res.filesParsed} קובץ/קבצי XML</span>` +
    (res.totals.hishtalmut > 0 ? ` · <strong>קרן השתלמות שזוהתה:</strong> ${fmt(res.totals.hishtalmut)}` : '') +
    (res.totals.excessAnnualFee > 0 ? ` · <span style="color:var(--warn)"><strong>עודף דמי ניהול:</strong> ${fmt(res.totals.excessAnnualFee)}/שנה</span>` : '');

  document.getElementById('mislaka-rows').innerHTML = res.holdings.map(h => `
    <tr>
      <td><strong>${escapeHtml(h.provider)}</strong></td>
      <td>${escapeHtml(h.kindLabelHe)} — ${escapeHtml(h.planName)} <span class="code">${escapeHtml(h.policyId)}</span></td>
      <td class="num">${fmt(h.savingsBalance)}</td>
      <td class="num">${fmt(h.severanceBalance)}</td>
      <td class="num">${h.accumFeePct.toFixed(2)}% ${h.accumFeePct > h.benchmarkFeePct ? '<span class="badge warn">גבוה</span>' : '<span class="badge">תקין</span>'}</td>
      <td class="num" style="color:${h.excessAnnualFee > 0 ? 'var(--warn)' : 'var(--ok)'}">${h.excessAnnualFee > 0 ? fmt(h.excessAnnualFee) : '0 ₪'}</td>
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
    runOptimizer();
  });
  document.querySelectorAll('input, select').forEach(el => {
    if (el.id !== 'mislaka-file' && el.id !== 'wiz-age') {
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
      document.getElementById('mislaka-status').innerHTML = `<span class="badge warn">שגיאה: ${escapeHtml(err.message)}</span>`;
    }
  });
  document.getElementById('mislaka-sample-btn').addEventListener('click', async () => {
    try {
      const resp = await fetch('mislaka-sample.xml');
      const text = await resp.text();
      const res = window.MislakaParser.parseMislakaXmls([{ name: 'mislaka-sample.xml', text }]);
      applyMislakaResult(res);
    } catch (err) {
      document.getElementById('mislaka-status').innerHTML = `<span class="badge warn">שגיאה בטעינת הדוגמה: ${escapeHtml(err.message)}</span>`;
    }
  });
  runOptimizer();
});
</script>
"""
    return layout("אופטימיזציית פרישה ומקלטי מס", "optimize", body, script)


def main() -> None:
    DOCS.mkdir(parents=True, exist_ok=True)
    API_DIR.mkdir(parents=True, exist_ok=True)

    (DOCS / "style.css").write_text(STYLE_CSS, encoding="utf-8")
    (DOCS / "app.js").write_text(APP_JS, encoding="utf-8")
    (DOCS / "index.html").write_text(build_index(), encoding="utf-8")
    (DOCS / "optimize.html").write_text(build_optimize(), encoding="utf-8")
    (DOCS / "laws.html").write_text(build_laws(), encoding="utf-8")
    (DOCS / "rules.html").write_text(build_rules(), encoding="utf-8")
    (DOCS / "findings.html").write_text(build_findings(), encoding="utf-8")

    sample_src = ROOT / "samples" / "mislaka-sample.xml"
    if sample_src.exists():
        (DOCS / "mislaka-sample.xml").write_text(sample_src.read_text(encoding="utf-8"), encoding="utf-8")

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
