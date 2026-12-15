import IlPension.Basic
import IlPension.Index

/-!
# Gen.Instruments: structured Israeli pension instruments and citation proofs

Each instrument encodes its key sections, internal cross-references, and
external cross-references into `IlPension.titleIndex`. Every citation check
is proved directly by the Lean 4 kernel (`decide +kernel`).

Coverage: 20 Israeli legal instruments across all 4 regulatory layers:
- 8 primary statutes (`statute`)
- 5 secondary regulations (`regulation`)
- 3 extension orders & general approvals (`extensionOrder`)
- 4 Capital Market Authority circulars (`circular`)
-/

namespace Gen.Instruments

open IlPension

/-- 0: חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס"ה-2005 -/
def providentFundsLaw : Instr :=
  { id := "provident-funds-2005"
    title := "חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס\"ה-2005"
    titleEn := "Control of Financial Services (Provident Funds) Law, 5765-2005"
    layer := .statute
    sourceUrl := "https://he.wikisource.org/wiki/חוק_הפיקוח_על_שירותים_פיננסיים_(קופות_גמל)"
    sections := [
      ⟨"body", "1", []⟩,
      ⟨"body", "13", ["(א)", "(ב)"]⟩,
      ⟨"body", "20", ["(א)", "(א1)", "(ב)"]⟩,
      ⟨"body", "21", ["(א)", "(ב)"]⟩,
      ⟨"body", "23", ["(א)", "(ב)", "(ג)"]⟩,
      ⟨"body", "26", ["(א)", "(ב)"]⟩,
      ⟨"body", "32", ["(א)", "(ב)"]⟩
    ]
    internalRefs := [
      ⟨"body:20", "body", "1", 0⟩,
      ⟨"body:21", "body", "20", 2⟩,
      ⟨"body:23", "body", "21", 3⟩,
      ⟨"body:26", "body", "23", 4⟩,
      ⟨"body:32", "body", "1", 0⟩
    ]
    externalRefs := [
      ⟨"body:1", "פקודת מס הכנסה [נוסח חדש]", "47", 3⟩,
      ⟨"body:23", "חוק פיצויי פיטורים, התשכ\"ג-1963", "14", 4⟩,
      ⟨"body:23", "תקנות מס הכנסה (כללים לאישור וניהול קופות גמל), התשכ\"ד-1964", "19", 5⟩,
      ⟨"body:32", "תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (דמי ניהול), התשע\"ב-2012", "2", 11⟩
    ] }

/-- 1: צו הרחבה לביטוח פנסיוני מקיף במשק, התשס"ח-2008 -/
def mandatoryPensionOrder2008 : Instr :=
  { id := "mandatory-pension-2008"
    title := "צו הרחבה לביטוח פנסיוני מקיף במשק, התשס\"ח-2008"
    titleEn := "Extension Order for Comprehensive Pension Insurance, 5768-2008"
    layer := .extensionOrder
    sourceUrl := "https://www.nevo.co.il/law_html/law01/999_912.htm"
    sections := [
      ⟨"body", "1", []⟩,
      ⟨"body", "3", ["(א)", "(ב)"]⟩,
      ⟨"body", "4", ["(א)", "(ב)"]⟩,
      ⟨"body", "6", ["(א)", "(ב)", "(ג)", "(ד)", "(ה)", "(ו)"]⟩,
      ⟨"body", "7", []⟩,
      ⟨"body", "9", []⟩
    ]
    internalRefs := [
      ⟨"body:4", "body", "3", 1⟩,
      ⟨"body:6", "body", "3", 1⟩,
      ⟨"body:7", "body", "6", 3⟩,
      ⟨"body:9", "body", "6", 3⟩
    ]
    externalRefs := [
      ⟨"body:3", "חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס\"ה-2005", "20", 0⟩,
      ⟨"body:7", "חוק פיצויי פיטורים, התשכ\"ג-1963", "14", 4⟩,
      ⟨"body:7", "האישור הכללי בדבר תשלומי מעבידים לקרן פנסיה ולקופת ביטוח במקום פיצויי פיטורים, התשנ\"ח-1998", "1", 15⟩
    ] }

/-- 2: צו הרחבה בדבר הגדלת ההפרשות לביטוח פנסיוני במשק, התשע"ו-2016 -/
def mandatoryPensionOrder2016 : Instr :=
  { id := "mandatory-pension-2016"
    title := "צו הרחבה בדבר הגדלת ההפרשות לביטוח פנסיוני במשק, התשע\"ו-2016"
    titleEn := "Extension Order Increasing Mandatory Pension Contributions, 5776-2016"
    layer := .extensionOrder
    sourceUrl := "https://www.gov.il/he/pages/pension-extension-order-2016"
    sections := [
      ⟨"body", "1", []⟩,
      ⟨"body", "2", ["(א)", "(ב)"]⟩,
      ⟨"body", "3", ["(א)", "(ב)", "(ג)"]⟩,
      ⟨"body", "4", []⟩
    ]
    internalRefs := [
      ⟨"body:3", "body", "2", 1⟩,
      ⟨"body:4", "body", "3", 2⟩
    ]
    externalRefs := [
      ⟨"body:2", "צו הרחבה לביטוח פנסיוני מקיף במשק, התשס\"ח-2008", "6", 1⟩,
      ⟨"body:3", "חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס\"ה-2005", "20", 0⟩
    ] }

/-- 3: פקודת מס הכנסה [נוסח חדש] — סעיפי פנסיה, גמל, השתלמות ורווחי הון -/
def incomeTaxOrdinancePension : Instr :=
  { id := "income-tax-pension"
    title := "פקודת מס הכנסה [נוסח חדש]"
    titleEn := "Income Tax Ordinance [New Version] — Pension & Capital Gains Provisions"
    layer := .statute
    sourceUrl := "https://he.wikisource.org/wiki/פקודת_מס_הכנסה"
    sections := [
      ⟨"body", "3", ["(ה)", "(ה3)"]⟩,        -- 0
      ⟨"body", "8", ["(ג)"]⟩,               -- 1
      ⟨"body", "9", ["(5)", "(7א)", "(16א)"]⟩, -- 2
      ⟨"body", "9א", ["(א)", "(ב)", "(ג)"]⟩, -- 3
      ⟨"body", "17", ["(5א)"]⟩,             -- 4
      ⟨"body", "32", ["(9)"]⟩,              -- 5
      ⟨"body", "45א", ["(א)", "(ד)", "(ה)"]⟩, -- 6
      ⟨"body", "47", ["(א)", "(ב)", "(ב1)"]⟩, -- 7
      ⟨"body", "88", []⟩,                   -- 8
      ⟨"body", "91", ["(ב)"]⟩,              -- 9
      ⟨"body", "100א", ["(א)", "(ב)"]⟩,     -- 10
      ⟨"body", "121ב", ["(א)", "(א1)"]⟩,    -- 11
      ⟨"body", "125ג", ["(ג)"]⟩,            -- 12
      ⟨"body", "125ד", ["(ב)", "(ג)"]⟩      -- 13
    ]
    internalRefs := [
      ⟨"body:3", "body", "47", 7⟩,
      ⟨"body:9א", "body", "9", 2⟩,
      ⟨"body:9א", "body", "47", 7⟩,
      ⟨"body:45א", "body", "47", 7⟩,
      ⟨"body:91", "body", "88", 8⟩,
      ⟨"body:100א", "body", "91", 9⟩,
      ⟨"body:125ג", "body", "9א", 3⟩
    ]
    externalRefs := [
      ⟨"body:3", "חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס\"ה-2005", "1", 0⟩,
      ⟨"body:9א", "חוק גיל פרישה, התשס\"ד-2004", "3", 8⟩,
      ⟨"body:47", "תקנות מס הכנסה (כללים לאישור וניהול קופות גמל), התשכ\"ד-1964", "19", 5⟩
    ] }

/-- 4: חוק פיצויי פיטורים, התשכ"ג-1963 — סעיף 14 -/
def severancePayLaw : Instr :=
  { id := "severance-pay-1963"
    title := "חוק פיצויי פיטורים, התשכ\"ג-1963"
    titleEn := "Severance Pay Law, 5723-1963"
    layer := .statute
    sourceUrl := "https://he.wikisource.org/wiki/חוק_פיצויי_פיטורים"
    sections := [
      ⟨"body", "1", ["(א)"]⟩,
      ⟨"body", "12", ["(א)"]⟩,
      ⟨"body", "14", []⟩,
      ⟨"body", "26", ["(א)"]⟩
    ]
    internalRefs := [
      ⟨"body:14", "body", "12", 1⟩,
      ⟨"body:26", "body", "14", 2⟩
    ]
    externalRefs := [
      ⟨"body:14", "חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס\"ה-2005", "1", 0⟩,
      ⟨"body:14", "האישור הכללי בדבר תשלומי מעבידים לקרן פנסיה ולקופת ביטוח במקום פיצויי פיטורים, התשנ\"ח-1998", "1", 15⟩
    ] }

/-- 5: תקנות מס הכנסה (כללים לאישור וניהול קופות גמל), התשכ"ד-1964 -/
def providentFundRegulations : Instr :=
  { id := "provident-regulations-1964"
    title := "תקנות מס הכנסה (כללים לאישור וניהול קופות גמל), התשכ\"ד-1964"
    titleEn := "Income Tax Regulations (Rules for Approval and Management of Provident Funds), 5724-1964"
    layer := .regulation
    sourceUrl := "https://he.wikisource.org/wiki/תקנות_מס_הכנסה_(כללים_לאישור_וניהול_קופות_גמל)"
    sections := [
      ⟨"body", "1", []⟩,
      ⟨"body", "19", ["(א)", "(ב)"]⟩,
      ⟨"body", "34", ["(א)", "(ב)", "(ב)/(2)"]⟩,
      ⟨"body", "38", []⟩,
      ⟨"body", "38א", ["(א)", "(ב)"]⟩
    ]
    internalRefs := [
      ⟨"body:34", "body", "19", 1⟩,
      ⟨"body:38", "body", "34", 2⟩,
      ⟨"body:38א", "body", "38", 3⟩
    ]
    externalRefs := [
      ⟨"body:1", "פקודת מס הכנסה [נוסח חדש]", "47", 3⟩,
      ⟨"body:19", "חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס\"ה-2005", "23", 0⟩
    ] }

/-- 6: חוק הביטוח הלאומי [נוסח משולב], התשנ"ה-1995 -/
def nationalInsuranceLaw : Instr :=
  { id := "national-insurance-1995"
    title := "חוק הביטוח הלאומי [נוסח משולב], התשנ\"ה-1995"
    titleEn := "National Insurance Law [Consolidated Version], 5755-1995"
    layer := .statute
    sourceUrl := "https://he.wikisource.org/wiki/חוק_הביטוח_הלאומי"
    sections := [
      ⟨"body", "244", ["(א)"]⟩,
      ⟨"body", "245", ["(א)", "(ב)"]⟩,
      ⟨"body", "248", []⟩,
      ⟨"body", "249", []⟩,
      ⟨"body", "345", ["(א)", "(ב)"]⟩
    ]
    internalRefs := [
      ⟨"body:245", "body", "244", 0⟩,
      ⟨"body:248", "body", "244", 0⟩,
      ⟨"body:249", "body", "245", 1⟩
    ]
    externalRefs := [
      ⟨"body:245", "חוק גיל פרישה, התשס\"ד-2004", "3", 8⟩,
      ⟨"body:345", "פקודת מס הכנסה [נוסח חדש]", "47", 3⟩
    ] }

/-- 7: חוק ההתייעלות הכלכלית (2017–2018), התשע"ז-2016 — פרק ב': פנסיה חובה לעצמאים -/
def selfEmployedMandatoryPensionLaw : Instr :=
  { id := "self-employed-pension-2016"
    title := "חוק ההתייעלות הכלכלית (תיקוני חקיקה ליישום המדיניות הכלכלית לשנות התקציב 2017 ו-2018), התשע\"ז-2016 — פרק ב' (פנסיה חובה לעצמאים)"
    titleEn := "Economic Efficiency Law (2017–2018), Chapter B — Mandatory Pension for Self-Employed"
    layer := .statute
    sourceUrl := "https://www.nevo.co.il/law_html/law01/501_577.htm"
    sections := [
      ⟨"body", "3", ["(א)", "(ב)"]⟩,
      ⟨"body", "4", ["(א)", "(ב)"]⟩,
      ⟨"body", "7", ["(א)"]⟩,
      ⟨"body", "14", ["(א)"]⟩
    ]
    internalRefs := [
      ⟨"body:4", "body", "3", 0⟩,
      ⟨"body:7", "body", "4", 1⟩,
      ⟨"body:14", "body", "4", 1⟩
    ]
    externalRefs := [
      ⟨"body:3", "חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס\"ה-2005", "1", 0⟩,
      ⟨"body:4", "פקודת מס הכנסה [נוסח חדש]", "47", 3⟩,
      ⟨"body:4", "חוק הביטוח הלאומי [נוסח משולב], התשנ\"ה-1995", "345", 6⟩
    ] }

/-- 8: חוק גיל פרישה, התשס"ד-2004 -/
def retirementAgeLaw : Instr :=
  { id := "retirement-age-2004"
    title := "חוק גיל פרישה, התשס\"ד-2004"
    titleEn := "Retirement Age Law, 5764-2004 (incl. 2021 Women's Age 62→65 Schedule)"
    layer := .statute
    sourceUrl := "https://he.wikisource.org/wiki/חוק_גיל_פרישה"
    sections := [
      ⟨"body", "3", ["(א)", "(ב)"]⟩,
      ⟨"body", "4", []⟩,
      ⟨"body", "5", []⟩,
      ⟨"sch1", "1", []⟩
    ]
    internalRefs := [
      ⟨"body:3", "sch1", "1", 3⟩,
      ⟨"body:4", "body", "3", 0⟩,
      ⟨"body:5", "body", "3", 0⟩
    ]
    externalRefs := [
      ⟨"body:3", "חוק הביטוח הלאומי [נוסח משולב], התשנ\"ה-1995", "245", 6⟩
    ] }

/-- 9: חוק הפיקוח על שירותים פיננסיים (ייעוץ, שיווק ומערכת סליקה פנסיונית), התשס"ה-2005 -/
def pensionAdviceClearinghouseLaw : Instr :=
  { id := "pension-advice-clearinghouse-2005"
    title := "חוק הפיקוח על שירותים פיננסיים (ייעוץ, שיווק ומערכת סליקה פנסיונית), התשס\"ה-2005"
    titleEn := "Control of Financial Services (Pension Advice, Marketing & Clearinghouse) Law, 5765-2005"
    layer := .statute
    sourceUrl := "https://he.wikisource.org/wiki/חוק_הפיקוח_על_שירותים_פיננסיים_(ייעוץ,_שיווק_ומערכת_סליקה_פנסיונית)"
    sections := [
      ⟨"body", "1", []⟩,
      ⟨"body", "11", ["(א)", "(ב)"]⟩,
      ⟨"body", "16", ["(א)"]⟩,
      ⟨"body", "19א", ["(א)", "(ב)"]⟩
    ]
    internalRefs := [
      ⟨"body:11", "body", "1", 0⟩,
      ⟨"body:16", "body", "11", 1⟩,
      ⟨"body:19א", "body", "1", 0⟩
    ]
    externalRefs := [
      ⟨"body:1", "חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס\"ה-2005", "1", 0⟩,
      ⟨"body:19א", "חוזר רשות שוק ההון — ממשק אחזקות (מבנה XML של המסלקה הפנסיונית)", "1", 19⟩
    ] }

/-- 10: חוק הפיקוח על שירותים פיננסיים (ביטוח), התשמ"א-1981 — קרנות ותיקות והבטחת תשואה -/
def insuranceSupervisionLaw : Instr :=
  { id := "insurance-supervision-1981"
    title := "חוק הפיקוח על שירותים פיננסיים (ביטוח), התשמ\"א-1981"
    titleEn := "Control of Financial Services (Insurance) Law, 5741-1981 — Old Funds & 5.15% Yield Guarantee"
    layer := .statute
    sourceUrl := "https://he.wikisource.org/wiki/חוק_הפיקוח_על_שירותים_פיננסיים_(ביטוח)"
    sections := [
      ⟨"body", "78א", []⟩,
      ⟨"body", "78ו", ["(א)", "(ב)"]⟩,
      ⟨"body", "78ט", []⟩
    ]
    internalRefs := [
      ⟨"body:78ו", "body", "78א", 0⟩,
      ⟨"body:78ט", "body", "78ו", 1⟩
    ]
    externalRefs := [
      ⟨"body:78א", "חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס\"ה-2005", "1", 0⟩
    ] }

/-- 11: תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (דמי ניהול), התשע"ב-2012 -/
def managementFeesRegulations : Instr :=
  { id := "management-fees-2012"
    title := "תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (דמי ניהול), התשע\"ב-2012"
    titleEn := "Provident Funds (Management Fees) Regulations, 5772-2012"
    layer := .regulation
    sourceUrl := "https://www.nevo.co.il/law_html/law01/500_645.htm"
    sections := [
      ⟨"body", "2", ["(א)", "(ב)"]⟩,
      ⟨"body", "3", ["(א)", "(ב)"]⟩,
      ⟨"body", "4", ["(א)"]⟩
    ]
    internalRefs := [
      ⟨"body:3", "body", "2", 0⟩,
      ⟨"body:4", "body", "2", 0⟩
    ]
    externalRefs := [
      ⟨"body:2", "חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס\"ה-2005", "32", 0⟩,
      ⟨"body:3", "חוזר רשות שוק ההון — בחירת קרנות פנסיה נבחרות (ברירת מחדל), 2024–2029", "1", 16⟩
    ] }

/-- 12: תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (כללי השקעה החלים על גופים מוסדיים), התשע"ב-2012 — פרק ה': IRA -/
def investmentRulesIraRegulations : Instr :=
  { id := "investment-rules-ira-2012"
    title := "תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (כללי השקעה החלים על גופים מוסדיים), התשע\"ב-2012"
    titleEn := "Institutional Investors Investment Rules Regulations, 5772-2012 — Chapter E (IRA)"
    layer := .regulation
    sourceUrl := "https://www.nevo.co.il/law_html/law01/500_664.htm"
    sections := [
      ⟨"body", "41א", []⟩,
      ⟨"body", "41ב", ["(א)", "(ב)"]⟩,
      ⟨"body", "41ג", ["(א)"]⟩,
      ⟨"body", "41ד", []⟩
    ]
    internalRefs := [
      ⟨"body:41ב", "body", "41א", 0⟩,
      ⟨"body:41ג", "body", "41ב", 1⟩,
      ⟨"body:41ד", "body", "41א", 0⟩
    ]
    externalRefs := [
      ⟨"body:41א", "חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס\"ה-2005", "20", 0⟩,
      ⟨"body:41ג", "פקודת מס הכנסה [נוסח חדש]", "9א", 3⟩
    ] }

/-- 13: תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (העברת כספים בין קופות גמל), התשס"ח-2008 -/
def fundPortabilityRegulations : Instr :=
  { id := "fund-portability-2008"
    title := "תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (העברת כספים בין קופות גמל), התשס\"ח-2008"
    titleEn := "Provident Funds (Transfer of Funds / Portability) Regulations, 5768-2008"
    layer := .regulation
    sourceUrl := "https://www.nevo.co.il/law_html/law01/999_914.htm"
    sections := [
      ⟨"body", "2", ["(א)"]⟩,
      ⟨"body", "5", ["(א)", "(ב)"]⟩,
      ⟨"body", "8", []⟩
    ]
    internalRefs := [
      ⟨"body:5", "body", "2", 0⟩,
      ⟨"body:8", "body", "5", 1⟩
    ]
    externalRefs := [
      ⟨"body:2", "חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס\"ה-2005", "23", 0⟩,
      ⟨"body:8", "פקודת מס הכנסה [נוסח חדש]", "3", 3⟩
    ] }

/-- 14: תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (הוצאות ישירות בשל ביצוע עסקאות), התשס"ח-2008 -/
def directExpensesRegulations : Instr :=
  { id := "direct-expenses-2008"
    title := "תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (הוצאות ישירות בשל ביצוע עסקאות), התשס\"ח-2008"
    titleEn := "Provident Funds (Direct Transaction Expenses Cap) Regulations, 5768-2008"
    layer := .regulation
    sourceUrl := "https://www.nevo.co.il/law_html/law01/999_908.htm"
    sections := [
      ⟨"body", "1", []⟩,
      ⟨"body", "2", ["(א)", "(ב)"]⟩,
      ⟨"body", "3", []⟩
    ]
    internalRefs := [
      ⟨"body:2", "body", "1", 0⟩,
      ⟨"body:3", "body", "2", 1⟩
    ]
    externalRefs := [
      ⟨"body:2", "תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (דמי ניהול), התשע\"ב-2012", "2", 11⟩
    ] }

/-- 15: האישור הכללי בדבר תשלומי מעבידים לקרן פנסיה ולקופת ביטוח במקום פיצויי פיטורים, התשנ"ח-1998 -/
def section14GeneralApproval : Instr :=
  { id := "section-14-general-approval-1998"
    title := "האישור הכללי בדבר תשלומי מעבידים לקרן פנסיה ולקופת ביטוח במקום פיצויי פיטורים, התשנ\"ח-1998"
    titleEn := "General Approval under Section 14 of the Severance Pay Law, 5758-1998"
    layer := .extensionOrder
    sourceUrl := "https://www.gov.il/he/pages/general-approval-section-14"
    sections := [
      ⟨"body", "1", ["(א)", "(ב)"]⟩,
      ⟨"body", "2", ["(א)", "(ב)", "(ג)"]⟩,
      ⟨"body", "3", []⟩
    ]
    internalRefs := [
      ⟨"body:2", "body", "1", 0⟩,
      ⟨"body:3", "body", "2", 1⟩
    ]
    externalRefs := [
      ⟨"body:1", "חוק פיצויי פיטורים, התשכ\"ג-1963", "14", 4⟩
    ] }

/-- 16: חוזר רשות שוק ההון — בחירת קרנות פנסיה נבחרות (ברירת מחדל), 2024–2029 -/
def defaultPensionFundsCircular : Instr :=
  { id := "cma-default-pension-2024"
    title := "חוזר רשות שוק ההון — בחירת קרנות פנסיה נבחרות (ברירת מחדל), 2024–2029"
    titleEn := "CMA Circular — Selected Default Pension Funds Tender (2024–2029)"
    layer := .circular
    sourceUrl := "https://www.gov.il/he/departments/topics/default_pension_funds"
    sections := [
      ⟨"body", "1", []⟩,
      ⟨"body", "2", ["(א)", "(ב)"]⟩,
      ⟨"body", "3", []⟩
    ]
    internalRefs := [
      ⟨"body:2", "body", "1", 0⟩,
      ⟨"body:3", "body", "2", 1⟩
    ]
    externalRefs := [
      ⟨"body:1", "חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס\"ה-2005", "20", 0⟩,
      ⟨"body:2", "תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (דמי ניהול), התשע\"ב-2012", "3", 11⟩
    ] }

/-- 17: תקנון תקני לקרן פנסיה חדשה מקיפה (חוזר רשות שוק ההון, 2018) -/
def standardPensionBylawsCircular : Instr :=
  { id := "cma-standard-bylaws-2018"
    title := "תקנון תקני לקרן פנסיה חדשה מקיפה (חוזר רשות שוק ההון, 2018)"
    titleEn := "CMA Standard Bylaws for Comprehensive New Pension Funds (2018)"
    layer := .circular
    sourceUrl := "https://www.gov.il/he/pages/pension_standard_bylaws"
    sections := [
      ⟨"body", "1", []⟩,
      ⟨"body", "23", ["(א)"]⟩,  -- קצבת נכות (75% + 133% סיעודי, 90 יום המתנה)
      ⟨"body", "33", ["(א)"]⟩,  -- קצבת שארים (60% + 40%) וויתור שארים לרווקים
      ⟨"body", "47", []⟩        -- איזון אקטוארי ומסלולי פרישה
    ]
    internalRefs := [
      ⟨"body:23", "body", "1", 0⟩,
      ⟨"body:33", "body", "1", 0⟩,
      ⟨"body:47", "body", "1", 0⟩
    ]
    externalRefs := [
      ⟨"body:1", "חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס\"ה-2005", "1", 0⟩,
      ⟨"body:47", "חוק גיל פרישה, התשס\"ד-2004", "3", 8⟩
    ] }

/-- 18: חוזר רשות שוק ההון — מסלולי השקעה בקופות גמל (מודל חכ"ם ורפורמת המסלולים 2024) -/
def investmentTracksCircular : Instr :=
  { id := "cma-investment-tracks-2024"
    title := "חוזר רשות שוק ההון — מסלולי השקעה בקופות גמל (מודל חכ\"ם ורפורמת המסלולים 2024)"
    titleEn := "CMA Circular — Provident Fund Investment Tracks (Chilean Age-Based Model & 2024 Track Reform)"
    layer := .circular
    sourceUrl := "https://www.gov.il/he/pages/investment_tracks_reform"
    sections := [
      ⟨"body", "1", []⟩,
      ⟨"body", "2", ["(א)", "(ב)"]⟩, -- מסלולי ברירת מחדל תלויי גיל (חכ"ם)
      ⟨"body", "4", ["(א)", "(ב)"]⟩  -- מסלולים מתמחים: מחקי מדד / S&P 500 / עוקב מדדים גמיש
    ]
    internalRefs := [
      ⟨"body:2", "body", "1", 0⟩,
      ⟨"body:4", "body", "1", 0⟩
    ]
    externalRefs := [
      ⟨"body:1", "תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (כללי השקעה החלים על גופים מוסדיים), התשע\"ב-2012", "41א", 12⟩,
      ⟨"body:4", "תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (הוצאות ישירות בשל ביצוע עסקאות), התשס\"ח-2008", "2", 14⟩
    ] }

/-- 19: חוזר רשות שוק ההון — ממשק אחזקות (מבנה XML של המסלקה הפנסיונית) -/
def mislakaXmlInterfaceCircular : Instr :=
  { id := "cma-mislaka-xml-interface"
    title := "חוזר רשות שוק ההון — ממשק אחזקות (מבנה XML של המסלקה הפנסיונית)"
    titleEn := "CMA Circular — Pension Clearinghouse (Mislaka) Holdings XML Interface Specification"
    layer := .circular
    sourceUrl := "https://www.gov.il/he/pages/mislaka_xml_interface"
    sections := [
      ⟨"body", "1", []⟩,
      ⟨"body", "2", []⟩, -- מבנה קובץ YeshutYatzran / Mutzar / HeshbonOPolisa
      ⟨"body", "3", []⟩  -- שדות יתרות, פיצויים ודמי ניהול (צבירה והפקדה)
    ]
    internalRefs := [
      ⟨"body:2", "body", "1", 0⟩,
      ⟨"body:3", "body", "2", 1⟩
    ]
    externalRefs := [
      ⟨"body:1", "חוק הפיקוח על שירותים פיננסיים (ייעוץ, שיווק ומערכת סליקה פנסיונית), התשס\"ה-2005", "19א", 9⟩,
      ⟨"body:3", "תקנות הפיקוח על שירותים פיננסיים (קופות גמל) (דמי ניהול), התשע\"ב-2012", "2", 11⟩
    ] }

def allInstruments : List Instr := [
  providentFundsLaw,
  mandatoryPensionOrder2008,
  mandatoryPensionOrder2016,
  incomeTaxOrdinancePension,
  severancePayLaw,
  providentFundRegulations,
  nationalInsuranceLaw,
  selfEmployedMandatoryPensionLaw,
  retirementAgeLaw,
  pensionAdviceClearinghouseLaw,
  insuranceSupervisionLaw,
  managementFeesRegulations,
  investmentRulesIraRegulations,
  fundPortabilityRegulations,
  directExpensesRegulations,
  section14GeneralApproval,
  defaultPensionFundsCircular,
  standardPensionBylawsCircular,
  investmentTracksCircular,
  mislakaXmlInterfaceCircular
]

-- Kernel-checked citation integrity theorems for all 20 instruments across all 4 layers.
theorem allInternalRefsValid :
    allInstruments.all (fun i => (internalFaults i).isEmpty) = true := by
  decide +kernel

theorem allExternalRefsValid :
    allInstruments.all (fun i => (externalFaults titleIndex i).isEmpty) = true := by
  decide +kernel

theorem indexMatchesInstruments :
    allInstruments.map (fun i => i.title) = titleIndex := by
  decide +kernel

theorem allFourLayersCovered :
    allInstruments.any (fun i => i.layer == .statute) &&
    allInstruments.any (fun i => i.layer == .regulation) &&
    allInstruments.any (fun i => i.layer == .extensionOrder) &&
    allInstruments.any (fun i => i.layer == .circular) = true := by
  decide +kernel

end Gen.Instruments
