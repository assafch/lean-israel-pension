/-!
# IlPension.AssetLocation: Whole-Portfolio Tax-Efficient Asset Location in Israel

Formalizes and verifies in Core Lean 4 (no Mathlib) the Israeli "One Portfolio"
(תיק השקעות אחד) Asset Location theorem:
- In Israel, equities in a taxable account face 25% real capital gains tax (§91),
  while nominal shekel bonds face 15% nominal tax (§125ג).
- Placing higher-return equities inside tax-exempt wrappers (Keren Hishtalmut §9(16a),
  pension / provident funds) and lower-return bonds inside the taxable account
  strictly dominates the inverted placement whenever `5 * rEq > 3 * rBond`
  (and in particular for every `rEq ≥ rBond > 0`).
-/

namespace IlPension.AssetLocation

/-- Scaled single-year net gain (×10000 to remain exact in `Nat`) when placing
    equities (return `rEqBps`) in the tax-exempt wrapper (0% tax) and bonds
    (return `rBondBps`) in the taxable wrapper (15% tax → 85% kept). -/
def netGainOptimalScaled (amount rEqBps rBondBps : Nat) : Nat :=
  100 * amount * rEqBps + 85 * amount * rBondBps

/-- Scaled single-year net gain (×10000) under the inverted ("Batya error") placement:
    bonds in the tax-exempt wrapper (0% tax) and equities in the taxable wrapper
    (25% tax → 75% kept). -/
def netGainInvertedScaled (amount rEqBps rBondBps : Nat) : Nat :=
  75 * amount * rEqBps + 100 * amount * rBondBps

/-- Theorem 1: Universal Israeli Asset Location Dominance.
    For any positive sleeve `amount > 0` and any returns satisfying `5 * rEqBps > 3 * rBondBps`,
    placing equities in the exempt wrapper and bonds in the taxable wrapper strictly beats
    the inverted placement. -/
theorem equityInExemptDominates (amount rEqBps rBondBps : Nat)
    (ha : amount > 0) (hr : 5 * rEqBps > 3 * rBondBps) :
    netGainOptimalScaled amount rEqBps rBondBps >
      netGainInvertedScaled amount rEqBps rBondBps := by
  unfold netGainOptimalScaled netGainInvertedScaled
  have hdiff : 25 * rEqBps > 15 * rBondBps := by omega
  have hmul : amount * (25 * rEqBps) > amount * (15 * rBondBps) :=
    Nat.mul_lt_mul_of_pos_left hdiff ha
  have h1 : 100 * amount * rEqBps = 75 * amount * rEqBps + amount * (25 * rEqBps) := by
    calc 100 * amount * rEqBps
        = (75 + 25) * (amount * rEqBps) := by rw [Nat.mul_assoc]
      _ = 75 * (amount * rEqBps) + 25 * (amount * rEqBps) := Nat.add_mul 75 25 (amount * rEqBps)
      _ = 75 * amount * rEqBps + amount * (25 * rEqBps) := by
          rw [Nat.mul_assoc, Nat.mul_left_comm 25 amount rEqBps]
  have h2 : 100 * amount * rBondBps = 85 * amount * rBondBps + amount * (15 * rBondBps) := by
    calc 100 * amount * rBondBps
        = (85 + 15) * (amount * rBondBps) := by rw [Nat.mul_assoc]
      _ = 85 * (amount * rBondBps) + 15 * (amount * rBondBps) := Nat.add_mul 85 15 (amount * rBondBps)
      _ = 85 * amount * rBondBps + amount * (15 * rBondBps) := by
          rw [Nat.mul_assoc, Nat.mul_left_comm 15 amount rBondBps]
  omega

/-- Theorem 2: Corollary — whenever equities yield at least as much as bonds (`rEqBps ≥ rBondBps > 0`),
    equities in the exempt wrapper strictly dominate. -/
theorem equityInExemptWhenEqBeatsBond (amount rEqBps rBondBps : Nat)
    (ha : amount > 0) (hb : rBondBps > 0) (hge : rEqBps ≥ rBondBps) :
    netGainOptimalScaled amount rEqBps rBondBps >
      netGainInvertedScaled amount rEqBps rBondBps :=
  equityInExemptDominates amount rEqBps rBondBps ha (by omega)

/-- Single-year tax saved in whole NIS from optimal Israeli Asset Location on `amount` per sleeve. -/
def annualTaxSavedNis (amount rEqBps rBondBps : Nat) : Nat :=
  (amount * (25 * rEqBps - 15 * rBondBps)) / 1000000

/-- Theorem 3: Kernel verification of HaSolidit's 300,000 ₪ 50/50 portfolio example
    (150,000 ₪ equities at 7% + 150,000 ₪ bonds at 2%): optimal Asset Location saves
    2,175 ₪ in year 1 alone (before 20-year compounding). -/
theorem haSolidit300kExample :
    annualTaxSavedNis 150000 700 200 = 2175 := by
  decide +kernel

end IlPension.AssetLocation
