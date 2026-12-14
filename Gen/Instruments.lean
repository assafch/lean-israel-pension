import IlPension.Basic
import IlPension.Index

/-!
# Gen.Instruments: structured Israeli pension instruments and citation proofs

Each instrument encodes its key sections, internal cross-references, and
external cross-references into `IlPension.titleIndex`. Every citation check
is proved directly by the Lean 4 kernel (`decide +kernel`).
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
      ⟨"body", "26", ["(א)", "(ב)"]⟩
    ]
    internalRefs := [
      ⟨"body:20", "body", "1", 0⟩,
      ⟨"body:21", "body", "20", 2⟩,
      ⟨"body:23", "body", "21", 3⟩,
      ⟨"body:26", "body", "23", 4⟩
    ]
    externalRefs := [
      ⟨"body:1", "פקודת מס הכנסה [נוסח חדש]", "47", 3⟩,
      ⟨"body:23", "חוק פיצויי פיטורים, התשכ\"ג-1963", "14", 4⟩,
      ⟨"body:23", "תקנות מס הכנסה (כללים לאישור וניהול קופות גמל), התשכ\"ד-1964", "19", 5⟩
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
      ⟨"body:7", "חוק פיצויי פיטורים, התשכ\"ג-1963", "14", 4⟩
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

/-- 3: פקודת מס הכנסה [נוסח חדש] — סעיפי פנסיה וגמל -/
def incomeTaxOrdinancePension : Instr :=
  { id := "income-tax-pension"
    title := "פקודת מס הכנסה [נוסח חדש]"
    titleEn := "Income Tax Ordinance [New Version] — Pension Provisions"
    layer := .statute
    sourceUrl := "https://he.wikisource.org/wiki/פקודת_מס_הכנסה"
    sections := [
      ⟨"body", "3", ["(ה3)"]⟩,
      ⟨"body", "9א", ["(א)", "(ב)", "(ג)"]⟩,
      ⟨"body", "45א", ["(א)", "(ד)", "(ה)"]⟩,
      ⟨"body", "47", ["(א)", "(ב)", "(ב1)"]⟩,
      ⟨"body", "125ג", ["(ג)"]⟩
    ]
    internalRefs := [
      ⟨"body:3", "body", "47", 3⟩,
      ⟨"body:45א", "body", "47", 3⟩,
      ⟨"body:9א", "body", "47", 3⟩
    ]
    externalRefs := [
      ⟨"body:3", "חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס\"ה-2005", "1", 0⟩,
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
      ⟨"body:14", "חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס\"ה-2005", "1", 0⟩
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
      ⟨"body", "34", ["(א)", "(ב)"]⟩,
      ⟨"body", "38", []⟩
    ]
    internalRefs := [
      ⟨"body:34", "body", "19", 1⟩,
      ⟨"body:38", "body", "34", 2⟩
    ]
    externalRefs := [
      ⟨"body:1", "פקודת מס הכנסה [נוסח חדש]", "47", 3⟩,
      ⟨"body:19", "חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס\"ה-2005", "23", 0⟩
    ] }

def allInstruments : List Instr := [
  providentFundsLaw,
  mandatoryPensionOrder2008,
  mandatoryPensionOrder2016,
  incomeTaxOrdinancePension,
  severancePayLaw,
  providentFundRegulations
]

-- Kernel-checked citation integrity theorems for all 6 instruments.
theorem allInternalRefsValid :
    allInstruments.all (fun i => (internalFaults i).isEmpty) = true := by
  decide +kernel

theorem allExternalRefsValid :
    allInstruments.all (fun i => (externalFaults titleIndex i).isEmpty) = true := by
  decide +kernel

theorem indexMatchesInstruments :
    allInstruments.map (fun i => i.title) = titleIndex := by
  decide +kernel

end Gen.Instruments
