/-!
# IlPension.FeeCompounding: Total Pension Fee Drag (Accumulation + Deposit + Direct Expenses)

Formalizes and verifies in Core Lean 4 (no Mathlib):
1. Total annual fee drag combining accumulation fee (`accumBps`), deposit fee (`depositBps`),
   and direct investment expenses (`directBps`) under the 2012 Management Fees Regulations
   and 2008 Direct Expenses Regulations.
2. Strict dominance of active default pension fund ceiling (22 bps) over dormant maximum fee (50 bps).
3. Monotonicity: lowering either accumulation fee or deposit fee never increases total annual drag.
-/

namespace IlPension.FeeCompounding

/-- Total annual fee cost in NIS combining:
    - Accumulation fee (`accumBps` basis points on `balance`, e.g. 22 = 0.22%)
    - Direct investment expenses (`directBps` basis points on `balance`, e.g. 15 = 0.15%)
    - Deposit fee (`depositBps` basis points on `annualDeposit`, e.g. 100 = 1.00%, 600 = 6.00%) -/
def totalAnnualFeeDrag (balance annualDeposit accumBps depositBps directBps : Nat) : Nat :=
  (balance * (accumBps + directBps)) / 10000 + (annualDeposit * depositBps) / 10000

/-- Dormant pension fund annual fee (0.50% statutory max accumulation fee, 0 deposit). -/
def dormantMaxAnnualFee (balance : Nat) : Nat :=
  (balance * 50) / 10000

/-- Default pension fund benchmark annual fee on balance (0.22% accumulation ceiling). -/
def defaultBenchmarkAccumFee (balance : Nat) : Nat :=
  (balance * 22) / 10000

/-- Theorem 1: For any dormant balance ≥ 10,000 ₪, consolidating into a default pension fund
    (0.22% ceiling) strictly reduces annual fee drag compared to the 0.50% dormant maximum. -/
theorem defaultFundBeatsDormantMaxFee (balance : Nat) (h : balance ≥ 10000) :
    defaultBenchmarkAccumFee balance < dormantMaxAnnualFee balance := by
  unfold defaultBenchmarkAccumFee dormantMaxAnnualFee
  omega

/-- Theorem 2: Lowering accumulation fee, deposit fee, or direct expenses never increases
    total annual fee drag. -/
theorem lowerTotalFeesReducesDrag
    (balance annualDeposit a1 a2 d1 d2 x1 x2 : Nat)
    (ha : a1 ≤ a2) (hd : d1 ≤ d2) (hx : x1 ≤ x2) :
    totalAnnualFeeDrag balance annualDeposit a1 d1 x1 ≤
      totalAnnualFeeDrag balance annualDeposit a2 d2 x2 := by
  unfold totalAnnualFeeDrag
  have h1 : balance * (a1 + x1) ≤ balance * (a2 + x2) :=
    Nat.mul_le_mul_left balance (Nat.add_le_add ha hx)
  have h2 : annualDeposit * d1 ≤ annualDeposit * d2 :=
    Nat.mul_le_mul_left annualDeposit hd
  exact Nat.add_le_add (Nat.div_le_div_right h1) (Nat.div_le_div_right h2)

/-- Theorem 3: Kernel-verified concrete example:
    200,000 ₪ balance + 30,000 ₪/yr deposit at statutory max (0.50% accum + 6.00% deposit + 0.25% direct)
    costs 3,300 ₪/yr vs. default benchmark (0.22% accum + 1.00% deposit + 0.15% direct) = 1,040 ₪/yr
    (annual savings of 2,260 ₪/yr). -/
theorem maxVsDefaultExample :
    totalAnnualFeeDrag 200000 30000 50 600 25 = 3300 ∧
    totalAnnualFeeDrag 200000 30000 22 100 15 = 1040 := by
  decide +kernel

end IlPension.FeeCompounding
