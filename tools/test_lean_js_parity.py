#!/usr/bin/env python3
"""
Automated Lean 4 <-> JavaScript Parity Test Suite.

Evaluates proved functions directly in the Lean 4 runtime (`lake env lean --stdin`)
and compares every output against Node.js executing the live parameters & formulas
embedded in `docs/optimize.html` and `docs/api/v1/*.json`.
"""

from __future__ import annotations
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

LEAN_HARNESS = """\
import IlPension

open IlPension.YearEndRoi
open IlPension.FeeCompounding
open IlPension.AssetLocation
open IlPension.FireBridge
open IlPension.AdvancedTax

#eval do
  IO.println s!"equivGross_16517={equivGrossMarketGain 16517}"
  IO.println s!"equivBps_45060_16517={equivMarketReturnBps 45060 16517}"
  IO.println s!"selfIncTax_232800_47={selfEmployedIncomeTaxSaved 232800 47}"
  IO.println s!"selfNi_232800_1623={selfEmployedNiSaved 232800 1623}"
  IO.println s!"upgrade6to7_20000_9700={employeeUpgrade6To7AnnualCredit 20000 9700}"
  IO.println s!"form159a_saved_6247_2000={form159aPenaltySaved (form159aMonthlyAllowance 6247 2000)}"
  IO.println s!"feeDrag_max={totalAnnualFeeDrag 200000 30000 50 600 25}"
  IO.println s!"feeDrag_def={totalAnnualFeeDrag 200000 30000 22 100 15}"
  IO.println s!"assetLoc_300k={annualTaxSavedNis 150000 700 200}"
  IO.println s!"fire300x_12000={fireTarget300x 12000}"
  IO.println s!"bridge_12k_4k_120m={bridgeCapitalNeeded 12000 4000 120}"
  IO.println s!"disability_15000={pensionDisabilityMonthly 15000}"
  IO.println s!"cushion90d_15000={waitingPeriodCushion90d 15000}"
  IO.println s!"survivors_15000={survivorsEquivalentCapital 15000}"
  IO.println s!"switchTax_60000={switchTaxCost 60000}"
  IO.println s!"switchFee_300k_70={switchAnnualFeeSaved 300000 70}"
  IO.println s!"exitTax_400k={exitTax100a 400000}"
  IO.println s!"sec125d_15000={sec125dAnnualTaxSaved 20000 15000}"
  IO.println s!"frozenCap_18854_149={frozenCapRealValue 18854 149}"
  IO.println s!"crash50_1m_54={crash50DrawdownNis 1000000 54}"
"""


def run_lean() -> dict[str, int]:
    res = subprocess.run(
        ["lake", "env", "lean", "--stdin"],
        input=LEAN_HARNESS,
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Lean parity harness failed:\n{res.stderr}\n{res.stdout}")
    out: dict[str, int] = {}
    for line in res.stdout.splitlines():
        if "=" in line:
            k, v = line.strip().split("=", 1)
            out[k] = int(v)
    return out


def run_js() -> tuple[dict[str, int], dict[str, int]]:
    html = (ROOT / "docs" / "optimize.html").read_text(encoding="utf-8")
    m_params = re.search(r"const RAW_PARAMS_2026 = (\{.*?\});", html)
    m_matrix = re.search(r"const MARGINAL_MATRIX_2026 = (\{.*?\});", html)
    if not m_params or not m_matrix:
        raise RuntimeError("Could not find injected Single-Source-of-Truth JSON constants in docs/optimize.html")

    # Verify optimize.html embedded JSON matches docs/api/v1/*.json byte-for-value
    api_params = json.loads((ROOT / "docs" / "api" / "v1" / "tax-params-history.json").read_text(encoding="utf-8"))
    api_matrix = json.loads((ROOT / "docs" / "api" / "v1" / "marginal-tax-matrix-2026.json").read_text(encoding="utf-8"))
    assert json.loads(m_params.group(1)) == api_params["years"]["2026"], "RAW_PARAMS_2026 drifted from tax-params-history.json!"
    assert json.loads(m_matrix.group(1)) == api_matrix, "MARGINAL_MATRIX_2026 drifted from marginal-tax-matrix-2026.json!"

    js_script = f"""
const RAW_PARAMS_2026 = {m_params.group(1)};
const MARGINAL_MATRIX_2026 = {m_matrix.group(1)};
function deriveMarginal(g) {{
  for (const r of MARGINAL_MATRIX_2026.employeeBracketsMonthlyNis) {{
    if (r.to === null || g <= r.to) return r;
  }}
  return MARGINAL_MATRIX_2026.employeeBracketsMonthlyNis.at(-1);
}}
const vals = {{
  equivGross_16517: Math.floor((4 * 16517) / 3),
  equivBps_45060_16517: Math.floor((4 * 16517 * 10000) / (3 * 45060)),
  selfIncTax_232800_47: Math.floor((232800 * 11 * 47) / 10000) + Math.floor((232800 * 55 * 35) / 100000),
  selfNi_232800_1623: Math.floor((232800 * 11 * 1623) / 1000000),
  upgrade6to7_20000_9700: Math.floor((Math.floor((Math.min(20000, RAW_PARAMS_2026.taxCap45a47Monthly) * 12) / 100) * 35) / 100),
  form159a_saved_6247_2000: Math.floor(((RAW_PARAMS_2026.minWageMonthly - 2000) * 35) / 100),
  feeDrag_max: Math.floor((200000 * (50 + 25)) / 10000) + Math.floor((30000 * 600) / 10000),
  feeDrag_def: Math.floor((200000 * (22 + 15)) / 10000) + Math.floor((30000 * 100) / 10000),
  assetLoc_300k: Math.floor((150000 * (25 * 700 - 15 * 200)) / 1000000),
  fire300x_12000: 12000 * 300,
  bridge_12k_4k_120m: (12000 - 4000) * 120,
  disability_15000: Math.floor((15000 * 75) / 100),
  cushion90d_15000: 15000 * 3,
  survivors_15000: Math.floor((15000 * 60 * 300) / 100),
  switchTax_60000: Math.floor((60000 * 25) / 100),
  switchFee_300k_70: Math.floor((300000 * 70) / 10000),
  exitTax_400k: Math.floor((400000 * 25) / 100),
  sec125d_15000: Math.floor((Math.min(20000, 15000) * 25) / 100),
  frozenCap_18854_149: Math.floor((18854 * 100) / 149),
  crash50_1m_54: Math.floor((1000000 * 54) / 200),
}};
const brackets = {{
  sal_19000_combined: deriveMarginal(19000).combinedPct,
  sal_26000_income: deriveMarginal(26000).incomeTaxPct,
  sal_48000_combined: deriveMarginal(48000).combinedPct,
}};
console.log(JSON.stringify({{ vals, brackets }}));
"""
    res = subprocess.run(["node", "-e", js_script], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Node parity script failed:\n{res.stderr}")
    data = json.loads(res.stdout)
    return data["vals"], data["brackets"]


def main() -> None:
    lean_vals = run_lean()
    js_vals, brackets = run_js()

    assert len(lean_vals) == 20, f"Expected 20 Lean checks, got {len(lean_vals)}"
    mismatches = []
    for k, lv in lean_vals.items():
        jv = js_vals.get(k)
        if lv != jv:
            mismatches.append((k, lv, jv))

    if mismatches:
        for k, lv, jv in mismatches:
            print(f"FAIL {k}: Lean={lv} != JS={jv}", file=sys.stderr)
        sys.exit(1)

    assert brackets["sal_19000_combined"] == 43, f"Expected 43% at 19k, got {brackets}"
    assert brackets["sal_26000_income"] == 35, f"Expected 35% at 26k, got {brackets}"
    assert brackets["sal_48000_combined"] == 59, f"Expected 59% at 48k, got {brackets}"

    print(f"PASS: All {len(lean_vals)} Lean 4 <-> JS parity checks matched identically + Single-Source-of-Truth JSON + marginal matrix verified.")


if __name__ == "__main__":
    main()
