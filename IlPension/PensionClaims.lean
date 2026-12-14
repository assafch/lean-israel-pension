import IlPension.PolicyImpact

/-!
# IlPension.PensionClaims: verified claims and counterexamples on pension reforms

Directly mirrors `IlLaw.PensionClaims`: proves dominance guarantees,
distinguishes reforms via concrete counterexample workers, and verifies exact
monthly contribution numbers with `decide +kernel`.
-/

namespace IlPension.PensionClaims

open IlPension.MandatoryPension
open IlPension.PolicyImpact

/-- Claim 1: None of the three reforms reduces any worker's monthly pension deposit
    compared to the 2026 statutory floor. -/
theorem allReformsNoLoss (f : Facts) :
    monthlyTotal baseline2026 f ≤ monthlyTotal reformCap150 f ∧
    monthlyTotal baseline2026 f ≤ monthlyTotal reformFullSec14 f ∧
    monthlyTotal baseline2026 f ≤ monthlyTotal reformDayOne f := by
  exact ⟨noLoss _ _ (by unfold Covers; decide) f,
         noLoss _ _ (by unfold Covers; decide) f,
         noLoss _ _ (by unfold Covers; decide) f⟩

/-- Claim 2: The combined reform weakly dominates every individual reform for all workers. -/
theorem combinedDominatesAll (f : Facts) :
    monthlyTotal reformCap150 f ≤ monthlyTotal reformCombined f ∧
    monthlyTotal reformFullSec14 f ≤ monthlyTotal reformCombined f ∧
    monthlyTotal reformDayOne f ≤ monthlyTotal reformCombined f := by
  exact ⟨noLoss _ _ (by unfold Covers; decide) f,
         noLoss _ _ (by unfold Covers; decide) f,
         noLoss _ _ (by unfold Covers; decide) f⟩

/-- Representative worker 1: High earner (NIS 22,000), tenured (24 months). -/
def highEarnerTenured : Facts := ⟨22000, 24, true, 35, true⟩

/-- Representative worker 2: Median earner (NIS 10,000), tenured (12 months). -/
def medianEarnerTenured : Facts := ⟨10000, 12, true, 30, false⟩

/-- Representative worker 3: New hire (NIS 10,000), month 2, no existing pension. -/
def newHireNoPension : Facts := ⟨10000, 2, false, 24, true⟩

/-- Exact kernel-checked monthly totals (in 10⁻⁴ NIS) for `highEarnerTenured`. -/
theorem highEarnerAmounts :
    monthlyTotal baseline2026 highEarnerTenured = 25472650 ∧
    monthlyTotal reformCap150 highEarnerTenured = 38209900 ∧
    monthlyTotal reformFullSec14 highEarnerTenured = 28680827 := by
  decide +kernel

/-- Claim 3 (Counterexample): Raising the cap (Reform A) and mandating 8.33% severance
    (Reform B) are NOT equivalent — neither dominates the other across all workers. -/
theorem capAndSec14Incomparable :
    monthlyTotal reformFullSec14 highEarnerTenured < monthlyTotal reformCap150 highEarnerTenured ∧
    monthlyTotal reformCap150 medianEarnerTenured < monthlyTotal reformFullSec14 medianEarnerTenured := by
  decide +kernel

/-- Claim 4 (Counterexample): Only Day-1 enrollment (Reform C) helps a new hire in month 2
    without an existing pension; Reforms A and B still yield 0 NIS. -/
theorem dayOneHelpsNewHire :
    monthlyTotal baseline2026 newHireNoPension = 0 ∧
    monthlyTotal reformCap150 newHireNoPension = 0 ∧
    monthlyTotal reformFullSec14 newHireNoPension = 0 ∧
    monthlyTotal reformDayOne newHireNoPension = 18500000 := by
  decide +kernel

end IlPension.PensionClaims
