# Pension Tax Benefits Model (`IlPension/TaxBenefits.lean`)

## Sources
- **פקודת מס הכנסה [נוסח חדש]** — §3(ה3), §45א, §47.
- **חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס"ה-2005** — §1, §23.

## Modeled Rules
1. **§45א Employee Tax Credit:** `35%` credit on employee pension deposits up to `7%` of `min(grossSalary, qualifyingIncomeCap)`.
2. **§3(ה3) Employer Savings Imputed Income:** Employer savings deposits (`תגמולי מעסיק`) above `7.5% × 2.5 × averageWage` are added to the employee's taxable income.
3. **§3(ה3) Employer Severance Imputed Income:** Employer severance deposits above `8.33% × severanceSalaryCap` are imputed as taxable income at deposit time.

## Scope & Open Questions
- Self-employed deduction + credit optimization (§47(ב1) vs. §45א) is planned for the next block.
- §9א qualified pension exemption at retirement (קיבוע זכויות, תיקון 190) requires cumulative career-level severance history and will live in a dedicated `IlPension/RetirementTax.lean` module.
- Disability insurance (`אובדן כושר עבודה`) split within the `7.5%` employer savings envelope is not yet separated.
