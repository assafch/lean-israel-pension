# Mandatory Pension Model (`IlPension/MandatoryPension.lean`)

## Sources
- **צו הרחבה לביטוח פנסיוני מקיף במשק, התשס"ח-2008** (§3, §4, §6(ג)–(ו), §7).
- **צו הרחבה בדבר הגדלת ההפרשות לביטוח פנסיוני במשק, התשע"ו-2016** (§2–§3).
- **חוק פיצויי פיטורים, התשכ"ג-1963** (§14).

## Explicit `Reading` Switches
1. **`applyAverageWageCap`**: Under §6(ג), the statutory floor caps the insured salary at the average wage in the economy (`השכר הממוצע במשק`). Many employment contracts waive this cap. Setting `false` models full-salary coverage.
2. **`useFullSection14`**: The statutory minimum employer severance deposit is `6.00%` (`600 bp`). Employers who adopt the full §14 general approval deposit `8.33%` (`833 bp`).

## Open Legal Questions (Not Silently Decided)
- **End-of-tax-year cutoff for retroactive deposits (§6(ה)):** When an employee with an existing pension starts in October–December, the extension order triggers deposit at the end of the tax year even before 3 months elapse. The current monthly-state model checks `monthsEmployed ≥ 3` and does not yet model calendar-month boundaries.
- **Definition of pensionable salary ("השכר הקובע"):** Overtime, travel allowance, and bonuses are excluded unless fixed by contract. The model takes `grossSalary` as the already-determined pensionable salary.
- **Sectoral collective agreements ("הסדר מיטיב"):** Collective agreements in specific industries (e.g., construction, guarding, public sector) can override the general extension order.

## Verified Test Cases
- Eligible worker, NIS 10,000 gross, statutory floor (18.5%): **NIS 1,850.00 / month**.
- Eligible worker, NIS 20,000 gross, statutory cap at NIS 13,769 (18.5%): **NIS 2,547.265 / month**.
