/-!
# IlPension.EdgeReleases: Edge-case pension withdrawal & release rules in Israeli law

Formalises 10 specialized Israeli pension release rules and edge-case products:
1. Pre-2008 lump-sum funds (תיקון 3 — 0% tax at age ≥ 60, zero 161ד clawback).
2. Recognized annuity / exempt payments (קצבה מוכרת — §9א + §3(ה3), avoiding double tax).
3. Guaranteed conversion factor managers insurance break-even (מקדם מובטח vs דמי ניהול).
4. Old pension fund 35-year / 70% accrual cap (קרן פנסיה ותיקה — תקנון אחיד).
5. Small & inactive funds exemption (תקנה 38א — ≤ NIS 108,000 or ≤ NIS 8,000 inactive).
6. Medical disability §9(5) + Form 161ד synergy (100% basket → tax-free commutation).
7. Hardship early withdrawal exemption (תקנה 34 — avoids 35% penalty).
8. Pension payout track selection (תקופת הבטחה + שיעור שאירים).
9. Backward vs. forward severance tax spreading (§8(ג)).
10. National Insurance §245(ב) income test (pension exempt) + §249 deferral (up to +25%).
-/

namespace IlPension.EdgeReleases

-- === 1. Pre-2008 Lump-Sum Funds (תיקון 3) ===

/-- Tax on withdrawing pre-2008 lump-sum provident funds at `age` (in `10⁻²` NIS).
    0% at age ≥ 60; 35% early-withdrawal penalty below age 60. -/
def pre2008TaxCents (amount age : Nat) : Nat :=
  if age ≥ 60 then 0 else 35 * amount

/-- §9א Form 161ד clawback caused by withdrawing pre-2008 lump-sum funds is always 0. -/
def pre2008Clawback (_amount : Nat) : Nat := 0

theorem pre2008ExemptAt60 (amount age : Nat) (hAge : age ≥ 60) :
    pre2008TaxCents amount age = 0 ∧ pre2008Clawback amount = 0 := by
  unfold pre2008TaxCents pre2008Clawback
  simp [hAge]

-- === 2. Recognized Annuity / Exempt Payments (קצבה מוכרת) ===

/-- Monthly tax saved (in `10⁻⁴` NIS) by filing "הודעה על תשלומים פטורים"
    on `monthlyRecognized` annuity instead of paying `postTaxBp`. -/
def recognizedAnnuityTaxSaved (monthlyRecognized postTaxBp : Nat) : Nat :=
  monthlyRecognized * postTaxBp

theorem filingExemptPaymentsSavesTax (m rateBp : Nat) (hM : m > 0) (hR : rateBp > 0) :
    recognizedAnnuityTaxSaved m rateBp > 0 := by
  unfold recognizedAnnuityTaxSaved
  exact Nat.mul_pos hM hR

-- === 3. Guaranteed Conversion Factor Break-Even (ביטוח מנהלים ותיק) ===

/-- Monthly gross pension (whole NIS) from balance `bal` divided by conversion `factor`. -/
def monthlyFromFactor (bal factor : Nat) : Nat :=
  bal / factor

theorem lowerFactorGivesHigherPension (bal fOld fNew : Nat)
    (hOldPos : fOld > 0) (hLe : fOld ≤ fNew) :
    monthlyFromFactor bal fNew ≤ monthlyFromFactor bal fOld := by
  unfold monthlyFromFactor
  exact Nat.div_le_div_left hLe hOldPos

/-- Kernel check: NIS 1,000,000 at guaranteed factor 155 gives NIS 6,451/mo vs 5,000/mo at 200. -/
theorem guaranteedFactorExample :
    monthlyFromFactor 1000000 155 = 6451 ∧ monthlyFromFactor 1000000 200 = 5000 := by
  decide +kernel

-- === 4. Old Pension Fund 35-Year / 70% Cap (קרן פנסיה ותיקה) ===

/-- Accrual percentage in an old defined-benefit pension fund (2% per year, capped at 70%). -/
def oldFundAccrualPct (serviceYears : Nat) : Nat :=
  min (2 * serviceYears) 70

/-- Excess service years beyond the 35-year (70%) statutory cap. -/
def oldFundExcessYears (serviceYears : Nat) : Nat :=
  serviceYears - 35

theorem oldFundCappedAt70Pct (y : Nat) : oldFundAccrualPct y ≤ 70 := by
  unfold oldFundAccrualPct
  omega

-- === 5. Small & Inactive Funds (תקנה 38א) ===

/-- Small-balance full-exemption check (Reg. 38א, age ≥ 60, total balance ≤ NIS 108,000). -/
def eligibleReg38aSmallTotal (totalSavings age : Nat) : Bool :=
  age ≥ 60 && totalSavings > 0 && totalSavings ≤ 108000

/-- Inactive small-account exemption check (≤ NIS 8,000). -/
def eligibleInactiveSmall (accountBal : Nat) : Bool :=
  accountBal > 0 && accountBal ≤ 8000

-- === 6. Medical Disability §9(5) + Form 161ד Synergy ===

/-- When a retiree qualifies for §9(5) disability exemption (up to ~NIS 445,000/yr),
    100% of the Form 161ד basket can be redirected to tax-free lump-sum commutation. -/
def commutationAvailableWithSec9_5 (hasSec9_5 : Bool) (basket : Nat) : Nat :=
  if hasSec9_5 then basket else 0

theorem sec9_5UnlocksFullCommutation (basket : Nat) :
    commutationAvailableWithSec9_5 true basket = basket := by
  rfl

-- === 7. Hardship Withdrawal Exemption (תקנה 34) ===

/-- Penalty saved (35% early-withdrawal tax avoided, in `10⁻²` NIS) under Reg. 34. -/
def reg34PenaltySavedCents (amount : Nat) : Nat :=
  35 * amount

theorem reg34Saves35PctPenalty (amount : Nat) (h : amount > 0) :
    reg34PenaltySavedCents amount > 0 := by
  unfold reg34PenaltySavedCents
  omega

-- === 8. Pension Payout Track Selection (תקופת הבטחה ושאירים) ===

/-- Monthly payout (in `10⁻⁴` NIS) for base pension `baseMonthly` under track factor `trackBp`.
    Examples: 100% spouse + 240mo guarantee ≈ 8800 bp; 60% spouse + 60mo ≈ 9600 bp;
    single / 0% spouse + 0mo guarantee ≈ 10800 bp. -/
def payoutUnderTrack (baseMonthly trackBp : Nat) : Nat :=
  baseMonthly * trackBp

theorem higherTrackFactorIncreasesPayout (base f₁ f₂ : Nat) (h : f₁ ≤ f₂) :
    payoutUnderTrack base f₁ ≤ payoutUnderTrack base f₂ := by
  unfold payoutUnderTrack
  exact Nat.mul_le_mul_left base h

-- === 9. Backward vs. Forward Severance Tax Spreading (§8(ג)) ===

/-- Optimal effective tax rate among no-spread (`cur`), forward (`fwd`), and backward (`bwd`). -/
def bestSpreadRateBp (cur fwd bwd : Nat) : Nat :=
  min cur (min fwd bwd)

theorem bestSpreadNeverWorse (cur fwd bwd : Nat) :
    bestSpreadRateBp cur fwd bwd ≤ cur ∧
    bestSpreadRateBp cur fwd bwd ≤ fwd ∧
    bestSpreadRateBp cur fwd bwd ≤ bwd := by
  unfold bestSpreadRateBp
  omega

-- === 10. National Insurance §249 Deferral Bonus ===

/-- Deferral bonus percentage on National Insurance old-age pension (5%/year, max 25%). -/
def niDeferralBonusPct (deferYears : Nat) : Nat :=
  min (5 * deferYears) 25

theorem niDeferralCappedAt25Pct (y : Nat) : niDeferralBonusPct y ≤ 25 := by
  unfold niDeferralBonusPct
  omega

end IlPension.EdgeReleases
