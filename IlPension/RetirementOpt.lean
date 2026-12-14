/-!
# IlPension.RetirementOpt: Pre-retirement tax shelters & pension optimization rules

Formalises the core Israeli pre-retirement optimization levers and statutory
constraints from פקודת מס הכנסה [נוסח חדש]:
1. **טופס 161ד — קיבוע זכויות (§9א):**
   - Exemption basket (`סל הפטור`) = `exemptPct × qualifyingPensionCap × 180`.
   - Severance clawback formula (`נוסחת הקיזוז`): every 1 NIS of exempt
     severance withdrawn within the 32 years preceding retirement reduces
     the §9א exemption basket by **1.35 NIS**.
2. **פריסת מס על פיצויים (§8(ג)):**
   - Spreading taxable severance across up to 6 post-retirement tax years
     saves `(currentRate - postRate) × taxableSeverance`.
3. **תיקון 190 (§9א, §125ג(ג)):**
   - Eligible at age ≥ 60 with minimal monthly pension ≥ `minimalPensionCap`.
   - Lump-sum withdrawal taxed at **15% nominal** vs standard **25% real**
     capital gains tax; annuity conversion (`קצבה מוכרת`) is **0% tax**.
4. **קופת גמל להשקעה (תיקון 21):**
   - Annual cap (`investmentProvidentCap`) compounded until age 60+;
     annuity conversion is **0% tax**.

Arithmetic:
- Rates are in basis points (`100 bp = 1%`) or exact percentages (`135 = 1.35×`).
- All monetary outputs are exact integers (no floating-point rounding drift).
-/

namespace IlPension.RetirementOpt

/-- Statutory 2026 baseline parameters for pre-retirement planning (whole NIS). -/
structure RetirementParams where
  /-- תקרת קצבה מזכה חודשית (§9א, monthly NIS). -/
  qualifyingPensionCap : Nat
  /-- אחוז הפטור המרבי (§9א, in percent: 57% in 2025–2026, rising toward 67%). -/
  exemptionPct : Nat
  /-- קצבה מזערית נדרשת לתיקון 190 (monthly NIS). -/
  minimalPensionThreshold : Nat
  /-- רובד ראשון נעול לקצבה בתיקון 190 (annual NIS). -/
  amendment190LockedTier : Nat
  /-- תקרת הפקדה שנתית לקופת גמל להשקעה (annual NIS). -/
  investmentProvidentAnnualCap : Nat
  /-- תקרת פיצויים פטורים ממס לשנת עבודה (§9(7א), NIS per year of service). -/
  exemptSeverancePerYear : Nat
  deriving DecidableEq, Repr

/-- 2026 reference parameters (configurable in the interactive optimizer). -/
def params2026 : RetirementParams :=
  { qualifyingPensionCap := 9430
    exemptionPct := 57
    minimalPensionThreshold := 5306
    amendment190LockedTier := 38412
    investmentProvidentAnnualCap := 81711
    exemptSeverancePerYear := 13750 }

-- === 1. Form 161ד (§9א) Exemption Basket & 1.35× Clawback ===

/-- Total §9א exemption basket in 10⁻² NIS (`180 × exemptionPct × qualifyingPensionCap`).
    Divide by 100 for whole NIS. -/
def fullExemptionBasketCents (p : RetirementParams) : Nat :=
  180 * p.exemptionPct * p.qualifyingPensionCap

/-- §9א clawback cost in 10⁻² NIS for withdrawing `exemptSeverance` (whole NIS)
    of tax-exempt severance within 32 years of retirement: `1.35 × exemptSeverance`. -/
def clawbackCostCents (exemptSeverance : Nat) : Nat :=
  135 * exemptSeverance

/-- Remaining §9א exemption basket in 10⁻² NIS after severance clawback. -/
def remainingBasketCents (p : RetirementParams) (exemptSeverance : Nat) : Nat :=
  fullExemptionBasketCents p - clawbackCostCents exemptSeverance

/-- Theorem: Withdrawing exempt severance costs 1.35× its nominal value in §9א basket. -/
theorem severanceClawbackExceedsNominal (s : Nat) (h : s > 0) :
    100 * s < clawbackCostCents s := by
  unfold clawbackCostCents
  omega

/-- Theorem: Choosing `רצף קצבה` (0 exempt severance withdrawn) preserves 100% of the basket. -/
theorem continuumPreservesFullBasket (p : RetirementParams) :
    remainingBasketCents p 0 = fullExemptionBasketCents p := by
  unfold remainingBasketCents clawbackCostCents
  simp

/-- Theorem: Withdrawing more exempt severance monotonically shrinks the remaining §9א basket. -/
theorem moreSeveranceShrinksBasket (p : RetirementParams) {s₁ s₂ : Nat} (h : s₁ ≤ s₂) :
    remainingBasketCents p s₂ ≤ remainingBasketCents p s₁ := by
  unfold remainingBasketCents clawbackCostCents
  omega

-- === 2. Tax Spreading on Severance (§8(ג)) ===

/-- Tax on taxable severance without spreading, in 10⁻⁴ NIS (`taxable × currentRateBp`). -/
def taxWithoutSpreading (taxableSeverance currentRateBp : Nat) : Nat :=
  taxableSeverance * currentRateBp

/-- Tax on taxable severance with §8(ג) spreading to post-retirement rate, in 10⁻⁴ NIS. -/
def taxWithSpreading (taxableSeverance postRateBp : Nat) : Nat :=
  taxableSeverance * postRateBp

/-- Tax saved by §8(ג) spreading in 10⁻⁴ NIS. -/
def spreadingSavings (taxableSeverance currentRateBp postRateBp : Nat) : Nat :=
  taxWithoutSpreading taxableSeverance currentRateBp -
  taxWithSpreading taxableSeverance postRateBp

/-- Theorem: §8(ג) spreading yields strictly positive tax savings whenever
    post-retirement marginal rate is lower than current marginal rate. -/
theorem spreadingSavesWhenPostRateLower (taxable curRate postRate : Nat)
    (hTax : taxable > 0) (hRate : postRate < curRate) :
    spreadingSavings taxable curRate postRate > 0 := by
  unfold spreadingSavings taxWithoutSpreading taxWithSpreading
  have hMul : taxable * postRate < taxable * curRate :=
    Nat.mul_lt_mul_of_pos_left hRate hTax
  omega

-- === 3. Amendment 190 (§9א + §125ג(ג)) ===

/-- Whether a retiree satisfies the statutory conditions for Amendment 190 lump-sum withdrawal. -/
def eligibleAmendment190 (p : RetirementParams) (age expectedMonthlyPension : Nat) : Bool :=
  age ≥ 60 && expectedMonthlyPension ≥ p.minimalPensionThreshold

/-- Amendment 190 lump-sum tax on nominal profit (15%), in 10⁻² NIS. -/
def amendment190TaxCents (nominalGain : Nat) : Nat :=
  15 * nominalGain

/-- Standard capital gains tax on real profit (25%), in 10⁻² NIS. -/
def standardRealTaxCents (realGain : Nat) : Nat :=
  25 * realGain

/-- Theorem (Break-even rule): Amendment 190's 15% nominal tax is strictly cheaper
    than standard 25% real tax whenever inflation consumes less than 40% of the
    nominal gain (`3 × nominalGain < 5 × realGain`). -/
theorem amendment190BeatsRealTaxWhenLowInflation (nominalGain realGain : Nat)
    (h : 3 * nominalGain < 5 * realGain) :
    amendment190TaxCents nominalGain < standardRealTaxCents realGain := by
  unfold amendment190TaxCents standardRealTaxCents
  omega

/-- Theorem: Converting Amendment 190 funds to a recognized annuity (`קצבה מוכרת`)
    pays 0 tax, strictly beating any positive lump-sum tax. -/
theorem recognizedAnnuityZeroTax (nominalGain : Nat) (h : nominalGain > 0) :
    0 < amendment190TaxCents nominalGain := by
  unfold amendment190TaxCents
  omega

-- === 4. Worked Kernel-Checked Examples ===

/-- 2026 full §9א exemption basket = NIS 967,518.00 (`96,751,800` cents). -/
theorem basket2026Exact :
    fullExemptionBasketCents params2026 = 96751800 := by
  decide +kernel

/-- Withdrawing NIS 200,000 exempt severance burns NIS 270,000 of the §9א basket,
    leaving NIS 697,518.00 (`69,751,800` cents). -/
theorem clawback200kExample :
    remainingBasketCents params2026 200000 = 69751800 := by
  decide +kernel

/-- Amendment 190 example: NIS 100,000 nominal gain with 20% inflation share
    (NIS 80,000 real gain) → 15% nominal = NIS 15,000 vs 25% real = NIS 20,000 (saves NIS 5,000). -/
theorem amendment190Example :
    standardRealTaxCents 80000 - amendment190TaxCents 100000 = 500000 := by
  decide +kernel

end IlPension.RetirementOpt
