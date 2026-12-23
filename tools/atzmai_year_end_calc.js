"use strict";

/* Inlined into docs/mahshevon-atzmaim-sof-shana.html by tools/make-site.py.
   Browser-only arithmetic. No network, no storage, no user input in the URL. */

var P2026 = { pensionCap: 232800, hishIncomeCap: 293397, hishDepositCap: 20566 };
var U = 100000;
var SHEKEL_MAX = 100000000;
var PAGE_URL = "https://assafch.github.io/lean-israel-pension/mahshevon-atzmaim-sof-shana.html";
var DISCLAIMER = "המחשבון הוא כלי קוד פתוח וחינמי לחישוב ולמידע בלבד, והוא אינו תחליף לייעוץ פנסיוני או מיסויי אישי. התוצאה היא אומדן לפי הנתונים שהזנת והנחות המודל. לפני הפקדה פנה/י לרואה החשבון או ליועץ המס שלך. כל החישוב מתבצע בדפדפן שלך, ושום נתון אינו נשלח או נשמר.";
var WA_BODY = "עצמאים, נשארו כמה ימים לסגור את 2026: אפשר לקבל הטבת מס על הפקדה לפנסיה (עד 16.5% מההכנסה) ולקרן השתלמות. בדקתי כמה חסר לי עם מחשבון חינמי, קוד פתוח, בלי פרטים מזהים וכל החישוב בדפדפן:";
var X_BODY = "עצמאים: לפני סוף השנה אפשר לתפוס הטבת מס על הפקדה לפנסיה (עד 16.5%) ולקרן השתלמות. מחשבון חינמי, קוד פתוח, 100% בדפדפן, בלי פרטים מזהים.";
var DIGIT_MAP = {
  "٠": "0", "١": "1", "٢": "2", "٣": "3", "٤": "4", "٥": "5", "٦": "6", "٧": "7", "٨": "8", "٩": "9",
  "۰": "0", "۱": "1", "۲": "2", "۳": "3", "۴": "4", "۵": "5", "۶": "6", "۷": "7", "۸": "8", "۹": "9"
};

function normalizeDigits(value) {
  return String(value).replace(/[٠-٩۰-۹]/g, function (ch) {
    return DIGIT_MAP[ch] || ch;
  });
}

function stripSeparators(value) {
  return normalizeDigits(value).replace(/[\s\u00a0\u2000-\u200b\u202f\u205f\u3000,٬₪]/g, "");
}

function parseShekels(raw, optional) {
  if (raw == null) return optional ? { ok: true, value: 0 } : { ok: false };
  var s = stripSeparators(raw);
  if (s === "") return optional ? { ok: true, value: 0 } : { ok: false };
  if (!/^[0-9]+$/.test(s)) return { ok: false };
  if (s.length > 9) return { ok: false };
  var n = Number(s);
  if (!Number.isSafeInteger(n) || n > SHEKEL_MAX) return { ok: false };
  if (!optional && n <= 0) return { ok: false };
  return { ok: true, value: n };
}

function parseRateTenth(raw) {
  if (raw == null) return null;
  var s = normalizeDigits(String(raw)).replace(/[\s\u00a0\u2000-\u200b\u202f\u205f\u3000%٪]/g, "");
  if (s.indexOf(",") >= 0 && s.indexOf(".") >= 0) return null;
  if (s.indexOf(",") >= 0) s = s.replace(",", ".");
  if (!/^[0-9]+(\.[0-9]+)?$/.test(s)) return null;
  var parts = s.split(".");
  var wholeStr = parts[0].replace(/^0+(?=\d)/, "");
  if (wholeStr.length > 3) return null;
  var whole = Number(wholeStr === "" ? "0" : wholeStr);
  var frac = parts[1] || "";
  var digit = frac.length ? frac.charCodeAt(0) - 48 : 0;
  var roundUp = frac.length > 1 && frac.charAt(1) >= "5";
  if (roundUp) {
    digit += 1;
    if (digit === 10) {
      digit = 0;
      whole += 1;
    }
  }
  var tenth = whole * 10 + digit;
  if (tenth <= 0 || tenth >= 1000) return null;
  return tenth;
}

function formatRateTenth(tenth) {
  return Math.floor(tenth / 10) + "." + (tenth % 10);
}

function calcSelfEmployed(input) {
  var profit = input.profit;
  var rateTenthPct = input.rateTenthPct;
  var depPension = input.depPension || 0;
  var depHish = input.depHish || 0;
  var elig = Math.min(profit, P2026.pensionCap);
  var bp = rateTenthPct * 10;
  var pensionTarget = elig * 165 * (U / 1000);
  var pensionSave = elig * (1925 + 11 * Math.trunc(bp / 10));
  var hishDeduct = Math.min(profit, P2026.hishIncomeCap) * 450 * (U / 10000);
  var hishSave = Math.round(hishDeduct * bp / 10000);
  function rnd(x) { return Math.floor(x / U + 0.5); }
  var sp = rnd(pensionSave);
  var sh = rnd(hishSave);
  return {
    pensionTarget: rnd(pensionTarget),
    creditBase: rnd(elig * 55 * (U / 1000)),
    deductBase: rnd(elig * 110 * (U / 1000)),
    pensionSave: sp,
    hishDeduct: rnd(hishDeduct),
    hishSave: sh,
    totalSave: sp + sh,
    gapPension: rnd(Math.max(0, pensionTarget - depPension * U)),
    gapHish: rnd(Math.max(0, hishDeduct - depHish * U)),
    hishExemptCap: P2026.hishDepositCap,
    atPensionCap: profit >= P2026.pensionCap,
    atHishCap: profit >= P2026.hishIncomeCap
  };
}

function taxYearEndState(now) {
  var today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  var end = new Date(2026, 11, 31);
  return {
    after: today.getTime() > end.getTime(),
    days: Math.round((end.getTime() - today.getTime()) / 86400000)
  };
}

function shekel(n) {
  var rounded = Math.round(n);
  try {
    return rounded.toLocaleString("he-IL");
  } catch (err) {
    return String(rounded);
  }
}

function shareUrl(source) {
  return PAGE_URL + "?utm_source=" + source + "&utm_medium=share";
}

function encComponent(value) {
  return encodeURIComponent(value).replace(/[!'()*]/g, function (ch) {
    return "%" + ch.charCodeAt(0).toString(16).toUpperCase();
  });
}

function shareHref(channel, body, url) {
  if (channel === "whatsapp") return "https://wa.me/?text=" + encComponent(body + " " + url);
  if (channel === "x") return "https://twitter.com/intent/tweet?text=" + encComponent(body) + "&url=" + encComponent(url);
  if (channel === "telegram") return "https://t.me/share/url?url=" + encComponent(url) + "&text=" + encComponent(body);
  return url;
}

function shareMessage(channel, includeResult, totalSave) {
  var url = shareUrl(channel);
  var body = WA_BODY;
  if (channel === "x") body = X_BODY;
  else if (includeResult && totalSave !== null && totalSave !== undefined) {
    body = "לפי המחשבון, הפקדה לפני סוף השנה שווה לי עד " + shekel(totalSave) + " ₪ החזר מס. בדוק/י כמה מגיע לך (חינם, בלי פרטים מזהים):\n" + DISCLAIMER;
  }
  return { channel: channel, url: url, body: body, full: body + " " + url, href: shareHref(channel, body, url) };
}

function accountantMessage(result) {
  return "שלום, לקראת סוף שנת המס 2026 ולפי הרווח החייב הצפוי שלי, אבקש לבדוק איתך הפקדה לפנסיה (יעד: "
    + shekel(result.pensionTarget) + " ₪, חסרים " + shekel(result.gapPension)
    + " ₪) ולקרן השתלמות (הפקדה מוכרת: " + shekel(result.hishDeduct)
    + " ₪, חסרים " + shekel(result.gapHish)
    + " ₪) כך שיקלטו בקרנות בזמן לשנת 2026 (בדרך כלל עד סוף השנה; אשמח שתאשר מול הקופה). האומדן בוצע במחשבון קוד פתוח, ואשמח לאישור שלך.";
}

function summaryShareText(result) {
  return "סיכום מחשבון הפקדה לעצמאים (סוף שנת המס 2026):\n"
    + "הטבת מס מוערכת (עד): " + shekel(result.totalSave) + " ₪\n"
    + "פער כולל להפקדה: " + shekel(result.gapPension + result.gapHish) + " ₪ "
    + "(פנסיה: " + shekel(result.gapPension) + " ₪, קרן השתלמות: " + shekel(result.gapHish) + " ₪)\n"
    + "סוף שנת המס מתקרב — ודאו מועד הפקדה מול הקופה.\n"
    + "אומדן לחישוב ולמידע בלבד, אינו ייעוץ אישי.\n"
    + shareUrl("copy_summary");
}

function bootAtzmaiPage() {
  var live = document.getElementById("atzmai-live");
  var ended = document.getElementById("atzmai-year-ended");
  if (!live || !ended) return;
  var state = taxYearEndState(new Date());
  if (state.after) {
    live.hidden = true;
    ended.hidden = false;
    return;
  }
  var daysEl = document.getElementById("atzmai-days");
  if (daysEl) daysEl.textContent = "נשארו " + state.days + " ימים עד סוף שנת המס (31.12.2026)";

  var profitEl = document.getElementById("atzmai-profit");
  var rateEl = document.getElementById("atzmai-rate");
  var depPEl = document.getElementById("atzmai-dep-pension");
  var depHEl = document.getElementById("atzmai-dep-hish");
  var selfEl = document.getElementById("atzmai-self-only");
  var includeEl = document.getElementById("atzmai-include-result");
  var output = document.getElementById("atzmai-output");
  var current = null;

  function setText(id, value) {
    var el = document.getElementById(id);
    if (el) el.textContent = value;
  }

  function showError(id, message) {
    var el = document.getElementById(id);
    if (!el) return;
    el.textContent = message || "";
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
    return new Promise(function (resolve, reject) {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.inset = "0 auto auto 0";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      try {
        var ok = document.execCommand("copy");
        document.body.removeChild(ta);
        if (ok) resolve();
        else reject(new Error("copy"));
      } catch (err) {
        document.body.removeChild(ta);
        reject(err);
      }
    });
  }

  function flash(btn, message) {
    var original = btn.getAttribute("data-label") || btn.textContent;
    btn.setAttribute("data-label", original);
    btn.textContent = message;
    setTimeout(function () { btn.textContent = original; }, 1600);
  }

  function paintShares() {
    var include = !!(includeEl && includeEl.checked && current);
    var total = current ? current.totalSave : null;
    ["whatsapp", "x", "telegram"].forEach(function (channel) {
      var msg = shareMessage(channel, include, total);
      var link = document.getElementById("share-" + channel);
      if (link) link.href = msg.href;
    });
    if (includeEl) includeEl.disabled = !current;
    var accountant = document.getElementById("share-accountant");
    if (accountant) accountant.disabled = !current;
    var summaryBtn = document.getElementById("share-copy-summary");
    if (summaryBtn) summaryBtn.disabled = !current;
    if (!current) setText("share-copy-summary-status", "");
  }

  function render(result) {
    current = result;
    output.hidden = false;
    var selfBanner = document.getElementById("atzmai-self-banner");
    if (selfBanner) selfBanner.hidden = !!(selfEl && selfEl.checked);
    var pensionCap = document.getElementById("atzmai-pension-cap");
    var hishCap = document.getElementById("atzmai-hish-cap");
    if (pensionCap) pensionCap.hidden = !result.atPensionCap;
    if (hishCap) hishCap.hidden = !result.atHishCap;
    setText("atzmai-share-line", "לפי המחשבון, הפקדה לפני סוף השנה שווה לי עד " + shekel(result.totalSave) + " ₪ החזר מס.");
    setText("out-total", shekel(result.totalSave) + " ₪");
    setText("out-gap-total", shekel(result.gapPension + result.gapHish) + " ₪");
    setText("out-pension-target", shekel(result.pensionTarget) + " ₪");
    setText("out-credit-base", shekel(result.creditBase) + " ₪");
    setText("out-deduct-base", shekel(result.deductBase) + " ₪");
    setText("out-pension-save", shekel(result.pensionSave) + " ₪");
    setText("out-gap-pension", shekel(result.gapPension) + " ₪");
    setText("out-hish-deduct", shekel(result.hishDeduct) + " ₪");
    setText("out-hish-save", shekel(result.hishSave) + " ₪");
    setText("out-gap-hish", shekel(result.gapHish) + " ₪");
    setText("atzmai-rate-used", "שיעור המס השולי לחישוב: " + formatRateTenth(result.rateTenthPct) + "% (עיגול חצי-מעלה לעשירית).");
    paintShares();
  }

  function clearOutput() {
    current = null;
    if (output) output.hidden = true;
    paintShares();
  }

  function recalculate() {
    var profit = parseShekels(profitEl.value, false);
    var rate = parseRateTenth(rateEl.value);
    var depP = parseShekels(depPEl.value, true);
    var depH = parseShekels(depHEl.value, true);
    showError("err-profit", profit.ok ? "" : "הזן רווח שנתי חייב בשקלים שלמים, גדול מאפס.");
    showError("err-rate", rate === null ? "הזן שיעור מס שולי גדול מאפס. אם אין לך חבות מס, ההטבה בפועל מוגבלת לגובה המס שאתה חייב (סעיף 8, מס' V7)." : "");
    showError("err-dep-pension", depP.ok ? "" : "הזן סכום אפס או גדול מאפס.");
    showError("err-dep-hish", depH.ok ? "" : "הזן סכום אפס או גדול מאפס.");
    if (!profit.ok || rate === null || !depP.ok || !depH.ok) {
      clearOutput();
      return;
    }
    var result = calcSelfEmployed({
      profit: profit.value,
      rateTenthPct: rate,
      depPension: depP.value,
      depHish: depH.value
    });
    result.rateTenthPct = rate;
    render(result);
  }

  function currentShareText() {
    var include = !!(includeEl && includeEl.checked && current);
    var total = current ? current.totalSave : null;
    return shareMessage("whatsapp", include, total).full;
  }

  live.addEventListener("input", recalculate);
  live.addEventListener("change", recalculate);
  live.addEventListener("click", function (event) {
    var el = event.target;
    if (!el || !el.closest) return;
    var chip = el.closest("[data-rate]");
    if (chip) {
      rateEl.value = chip.getAttribute("data-rate");
      recalculate();
      return;
    }
    var copyBtn = el.closest("#share-copy");
    if (copyBtn) {
      copyText(currentShareText()).then(function () { flash(copyBtn, "הועתק"); }).catch(function () {
        flash(copyBtn, "העתיקו ידנית");
      });
      return;
    }
    var accountant = el.closest("#share-accountant");
    if (accountant && current) {
      copyText(accountantMessage(current)).then(function () { flash(accountant, "הועתק"); }).catch(function () {
        flash(accountant, "העתיקו ידנית");
      });
      return;
    }
    var summaryBtn = el.closest("#share-copy-summary");
    if (summaryBtn) {
      if (!current) return;
      var summaryText = summaryShareText(current);
      copyText(summaryText).then(function () {
        setText("share-copy-summary-status", "הסיכום הועתק!");
      }).catch(function () {
        setText("share-copy-summary-status", "לא הצלחנו להעתיק אוטומטית. העתיקו ידנית: " + summaryText);
      });
      return;
    }
    var nativeBtn = el.closest("#share-native");
    if (nativeBtn && navigator.share) {
      var include = !!(includeEl && includeEl.checked && current);
      var msg = shareMessage("whatsapp", include, current ? current.totalSave : null);
      navigator.share({ title: "מחשבון הפקדה לעצמאים", text: msg.body, url: msg.url }).catch(function () {});
    }
  });
  var nativeBtn = document.getElementById("share-native");
  if (nativeBtn && navigator.share) nativeBtn.hidden = false;
  paintShares();
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = {
    calcSelfEmployed: calcSelfEmployed,
    parseShekels: parseShekels,
    parseRateTenth: parseRateTenth,
    taxYearEndState: taxYearEndState,
    shareMessage: shareMessage,
    shareHref: shareHref,
    accountantMessage: accountantMessage,
    summaryShareText: summaryShareText,
    formatRateTenth: formatRateTenth,
    shekel: shekel,
    DISCLAIMER: DISCLAIMER,
    WA_BODY: WA_BODY,
    X_BODY: X_BODY,
    PAGE_URL: PAGE_URL,
    P2026: P2026
  };
}

if (typeof document !== "undefined") bootAtzmaiPage();
