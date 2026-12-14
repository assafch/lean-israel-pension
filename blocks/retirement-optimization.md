# Pre-Retirement Optimization Model (`IlPension/RetirementOpt.lean`)

## Sources
- **פקודת מס הכנסה [נוסח חדש]** — §8(ג) (פריסת מס), §9(7א) (פיצויים פטורים ורצף), §9א (קיבוע זכויות — טופס 161ד ותיקון 190), §125ג(ג) (15% מס נומינלי).
- **חוק הפיקוח על שירותים פיננסיים (קופות גמל), התשס"ה-2005** — תיקון 21 (קופת גמל להשקעה).

## Verified Optimization Levers
1. **Form 161ד (§9א) & 1.35× Severance Clawback:**
   - Proves that every NIS 1 of tax-exempt severance withdrawn in the 32 years before retirement reduces the §9א exemption basket by NIS 1.35.
   - Compares taking exempt severance vs. preserving the full basket via `רצף קצבה` or paying spread tax on severance.
2. **§8(ג) Tax Spreading:**
   - Proves positive net tax savings whenever post-retirement marginal tax rate is lower than pre-retirement marginal rate (up to 6 years forward).
3. **Amendment 190 (§9א + §125ג(ג)):**
   - Enforces age ≥ 60 and minimal pension threshold (NIS 5,306/month in 2026).
   - Proves the exact break-even threshold: 15% nominal tax beats 25% real tax whenever inflation accounts for less than 40% of total nominal gain (`3 × nominal < 5 × real`).
   - Highlights 0% lifetime tax when converted to a recognized annuity (`קצבה מוכרת`).
4. **Investment Provident Fund (קופת גמל להשקעה):**
   - Annual deposit up to NIS 81,711 per person; 0% capital gains and income tax when drawn as an annuity from age 60+.
5. **Pre-Retirement §45א / §47 Uninsured-Salary Top-Up:**
   - Captures unused 35% tax credit and income deduction on uninsured bonuses/overtime before year-end.
