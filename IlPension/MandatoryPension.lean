/-!
# IlPension.MandatoryPension: Extension Order for Comprehensive Pension Insurance

Formalises:
- צו הרחבה לביטוח פנסיוני מקיף במשק, התשס"ח-2008 (§3, §4, §6(ג)–(ו), §7)
- צו הרחבה בדבר הגדלת ההפרשות לביטוח פנסיוני במשק, התשע"ו-2016 (§2–§3)

Scope:
- Mandatory minimum monthly contributions (employee 6%, employer savings 6.5%,
  employer severance 6% — total 18.5%), plus optional full §14 severance (8.33%).
- Insured salary cap under §6(ג): minimum of gross salary and the statutory
  average wage in the economy (השכר הממוצע במשק), with an explicit `Reading`
  switch for employers who waive the cap.
- Waiting period and retroactive entitlement under §6(ה)–(ו):
  * Worker with an existing active pension: eligible after 3 months,
    retroactively from day 1 (or end of tax year, whichever is earlier).
  * Worker without an existing pension: eligible after 6 months, not retroactive.

Arithmetic:
- All rates are in basis points (10⁻⁴, so 6.5% = 650, 8.33% = 833).
- All monetary outputs are exact integers in 10⁻⁴ shekel (`shekels * bp`).
  Divide by 10,000 for whole shekels (or by 100 for agorot).
-/

namespace IlPension.MandatoryPension

/-- Statutory parameters for a given calendar year (in whole shekels). -/
structure Params where
  /-- השכר הממוצע במשק according to National Insurance Law §1 (whole NIS/month). -/
  averageWage : Nat
  deriving DecidableEq, Repr

/-- 2026 baseline parameter (NIS 13,769/month reference; configurable in simulator). -/
def params2026 : Params := ⟨13769⟩

/-- Contribution rates in basis points (100 bp = 1%). -/
structure Rates where
  /-- Employee savings rate (default 600 = 6.00%). -/
  employeeBp : Nat
  /-- Employer savings rate (default 650 = 6.50%). -/
  employerSavingsBp : Nat
  /-- Employer severance rate (default 600 = 6.00%, full §14 = 833 = 8.33%). -/
  employerSeveranceBp : Nat
  deriving DecidableEq, Repr

/-- Statutory minimum rates effective since 1 January 2017 (2016 Extension Order). -/
def mandatoryRates : Rates := ⟨600, 650, 600⟩

/-- Common market arrangement with full §14 severance (8.33% instead of 6%). -/
def fullSection14Rates : Rates := ⟨600, 650, 833⟩

/-- Facts about the employee and employment relationship. -/
structure Facts where
  /-- Monthly pensionable gross salary in whole NIS. -/
  grossSalary : Nat
  /-- Completed months of employment at current employer. -/
  monthsEmployed : Nat
  /-- Whether employee had an active pension arrangement when hired (§6(ה)). -/
  hasExistingPension : Bool
  /-- Employee age in years (statutory floor: 21 for men, 20 for women under §4). -/
  age : Nat
  /-- `true` for male (min age 21), `false` for female (min age 20). -/
  isMale : Bool
  deriving DecidableEq, Repr

/-- Explicit interpretive / contractual switches so nothing is decided silently. -/
structure Reading where
  /-- §6(ג): Cap insured salary at `averageWage` (true = statutory floor,
      false = employer waives cap and insures full gross salary). -/
  applyAverageWageCap : Bool
  /-- §7 / §14: Use full 8.33% severance instead of the 6% statutory minimum. -/
  useFullSection14 : Bool
  deriving DecidableEq, Repr

def Reading.statutoryFloor : Reading := ⟨true, false⟩
def Reading.fullSalaryAndSeverance : Reading := ⟨false, true⟩

/-- Minimum qualifying age under §4 of the 2008 Extension Order. -/
def minQualifyingAge (isMale : Bool) : Nat :=
  if isMale then 21 else 20

/-- Waiting period in months under §6(ה)–(ו). -/
def waitingPeriodMonths (hasExistingPension : Bool) : Nat :=
  if hasExistingPension then 3 else 6

/-- Whether contributions apply retroactively to day 1 upon completing the waiting period. -/
def isRetroactive (hasExistingPension : Bool) : Bool :=
  hasExistingPension

/-- Whether the employee is currently eligible for mandatory contributions. -/
def isEligible (f : Facts) : Bool :=
  f.age ≥ minQualifyingAge f.isMale &&
  f.monthsEmployed ≥ waitingPeriodMonths f.hasExistingPension

/-- Effective insured salary in whole NIS under §6(ג). -/
def insuredSalary (p : Params) (r : Reading) (grossSalary : Nat) : Nat :=
  if r.applyAverageWageCap then min grossSalary p.averageWage else grossSalary

/-- Active rate schedule under the chosen reading. -/
def activeRates (r : Reading) : Rates :=
  if r.useFullSection14 then fullSection14Rates else mandatoryRates

/-- Monthly employee contribution in 10⁻⁴ NIS. -/
def employeeMonthly (p : Params) (r : Reading) (f : Facts) : Nat :=
  if isEligible f then insuredSalary p r f.grossSalary * (activeRates r).employeeBp else 0

/-- Monthly employer savings contribution in 10⁻⁴ NIS. -/
def employerSavingsMonthly (p : Params) (r : Reading) (f : Facts) : Nat :=
  if isEligible f then insuredSalary p r f.grossSalary * (activeRates r).employerSavingsBp else 0

/-- Monthly employer severance contribution in 10⁻⁴ NIS. -/
def employerSeveranceMonthly (p : Params) (r : Reading) (f : Facts) : Nat :=
  if isEligible f then insuredSalary p r f.grossSalary * (activeRates r).employerSeveranceBp else 0

/-- Total monthly pension deposit (employee + employer savings + severance) in 10⁻⁴ NIS. -/
def totalMonthly (p : Params) (r : Reading) (f : Facts) : Nat :=
  employeeMonthly p r f + employerSavingsMonthly p r f + employerSeveranceMonthly p r f

/-- Total basis points for a rate schedule. -/
def Rates.totalBp (rt : Rates) : Nat :=
  rt.employeeBp + rt.employerSavingsBp + rt.employerSeveranceBp

-- === Formal Theorems ===

/-- Statutory minimum total rate is exactly 18.50% (1850 bp). -/
theorem mandatoryTotalIs1850Bp : mandatoryRates.totalBp = 1850 := by
  decide +kernel

/-- Full §14 total rate is exactly 20.83% (2083 bp). -/
theorem fullSection14TotalIs2083Bp : fullSection14Rates.totalBp = 2083 := by
  decide +kernel

/-- Under the statutory cap, insured salary never exceeds the average wage. -/
theorem insuredSalaryBoundedByCap (p : Params) (s : Nat) :
    insuredSalary p Reading.statutoryFloor s ≤ p.averageWage := by
  unfold insuredSalary Reading.statutoryFloor
  simp
  omega

/-- Above the average wage, insured salary under the statutory floor saturates at `averageWage`. -/
theorem insuredSalarySaturates (p : Params) (s : Nat) (h : s ≥ p.averageWage) :
    insuredSalary p Reading.statutoryFloor s = p.averageWage := by
  unfold insuredSalary Reading.statutoryFloor
  simp
  omega

/-- Insured salary is monotonically non-decreasing in gross salary under any reading. -/
theorem insuredSalaryMono (p : Params) (r : Reading) {s₁ s₂ : Nat} (h : s₁ ≤ s₂) :
    insuredSalary p r s₁ ≤ insuredSalary p r s₂ := by
  unfold insuredSalary
  cases r.applyAverageWageCap <;> simp <;> omega

/-- An employee with an existing pension always has a strictly shorter waiting period
    and retroactive coverage. -/
theorem existingPensionAdvantage :
    waitingPeriodMonths true < waitingPeriodMonths false ∧
    isRetroactive true = true ∧
    isRetroactive false = false := by
  decide +kernel

/-- Full §14 severance (8.33%) always yields at least as much total monthly deposit
    as the 6% statutory minimum, for every parameter set and employee. -/
theorem fullSection14DominatesFloor (p : Params) (cap : Bool) (f : Facts) :
    totalMonthly p ⟨cap, false⟩ f ≤ totalMonthly p ⟨cap, true⟩ f := by
  unfold totalMonthly employeeMonthly employerSavingsMonthly employerSeveranceMonthly activeRates
  unfold mandatoryRates fullSection14Rates
  cases isEligible f with
  | false => simp
  | true =>
    simp
    have h : insuredSalary p ⟨cap, false⟩ f.grossSalary =
             insuredSalary p ⟨cap, true⟩ f.grossSalary := by
      unfold insuredSalary; rfl
    rw [h]
    omega

/-- Waiving the average-wage cap never reduces the total monthly deposit. -/
theorem waivingCapNeverReduces (p : Params) (sec14 : Bool) (f : Facts) :
    totalMonthly p ⟨true, sec14⟩ f ≤ totalMonthly p ⟨false, sec14⟩ f := by
  unfold totalMonthly employeeMonthly employerSavingsMonthly employerSeveranceMonthly
  cases isEligible f with
  | false => simp
  | true =>
    simp
    have hSal : insuredSalary p ⟨true, sec14⟩ f.grossSalary ≤
                insuredSalary p ⟨false, sec14⟩ f.grossSalary := by
      unfold insuredSalary; simp; omega
    have hRt : activeRates ⟨true, sec14⟩ = activeRates ⟨false, sec14⟩ := by
      unfold activeRates; rfl
    rw [hRt]
    have h1 := Nat.mul_le_mul_right (activeRates ⟨false, sec14⟩).employeeBp hSal
    have h2 := Nat.mul_le_mul_right (activeRates ⟨false, sec14⟩).employerSavingsBp hSal
    have h3 := Nat.mul_le_mul_right (activeRates ⟨false, sec14⟩).employerSeveranceBp hSal
    omega

/-- Worked example: NIS 10,000/month eligible worker under statutory floor = NIS 1,850/month. -/
example :
    totalMonthly params2026 Reading.statutoryFloor ⟨10000, 12, true, 30, true⟩ = 18500000 := by
  decide +kernel

/-- Worked example: NIS 20,000/month eligible worker under statutory cap (13,769) = NIS 2,547.265/month. -/
example :
    totalMonthly params2026 Reading.statutoryFloor ⟨20000, 12, true, 30, true⟩ = 25472650 := by
  decide +kernel

end IlPension.MandatoryPension
