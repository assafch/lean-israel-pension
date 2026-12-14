import IlPension.MandatoryPension

/-!
# IlPension.PolicyImpact: comparing mandatory pension law against reform proposals

Follows the `IlLaw.PensionImpact` pattern from `matanpaul/lean-israel-law`:
a `Policy` encodes the statutory parameters, rates, waiting periods, and cap
multiplier. A decidable `Covers` predicate certifies that every component of
policy `b` is at least as generous as policy `a`, yielding a single general
`noLoss` theorem across all possible workers `f : Facts`.
-/

namespace IlPension.PolicyImpact

open IlPension.MandatoryPension

/-- A parameterised mandatory-pension policy regime. -/
structure Policy where
  /-- Human-readable identifier. -/
  name : String
  /-- Statutory insured salary cap in whole NIS/month. -/
  salaryCap : Nat
  /-- Employee contribution rate in basis points. -/
  employeeBp : Nat
  /-- Employer savings rate in basis points. -/
  employerSavingsBp : Nat
  /-- Employer severance rate in basis points. -/
  employerSeveranceBp : Nat
  /-- Waiting period in months for employee WITH existing pension. -/
  waitExisting : Nat
  /-- Waiting period in months for employee WITHOUT existing pension. -/
  waitNew : Nat
  deriving DecidableEq, Repr

/-- Whether an employee is eligible under policy `pol`. -/
def eligible (pol : Policy) (f : Facts) : Bool :=
  let wait := if f.hasExistingPension then pol.waitExisting else pol.waitNew
  f.age ≥ minQualifyingAge f.isMale && f.monthsEmployed ≥ wait

/-- Effective insured salary under policy `pol` (whole NIS). -/
def insured (pol : Policy) (f : Facts) : Nat :=
  min f.grossSalary pol.salaryCap

/-- Total monthly pension contribution under policy `pol` (in 10⁻⁴ NIS). -/
def monthlyTotal (pol : Policy) (f : Facts) : Nat :=
  if eligible pol f then
    insured pol f * (pol.employeeBp + pol.employerSavingsBp + pol.employerSeveranceBp)
  else
    0

/-- Employer-only monthly contribution under policy `pol` (in 10⁻⁴ NIS). -/
def monthlyEmployer (pol : Policy) (f : Facts) : Nat :=
  if eligible pol f then
    insured pol f * (pol.employerSavingsBp + pol.employerSeveranceBp)
  else
    0

/-- Decidable dominance condition: policy `b` weakly dominates policy `a` on
    cap, rates, and waiting periods (shorter or equal waiting periods). -/
def Covers (a b : Policy) : Prop :=
  a.salaryCap ≤ b.salaryCap ∧
  a.employeeBp ≤ b.employeeBp ∧
  a.employerSavingsBp ≤ b.employerSavingsBp ∧
  a.employerSeveranceBp ≤ b.employerSeveranceBp ∧
  b.waitExisting ≤ a.waitExisting ∧
  b.waitNew ≤ a.waitNew

instance (a b : Policy) : Decidable (Covers a b) := by
  unfold Covers
  infer_instance

/-- General non-decrease theorem: if `Covers a b`, then every employee receives
    at least as much total monthly pension deposit under `b` as under `a`. -/
theorem noLoss (a b : Policy) (h : Covers a b) (f : Facts) :
    monthlyTotal a f ≤ monthlyTotal b f := by
  rcases h with ⟨hCap, hEmp, hSav, hSev, hWE, hWN⟩
  unfold monthlyTotal eligible insured
  cases hEligA : (f.age ≥ minQualifyingAge f.isMale &&
      f.monthsEmployed ≥ (if f.hasExistingPension then a.waitExisting else a.waitNew)) with
  | false =>
    simp
  | true =>
    have hEligB : (f.age ≥ minQualifyingAge f.isMale &&
        f.monthsEmployed ≥ (if f.hasExistingPension then b.waitExisting else b.waitNew)) = true := by
      simp only [Bool.and_eq_true, decide_eq_true_eq] at hEligA ⊢
      constructor
      · exact hEligA.1
      · cases hEx : f.hasExistingPension <;> simp [hEx] at hEligA ⊢ <;> omega
    simp [hEligB]
    have hSal : min f.grossSalary a.salaryCap ≤ min f.grossSalary b.salaryCap := by omega
    have hRate : a.employeeBp + a.employerSavingsBp + a.employerSeveranceBp ≤
                 b.employeeBp + b.employerSavingsBp + b.employerSeveranceBp := by omega
    exact Nat.mul_le_mul hSal hRate

/-- General employer-contribution non-decrease theorem under `Covers a b`. -/
theorem noEmployerLoss (a b : Policy) (h : Covers a b) (f : Facts) :
    monthlyEmployer a f ≤ monthlyEmployer b f := by
  rcases h with ⟨hCap, _, hSav, hSev, hWE, hWN⟩
  unfold monthlyEmployer eligible insured
  cases hEligA : (f.age ≥ minQualifyingAge f.isMale &&
      f.monthsEmployed ≥ (if f.hasExistingPension then a.waitExisting else a.waitNew)) with
  | false =>
    simp
  | true =>
    have hEligB : (f.age ≥ minQualifyingAge f.isMale &&
        f.monthsEmployed ≥ (if f.hasExistingPension then b.waitExisting else b.waitNew)) = true := by
      simp only [Bool.and_eq_true, decide_eq_true_eq] at hEligA ⊢
      constructor
      · exact hEligA.1
      · cases hEx : f.hasExistingPension <;> simp [hEx] at hEligA ⊢ <;> omega
    simp [hEligB]
    have hSal : min f.grossSalary a.salaryCap ≤ min f.grossSalary b.salaryCap := by omega
    have hRate : a.employerSavingsBp + a.employerSeveranceBp ≤
                 b.employerSavingsBp + b.employerSeveranceBp := by omega
    exact Nat.mul_le_mul hSal hRate

-- === Baseline and Concrete Reform Scenarios (2026) ===

/-- Current statutory floor (2016 Extension Order, 2026 average wage = NIS 13,769). -/
def baseline2026 : Policy :=
  { name := "החוק הקיים (2026)"
    salaryCap := 13769
    employeeBp := 600
    employerSavingsBp := 650
    employerSeveranceBp := 600
    waitExisting := 3
    waitNew := 6 }

/-- Reform A: Raise mandatory insured salary cap to 1.5× average wage (NIS 20,654). -/
def reformCap150 : Policy :=
  { baseline2026 with
    name := "הצעה א׳: העלאת תקרת השכר ל-1.5× השכר הממוצע"
    salaryCap := 20654 }

/-- Reform B: Mandate full §14 severance (8.33% instead of 6.00%). -/
def reformFullSec14 : Policy :=
  { baseline2026 with
    name := "הצעה ב׳: השלמת פיצויים חובה ל-8.33% (סעיף 14)"
    employerSeveranceBp := 833 }

/-- Reform C: Day-1 mandatory pension (eliminate waiting periods). -/
def reformDayOne : Policy :=
  { baseline2026 with
    name := "הצעה ג׳: ביטול תקופת ההמתנה (הפקדה מהיום הראשון)"
    waitExisting := 0
    waitNew := 0 }

/-- Combined Reform: All three improvements together. -/
def reformCombined : Policy :=
  { name := "רפורמה משולבת (תקרה 1.5× + פיצויים 8.33% + יום 1)"
    salaryCap := 20654
    employeeBp := 600
    employerSavingsBp := 650
    employerSeveranceBp := 833
    waitExisting := 0
    waitNew := 0 }

end IlPension.PolicyImpact
