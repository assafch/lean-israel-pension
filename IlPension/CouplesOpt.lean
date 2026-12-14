import IlPension.RetirementOpt

/-!
# IlPension.CouplesOpt: Married couples pension & tax-shelter splitting rules

Formalises household-level pension tax optimization for married couples in Israel:
1. **Individual Statutory Ceilings:** Both the §9א Form 161ד exemption basket
   and the §21 Investment Provident Fund annual deposit cap (NIS 81,711) apply
   *per spouse*, effectively doubling household tax-shelter capacity.
2. **Marginal-Rate Arbitrage:** Routing additional taxable income/annuity to
   the lower-tax-bracket spouse strictly reduces household tax.
3. **Early Amendment 190 Unlock:** A household can use Amendment 190 as soon
   as *either* spouse satisfies age ≥ 60 and minimal monthly pension ≥ threshold.
-/

namespace IlPension.CouplesOpt

open IlPension.RetirementOpt

/-- Facts for one spouse relevant to household tax-shelter splitting. -/
structure SpouseFacts where
  age : Nat
  expectedMonthlyPension : Nat
  /-- Expected post-retirement marginal tax rate in basis points (e.g., 2000 = 20%). -/
  postTaxBp : Nat
  /-- Exempt severance withdrawn within 32 years (whole NIS). -/
  exemptSeverance : Nat
  deriving DecidableEq, Repr

/-- Combined §9א Form 161ד exemption basket for a married couple in 10⁻² NIS. -/
def coupleExemptionBasketCents (p : RetirementParams) : Nat :=
  2 * fullExemptionBasketCents p

/-- Remaining combined §9א basket after each spouse's individual 1.35× severance clawback. -/
def coupleRemainingBasketCents (p : RetirementParams) (a b : SpouseFacts) : Nat :=
  remainingBasketCents p a.exemptSeverance + remainingBasketCents p b.exemptSeverance

/-- Combined Investment Provident Fund (קופת גמל להשקעה) deposit cap over `years` for a couple. -/
def coupleInvestmentProvidentCap (p : RetirementParams) (years : Nat) : Nat :=
  2 * p.investmentProvidentAnnualCap * years

/-- Whether at least one spouse qualifies for Amendment 190 lump-sum withdrawal. -/
def coupleEligibleAmendment190 (p : RetirementParams) (a b : SpouseFacts) : Bool :=
  eligibleAmendment190 p a.age a.expectedMonthlyPension ||
  eligibleAmendment190 p b.age b.expectedMonthlyPension

/-- Tax paid on `amount` (whole NIS) at a given rate in basis points (output in 10⁻⁴ NIS). -/
def taxAtRate (amount rateBp : Nat) : Nat :=
  amount * rateBp

/-- Tax saved by routing `amount` from spouse `a` to lower-bracket spouse `b` (in 10⁻⁴ NIS). -/
def spouseSplitTaxSavings (amount rateA rateB : Nat) : Nat :=
  taxAtRate amount rateA - taxAtRate amount rateB

-- === Formal Theorems ===

/-- A married couple's §9א Form 161ד exemption basket is exactly twice an individual's. -/
theorem coupleDoubles161dBasket (p : RetirementParams) :
    coupleExemptionBasketCents p = fullExemptionBasketCents p + fullExemptionBasketCents p := by
  unfold coupleExemptionBasketCents
  omega

/-- For any positive annual cap and horizon, a couple's Investment Provident Fund cap
    strictly exceeds a single individual's cap. -/
theorem coupleDoublesGmlCap (p : RetirementParams) (years : Nat)
    (hCap : p.investmentProvidentAnnualCap > 0) (hY : years > 0) :
    p.investmentProvidentAnnualCap * years < coupleInvestmentProvidentCap p years := by
  unfold coupleInvestmentProvidentCap
  have hPos : p.investmentProvidentAnnualCap * years > 0 := Nat.mul_pos hCap hY
  have hAssoc : 2 * p.investmentProvidentAnnualCap * years =
                2 * (p.investmentProvidentAnnualCap * years) := by
    rw [Nat.mul_assoc]
  omega

/-- Routing positive taxable income to a spouse with a strictly lower marginal tax rate
    always produces strictly positive household tax savings. -/
theorem splittingToLowerTaxSpouseSaves (amount rateA rateB : Nat)
    (hAmt : amount > 0) (hRate : rateB < rateA) :
    spouseSplitTaxSavings amount rateA rateB > 0 := by
  unfold spouseSplitTaxSavings taxAtRate
  have hMul : amount * rateB < amount * rateA :=
    Nat.mul_lt_mul_of_pos_left hRate hAmt
  omega

/-- If either spouse qualifies for Amendment 190, the couple qualifies via that spouse. -/
theorem coupleUnlocksAmendment190ViaSpouseB (p : RetirementParams) (a b : SpouseFacts)
    (hB : eligibleAmendment190 p b.age b.expectedMonthlyPension = true) :
    coupleEligibleAmendment190 p a b = true := by
  unfold coupleEligibleAmendment190
  simp [hB]

-- === Worked 2026 Kernel-Checked Examples ===

/-- 2026 combined couple §9א exemption basket = NIS 1,935,036.00 (`193,503,600` cents). -/
theorem coupleBasket2026Exact :
    coupleExemptionBasketCents params2026 = 193503600 := by
  decide +kernel

/-- 2026 combined annual Investment Provident Fund cap for a couple = NIS 163,422/year. -/
theorem coupleAnnualGml2026Exact :
    coupleInvestmentProvidentCap params2026 1 = 163422 := by
  decide +kernel

end IlPension.CouplesOpt
