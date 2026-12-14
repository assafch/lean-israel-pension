/-!
# IlPension.DrawdownOrder: Optimal retirement asset drawdown order (§9(16א) Keren Hishtalmut)

Formalises why retirees in Israel should withdraw taxable assets *before*
withdrawing from a tax-exempt Keren Hishtalmut (קרן השתלמות, Income Tax
Ordinance §9(16א), 0% capital gains tax up to statutory ceiling).

Model:
- Two equal-sized asset pools `B` (whole NIS):
  1. Tax-exempt Keren Hishtalmut compounding at annual rate `rExemptBp` (in basis points).
  2. Taxable investment account compounding at after-tax rate `rTaxableBp < rExemptBp`
     (reduced by 25% real capital gains tax).
- Retiree must withdraw `W ≤ B` today.
- We prove mathematically that withdrawing `W` from the taxable account first
  strictly dominates withdrawing `W` from Keren Hishtalmut first, with exact
  single-period wealth advantage `W × (rExemptBp - rTaxableBp)` (in `10⁻⁴` NIS).
-/

namespace IlPension.DrawdownOrder

/-- Asset buckets ordered by tax efficiency for Israeli retirees. -/
inductive Bucket where
  | cashDeposits    -- 1st to draw: low yield, 15% nominal tax
  | taxableBrokerage -- 2nd to draw: 25% real capital gains tax
  | hishtalmut      -- Last to draw: §9(16א) 0% capital gains tax
  deriving DecidableEq, Repr

/-- Statutory tax-priority rank (lower = draw earlier). -/
def drawPriority : Bucket → Nat
  | .cashDeposits     => 1
  | .taxableBrokerage => 2
  | .hishtalmut       => 3

/-- Ending total wealth (in `10⁻⁴` NIS) after 1 compounding period when drawing `W`
    from the **taxable** account first (Optimal strategy). -/
def endingWealthOptimal (B W rExemptBp rTaxableBp : Nat) : Nat :=
  (B - W) * (10000 + rTaxableBp) + B * (10000 + rExemptBp)

/-- Ending total wealth (in `10⁻⁴` NIS) after 1 compounding period when drawing `W`
    from **Keren Hishtalmut** first (Naive strategy). -/
def endingWealthNaive (B W rExemptBp rTaxableBp : Nat) : Nat :=
  (B - W) * (10000 + rExemptBp) + B * (10000 + rTaxableBp)

-- === Formal Theorems ===

/-- Optimal drawdown priority always places Keren Hishtalmut strictly last. -/
theorem hishtalmutDrawnLast :
    drawPriority .cashDeposits < drawPriority .taxableBrokerage ∧
    drawPriority .taxableBrokerage < drawPriority .hishtalmut := by
  decide +kernel

/-- Exact single-period wealth advantage of drawing taxable before Keren Hishtalmut:
    `endingWealthOptimal - endingWealthNaive = W * (rExemptBp - rTaxableBp)`. -/
theorem drawdownAdvantageExact (B W rExemptBp rTaxableBp : Nat)
    (hW : W ≤ B) (hRate : rTaxableBp ≤ rExemptBp) :
    endingWealthOptimal B W rExemptBp rTaxableBp -
    endingWealthNaive B W rExemptBp rTaxableBp =
    W * (rExemptBp - rTaxableBp) := by
  unfold endingWealthOptimal endingWealthNaive
  have h1 : (B - W) * (10000 + rTaxableBp) + W * (10000 + rTaxableBp) =
            B * (10000 + rTaxableBp) := by
    rw [← Nat.add_mul, Nat.sub_add_cancel hW]
  have h2 : (B - W) * (10000 + rExemptBp) + W * (10000 + rExemptBp) =
            B * (10000 + rExemptBp) := by
    rw [← Nat.add_mul, Nat.sub_add_cancel hW]
  have h3 : W * rTaxableBp + W * (rExemptBp - rTaxableBp) = W * rExemptBp := by
    rw [← Nat.mul_add, Nat.add_sub_cancel' hRate]
  have h4 : W * (10000 + rTaxableBp) = W * 10000 + W * rTaxableBp := Nat.mul_add _ _ _
  have h5 : W * (10000 + rExemptBp) = W * 10000 + W * rExemptBp := Nat.mul_add _ _ _
  omega

/-- Main dominance theorem: whenever `W > 0`, `W ≤ B`, and Keren Hishtalmut compounds
    faster after tax than the taxable account (`rTaxableBp < rExemptBp`), drawing
    taxable first strictly dominates drawing Keren Hishtalmut first. -/
theorem drawTaxableBeforeHishtalmutDominates (B W rExemptBp rTaxableBp : Nat)
    (hWPos : W > 0) (hW : W ≤ B) (hRate : rTaxableBp < rExemptBp) :
    endingWealthNaive B W rExemptBp rTaxableBp <
    endingWealthOptimal B W rExemptBp rTaxableBp := by
  have hExact := drawdownAdvantageExact B W rExemptBp rTaxableBp hW (Nat.le_of_lt hRate)
  have hDiffPos : rExemptBp - rTaxableBp > 0 := by omega
  have hProdPos : W * (rExemptBp - rTaxableBp) > 0 := Nat.mul_pos hWPos hDiffPos
  omega

/-- Worked kernel-checked example: NIS 300,000 withdrawal, 6.00% exempt vs 4.50% after-tax
    → NIS 4,500 (`45,000,000` in 10⁻⁴ NIS) saved in year 1 alone. -/
theorem hishtalmutDrawdownExample :
    endingWealthOptimal 400000 300000 600 450 -
    endingWealthNaive 400000 300000 600 450 = 45000000 := by
  decide +kernel

end IlPension.DrawdownOrder
