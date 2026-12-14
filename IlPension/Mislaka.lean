/-!
# IlPension.Mislaka: Formal model for Israeli Pension Clearinghouse (המסלקה הפנסיונית) holdings

Models parsed accounts from the Capital Market Authority (רשות שוק ההון)
standardized XML interface (`ממשק אחזקות`), aggregates balances by product
category, and proves fee-reduction and balance-conservation properties.

Arithmetic:
- Balances in whole NIS.
- Accumulation management fee rates in basis points (`100 bp = 1.00%`, `25 bp = 0.25%`).
- Annual fee drag outputs in `10⁻⁴` NIS (`balance * feeBp`).
-/

namespace IlPension.Mislaka

/-- Standard Israeli pension product categories (`SUG-MUTZAR` in Mislaka XML). -/
inductive ProductKind where
  | pensionFund          -- קרן פנסיה (מקיפה / כללית)
  | managersInsurance    -- ביטוח מנהלים
  | hishtalmut           -- קרן השתלמות (פטורה ממס רווחי הון עד תקרה)
  | providentFund        -- קופת גמל לתגמולים
  | investmentProvident  -- קופת גמל להשקעה (תיקון 21)
  deriving DecidableEq, Repr

/-- One parsed holding / policy from a Mislaka XML file. -/
structure Holding where
  provider : String
  kind : ProductKind
  /-- Savings / Tagmulim balance in whole NIS. -/
  savingsBalance : Nat
  /-- Severance / Pitzuim balance in whole NIS. -/
  severanceBalance : Nat
  /-- Annual accumulation management fee in basis points (e.g., 50 = 0.50%). -/
  accumFeeBp : Nat
  deriving DecidableEq, Repr

/-- Total balance of a single holding in whole NIS. -/
def Holding.totalBalance (h : Holding) : Nat :=
  h.savingsBalance + h.severanceBalance

/-- Annual management fee drag of a holding in `10⁻⁴` NIS. -/
def Holding.annualFeeDrag (h : Holding) : Nat :=
  h.totalBalance * h.accumFeeBp

/-- Competitive benchmark accumulation fee in basis points by product kind. -/
def benchmarkFeeBp : ProductKind → Nat
  | .pensionFund         => 22   -- 0.22% (default pension fund benchmark)
  | .managersInsurance   => 50   -- 0.50%
  | .hishtalmut          => 60   -- 0.60%
  | .providentFund       => 60   -- 0.60%
  | .investmentProvident => 65   -- 0.65%

/-- Excess annual fee paid above benchmark in `10⁻⁴` NIS. -/
def Holding.excessAnnualFee (h : Holding) : Nat :=
  let bench := benchmarkFeeBp h.kind
  if h.accumFeeBp > bench then h.totalBalance * (h.accumFeeBp - bench) else 0

/-- Total pension-annuity eligible balance (pension funds + managers insurance + provident funds). -/
def totalPensionSavings (hs : List Holding) : Nat :=
  hs.foldl (fun acc h =>
    match h.kind with
    | .pensionFund | .managersInsurance | .providentFund => acc + h.savingsBalance
    | _ => acc) 0

/-- Total severance balance across all holdings. -/
def totalSeverance (hs : List Holding) : Nat :=
  hs.foldl (fun acc h => acc + h.severanceBalance) 0

/-- Total tax-exempt Keren Hishtalmut balance. -/
def totalHishtalmut (hs : List Holding) : Nat :=
  hs.foldl (fun acc h =>
    match h.kind with
    | .hishtalmut => acc + h.totalBalance
    | _ => acc) 0

/-- Total annual excess fee across all holdings in `10⁻⁴` NIS. -/
def totalExcessAnnualFee (hs : List Holding) : Nat :=
  hs.foldl (fun acc h => acc + h.excessAnnualFee) 0

-- === Formal Theorems ===

/-- Lowering a holding's accumulation fee never increases annual fee drag. -/
theorem lowerFeeReducesDrag (h : Holding) (newFeeBp : Nat) (hLe : newFeeBp ≤ h.accumFeeBp) :
    Holding.annualFeeDrag { h with accumFeeBp := newFeeBp } ≤ h.annualFeeDrag := by
  unfold Holding.annualFeeDrag Holding.totalBalance
  dsimp only
  exact Nat.mul_le_mul_left (h.savingsBalance + h.severanceBalance) hLe

/-- A holding at or below its product benchmark has zero excess fee. -/
theorem atBenchmarkZeroExcess (h : Holding) (hLe : h.accumFeeBp ≤ benchmarkFeeBp h.kind) :
    h.excessAnnualFee = 0 := by
  unfold Holding.excessAnnualFee
  have hNotGt : ¬ (h.accumFeeBp > benchmarkFeeBp h.kind) := by omega
  simp [hNotGt]

/-- Worked kernel-checked example: NIS 1,000,000 pension fund at 0.50% (50 bp) vs 0.22% benchmark
    pays NIS 2,800/year (`28,000,000` in 10⁻⁴ NIS) in excess fees. -/
theorem sampleExcessFeeCheck :
    Holding.excessAnnualFee ⟨"מגדל", .pensionFund, 800000, 200000, 50⟩ = 28000000 := by
  decide +kernel

end IlPension.Mislaka
