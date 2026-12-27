"use strict";

const assert = require("assert");
const fs = require("fs");
const path = require("path");
const calc = require("./atzmai_year_end_calc.js");

const cases = [
  { id: "T1", profit: 100000, rate: 200, depP: 0, depH: 0, pensionTarget: 16500, pensionSave: 4125, hishDeduct: 4500, hishSave: 900, totalSave: 5025, gapPension: 16500, gapHish: 4500, atPensionCap: false, atHishCap: false },
  { id: "T2", profit: 232800, rate: 350, depP: 0, depH: 0, pensionTarget: 38412, pensionSave: 13444, hishDeduct: 10476, hishSave: 3667, totalSave: 17111, gapPension: 38412, gapHish: 10476, atPensionCap: true, atHishCap: false },
  { id: "T3", profit: 293397, rate: 350, depP: 0, depH: 0, pensionTarget: 38412, pensionSave: 13444, hishDeduct: 13203, hishSave: 4621, totalSave: 18065, gapPension: 38412, gapHish: 13203, atPensionCap: true, atHishCap: true },
  { id: "T4", profit: 500000, rate: 470, depP: 0, depH: 0, pensionTarget: 38412, pensionSave: 16517, hishDeduct: 13203, hishSave: 6205, totalSave: 22722, gapPension: 38412, gapHish: 13203, atPensionCap: true, atHishCap: true },
  { id: "T5", profit: 150000, rate: 316, depP: 0, depH: 0, pensionTarget: 24750, pensionSave: 8102, hishDeduct: 6750, hishSave: 2133, totalSave: 10235, gapPension: 24750, gapHish: 6750, atPensionCap: false, atHishCap: false },
  { id: "T6", profit: 100000, rate: 200, depP: 10000, depH: 4500, pensionTarget: 16500, pensionSave: 4125, hishDeduct: 4500, hishSave: 900, totalSave: 5025, gapPension: 6500, gapHish: 0, atPensionCap: false, atHishCap: false },
  { id: "T7", profit: 100000, rate: 200, depP: 20000, depH: 0, pensionTarget: 16500, pensionSave: 4125, hishDeduct: 4500, hishSave: 900, totalSave: 5025, gapPension: 0, gapHish: 4500, atPensionCap: false, atHishCap: false },
  { id: "T8", profit: 50000, rate: 100, depP: 0, depH: 0, pensionTarget: 8250, pensionSave: 1513, hishDeduct: 2250, hishSave: 225, totalSave: 1738, gapPension: 8250, gapHish: 2250, atPensionCap: false, atHishCap: false }
];

cases.forEach(function (row) {
  const got = calc.calcSelfEmployed({
    profit: row.profit,
    rateTenthPct: row.rate,
    depPension: row.depP,
    depHish: row.depH
  });
  ["pensionTarget", "pensionSave", "hishDeduct", "hishSave", "totalSave", "gapPension", "gapHish", "atPensionCap", "atHishCap"].forEach(function (key) {
    assert.strictEqual(got[key], row[key], row.id + " " + key + " expected " + row[key] + " got " + got[key]);
  });
  assert.strictEqual(got.hishExemptCap, 20566, row.id + " hishExemptCap");
  assert.strictEqual(got.pensionSave + got.hishSave, got.totalSave, row.id + " total is sum of rounded cards");
});

assert.strictEqual(calc.parseRateTenth("31.55"), 316, "T5 half-up 31.55% -> 31.6%");
assert.strictEqual(calc.parseRateTenth("31.55%"), 316);
assert.strictEqual(calc.parseRateTenth("31.54"), 315);
assert.strictEqual(calc.parseRateTenth("35"), 350);
assert.strictEqual(calc.parseRateTenth("20.0"), 200);
assert.strictEqual(calc.parseRateTenth("10"), 100);

function rejectShekel(raw) {
  assert.strictEqual(calc.parseShekels(raw, false).ok, false, "expected reject " + JSON.stringify(raw));
}
["", "0", "-1", "abc", "1.5", "100000001"].forEach(rejectShekel);
assert.strictEqual(calc.parseShekels("100,000 ₪", false).value, 100000);
assert.strictEqual(calc.parseShekels("\u0661\u0660\u0660\u0660\u0660\u0660", false).value, 100000);
assert.strictEqual(calc.parseShekels("100000000", false).value, 100000000);
assert.strictEqual(calc.parseRateTenth(""), null);
assert.strictEqual(calc.parseRateTenth("0"), null);
assert.strictEqual(calc.parseRateTenth("100"), null);
assert.strictEqual(calc.parseShekels("", true).value, 0);
assert.strictEqual(calc.parseShekels("-1", true).ok, false);

const atCap = calc.calcSelfEmployed({ profit: 232800, rateTenthPct: 350, depPension: 0, depHish: 0 });
const belowCap = calc.calcSelfEmployed({ profit: 232799, rateTenthPct: 350, depPension: 0, depHish: 0 });
assert.strictEqual(atCap.atPensionCap, true);
assert.strictEqual(belowCap.atPensionCap, false);

assert.strictEqual(calc.taxYearEndState(new Date(2027, 0, 1)).after, true);
assert.strictEqual(calc.taxYearEndState(new Date(2026, 11, 31)).after, false);
assert.strictEqual(calc.taxYearEndState(new Date(2026, 11, 31)).days, 0);
assert.strictEqual(calc.taxYearEndState(new Date(2026, 11, 16)).days, 15);

const xDefault = calc.shareMessage("x", false, null);
assert.ok(xDefault.full.length <= 280, "X text length " + xDefault.full.length);
assert.strictEqual(xDefault.url, calc.PAGE_URL + "?utm_source=x&utm_medium=share");
assert.ok(!xDefault.full.includes("100000"));
const xWithResult = calc.shareMessage("x", true, 5025);
assert.strictEqual(xWithResult.body, calc.X_BODY);
assert.ok(xWithResult.full.length <= 280);

const waDefault = calc.shareMessage("whatsapp", false, null);
assert.strictEqual(waDefault.url, calc.PAGE_URL + "?utm_source=whatsapp&utm_medium=share");
assert.ok(waDefault.full.startsWith(calc.WA_BODY));
assert.ok(!waDefault.body.includes(calc.DISCLAIMER));
const waResult = calc.shareMessage("whatsapp", true, 5025);
assert.ok(waResult.body.includes(calc.DISCLAIMER));
assert.ok(/5,?025/.test(waResult.body));
assert.ok(!waResult.full.includes("100000"));
assert.ok(!waResult.url.includes("profit"));

const tg = calc.shareMessage("telegram", false, null);
assert.strictEqual(tg.url, calc.PAGE_URL + "?utm_source=telegram&utm_medium=share");
["whatsapp", "telegram", "x"].forEach(function (channel) {
  const msg = calc.shareMessage(channel, false, null);
  const keys = Array.from(new URL(msg.url).searchParams.keys()).sort();
  assert.deepStrictEqual(keys, ["utm_medium", "utm_source"]);
  assert.strictEqual(new URL(msg.url).searchParams.get("utm_medium"), "share");
});

const letter = calc.accountantMessage(cases[0] && calc.calcSelfEmployed({
  profit: 100000, rateTenthPct: 200, depPension: 10000, depHish: 4500
}));
assert.ok(letter.includes("בדרך כלל עד סוף השנה"));
assert.ok(!letter.includes("28"));
assert.ok(!letter.includes("31.12"));

const root = path.resolve(__dirname, "..");
const pagePath = path.join(root, "docs", "mahshevon-atzmaim-sof-shana.html");
if (!fs.existsSync(pagePath)) {
  console.log("calc cases ok; page html not built yet");
  process.exit(0);
}

const html = fs.readFileSync(pagePath, "utf8");
["fetch(", "XMLHttpRequest", "sendBeacon", "localStorage", "sessionStorage", "document.cookie"].forEach(function (token) {
  assert.strictEqual(html.includes(token), false, "page contains " + token);
});
assert.ok(!html.includes("28.12"));
assert.ok(!html.includes("28 בדצמבר"));
assert.ok(!/13[,.]?203|13[,.]?202/.test(html), "13,203 must not be hardcoded");
assert.ok(!html.includes("פטור ממס רווחי הון"));
assert.ok(html.includes(calc.DISCLAIMER));
assert.ok(html.split(calc.DISCLAIMER).length >= 3, "disclaimer above the fold and at the bottom");
assert.ok(html.includes("הפקדה מוטבת"));
assert.ok(html.includes("20,566") || html.includes("20566"));
assert.ok(html.includes("נגזר"));
assert.ok(html.includes("utm_source=whatsapp") || html.includes("utm_source%3Dwhatsapp"));
assert.ok(html.includes("utm_medium=share") || html.includes("utm_medium%3Dshare"));
assert.ok(html.includes("utm_source=telegram") || html.includes("utm_source%3Dtelegram") || html.includes("utm_source%3Dtelegram".toLowerCase()));
assert.ok(html.includes("פרמטרי 2027 טרם אומתו ב-Lean"));
assert.strictEqual((html.match(/<link rel="canonical"[^>]+>/) || [""])[0].includes("?"), false);

const bodyMatch = html.match(/<body[\s\S]*<\/body>/i);
const visible = (bodyMatch ? bodyMatch[0] : html)
  .replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, "")
  .replace(/<style\b[^>]*>[\s\S]*?<\/style>/gi, "")
  .replace(/<pre\b[^>]*>[\s\S]*?<\/pre>/gi, "")
  .replace(/\s(?:href|src)="[^"]*"/gi, "");
const allowed = new Set([
  232800, 293397, 20566, 9700, 12804, 25608, 38412,
  84120, 84121, 120720, 120721, 228000, 228001, 301200, 301201, 560280, 721560,
  2026, 2027,
  // 2026 vs 2027 comparison table copied verbatim from Ori's verified Lean 4 table (7425f68)
  2028, 976005, 1060875, 1137258, 1952010, 2274516, 9430, 5422, 5893, 6318,
  81711, 163422, 5306
]);
const found = visible.match(/\d{1,3}(?:,\d{3})+|\d{4,}/g) || [];
found.forEach(function (raw) {
  const n = Number(raw.replace(/,/g, ""));
  assert.ok(allowed.has(n), "unexpected visible number " + raw);
});

const guide = fs.readFileSync(path.join(root, "docs", "atzmai-sof-shana-2026.html"), "utf8");
assert.ok(guide.includes('href="mahshevon-atzmaim-sof-shana.html">מחשבון הפקדה לעצמאים לפני סוף השנה'));
const optimize = fs.readFileSync(path.join(root, "docs", "optimize.html"), "utf8");
assert.ok(optimize.includes('id="self-employed-year-end"'));
assert.ok(optimize.includes('href="mahshevon-atzmaim-sof-shana.html">מחשבון הפקדה לעצמאים לפני סוף השנה'));
const sitemap = fs.readFileSync(path.join(root, "docs", "sitemap.xml"), "utf8");
assert.ok(sitemap.includes("mahshevon-atzmaim-sof-shana.html"));

console.log("atzmai year-end calc: T1-T8, validation, share, and page checks ok");
