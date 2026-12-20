# פנסיה פתוחה | Lean Israel Pension (`lean-israel-pension`)

**פנסיה פתוחה** היא מערכת חינמית ופתוחה של מחשבונים ומדריכים לפנסיה, למקלטי מס ולתכנון פרישה בישראל. החישובים מבוססים על כללים שנוסחו ונבדקו ב-**Lean 4** (‏51 משפטים מוכחים, Core Lean 4 בלבד, ללא Mathlib). כל החישובים רצים בדפדפן שלכם, ללא שליחת פרטים מזהים וללא הרשמה.

**Lean Israel Pension** is a free, open-source set of calculators and guides for Israeli pensions, tax shelters and retirement planning. The underlying rules are formally specified and checked in **Lean 4** (51 proved theorems, Core Lean 4 only, no Mathlib). All calculations run client-side in your browser, with no sign-up and no personally identifiable information.

## 🔗 התחילו כאן | Start here

| עמוד / Page | מה יש בו / What's there | קישור / Link |
|---|---|---|
| 🏠 **האתר הראשי** · Site home | נקודת הכניסה למחשבונים ולמדריכים · Entry point to the calculators and guides | [assafch.github.io/lean-israel-pension](https://assafch.github.io/lean-israel-pension/?utm_source=github&utm_medium=readme) |
| 🧮 **אופטימייזר פרישה** · Retirement optimizer (`optimize.html`) | 5 שאלות, ללא פרטים מזהים · 5 questions, no personal details | [optimize.html](https://assafch.github.io/lean-israel-pension/optimize.html?utm_source=github&utm_medium=readme) |
| 📋 **טופס 161ד** · Form 161D (`161d.html`) | מחשבון פטור קצבה ומלכודת הקיזוז 1.35× · Pension-exemption calculator and the 1.35× offset trap | [161d.html](https://assafch.github.io/lean-israel-pension/161d.html?utm_source=github&utm_medium=readme) |
| 📂 **המסלקה הפנסיונית** · Pension clearing house (`mislaka.html`) | פענוח קובץ המסלקה בדפדפן ובדיקת דמי ניהול · Decode your clearing-house file in the browser and check management fees | [mislaka.html](https://assafch.github.io/lean-israel-pension/mislaka.html?utm_source=github&utm_medium=readme) |
| 🧑‍💼 **עצמאים לפני סוף 2026** · Self-employed year-end 2026 (`atzmai-sof-shana-2026.html`) | מדריך ומחשבון להפקדות סוף שנה · Year-end deposit guide and calculator | [atzmai-sof-shana-2026.html](https://assafch.github.io/lean-israel-pension/atzmai-sof-shana-2026.html?utm_source=github&utm_medium=readme) |
| 📚 **בלוג ומדריכים** · Blog & guides (`blog.html`) | מדריכי פרישה ומקלטי מס בעברית · Hebrew guides on retirement and tax shelters | [blog.html](https://assafch.github.io/lean-israel-pension/blog.html?utm_source=github&utm_medium=readme) |

## מה כלול בפרויקט (51 משפטים מוכחים ב-Lean 4)

1. **אימות הפניות בין חוקים וצווים** ([IlPension/Basic.lean](IlPension/Basic.lean), [Gen/Instruments.lean](Gen/Instruments.lean)) — 6 דברי חקיקה ו-29 הפניות מאומתות בקרנל.
2. **צו הרחבה לפנסיה חובה** ([IlPension/MandatoryPension.lean](IlPension/MandatoryPension.lean)) — שיעורי הפקדה, תקרת השכר הממוצע, זמני המתנה ומתגי פרשנות (`Reading`).
3. **הטבות מס ותקרות זקיפה** ([IlPension/TaxBenefits.lean](IlPension/TaxBenefits.lean)) — זיכוי 35% (§45א) וזקיפת הכנסה (§3(ה3)).
4. **השוואת רפורמות והוכחות נגדיות** ([IlPension/PolicyImpact.lean](IlPension/PolicyImpact.lean), [IlPension/PensionClaims.lean](IlPension/PensionClaims.lean)).
5. **אופטימיזציית פרישה ומקלטי מס** ([IlPension/RetirementOpt.lean](IlPension/RetirementOpt.lean)) — טופס 161ד ומלכודת ה-1.35× (§9א), פריסת מס (§8(ג)), תיקון 190 (§125ג(ג)) וקופת גמל להשקעה (תיקון 21).
6. **ייבוא מקומי מהמסלקה הפנסיונית (ZIP / XML)** ([IlPension/Mislaka.lean](IlPension/Mislaka.lean), [docs/mislaka.js](docs/mislaka.js)) — פענוח 100% מקומי בדפדפן וזיהוי עודף דמי ניהול.
7. **אופטימיזציה לזוגות נשואים** ([IlPension/CouplesOpt.lean](IlPension/CouplesOpt.lean)) — הכפלת סל 161ד (1,952,010 ₪ לזוג ב-2026), הכפלת גמל להשקעה (163,422 ₪/שנה) וארביטראז׳ מדרגות מס.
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

## גילוי נאות | Disclaimer

> **גילוי נאות:** האתר והמאגר הזה הם כלי חינמי ופתוח לחישוב, לסימולציה ולאימות פורמלי. הם אינם ייעוץ משפטי, פנסיוני או מיסויי אישי. לפני החלטה פנסיונית או מיסויית כדאי להתייעץ עם בעל רישיון.

> **Disclaimer:** This website and repository are a free, open-source tool for calculation, simulation and formal verification. They do not constitute personal legal, pension or tax advice. Before making a pension or tax decision, consult a licensed professional.
