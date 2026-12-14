/-!
# IlPension.Index: title index of Israeli pension legislation

Ordered catalog of primary statutes, regulations, and extension orders
used as the witness target table for `IlPension.externalFaults`.
-/

namespace IlPension

/-- Ordered list of canonical Hebrew titles for external citation checks. -/
def titleIndex : List String := [
  "חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס\"ה-2005",
  "צו הרחבה לביטוח פנסיוני מקיף במשק, התשס\"ח-2008",
  "צו הרחבה בדבר הגדלת ההפרשות לביטוח פנסיוני במשק, התשע\"ו-2016",
  "פקודת מס הכנסה [נוסח חדש]",
  "חוק פיצויי פיטורים, התשכ\"ג-1963",
  "תקנות מס הכנסה (כללים לאישור וניהול קופות גמל), התשכ\"ד-1964"
]

end IlPension
