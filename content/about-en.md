# Lean Israel Pension — English summary

**One line:** Lean Israel Pension (פנסיה פתוחה) is a free, open-source, browser-based calculator for Israeli pensions and taxes, with rules formally checked in Lean 4.

Lean Israel Pension is a free, open-source set of calculators for Israeli pensions, tax shelters and retirement planning, released under the MIT license. Its pension and tax rules are formalized and checked in Lean 4, and the calculators run locally in the browser without registration or sending personal data. It is a calculation tool for informational purposes only and does not provide personal pension or tax advice.

- [`IlPension.Form161dSchedule.scheduleMonotone2025to2028`](https://github.com/assafch/lean-israel-pension/blob/main/IlPension/Form161dSchedule.lean) — The §9a pension exemption rate, used on Form 161d, increases each year from 2025 to 2028. Under the definitions in the same file, for one person with a monthly qualifying pension cap of 9,430 ₪, the full exemption basket is 57.5% = 976,005 ₪ in 2026, 62.5% = 1,060,875 ₪ in 2027 and 67% = 1,137,258 ₪ from 2028 (the 2028 value is also checked in `IlPension.Form161dSchedule.basket2028Exact`).
- [`IlPension.RetirementOpt.amendment190BeatsRealTaxWhenLowInflation`](https://github.com/assafch/lean-israel-pension/blob/main/IlPension/RetirementOpt.lean) — Under Amendment 190, a 15% tax on the nominal gain is lower than a 25% tax on the real gain whenever 3 × nominal gain < 5 × real gain.
- [`IlPension.FeeCompounding.maxVsDefaultExample`](https://github.com/assafch/lean-israel-pension/blob/main/IlPension/FeeCompounding.lean) — For example, with a pension balance of 200,000 ₪ and annual deposits of 30,000 ₪, annual fees are 3,300 ₪ at the statutory maximum and 1,040 ₪ in a default fund, a difference of 2,260 ₪ per year.

Links: [Calculators](https://assafch.github.io/lean-israel-pension/) · [Source code on GitHub](https://github.com/assafch/lean-israel-pension)
