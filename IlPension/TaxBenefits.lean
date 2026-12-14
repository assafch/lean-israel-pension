/-!
# IlPension.TaxBenefits: Income Tax Ordinance pension tax rules (§45א, §47, §3(ה3))

Formalises key monthly pension tax-benefit and imputed-income thresholds from
פקודת מס הכנסה [נוסח חדש]:
- **§45א (זיכוי מס בהפקדה לקצבה):** 35% tax credit on employee pension
  contributions up to 7% of eligible monthly salary, capped at `qualifyingIncomeCap`
  (התקרה להכנסה מזכה).
- **§3(ה3) (זקיפת הכנסה בגין הפקדת מעסיק לתגמולים):** Employer savings deposits
  above 7.5% of `2.5 × averageWage` are imputed as taxable income to the employee.
- **§3(ה3) (תקרת פיצויים פטורה ממס בהפקדה):** Employer severance deposits above
  8.33% of the statutory severance cap (`severanceCap`) are imputed as taxable
  income at deposit time.

Arithmetic:
- All monetary inputs are in whole NIS per month.
- Tax credit outputs are exact integers in 10⁻⁴ NIS (divide by 10,000 for NIS).
- Imputed income outputs are exact integers in 10⁻⁴ NIS.
-/

namespace IlPension.TaxBenefits

/-- Statutory monthly tax parameters (whole NIS / month). -/
structure TaxParams where
  /-- התקרה להכנסה מזכה לעובד שכיר (סעיף 47, monthly NIS). -/
  qualifyingIncomeCap : Nat
  /-- השכר הממוצע במשק for §3(ה3) employer savings cap (monthly NIS). -/
  averageWage : Nat
  /-- תקרת שכר חודשית לפטור בהפקדת פיצויים (סעיף 3(ה3), monthly NIS). -/
  severanceSalaryCap : Nat
  deriving DecidableEq, Repr

/-- 2026 baseline monthly tax parameters (reference values; editable in simulator). -/
def taxParams2026 : TaxParams :=
  { qualifyingIncomeCap := 9700
    averageWage := 13769
    severanceSalaryCap := 43800 }

/-- Monthly employee & employer deposit facts (whole NIS / month). -/
structure TaxFacts where
  /-- Monthly gross salary in whole NIS. -/
  grossSalary : Nat
  /-- Employee monthly pension deposit in whole NIS. -/
  employeeDeposit : Nat
  /-- Employer monthly savings deposit (תגמולי מעסיק) in whole NIS. -/
  employerSavingsDeposit : Nat
  /-- Employer monthly severance deposit (פיצויים) in whole NIS. -/
  employerSeveranceDeposit : Nat
  deriving DecidableEq, Repr

/-- §45א: Maximum monthly employee deposit eligible for the 35% tax credit,
    in 10⁻² NIS (`7% * min grossSalary qualifyingIncomeCap`). -/
def maxCreditableDepositCents (p : TaxParams) (f : TaxFacts) : Nat :=
  7 * min f.grossSalary p.qualifyingIncomeCap

/-- §45א: Monthly tax credit in 10⁻⁴ NIS (`35%` of eligible deposit).
    Since `employeeDeposit` is in whole NIS (`100` cents), we cap at
    `maxCreditableDepositCents` and multiply by 35. -/
def section45aCredit (p : TaxParams) (f : TaxFacts) : Nat :=
  35 * min (100 * f.employeeDeposit) (maxCreditableDepositCents p f)

/-- §3(ה3): Maximum tax-exempt monthly employer savings deposit in 10⁻⁴ NIS.
    `7.5% × 2.5 × averageWage = 18.75% × averageWage = 1875 × averageWage` (in 10⁻⁴ NIS). -/
def maxExemptEmployerSavings (p : TaxParams) : Nat :=
  1875 * p.averageWage

/-- §3(ה3): Monthly taxable imputed income from excess employer savings deposit,
    in 10⁻⁴ NIS. -/
def employerSavingsImputedIncome (p : TaxParams) (f : TaxFacts) : Nat :=
  (10000 * f.employerSavingsDeposit) - maxExemptEmployerSavings p

/-- §3(ה3): Maximum tax-exempt monthly employer severance deposit in 10⁻⁴ NIS.
    `8.33% × severanceSalaryCap = 833 × severanceSalaryCap` (in 10⁻⁴ NIS). -/
def maxExemptSeverance (p : TaxParams) : Nat :=
  833 * p.severanceSalaryCap

/-- §3(ה3): Monthly taxable imputed income from excess employer severance deposit,
    in 10⁻⁴ NIS. -/
def employerSeveranceImputedIncome (p : TaxParams) (f : TaxFacts) : Nat :=
  (10000 * f.employerSeveranceDeposit) - maxExemptSeverance p

/-- Total monthly imputed income under §3(ה3) in 10⁻⁴ NIS. -/
def totalImputedIncome (p : TaxParams) (f : TaxFacts) : Nat :=
  employerSavingsImputedIncome p f + employerSeveranceImputedIncome p f

-- === Formal Theorems ===

/-- §45א monthly tax credit can never exceed `35% × 7% × qualifyingIncomeCap`
    (= `245 × qualifyingIncomeCap` in 10⁻⁴ NIS). -/
theorem section45aCreditUpperBound (p : TaxParams) (f : TaxFacts) :
    section45aCredit p f ≤ 245 * p.qualifyingIncomeCap := by
  unfold section45aCredit maxCreditableDepositCents
  omega

/-- §45א credit is monotonically non-decreasing in the employee's deposit. -/
theorem section45aCreditMonoDeposit (p : TaxParams) (g s₁ s₂ e₁ e₂ : Nat)
    (h : s₁ ≤ s₂) :
    section45aCredit p ⟨g, s₁, e₁, e₂⟩ ≤ section45aCredit p ⟨g, s₂, e₁, e₂⟩ := by
  unfold section45aCredit maxCreditableDepositCents
  dsimp only
  omega

/-- Employer savings deposit produces zero imputed income whenever it stays at or
    below `7.5% × 2.5 × averageWage`. -/
theorem zeroImputedSavingsWithinCap (p : TaxParams) (f : TaxFacts)
    (h : 10000 * f.employerSavingsDeposit ≤ maxExemptEmployerSavings p) :
    employerSavingsImputedIncome p f = 0 := by
  unfold employerSavingsImputedIncome
  omega

/-- Employer severance deposit produces zero imputed income whenever it stays at or
    below `8.33% × severanceSalaryCap`. -/
theorem zeroImputedSeveranceWithinCap (p : TaxParams) (f : TaxFacts)
    (h : 10000 * f.employerSeveranceDeposit ≤ maxExemptSeverance p) :
    employerSeveranceImputedIncome p f = 0 := by
  unfold employerSeveranceImputedIncome
  omega

/-- Worked example (2026): Employee earning NIS 12,000 depositing 6% (NIS 720).
    Eligible salary capped at NIS 9,700 → 7% is NIS 679 → 35% credit = NIS 237.65/month. -/
example :
    section45aCredit taxParams2026 ⟨12000, 720, 780, 720⟩ = 2376500 := by
  decide +kernel

/-- Worked example (2026): Same employee has zero §3(ה3) imputed income. -/
example :
    totalImputedIncome taxParams2026 ⟨12000, 720, 780, 720⟩ = 0 := by
  decide +kernel

end IlPension.TaxBenefits
