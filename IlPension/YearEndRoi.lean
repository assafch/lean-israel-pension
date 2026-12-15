/-!
# IlPension.YearEndRoi: Self-Employed Year-End ROI, 6%→7% Upgrade & Form 159a

Formalizes and verifies in Core Lean 4 (no Mathlib):
1. Self-employed year-end pension deposit tax savings (Income Tax §45a/§47 + National Insurance §345)
   and the exact Before-Tax Equivalent Market Return (`equivGrossGain / deposit`) assuming 25% capital gains tax.
2. Employee contribution upgrade from 6% to 7% (§45a 35% tax credit on the extra 1%).
3. Regulation 34(b)(2) / Form 159a penalty-free low-income withdrawal ceiling vs. 35% penalty.
-/

namespace IlPension.YearEndRoi

/-- Gross market gain required (before 25% capital gains tax) to equal a given net tax saving:
    since 25% tax leaves 75% net (`3/4`), `equivGross = 4 * netSaved / 3`. -/
def equivGrossMarketGain (netTaxSaved : Nat) : Nat :=
  (4 * netTaxSaved) / 3

/-- Equivalent risk-free gross market return in basis points (100 bps = 1%):
    `equivReturnBps = (4 * netTaxSaved * 10000) / (3 * deposit)`. -/
def equivMarketReturnBps (deposit netTaxSaved : Nat) : Nat :=
  if deposit = 0 then 0 else (4 * netTaxSaved * 10000) / (3 * deposit)

/-- Self-employed income tax saving (11% deduction at `marginalPct` + 5.5% credit at 35%)
    on eligible profit `eligProfit` (capped at 232,800 ₪ in 2026). -/
def selfEmployedIncomeTaxSaved (eligProfit marginalPct : Nat) : Nat :=
  (eligProfit * 11 * marginalPct) / 10000 + (eligProfit * 55 * 35) / 100000

/-- Self-employed National Insurance saving on the 11% deductible pension contribution
    at effective NI rate `niRateBps` (e.g., 1623 bps = 16.23% above 60% of average wage). -/
def selfEmployedNiSaved (eligProfit niRateBps : Nat) : Nat :=
  (eligProfit * 11 * niRateBps) / 1000000

/-- Theorem 1: Whenever net tax saved is at least 3 ₪, the equivalent gross market gain
    strictly exceeds the nominal tax saving (because market gains face 25% capital gains tax). -/
theorem equivGrossExceedsTaxSaved (netTaxSaved : Nat) (h : netTaxSaved ≥ 3) :
    equivGrossMarketGain netTaxSaved > netTaxSaved := by
  unfold equivGrossMarketGain
  omega

/-- Theorem 2: Kernel verification of the 2026 top-bracket self-employed example:
    45,060 ₪ deposit yielding 16,517 ₪ income tax saving equals 22,022 ₪ gross market gain
    (4,887 bps = 48.87% risk-free gross equivalent return, before NI savings). -/
theorem selfEmployed2026TopBracketCheck :
    equivGrossMarketGain 16517 = 22022 ∧ equivMarketReturnBps 45060 16517 = 4887 := by
  decide +kernel

/-- Theorem 3: Adding National Insurance savings never decreases total year-end tax savings. -/
theorem niSavingsStrictlyAdds (eligProfit marginalPct niRateBps : Nat)
    (h1 : eligProfit * 11 * niRateBps ≥ 1000000) :
    selfEmployedIncomeTaxSaved eligProfit marginalPct + selfEmployedNiSaved eligProfit niRateBps >
      selfEmployedIncomeTaxSaved eligProfit marginalPct := by
  unfold selfEmployedNiSaved
  omega

/-- Employee 6% → 7% contribution upgrade: extra 1% monthly deposit up to §45a cap (9,700 ₪/mo)
    yields an immediate 35% annual tax credit. -/
def employeeUpgrade6To7AnnualCredit (monthlySalary cap45a : Nat) : Nat :=
  let insured := min monthlySalary cap45a
  let extraAnnual := (insured * 12) / 100
  (extraAnnual * 35) / 100

/-- Theorem 4: For any salary of at least 1,000 ₪/month (and cap ≥ 1,000), upgrading from 6% to 7%
    generates a strictly positive annual §45a tax credit. -/
theorem upgrade6To7SavesTax (monthlySalary cap45a : Nat)
    (hs : monthlySalary ≥ 1000) (hc : cap45a ≥ 1000) :
    employeeUpgrade6To7AnnualCredit monthlySalary cap45a > 0 := by
  unfold employeeUpgrade6To7AnnualCredit
  simp only [Nat.min_def]
  split <;> omega

/-- Regulation 34(b)(2) / Form 159a: monthly penalty-free withdrawal allowance for low-income
    households equals `minWageThreshold - householdMonthlyIncome` (doubled with minor child). -/
def form159aMonthlyAllowance (minWageThreshold householdMonthlyIncome : Nat) : Nat :=
  minWageThreshold - householdMonthlyIncome

/-- Penalty avoided by using Form 159a (0% tax) instead of early withdrawal (35% statutory penalty). -/
def form159aPenaltySaved (amount : Nat) : Nat :=
  (amount * 35) / 100

/-- Theorem 5: Whenever household income is below the minimum-wage threshold by at least 100 ₪,
    Form 159a yields a strictly positive penalty saving compared to 35% early withdrawal. -/
theorem form159aZeroPenaltyBeats35Pct (minWageThreshold householdIncome : Nat)
    (h : minWageThreshold ≥ householdIncome + 100) :
    form159aPenaltySaved (form159aMonthlyAllowance minWageThreshold householdIncome) > 0 := by
  unfold form159aPenaltySaved form159aMonthlyAllowance
  omega

end IlPension.YearEndRoi
