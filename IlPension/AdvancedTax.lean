/-!
# IlPension.AdvancedTax: Switch Break-Even, Exit Tax §100a, §125d, Bracket Creep & Crash Stress Test

Formalizes and verifies in Core Lean 4 (no Mathlib):
1. Switch Break-Even: when selling an expensive fund (paying 25% real capital gains tax)
   strictly beats holding it over `years` given annual fee savings.
2. Exit Tax §100a: deemed disposition capital gains tax on tax-residency severance.
3. Section 125d senior exemption (born ≤ 1948): annual tax savings up to statutory cap.
4. Frozen Cap Real Erosion (Bracket Creep): cumulative inflation strictly erodes frozen caps.
5. 50% Equity Crash Stress Test: exact portfolio drawdown formula for `eqPct` equity share.
-/

namespace IlPension.AdvancedTax

/-- Capital gains tax paid today when switching an expensive taxable fund (25% of real gain). -/
def switchTaxCost (realGain : Nat) : Nat :=
  (realGain * 25) / 100

/-- Annual fee saved in NIS by switching `balance` to a fund cheaper by `feeDiffBps` bps. -/
def switchAnnualFeeSaved (balance feeDiffBps : Nat) : Nat :=
  (balance * feeDiffBps) / 10000

/-- Theorem 1: Switching strictly beats holding whenever cumulative fee savings exceed
    the upfront 25% capital gains tax cost. -/
theorem switchBeatsHoldWhenHorizonLongEnough (balance feeDiffBps realGain years : Nat)
    (h : switchAnnualFeeSaved balance feeDiffBps * years > switchTaxCost realGain) :
    switchAnnualFeeSaved balance feeDiffBps * years - switchTaxCost realGain > 0 := by
  omega

/-- Theorem 2: Kernel verification of a concrete Switch Break-Even example:
    300,000 ₪ balance with 60,000 ₪ real gain (15,000 ₪ tax) saving 0.70% (70 bps = 2,100 ₪/yr)
    breaks even in 8 years (16,800 ₪ > 15,000 ₪). -/
theorem switchBreakEvenExample :
    switchTaxCost 60000 = 15000 ∧
    switchAnnualFeeSaved 300000 70 = 2100 ∧
    switchAnnualFeeSaved 300000 70 * 8 > switchTaxCost 60000 := by
  decide +kernel

/-- Section 100a Exit Tax (deemed sale at 25% real capital gains rate, before surtax). -/
def exitTax100a (realGain : Nat) : Nat :=
  (realGain * 25) / 100

/-- Theorem 3: Standard §100a exit tax never exceeds 25% of the accumulated real gain. -/
theorem exitTaxBoundedByQuarterOfGain (realGain : Nat) :
    exitTax100a realGain ≤ realGain / 4 := by
  unfold exitTax100a
  omega

/-- Section 125d senior exemption (born ≤ 1948): annual tax saved at 25% on gains up to `cap125d`. -/
def sec125dAnnualTaxSaved (realGain cap125d : Nat) : Nat :=
  (min realGain cap125d * 25) / 100

/-- Theorem 4: For any eligible senior with at least 4 ₪ gain and cap ≥ 4 ₪, §125d saves positive tax. -/
theorem sec125dSavesPositiveTax (realGain cap125d : Nat) (hg : realGain ≥ 4) (hc : cap125d ≥ 4) :
    sec125dAnnualTaxSaved realGain cap125d > 0 := by
  unfold sec125dAnnualTaxSaved
  simp only [Nat.min_def]
  split <;> omega

/-- Real purchasing power of a frozen statutory cap after cumulative inflation `cpiIndexPct`
    (where `cpiIndexPct = 100` means 0% inflation, `149` means 49% cumulative inflation). -/
def frozenCapRealValue (nominalCap cpiIndexPct : Nat) : Nat :=
  if cpiIndexPct = 0 then 0 else (nominalCap * 100) / cpiIndexPct

/-- Theorem 5: Whenever cumulative inflation is positive (`cpiIndexPct > 100`) and `nominalCap > 0`,
    a frozen statutory cap strictly loses real purchasing power. -/
theorem frozenCapLosesRealValue (nominalCap cpiIndexPct : Nat)
    (hc : nominalCap > 0) (hi : cpiIndexPct > 100) :
    frozenCapRealValue nominalCap cpiIndexPct < nominalCap := by
  unfold frozenCapRealValue
  have hne : cpiIndexPct ≠ 0 := by omega
  simp only [hne, ↓reduceIte]
  rw [Nat.div_lt_iff_lt_mul (by omega)]
  have h1 : nominalCap * 100 < nominalCap * cpiIndexPct :=
    Nat.mul_lt_mul_of_pos_left hi hc
  exact h1

/-- 50% equity market crash drawdown in NIS for a portfolio with `eqPct`% equity allocation. -/
def crash50DrawdownNis (portfolio eqPct : Nat) : Nat :=
  (portfolio * eqPct) / 200

/-- Kernel check: 18,854 ₪ frozen Hishtalmut cap under 49% inflation (cpi=149) drops to 12,653 ₪ real;
    a 1,000,000 ₪ portfolio at 54% equities drops 270,000 ₪ in a 50% equity crash. -/
theorem bracketCreepAndCrash2026Check :
    frozenCapRealValue 18854 149 = 12653 ∧
    crash50DrawdownNis 1000000 54 = 270000 := by
  decide +kernel

end IlPension.AdvancedTax
