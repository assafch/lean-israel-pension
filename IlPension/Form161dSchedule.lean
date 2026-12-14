/-!
# IlPension.Form161dSchedule: §9א Exemption Ramp-Up (2025–2028) & Future-Tranche Reservation

Formalises the multi-year statutory ramp-up of the §9א qualified pension
exemption rate in Israel (57.0% → 57.5% → 62.5% → 67.0% by 2028) and the
value of reserving future statutory tranches on Form 161ד (טופס 161ד).

Arithmetic:
- Rates in basis points (`5700 = 57.0%`, `5750 = 57.5%`, `6250 = 62.5%`, `6700 = 67.0%`).
- Basket outputs in `10⁻⁴` NIS (`180 × rateBp × qualifyingPensionCap`).
  Divide by `10,000` for whole NIS.
-/

namespace IlPension.Form161dSchedule

/-- Statutory §9א maximum exemption rate in basis points by calendar year. -/
def exemptionRateBp (year : Nat) : Nat :=
  if year ≤ 2025 then 5700
  else if year = 2026 then 5750
  else if year = 2027 then 6250
  else 6700

/-- Full §9א exemption basket for a given year and monthly qualifying cap (in `10⁻⁴` NIS). -/
def basketForYear (qualifyingCap year : Nat) : Nat :=
  180 * exemptionRateBp year * qualifyingCap

/-- Value of future statutory exemption tranches unlocked between `startYear` and 2028
    (in `10⁻⁴` NIS). -/
def futureTrancheValue (qualifyingCap startYear : Nat) : Nat :=
  basketForYear qualifyingCap 2028 - basketForYear qualifyingCap startYear

/-- Allocation choice for future §9א tranches on Form 161ד. -/
inductive TrancheAllocation where
  /-- Reserve future increases to boost tax-free monthly pension. -/
  | monthlyPension
  /-- Reserve future increases for a tax-free lump-sum commutation (היוון). -/
  | lumpSumCommutation
  deriving DecidableEq, Repr

/-- Optimal reservation heuristic: if expected monthly pension exceeds the current
    monthly exempt cap, reserving for monthly pension avoids marginal income tax
    automatically; otherwise reserve for tax-free lump-sum commutation. -/
def recommendedAllocation (expectedMonthlyPension currentExemptCap : Nat) : TrancheAllocation :=
  if expectedMonthlyPension > currentExemptCap then .monthlyPension else .lumpSumCommutation

-- === Formal Theorems ===

/-- Statutory exemption rates increase strictly each year from 2025 through 2028. -/
theorem scheduleMonotone2025to2028 :
    exemptionRateBp 2025 < exemptionRateBp 2026 ∧
    exemptionRateBp 2026 < exemptionRateBp 2027 ∧
    exemptionRateBp 2027 < exemptionRateBp 2028 := by
  decide +kernel

/-- For any positive qualifying cap, retiring before 2028 leaves a strictly positive
    future exemption tranche to reserve on Form 161ד. -/
theorem futureTranchePositiveBefore2028 (cap year : Nat)
    (hCap : cap > 0) (hYear : year < 2028) :
    futureTrancheValue cap year > 0 := by
  unfold futureTrancheValue basketForYear
  have hRate : exemptionRateBp year < 6700 := by
    unfold exemptionRateBp
    split
    · omega
    · split
      · omega
      · split <;> omega
  have h2028 : exemptionRateBp 2028 = 6700 := by decide
  rw [h2028]
  have hMul : 180 * exemptionRateBp year < 180 * 6700 := by omega
  have hMulCap := Nat.mul_lt_mul_of_pos_right hMul hCap
  omega

/-- Exact 2028 full §9א basket at NIS 9,430 cap = NIS 1,137,258.00. -/
theorem basket2028Exact :
    basketForYear 9430 2028 = 11372580000 := by
  decide +kernel

/-- Exact future tranches from 2026 → 2028 at NIS 9,430 cap = +NIS 161,253.00. -/
theorem futureTrancheFrom2026Exact :
    futureTrancheValue 9430 2026 = 1612530000 := by
  decide +kernel

/-- Exact future tranches from 2025 → 2028 at NIS 9,430 cap = +NIS 169,740.00. -/
theorem futureTrancheFrom2025Exact :
    futureTrancheValue 9430 2025 = 1697400000 := by
  decide +kernel

end IlPension.Form161dSchedule
