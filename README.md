# Lean Israel Pension (`lean-israel-pension`)

מערכת קוד פתוח למידול פורמלי, אימות הפניות ואופטימיזציית פרישה ומקלטי מס בישראל באמצעות **Lean 4** (Core Lean 4 בלבד, ללא Mathlib).

* **אתר ואפליקציה חיה (GitHub Pages):** https://assafch.github.io/lean-israel-pension/
* **אופטימייזר פרישה (5 שאלות · אפס פרטים מזהים):** https://assafch.github.io/lean-israel-pension/optimize.html

## מה כלול בפרויקט (17 משימות בנייה, 28 משפטים מוכחים)

1. **אימות הפניות בין חוקים וצווים** ([IlPension/Basic.lean](IlPension/Basic.lean), [Gen/Instruments.lean](Gen/Instruments.lean)) — 6 דברי חקיקה ו-29 הפניות מאומתות בקרנל.
2. **צו הרחבה לפנסיה חובה** ([IlPension/MandatoryPension.lean](IlPension/MandatoryPension.lean)) — שיעורי הפקדה, תקרת השכר הממוצע, זמני המתנה ומתגי פרשנות (`Reading`).
3. **הטבות מס ותקרות זקיפה** ([IlPension/TaxBenefits.lean](IlPension/TaxBenefits.lean)) — זיכוי 35% (§45א) וזקיפת הכנסה (§3(ה3)).
4. **השוואת רפורמות והוכחות נגדיות** ([IlPension/PolicyImpact.lean](IlPension/PolicyImpact.lean), [IlPension/PensionClaims.lean](IlPension/PensionClaims.lean)).
5. **אופטימיזציית פרישה ומקלטי מס** ([IlPension/RetirementOpt.lean](IlPension/RetirementOpt.lean)) — טופס 161ד ומלכודת ה-1.35× (§9א), פריסת מס (§8(ג)), תיקון 190 (§125ג(ג)) וקופת גמל להשקעה (תיקון 21).
6. **ייבוא מקומי מהמסלקה הפנסיונית (ZIP / XML)** ([IlPension/Mislaka.lean](IlPension/Mislaka.lean), [docs/mislaka.js](docs/mislaka.js)) — פענוח 100% מקומי בדפדפן וזיהוי עודף דמי ניהול.
7. **אופטימיזציה לזוגות נשואים** ([IlPension/CouplesOpt.lean](IlPension/CouplesOpt.lean)) — הכפלת סל 161ד (1,935,036 ₪), הכפלת גמל להשקעה (163,422 ₪/שנה) וארביטראז׳ מדרגות מס.
8. **קרן השתלמות וסדר משיכת נכסים בפרישה** ([IlPension/DrawdownOrder.lean](IlPension/DrawdownOrder.lean)) — הוכחת עדיפות משיכת תיק חייב במס לפני קרן השתלמות (§9(16א)) וסימולטור שנה-אחר-שנה.
9. **עצמאים ובעלי שליטה (חברה בע״מ)** ([IlPension/OwnerOpt.lean](IlPension/OwnerOpt.lean)) — פנסיה מוכרת מול דיבידנד (46.1% / 49.95%), תקרת §32(9) (13,750 ₪/שנה) ותקרות 16.5% לעצמאים.
10. **מתווה העלאת הפטור ב-161ד (2025–2028)** ([IlPension/Form161dSchedule.lean](IlPension/Form161dSchedule.lean)) — 57% → 57.5% → 62.5% → 67% ושריון פעימות עתידיות לקצבה או להיוון.
11. **מקרי קצה ושחרור מוצרים מיוחדים** ([IlPension/EdgeReleases.lean](IlPension/EdgeReleases.lean)) — כספים הוניים לפני 2008, קצבה מוכרת, נקודת איזון מקדם מובטח בביטוח מנהלים, קרן פנסיה ותיקה (תקרת 70%), תקנה 38א, שילוב פטור נכות §9(5), תקנה 34, בחירת מסלול פרישה/שאירים, פריסה אחורה vs קדימה וביטוח לאומי §245(ב)/§249.

## הפעלה מקומית

```bash
# 1. אימות כל ההוכחות ב-Lean 4
lake build

# 2. בניית האתר הסטטי (docs/)
python3 tools/make-site.py

# 3. הפעלת השרת המקומי (פתח http://localhost:8080/optimize.html)
python3 -m http.server -d docs 8080
```

> **הבהרה:** הפרויקט הוא כלי מחקר, סימולציה ואימות פורמלי ואינו מהווה ייעוץ משפטי, פנסיוני או מיסויי.
