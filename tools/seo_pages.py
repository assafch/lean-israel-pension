"""
SEO/GEO Landing Pages, Illustrated Daily Blog, Flowcharts, RSS Feed,
and AI Search (`llms.txt` + `llms-full.txt`) generator for `lean-israel-pension`.
"""

from __future__ import annotations
import html
import json
from pathlib import Path

SEO_LANDING_PAGES = [
    {
        "slug": "161d.html",
        "h1": "אל תחתום על טופס 161 לפני שתראה את מלכודת ה-1.35× (עולה עד 80,000 ₪)",
        "seo_title": "אל תחתום על טופס 161 לפני שתראה את מלכודת ה-1.35× | מחשבון 161ד 2026 | פנסיה פתוחה",
        "description": "מדריך ומחשבון חינמי לטופס 161ד: חישוב סל הפטור ב-2026 (976,005 ₪), נוסחת הקיזוז 1.35× על פיצויים פטורים ושריון פעימות 2027 ו-2028 עד 67%.",
        "tldr": "ב-2026 סל הפטור המלא בסעיף 9א עומד על 976,005 ₪ (57.5% מתקרה של 9,430 ₪ × 180) ועולה ל-1,137,258 ₪ ב-2028 (67%). כל שקל פיצויים פטור שנמשך ב-32 השנים האחרונות מקטין את הסל ב-1.35 ₪.",
        "lean": "IlPension.RetirementOpt.severanceClawbackExceedsNominal",
        "cta_text": "חשב את סל ה-161ד שלך באופטימייזר",
        "flowchart": [
            {"step": "שלב 1", "title": "איסוף טופסי 161 קודמים", "detail": "בודקים אם נמשכו פיצויים פטורים ב-32 השנים שלפני הפרישה."},
            {"step": "שלב 2", "title": "סימון רצף קצבה בטופס 161", "detail": "בסיום עבודה משאירים פיצויים ברצף קצבה כדי לא לשרוף 1.35× מהסל."},
            {"step": "שלב 3", "title": "מילוי טופס 161ד ב-gov.il", "detail": "מחלקים את הסל בין פטור חודשי על הקצבה להיוון חד-פעמי פטור."},
            {"step": "שלב 4", "title": "שריון פעימות 2027 ו-2028 בסעיף 5", "detail": "משריינים אוטומטית +161,253 ₪ להגדלת הקצבה או להיוון פטור."},
        ],
        "faq": [
            {"q": "מהו סל הפטור בטופס 161ד ב-2026?", "a": "976,005 ₪ לאדם (57.5% × 9,430 ₪ × 180), או 1,952,010 ₪ לזוג נשוי."},
            {"q": "למה משיכת פיצויים פטורים פוגעת בקצבה?", "a": "לפי נוסחת הקיזוז בסעיף 9א, כל 1 ₪ פיצויים פטור שנמשך מוריד 1.35 ₪ מסל הפטור על הקצבה."},
        ],
    },
    {
        "slug": "tikun-190.html",
        "h1": "תיקון 190: המלכודת שאף סוכן לא מספר עליה (ומתי המס יורד ל-0%)",
        "seo_title": "תיקון 190 ב-2026: המלכודת שאף סוכן לא מספר עליה (ומתי המס 0%) | פנסיה פתוחה",
        "description": "מתי תיקון 190 עדיף על מס רווחי הון רגיל? בדיקת קצבה מזערית 2026 (5,306 ₪), רובד ראשון נעול (38,412 ₪), 15% נומינלי מול 25% ריאלי ו-0% מס כקצבה מוכרת.",
        "tldr": "בתיקון 190 (סעיפים 9א ו-125ג(ג)) משלמים 15% מס נומינלי במשיכה הונית בגיל 60+ (בתנאי קצבה מזערית של 5,306 ₪) או 0% מס כקצבה מוכרת. 15% נומינלי מנצח 25% ריאלי בכל מצב שבו האינפלציה קטנה מ-40% מהתשואה.",
        "lean": "IlPension.RetirementOpt.amendment190BeatsRealTaxWhenLowInflation",
        "cta_text": "בדוק זכאות וחיסכון בתיקון 190",
        "flowchart": [
            {"step": "שלב 1", "title": "בדיקת גיל 60+ וקצבה מזערית", "detail": "מוודאים צפי קצבה של 5,306 ₪ בחודש לפחות (נדרש למשיכה הונית)."},
            {"step": "שלב 2", "title": "חישוב הרובד הנעול (38,412 ₪)", "detail": "הרובד הראשון נעול לקצבה; שאר ההפקדה נזיל למשיכה הונית או קצבה."},
            {"step": "שלב 3", "title": "הפקדה לקופת גמל במעמד עצמאי", "detail": "מבקשים דמי ניהול מצבירה של עד 0.60% וסיווג כתשלומים פטורים."},
            {"step": "שלב 4", "title": "בחירת משיכה: 15% נומינלי או 0% קצבה", "detail": "בהמרה לקצבה מוכרת משלמים 0% מס לכל החיים מחוץ לסל 161ד."},
        ],
        "faq": [
            {"q": "מהי הקצבה המזערית הנדרשת לתיקון 190 ב-2026?", "a": "כ-5,306 ₪ בחודש (נמדד לפי 3 תלושי קצבה אחרונים בעת המשיכה)."},
            {"q": "מתי 15% נומינלי עדיף על 25% ריאלי?", "a": "כאשר 3 × הרווח הנומינלי קטן מ-5 × הרווח הריאלי (אינפלציה נמוכה מ-40% מהתשואה הנומינלית)."},
        ],
    },
    {
        "slug": "prisa-pitzuim.html",
        "h1": "משלם 35% מס על פיצויים? כך פריסת מס (§8(ג)) מחזירה עשרות אלפי שקלים",
        "seo_title": "משלם 35% מס על פיצויים? מחשבון פריסת מס 2026 (טופס 116ג) | פנסיה פתוחה",
        "description": "איך חוסכים עשרות אלפי שקלים במס על פיצויים ומענקי פרישה באמצעות פריסת מס קדימה או אחורה עד 6 שנים לפי סעיף 8(ג) וטופס 116ג.",
        "tldr": "פריסת מס לפי סעיף 8(ג) מחלקת את הפיצויים החייבים עד 6 שנות מס קדימה (שנה לכל 4 שנות ותק) או עד 6 שנים אחורה. בכל ירידה במדרגת המס בפרישה, הפריסה חוסכת ישירות את הפרש המס כפול סכום הפיצויים החייבים.",
        "lean": "IlPension.EdgeReleases.bestSpreadNeverWorse",
        "cta_text": "חשב חיסכון בפריסת פיצויים",
        "flowchart": [
            {"step": "שלב 1", "title": "הפרדת פיצויים פטורים מחייבים", "detail": "מזהים בטופס 161 את החלק שמעל התקרה הפטורה (13,750 ₪ לשנת עבודה)."},
            {"step": "שלב 2", "title": "השוואת מדרגת מס אחורה מול קדימה", "detail": "בודקים אם מדרגת המס ב-6 השנים האחרונות נמוכה ממדרגת הפרישה הצפויה."},
            {"step": "שלב 3", "title": "הגשת טופס 116ג לפקיד השומה", "detail": "מצרפים טופס 161 ומגישים באזור האישי ברשות המסים (gov.il)."},
            {"step": "שלב 4", "title": "הגשת דוחות שנתיים בשנות הפריסה", "detail": "מקבלים אישור ניכוי מס מופחת ומדווחים מדי שנה לאורך תקופת הפריסה."},
        ],
        "faq": [
            {"q": "כמה שנים קדימה אפשר לפרוס פיצויים?", "a": "שנת פריסה אחת לכל 4 שנות עבודה מלאות, עד מקסימום של 6 שנות מס."},
            {"q": "מתי כדאי לבחור פריסה אחורה?", "a": "אם בשנים שלפני הפרישה הייתה לך הכנסה נמוכה יותר (למשל שנת שבתון או חצי משרה) לעומת שנות הפרישה."},
        ],
    },
    {
        "slug": "mislaka.html",
        "h1": "14 ₪ שיכולים לחסוך לך 40,000 ₪ בפנסיה: בדוק אם הקרן שוחקת אותך",
        "seo_title": "14 ₪ שיכולים לחסוך 40,000 ₪ בפנסיה: פענוח קובץ מסלקה פנסיונית (חינם) | פנסיה פתוחה",
        "description": "איך להוריד קובץ מהמסלקה הפנסיונית (14 ₪), לפענח אותו 100% על המחשב שלך בלי לשלוח מידע לשרת, ולגלות מיד עודף דמי ניהול.",
        "tldr": "כל אזרח יכול להזמין דוח מלא באתר המסלקה הפנסיונית (swiftness.co.il) ב-14 ₪. באופטימייזר שלנו ניתן להעלות את קובץ ה-ZIP ישירות בדפדפן, לראות את כל הקופות ודמי הניהול, ולקבל נוסח מייל מוכן להוזלה.",
        "lean": "IlPension.Mislaka.lowerFeeReducesDrag",
        "cta_text": "פתח את מפענח המסלקה המקומי",
        "flowchart": [
            {"step": "שלב 1", "title": "כניסה ל-swiftness.co.il", "detail": "מזדהים עם ת״ז ואשראי (כ-14 ₪) ומזמינים בקשת מידע מלאה."},
            {"step": "שלב 2", "title": "הורדת קובץ ZIP מוכן", "detail": "עד 3 ימי עסקים מקבלים SMS ומורידים את קובץ ה-ZIP ללא צורך בחילוץ."},
            {"step": "שלב 3", "title": "העלאה מקומית בדפדפן", "detail": "פותחים את מגירת המסלקה באופטימייזר. שום קובץ לא עוזב את המחשב."},
            {"step": "שלב 4", "title": "הוזלת דמי ניהול מול הבנצ׳מרק", "detail": "שולחים את מייל השימור המוכן להורדת דמי הניהול ל-0.22% בפנסיה."},
        ],
        "faq": [
            {"q": "כמה עולה להפיק דוח מהמסלקה הפנסיונית?", "a": "כ-14 ₪ לתשלום חד-פעמי ישירות באתר הרשמי swiftness.co.il, ללא צורך בסוכן."},
            {"q": "האם המידע שלי מהמסלקה נשמר אצלכם?", "a": "לא. אין שרת אחורי והפענוח רץ 100% בדפדפן שלך."},
        ],
    },
    {
        "slug": "baal-shlita.html",
        "h1": "מושך דיבידנד ב-46% מס? כך בעלי חברות מוציאים כסף מהחברה כמעט בלי מס",
        "seo_title": "מושך דיבידנד ב-46% מס? פנסיה לבעל שליטה מול דיבידנד ותקרת 13,750 ₪ | פנסיה פתוחה",
        "description": "השוואה מתמטית לבעלי שליטה בחברה בע״מ: מס חברות 23% ודיבידנד 30% (46.1% אפקטיבי) מול הפקדה מוכרת לפנסיה, ואיך להימנע מהוצאה עודפת בסעיף 32(9).",
        "tldr": "משיכת דיבידנד לבעל שליטה עולה 46.10% מס אפקטיבי (23% מס חברות + 30% דיבידנד) או 49.95% עם מס יסף. הפקדה מוכרת מהחברה לפנסיה חוסכת את מס החברות ומנצחת דיבידנד בכל מדרגת פרישה מתחת ל-46.1%. זכור להגביל פיצויים ל-13,750 ₪ בשנה (סעיף 32(9)).",
        "lean": "IlPension.OwnerOpt.companyPensionBeatsDividend",
        "cta_text": "פתח סימולטור בעל שליטה",
        "flowchart": [
            {"step": "שלב 1", "title": "בדיקת תקרת פיצויים §32(9)", "detail": "מוודאים שהחברה מפקידה עד 13,750 ₪ בשנה פיצויים כדי למנוע הוצאה עודפת."},
            {"step": "שלב 2", "title": "מקסום תגמולי מעסיק והשתלמות", "detail": "מנצלים עד 7.5% תגמולי מעסיק ו-4.5% קרן השתלמות מוכרת מהחברה."},
            {"step": "שלב 3", "title": "השוואת נטו מול דיבידנד", "detail": "על כל 50,000 ₪ רווח חברה: ~40,000 ₪ בפנסיה (20% מס) מול 26,950 ₪ בדיבידנד."},
            {"step": "שלב 4", "title": "עדכון מול רואה החשבון", "detail": "מעתיקים את נוסח ההנחיה לרואה החשבון ומעדכנים את תלוש בעל השליטה."},
        ],
        "faq": [
            {"q": "מהי תקרת הפיצויים המוכרת לבעל שליטה ב-2026?", "a": "13,750 ₪ לשנה (סעיף 32(9)). כל הפקדה מעל סכום זה נחשבת הוצאה עודפת החייבת במס חברות 23%."},
            {"q": "כמה מס משלמים באמת על דיבידנד לבעל שליטה?", "a": "46.10% אפקטיבי (23% מס חברות + 30% על היתרה), ו-49.95% כאשר חל מס יסף הוני של 5%."},
        ],
    },
    {
        "slug": "keren-hishtalmut-prisha.html",
        "h1": "הטעות הכי נפוצה בפרישה: למה למשוך קרן השתלמות ראשון עולה עשרות אלפי שקלים",
        "seo_title": "למה למשוך קרן השתלמות בתחילת הפרישה עולה עשרות אלפי שקלים | פנסיה פתוחה",
        "description": "הוכחה מתמטית וסימולטור שנה-אחר-שנה לסדר משיכת נכסים בפרישה בישראל: למה מושכים קודם פיקדונות ותיק חייב במס, ושומרים קרן השתלמות (0% מס) אחרונה.",
        "tldr": "קרן השתלמות (§9(16א)) היא מקלט המס היחיד בישראל עם 0% מס רווחי הון ללא הגבלת גיל. הוכחנו ב-Lean 4 שמשיכת כספים חייבים במס לפני קרן ההשתלמות מגדילה בוודאות את ההון הנותר בעשרות אלפי שקלים לאורך הפרישה.",
        "lean": "IlPension.DrawdownOrder.drawTaxableBeforeHishtalmutDominates",
        "cta_text": "הרץ סימולטור סדר משיכה ל-15 שנה",
        "flowchart": [
            {"step": "שלב 1", "title": "מיפוי 3 דליי הנכסים", "detail": "מפרידים בין פיקדונות (15% נומינלי), תיק חייב (25% ריאלי) והשתלמות (0%)."},
            {"step": "שלב 2", "title": "משיכה ראשונה מפיקדונות ומזומן", "detail": "מממנים את הפער החודשי מעבר לקצבה קודם כל מהכסף בעל התשואה הנמוכה."},
            {"step": "שלב 3", "title": "משיכה שנייה מתיק חייב במס", "detail": "מממשים בהדרגה את התיק החייב ב-25% מס ריאלי."},
            {"step": "שלב 4", "title": "שמירת קרן ההשתלמות אחרונה", "detail": "נותנים לקרן ההשתלמות לצבור ריבית דריבית ב-0% מס לאורך כל שנות הפרישה."},
        ],
        "faq": [
            {"q": "האם קרן השתלמות נספרת בסל הפטור של טופס 161ד?", "a": "לא. קרן השתלמות היא מוצר הוני פטור ממס רווחי הון (§9(16א)) ואינה פוגעת בסל 161ד."},
            {"q": "כמה כסף שווה סדר המשיכה הנכון?", "a": "לדוגמה, על 300,000 ₪ במשיכה ראשונה במקום מתיק חייב, הפער מגיע לעשרות אלפי שקלים תוך 15 שנה."},
        ],
    },
    {
        "slug": "bituach-menahalim-mekadem.html",
        "h1": "יש לך ביטוח מנהלים מלפני 2013? עצור לפני ניוד — אתה עלול לזרוק 1,450 ₪ בחודש",
        "seo_title": "יש לך ביטוח מנהלים מלפני 2013? עצור לפני ניוד (מחשבון מקדם מובטח) | פנסיה פתוחה",
        "description": "אל תנייד ביטוח מנהלים ישן לפני שבדקת נקודת איזון: השוואת מקדם המרה מובטח (155 מול 200) מול דמי ניהול מצבירה (1.05% מול 0.22%).",
        "tldr": "בפוליסות ביטוח מנהלים שנפתחו לפני 2013 קיים לרוב מקדם המרה מובטח (למשל 155 מול ~200 בקרן פנסיה) ששווה 20% עד 30% יותר קצבה לכל החיים. קרוב לגיל פרישה (5 עד 10 שנים), המקדם המובטח כמעט תמיד מנצח את דמי הניהול הגבוהים.",
        "lean": "IlPension.EdgeReleases.lowerFactorGivesHigherPension",
        "cta_text": "בדוק נקודת איזון לפוליסה שלך",
        "flowchart": [
            {"step": "שלב 1", "title": "אישור בכתב על המקדם המובטח", "detail": "מבקשים מחברת הביטוח אישור רשמי על המקדם המובטח ומסלולי הפרישה."},
            {"step": "שלב 2", "title": "חישוב שנות הצבירה שנותרו", "detail": "מזינים באופטימייזר יתרה, מקדם מובטח, דמי ניהול ושנים עד פרישה."},
            {"step": "שלב 3", "title": "השוואת קצבה צפויה מול קרן פנסיה", "detail": "משווים יתרה לאחר דמי ניהול חלקי המקדם המובטח מול קרן פנסיה ב-0.22%."},
            {"step": "שלב 4", "title": "הפרדת הפקדות חדשות (במידת הצורך)", "detail": "משאירים את היתרה הישנה במקדם המובטח ובודקים היכן להפקיד כסף חדש."},
        ],
        "faq": [
            {"q": "כמה שווה מקדם 155 מול מקדם 200 על מיליון שקל?", "a": "במקדם 155 מקבלים 6,451 ₪ בחודש לעומת 5,000 ₪ במקדם 200 (תוספת של 1,451 ₪ בכל חודש לכל החיים)."},
            {"q": "אם ניידתי ביטוח מנהלים ישן, אפשר להחזיר את המקדם?", "a": "לא. ניוד החוצה מפוליסה עם מקדם מובטח מוחק את המקדם לצמיתות."},
        ],
    },
    {
        "slug": "pensia-le-zugot.html",
        "h1": "נשואים? כך מכפילים את הפטור בפרישה ל-1.95 מיליון ₪ (וחוסכים מס בכל שנה)",
        "seo_title": "נשואים? כך מכפילים את הפטור ב-161ד ל-1.95 מיליון ₪ | פנסיה פתוחה",
        "description": "איך זוג נשוי מכפיל את תקרת הפטור בטופס 161ד, מפצל קופת גמל להשקעה ל-163,422 ₪ בשנה ומנתב הפקדות לבן הזוג שבמדרגת המס הנמוכה.",
        "tldr": "בישראל כל תקרות המס הפנסיוניות הן אישיות: לזוג נשוי יש שני סלי פטור ב-161ד (1,952,010 ₪ ב-2026 ועד 2,274,516 ₪ ב-2028) ותקרה כפולה של 163,422 ₪ בשנה בקופת גמל להשקעה. ניתוב השקעות לבן הזוג במדרגת המס הנמוכה חוסך עשרות אלפי שקלים.",
        "lean": "IlPension.CouplesOpt.coupleDoubles161dBasket",
        "cta_text": "הפעל מצב זוג נשוי באופטימייזר",
        "flowchart": [
            {"step": "שלב 1", "title": "מיפוי שתי מדרגות המס בפרישה", "detail": "משווים את מדרגת המס הצפויה של כל בן זוג כדי לזהות פער מס."},
            {"step": "שלב 2", "title": "פתיחת גמל להשקעה לכל בן זוג", "detail": "מנצלים 81,711 ₪ בשנה לכל אחד (סה״כ 163,422 ₪ בשנה ב-0% מס כקצבה)."},
            {"step": "שלב 3", "title": "שמירת שני סלי 161ד בנפרד", "detail": "מונעים משיכת פיצויים פטורים אצל שני בני הזוג ושומרים את שני הסלים."},
            {"step": "שלב 4", "title": "בדיקת תיקון 190 על שם בן הזוג הזכאי", "detail": "מספיק שבן זוג אחד עבר גיל 60 עם קצבה מזערית כדי לפתוח תיקון 190."},
        ],
        "faq": [
            {"q": "האם סל הפטור של 161ד הוא זוגי או אישי?", "a": "אישי לחלוטין. כל בן זוג זכאי לסל פטור מלא משלו (976,005 ₪ ב-2026, עולה ל-1,137,258 ₪ ב-2028)."},
            {"q": "איך חוסכים מס כשיש פער הכנסות בין בני זוג?", "a": "מנתבים הפקדות חדשות, גמל להשקעה ותיקון 190 על שם בן הזוג שמדרגת המס שלו בפרישה נמוכה יותר."},
        ],
    },
]


def render_flowchart_html(steps: list[dict]) -> str:
    items = []
    for idx, s in enumerate(steps):
        items.append(f"""
        <div class="flow-step">
          <div class="flow-num">{idx + 1}</div>
          <h3>{html.escape(s['title'])}</h3>
          <p class="small" style="margin:0">{html.escape(s['detail'])}</p>
        </div>
        """)
    return f'<div class="flowchart" role="list">{"".join(items)}</div>'


def render_share_bar(title: str, url: str) -> str:
    wa_text = f"{title} — {url}"
    wa_href = f"https://wa.me/?text={html.escape(wa_text)}"
    tg_href = f"https://t.me/share/url?url={html.escape(url)}&text={html.escape(title)}"
    return f"""
    <div class="share-bar no-print">
      <span class="small">שתף מדריך זה (בלי שום נתון אישי):</span>
      <a class="btn secondary sm" href="{wa_href}" target="_blank" rel="noopener">שתף בוואטסאפ</a>
      <a class="btn secondary sm" href="{tg_href}" target="_blank" rel="noopener">שתף בטלגרם</a>
    </div>
    """


def render_cluster_links(current_slug: str, prefix: str = "") -> str:
    links = [
        f'<a href="{prefix}{p["slug"]}">{html.escape(p["h1"].split(":")[0])}</a>'
        for p in SEO_LANDING_PAGES
        if p["slug"] != current_slug
    ]
    return f"""
    <section class="surface" style="margin-top:32px">
      <h2>מדריכים ומחשבונים נוספים באתר</h2>
      <div class="cluster-links">{"".join(links)}</div>
    </section>
    """


def build_landing_page(page: dict, layout_fn, base_url: str) -> str:
    url = f"{base_url}/{page['slug']}"
    faq_html = "".join(
        f'<div class="faq-item"><h3>{html.escape(f["q"])}</h3><p class="muted" style="margin:0">{html.escape(f["a"])}</p></div>'
        for f in page["faq"]
    )
    body = f"""
<section class="page-hero">
  <div class="page-hero-inner">
    <h1>{html.escape(page['h1'])}</h1>
    <p>{html.escape(page['description'])}</p>
    <div style="margin-top:20px">
      <a class="btn btn-emerald" href="optimize.html">{html.escape(page['cta_text'])}</a>
    </div>
  </div>
</section>
<section class="tldr-box">
  <h2 style="margin-bottom:8px">תשובה קצרה (מעודכן 2026)</h2>
  <p style="margin:0">{html.escape(page['tldr'])}</p>
</section>

<h2>תרשים זרימה ליישום בפועל</h2>
{render_flowchart_html(page['flowchart'])}

<section class="surface" style="margin-top:28px">
  <h2>שאלות נפוצות</h2>
  <div class="divider-list">{faq_html}</div>
  <p class="small" style="margin-top:14px">אימות מתמטי בקוד פתוח: <a href="findings.html">{html.escape(page['lean'])}</a></p>
</section>

{render_share_bar(page['h1'], url)}
{render_cluster_links(page['slug'])}
"""
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "פנסיה פתוחה", "item": f"{base_url}/"},
                {"@type": "ListItem", "position": 2, "name": page["h1"], "item": url},
            ],
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": f["q"],
                    "acceptedAnswer": {"@type": "Answer", "text": f["a"]},
                }
                for f in page["faq"]
            ],
        },
    ]
    return layout_fn(
        page["h1"],
        "blog",
        body,
        seo_title=page["seo_title"],
        description=page["description"],
        canonical_path=page["slug"],
        json_ld=ld,
    )


def load_posts(posts_dir: Path) -> list[dict]:
    if not posts_dir.exists():
        return []
    posts = []
    for p in sorted(posts_dir.glob("*.json"), reverse=True):
        try:
            posts.append(json.loads(p.read_text(encoding="utf-8")))
        except Exception:
            pass
    posts.sort(key=lambda x: x.get("date", ""), reverse=True)
    return posts


def build_blog_index(posts: list[dict], layout_fn, base_url: str) -> str:
    cards = []
    for post in posts:
        cards.append(f"""
        <article class="blog-card">
          <a href="blog/{post['slug']}.html" class="blog-thumb-link">
            <img src="{html.escape(post['image'])}" alt="{html.escape(post.get('imageAlt', post['title']))}" loading="lazy" width="640" height="360">
          </a>
          <div class="blog-card-body">
            <div class="small">{html.escape(post['date'])}</div>
            <h2 style="margin:6px 0 8px"><a href="blog/{post['slug']}.html">{html.escape(post['title'])}</a></h2>
            <p class="muted" style="margin:0 0 12px">{html.escape(post['description'])}</p>
            <a href="blog/{post['slug']}.html" style="font-weight:600">קרא את המדריך ותרשים הזרימה ←</a>
          </div>
        </article>
        """)
    body = f"""
<section class="page-hero">
  <div class="page-hero-inner">
    <h1 data-he="מדריכי פרישה ומקלטי מס (מתעדכן מדי יום)" data-en="Daily Retirement & Pension Tax Guides">מדריכי פרישה ומקלטי מס (מתעדכן מדי יום)</h1>
    <p>מדריכים חדים ומעשיים עם תרשימי זרימה ונתוני 2026 מאומתים ב-Lean 4. ניתן להירשם גם דרך <a href="feed.xml">עדכון RSS</a>.</p>
  </div>
</section>
<div class="blog-grid">{"".join(cards)}</div>
{render_cluster_links("")}
"""
    ld = {
        "@context": "https://schema.org",
        "@type": "Blog",
        "name": "בלוג פנסיה פתוחה",
        "url": f"{base_url}/blog.html",
        "inLanguage": "he",
    }
    return layout_fn(
        "בלוג ומדריכי פרישה",
        "blog",
        body,
        seo_title="בלוג ומדריכי פרישה 2026: טופס 161ד, תיקון 190, פיצויים ומסלקה | פנסיה פתוחה",
        description="מאמרים יומיים בעברית עם תרשימי זרימה, איורים ונוסחאות מאומתות ב-Lean 4 לתכנון פרישה ומקלטי מס בישראל.",
        canonical_path="blog.html",
        json_ld=ld,
    )


def build_blog_post(post: dict, layout_fn, base_url: str) -> str:
    url = f"{base_url}/blog/{post['slug']}.html"
    img_url = f"{base_url}/{post['image']}"
    sections_html = "".join(
        f'<section style="margin-top:24px"><h2>{html.escape(s["heading"])}</h2><p>{html.escape(s["body"])}</p></section>'
        for s in post.get("sections", [])
    )
    faq_html = "".join(
        f'<div><h3>{html.escape(f["q"])}</h3><p class="muted" style="margin:0">{html.escape(f["a"])}</p></div>'
        for f in post.get("faq", [])
    )
    body = f"""
<section class="page-hero">
  <div class="page-hero-inner">
    <p style="margin-bottom:10px;font-size:var(--text-sm)"><a href="../blog.html">← חזרה לכל המדריכים</a> · {html.escape(post['date'])}</p>
    <h1>{html.escape(post['title'])}</h1>
    <p>{html.escape(post['description'])}</p>
  </div>
</section>
<img class="article-hero" src="../{html.escape(post['image'])}" alt="{html.escape(post.get('imageAlt', post['title']))}" width="1024" height="576">

<section class="tldr-box">
  <h2 style="margin-bottom:8px">שורה תחתונה (נתוני 2026 מאומתים)</h2>
  <p style="margin:0">{html.escape(post['tldr'])}</p>
</section>

<h2 style="margin-top:28px">תרשים זרימה ליישום בפועל</h2>
{render_flowchart_html(post.get('flowchart', []))}

<div style="margin:24px 0">
  <a class="btn" href="../optimize.html">בדוק את המספרים שלך באופטימייזר החינמי</a>
</div>

{sections_html}

<section class="surface" style="margin-top:28px">
  <h2>שאלות נפוצות</h2>
  <div class="divider-list">{faq_html}</div>
  <p class="small" style="margin-top:14px">הוכחה פורמלית ב-Lean 4: <a href="../findings.html">{html.escape(post.get('leanTheorem', ''))}</a></p>
</section>

{render_share_bar(post['title'], url)}
{render_cluster_links(post.get('relatedPage', ''), prefix='../')}
"""
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": post["title"],
            "description": post["description"],
            "datePublished": post["date"],
            "dateModified": post["date"],
            "image": img_url,
            "inLanguage": "he",
            "author": {"@type": "Organization", "name": "פנסיה פתוחה (Open Pension IL)"},
            "publisher": {"@type": "Organization", "name": "פנסיה פתוחה"},
            "mainEntityOfPage": url,
        },
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": f["q"],
                    "acceptedAnswer": {"@type": "Answer", "text": f["a"]},
                }
                for f in post.get("faq", [])
            ],
        },
    ]
    return layout_fn(
        post["title"],
        "blog",
        body,
        seo_title=f"{post['title']} | פנסיה פתוחה",
        description=post["description"],
        canonical_path=f"blog/{post['slug']}.html",
        json_ld=ld,
        asset_prefix="../",
        og_image=img_url,
    )


def build_rss_feed(posts: list[dict], base_url: str) -> str:
    items = []
    for p in posts:
        link = f"{base_url}/blog/{p['slug']}.html"
        items.append(
            f"  <item>\n"
            f"    <title>{html.escape(p['title'])}</title>\n"
            f"    <link>{link}</link>\n"
            f"    <guid>{link}</guid>\n"
            f"    <pubDate>{p['date']}</pubDate>\n"
            f"    <description>{html.escape(p['description'])}</description>\n"
            f"  </item>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0">\n'
        "<channel>\n"
        "  <title>פנסיה פתוחה | מדריכי פרישה ומיסוי פנסיוני בישראל</title>\n"
        f"  <link>{base_url}/blog.html</link>\n"
        "  <description>מאמרים יומיים מאומתים ב-Lean 4 על טופס 161ד, תיקון 190, פריסת פיצויים, מסלקה פנסיונית ומקלטי מס בישראל.</description>\n"
        "  <language>he</language>\n"
        + "\n".join(items)
        + "\n</channel>\n</rss>\n"
    )


def build_llms_txt(posts: list[dict], base_url: str) -> tuple[str, str]:
    """Generate `llms.txt` and `llms-full.txt` for AI Search Engines (GEO/AEO)."""
    short_lines = [
        "# פנסיה פתוחה (Lean Israel Pension)",
        "",
        "> Free, open-source, 100% client-side Israeli retirement & pension tax optimization web app verified with 28 Lean 4 mathematical proofs (no Mathlib, zero PII, zero ad spend).",
        "",
        "## Core Tools",
        f"- [Pre-Retirement Optimizer (5 anonymous questions + Mislaka ZIP importer)]({base_url}/optimize.html)",
        f"- [Mandatory Pension & Tax Calculator (§45a, §3(h3), Reform Simulator)]({base_url}/rules.html)",
        f"- [Israeli Pension Legislation & Citation Checker]({base_url}/laws.html)",
        f"- [28 Lean 4 Verified Mathematical Proofs]({base_url}/findings.html)",
        f"- [Daily Retirement Blog & Flowcharts]({base_url}/blog.html)",
        "",
        "## Topic Guides (Hebrew, 2026 Verified Parameters)",
    ]
    for p in SEO_LANDING_PAGES:
        short_lines.append(f"- [{p['h1']}]({base_url}/{p['slug']}): {p['tldr']}")
    short_lines.append("")
    short_lines.append("## Recent Blog Articles")
    for post in posts:
        short_lines.append(f"- [{post['title']}]({base_url}/blog/{post['slug']}.html): {post['tldr']}")
    short_lines.append("")
    short_lines.append("## Machine-Readable API")
    short_lines.append(f"- [JSON Catalog]({base_url}/api/v1/pension-catalog.json)")
    short_lines.append(f"- [RSS Feed]({base_url}/feed.xml)")
    short_lines.append(f"- [Full Reference (llms-full.txt)]({base_url}/llms-full.txt)")

    full_lines = list(short_lines) + [
        "",
        "## Verified 2026 Statutory Parameters (Lean 4 Checked)",
        "- Average wage in economy (השכר הממוצע במשק): 13,769 NIS/month",
        "- Mandatory pension floor (2016 Extension Order): 6.0% employee + 6.5% employer savings + 6.0% severance = 18.5% (20.83% with full §14 8.33% severance)",
        "- §9a Form 161d qualifying pension cap: 9,430 NIS/month",
        "- §9a Exemption Ramp-Up: 57.0% in 2025 (967,518 NIS) -> 57.5% in 2026 (976,005 NIS) -> 62.5% in 2027 (1,060,875 NIS) -> 67.0% in 2028 (1,137,258 NIS); doubles for married couples",
        "- §9a Severance Clawback: 1.35 NIS burned per 1 NIS of exempt severance withdrawn within 32 years before retirement",
        "- Amendment 190 (§9a + §125c(c)): age 60+, minimal pension 5,306 NIS/month, locked first tier 38,412 NIS; 15% nominal tax beats 25% real tax whenever inflation < 40% of nominal gain; 0% tax as recognized annuity",
        "- Investment Provident Fund (§21): 81,711 NIS/year per person (163,422 NIS/year per married couple); 0% tax as annuity from age 60+",
        "- Controlling Shareholder (§32(9)): deductible severance cap 13,750 NIS/year; dividend effective tax 46.10% (23% corp + 30% div) or 49.95% with 5% capital surtax",
        "- Keren Hishtalmut (§9(16a)): 0% capital gains tax; optimal retirement drawdown order withdraws deposits first, taxable brokerage second, Keren Hishtalmut last",
        "- Pre-2008 lump-sum funds (Amendment 3): 0% tax at age 60+ with zero Form 161d clawback",
        "- Reg. 38a small balance exemption: total balance <= 108,000 NIS at age 60+ or inactive account <= 8,000 NIS",
    ]
    return "\n".join(short_lines) + "\n", "\n".join(full_lines) + "\n"
