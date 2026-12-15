/-!
# IlPension.OwnerOpt: Self-Employed (עצמאים) & Controlling Shareholder (בעל שליטה) Tax Optimization

Formalises two core Israeli business-owner pension regimes:
1. **Self-Employed (עצמאי):**
   - Mandatory pension under Economic Efficiency Law 2017: 4.45% up to 50% of
     annual average wage, plus 12.55% from 50% to 100% of annual average wage.
   - Optimal 16.5% tax-advantaged pension deposit (§45א 5.5% × 35% credit +
     §47 11.0% × marginal tax deduction) up to the annual qualifying cap.
   - Self-employed Keren Hishtalmut (§17(5א)): 4.5% deductible up to income cap,
     NIS 20,566/year preferential-deposit ceiling (הפקדה מוטבת 9(16א)/(16ב)).
2. **Controlling Shareholder in a Ltd Company (בעל שליטה — §32(9)):**
   - Company deductible severance cap for a controlling shareholder: NIS 13,750/year.
   - Mathematical comparison of **Dividend Extraction** (23% corporate tax + 30%
     dividend tax = 46.10% effective tax, or 49.95% with 5% capital surtax) vs.
     **Deductible Company Pension Contribution** (0% corporate tax, taxed only
     at post-retirement rate `postTaxBp` or 0% inside §9א basket).
-/

namespace IlPension.OwnerOpt

/-- 2026 statutory annual parameters for self-employed and controlling shareholders (whole NIS). -/
structure OwnerParams where
  /-- 12 × average monthly wage (NIS 165,228 in 2026). -/
  annualAvgWage : Nat
  /-- Annual qualifying income cap for self-employed 16.5% pension (§47, NIS 232,800).
      DERIVED, not an official annual figure: the Tax Authority 2026 monthly-deductions booklet
      (edition 2, ch. ג §ב, p. 12) lists only monthly ceilings (`תקרת הכנסה לעמית עצמאי 47(א)` 9,700 and
      `תקרת הכנסה נוספת 47(א)(5)` 24,250). 232,800 = 19,400 × 12 (= 2 × 9,700 × 12); the
      booklet does not state this combination. -/
  selfEmployedPensionCap : Nat
  /-- Annual income cap for self-employed 4.5% Keren Hishtalmut deduction (§17(5א), NIS 293,397).
      Official: Tax Authority 2026 monthly-deductions booklet (edition 2), ch. ג §ב, p. 12,
      `תקרת הכנסה קובעת בקרן השתלמות לעצמאיים 17(5א)` (annual). The 4.5% rate is not in that booklet. -/
  selfEmployedHishIncomeCap : Nat
  /-- Annual preferential-deposit ceiling (`הפקדה מוטבת 9(16א)/(16ב)`) for self-employed
      Keren Hishtalmut (NIS 20,566). Official: Tax Authority 2026 monthly-deductions booklet
      (edition 2), ch. ג §ב, p. 12 (annual). It is a benefit-eligible deposit ceiling, not a deduction. -/
  selfEmployedHishDepositCap : Nat
  /-- Annual recognized severance deposit cap for controlling shareholder (§32(9), NIS 13,750). -/
  ownerSeveranceCap : Nat
  /-- Corporate tax rate in basis points (2300 = 23%). -/
  corpTaxBp : Nat
  /-- Controlling shareholder dividend tax rate in basis points (3000 = 30%). -/
  dividendTaxBp : Nat
  deriving DecidableEq, Repr

def ownerParams2026 : OwnerParams :=
  { annualAvgWage := 165228
    selfEmployedPensionCap := 232800
    selfEmployedHishIncomeCap := 293397
    selfEmployedHishDepositCap := 20566
    ownerSeveranceCap := 13750
    corpTaxBp := 2300
    dividendTaxBp := 3000 }

-- === 1. Self-Employed (עצמאי) ===

/-- Mandatory annual pension contribution for a self-employed person in `10⁻⁴` NIS:
    4.45% on slice [0, halfAvg] + 12.55% on slice [halfAvg, fullAvg]. -/
def selfEmployedMandatoryAnnual (p : OwnerParams) (annualProfit : Nat) : Nat :=
  let half := p.annualAvgWage / 2
  let slice1 := min annualProfit half
  let slice2 := min annualProfit p.annualAvgWage - slice1
  slice1 * 445 + slice2 * 1255

/-- Annual tax saved by optimal 16.5% self-employed pension deposit in `10⁻⁵` NIS
    (divide the result by `100000` for whole NIS; e.g. profit 232,800 at 3500 bp gives
    `1344420000` = 13,444.2 NIS):
    `5.5% × 35%` (§45א credit = `1925` per `10⁵` = 1.925%) + `11% × marginalRateBp` (§47 deduction,
    `11 * (marginalRateBp / 10)` per `10⁵`).
    Input: `annualProfit` (whole NIS), `marginalRateBp` (e.g., 3500 = 35%; integer division by 10
    truncates to 0.1%). -/
def selfEmployedOptimalTaxSave (p : OwnerParams) (annualProfit marginalRateBp : Nat) : Nat :=
  let eligible := min annualProfit p.selfEmployedPensionCap
  eligible * (1925 + 11 * (marginalRateBp / 10))

/-- Self-employed Keren Hishtalmut deductible amount (4.5% of capped profit) in `10⁻⁴` NIS. -/
def selfEmployedHishDeductible (p : OwnerParams) (annualProfit : Nat) : Nat :=
  min annualProfit p.selfEmployedHishIncomeCap * 450

-- === 2. Controlling Shareholder (בעל שליטה) ===

/-- Net NIS (in `10⁻⁴` NIS per 1 NIS of pre-tax company profit) kept by a controlling
    shareholder after 23% corporate tax + 30% dividend tax = `5390` (53.90% net, 46.10% tax). -/
def dividendNetPerNisBp : Nat := 77 * 70

/-- Net NIS (in `10⁻⁴` NIS per 1 NIS of pre-tax company profit) kept after 23% corporate
    tax + 35% dividend+surtax (30% + 5% capital surtax) = `5005` (50.05% net, 49.95% tax). -/
def dividendSurtaxNetPerNisBp : Nat := 77 * 65

/-- Net value (in `10⁻⁴` NIS) of `preTaxProfit` (whole NIS) distributed as a dividend
    to a controlling shareholder (standard 30% dividend). -/
def netFromDividend (preTaxProfit : Nat) : Nat :=
  preTaxProfit * dividendNetPerNisBp

/-- Net value (in `10⁻⁴` NIS) of `preTaxProfit` (whole NIS) routed into a deductible
    company pension contribution and withdrawn at post-retirement effective tax `postTaxBp`. -/
def netFromCompanyPension (preTaxProfit postTaxBp : Nat) : Nat :=
  preTaxProfit * (10000 - postTaxBp)

/-- Disallowed severance expense above §32(9) cap for a controlling shareholder (whole NIS). -/
def ownerExcessSeverance (p : OwnerParams) (annualSeverance : Nat) : Nat :=
  annualSeverance - p.ownerSeveranceCap

-- === Formal Theorems ===

/-- Effective net retention on a controlling shareholder dividend is exactly 53.90% (46.10% tax). -/
theorem dividendEffectiveNetExact :
    dividendNetPerNisBp = 5390 ∧ dividendSurtaxNetPerNisBp = 5005 := by
  decide +kernel

/-- Routing pre-tax company profit into a deductible pension contribution strictly beats
    distributing a dividend whenever the shareholder's post-retirement effective tax rate
    is below 46.10% (`postTaxBp < 4610`). -/
theorem companyPensionBeatsDividend (preTaxProfit postTaxBp : Nat)
    (hProfit : preTaxProfit > 0) (hRate : postTaxBp < 4610) :
    netFromDividend preTaxProfit < netFromCompanyPension preTaxProfit postTaxBp := by
  unfold netFromDividend netFromCompanyPension dividendNetPerNisBp
  have hCmp : 77 * 70 < 10000 - postTaxBp := by omega
  exact Nat.mul_lt_mul_of_pos_left hCmp hProfit

/-- Any self-employed person with positive profit gets strictly positive tax savings
    from the §45א + §47 16.5% pension shelter. -/
theorem selfEmployedTaxBenefitPositive (p : OwnerParams) (profit rateBp : Nat)
    (hCap : p.selfEmployedPensionCap > 0) (hProf : profit > 0) :
    selfEmployedOptimalTaxSave p profit rateBp > 0 := by
  unfold selfEmployedOptimalTaxSave
  have hMinPos : min profit p.selfEmployedPensionCap > 0 := by omega
  have hFactorPos : 1925 + 11 * (rateBp / 10) > 0 := by omega
  exact Nat.mul_pos hMinPos hFactorPos

/-- Company severance for a controlling shareholder stays 100% deductible (zero disallowed
    expense) whenever it does not exceed the §32(9) cap (NIS 13,750/yr). -/
theorem ownerSeveranceWithinCapZeroExcess (p : OwnerParams) (sev : Nat)
    (h : sev ≤ p.ownerSeveranceCap) :
    ownerExcessSeverance p sev = 0 := by
  unfold ownerExcessSeverance
  omega

/-- Worked kernel-checked example: NIS 50,000 pre-tax company profit at 20% post-retirement
    tax yields NIS 40,000 net via pension vs NIS 26,950 via dividend (saves NIS 13,050!). -/
theorem ownerPensionVsDividendExample :
    netFromCompanyPension 50000 2000 - netFromDividend 50000 = 130500000 := by
  decide +kernel

end IlPension.OwnerOpt
