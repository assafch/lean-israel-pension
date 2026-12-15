/-!
# IlPension.FireBridge: Two-Stage FIRE Bridge, Barista FIRE & Pension Insurance Overlap

Formalizes and verifies in Core Lean 4 (no Mathlib):
1. Two-stage FIRE model (Stage 1: liquid bridge until age 60; Stage 2: pension + NI from age 60+)
   and the 300x rule (4% SWR: every 1,000 ₪ monthly expense cut saves 300,000 ₪ in target capital).
2. Barista / Partial FIRE: active part-time income strictly lowers the required liquid bridge.
3. CMA Standard Bylaws (2018) §23 & §33 insurance overlap:
   - Disability pension (75% of insured salary; 133% in nursing = 100% cap)
   - 90-day waiting period emergency cushion (3 months salary)
   - Survivors pension equivalent capital (60% spouse life cover) reducing private life insurance need.
-/

namespace IlPension.FireBridge

/-- Standard 4% SWR FIRE target capital = 300 × monthly expenses. -/
def fireTarget300x (monthlyExpenses : Nat) : Nat :=
  monthlyExpenses * 300

/-- Conservative 3% SWR FIRE target capital = 400 × monthly expenses. -/
def fireTarget400x (monthlyExpenses : Nat) : Nat :=
  monthlyExpenses * 400

/-- Liquid bridge capital needed to cover `bridgeMonths` before age 60 given monthly expenses
    and optional part-time ("Barista FIRE") monthly income. -/
def bridgeCapitalNeeded (monthlyExpenses partTimeIncome bridgeMonths : Nat) : Nat :=
  (monthlyExpenses - partTimeIncome) * bridgeMonths

/-- Theorem 1: Every monthly expense cut of `cut` ₪ reduces the 4% FIRE target by `300 * cut` ₪. -/
theorem expenseCutSaves300xCapital (monthlyExpenses cut : Nat) (h : cut ≤ monthlyExpenses) :
    fireTarget300x (monthlyExpenses - cut) + cut * 300 = fireTarget300x monthlyExpenses := by
  unfold fireTarget300x
  have h1 : (monthlyExpenses - cut) * 300 + cut * 300 = ((monthlyExpenses - cut) + cut) * 300 :=
    (Nat.add_mul (monthlyExpenses - cut) cut 300).symm
  rw [h1, Nat.sub_add_cancel h]

/-- Theorem 2: Earning positive part-time income during the pre-60 bridge strictly reduces
    the required liquid bridge capital whenever `bridgeMonths > 0` and `monthlyExpenses > 0`. -/
theorem baristaIncomeReducesBridgeNeed (monthlyExpenses partTimeIncome bridgeMonths : Nat)
    (he : monthlyExpenses > 0) (hp : partTimeIncome > 0) (hm : bridgeMonths > 0) :
    bridgeCapitalNeeded monthlyExpenses partTimeIncome bridgeMonths <
      bridgeCapitalNeeded monthlyExpenses 0 bridgeMonths := by
  unfold bridgeCapitalNeeded
  have hsub : monthlyExpenses - partTimeIncome < monthlyExpenses - 0 := by omega
  exact Nat.mul_lt_mul_of_pos_right hsub hm

/-- CMA Standard Bylaws §23: monthly disability pension = 75% of insured salary. -/
def pensionDisabilityMonthly (insuredSalary : Nat) : Nat :=
  (insuredSalary * 75) / 100

/-- CMA Standard Bylaws §23: 90-day waiting period (0 ₪ payout) requires 3 months emergency fund. -/
def waitingPeriodCushion90d (monthlySalary : Nat) : Nat :=
  monthlySalary * 3

/-- CMA Standard Bylaws §33: equivalent lump-sum capital of 60% spouse life survivors pension
    (valued at 300 months = 25 years equivalent). -/
def survivorsEquivalentCapital (insuredSalary : Nat) : Nat :=
  (insuredSalary * 60 * 300) / 100

/-- Net private life insurance gap after subtracting pension survivors equivalent capital. -/
def netPrivateLifeGap (desiredTotalCover insuredSalary : Nat) : Nat :=
  desiredTotalCover - survivorsEquivalentCapital insuredSalary

/-- Theorem 3: Accounting for pension survivors coverage strictly reduces required private
    life insurance whenever `desiredTotalCover > 0` and `insuredSalary ≥ 100`. -/
theorem survivorsOffsetReducesPrivateLifeInsurance (desiredTotalCover insuredSalary : Nat)
    (hd : desiredTotalCover > 0) (hs : insuredSalary ≥ 100) :
    netPrivateLifeGap desiredTotalCover insuredSalary < desiredTotalCover := by
  unfold netPrivateLifeGap survivorsEquivalentCapital
  omega

/-- Theorem 4: Replacing a conservative 3% target (400×) with a 4% target (300×) saves 100×
    monthly expenses in capital. -/
theorem swr400Exceeds300By100x (monthlyExpenses : Nat) :
    fireTarget400x monthlyExpenses = fireTarget300x monthlyExpenses + monthlyExpenses * 100 := by
  unfold fireTarget400x fireTarget300x
  omega

/-- Theorem 5: Kernel-verified concrete benchmark:
    - Cutting 1,000 ₪/mo saves 300,000 ₪ in FIRE capital
    - 15,000 ₪ insured salary → 11,250 ₪/mo disability, 45,000 ₪ 90-day cushion,
      and 2,700,000 ₪ spouse survivors equivalent capital. -/
theorem fireAndInsurance2026Check :
    fireTarget300x 1000 = 300000 ∧
    pensionDisabilityMonthly 15000 = 11250 ∧
    waitingPeriodCushion90d 15000 = 45000 ∧
    survivorsEquivalentCapital 15000 = 2700000 := by
  decide +kernel

end IlPension.FireBridge
