(function () {
  function enc(s) { return encodeURIComponent(s); }

  function currentText(root) {
    var en = document.documentElement.lang === "en";
    return (en ? root.getAttribute("data-text-en") : root.getAttribute("data-text-he")) || "";
  }

  function applyRoot(root) {
    var text = currentText(root);
    root.querySelectorAll("[data-channel]").forEach(function (el) {
      var channel = el.getAttribute("data-channel");
      var url = el.getAttribute("data-url");
      if (!url || el.tagName !== "A") return;
      if (channel === "whatsapp") el.href = "https://wa.me/?text=" + enc(text + " " + url);
      else if (channel === "x") el.href = "https://twitter.com/intent/tweet?text=" + enc(text) + "&url=" + enc(url);
      else if (channel === "linkedin") el.href = "https://www.linkedin.com/sharing/share-offsite/?url=" + enc(url);
      else if (channel === "telegram") el.href = "https://t.me/share/url?url=" + enc(url) + "&text=" + enc(text);
    });
  }

  function applyAll() {
    document.querySelectorAll("[data-share-root]").forEach(applyRoot);
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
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

  function targetEl(event) {
    var el = event.target;
    if (el && el.nodeType !== 1) el = el.parentElement;
    return el;
  }

  document.addEventListener("DOMContentLoaded", function () {
    applyAll();
    document.querySelectorAll("[data-channel='native']").forEach(function (btn) {
      if (navigator.share) btn.hidden = false;
    });
    document.addEventListener("click", function (event) {
      var el = targetEl(event);
      if (!el || !el.closest) return;
      var nativeBtn = el.closest("[data-channel='native']");
      if (nativeBtn) {
        event.preventDefault();
        var root = nativeBtn.closest("[data-share-root]");
        var url = nativeBtn.getAttribute("data-url") || "";
        var text = root ? currentText(root) : "";
        if (navigator.share) {
          navigator.share({ title: "פנסיה פתוחה", text: text, url: url }).catch(function () {});
        }
        return;
      }
      var copyBtn = el.closest("[data-channel='copy']");
      if (copyBtn) {
        event.preventDefault();
        var link = copyBtn.getAttribute("data-url") || "";
        var done = document.documentElement.lang === "en" ? "Copied" : "הועתק";
        copyText(link).then(function () { flash(copyBtn, done); }).catch(function () {
          flash(copyBtn, document.documentElement.lang === "en" ? "Copy manually" : "העתיקו ידנית");
        });
        return;
      }
      var openBtn = el.closest("[data-embed-open]");
      if (openBtn) {
        var panelRoot = openBtn.closest("[data-share-root]") || openBtn.parentElement;
        var panel = panelRoot && panelRoot.querySelector("[data-embed-panel]");
        if (panel) {
          panel.hidden = !panel.hidden;
          openBtn.setAttribute("aria-expanded", panel.hidden ? "false" : "true");
        }
        return;
      }
      var embedCopy = el.closest("[data-embed-copy]");
      if (embedCopy) {
        var boxRoot = embedCopy.closest("[data-embed-panel]") || embedCopy.parentElement;
        var box = boxRoot && boxRoot.querySelector("[data-embed-code]");
        if (!box) return;
        var copied = document.documentElement.lang === "en" ? "Copied" : "הועתק ✓";
        copyText((box.textContent || "").trim()).then(function () { flash(embedCopy, copied); }).catch(function () {
          flash(embedCopy, document.documentElement.lang === "en" ? "Copy manually" : "העתיקו ידנית");
        });
      }
    });
    var langBtn = document.getElementById("lang-toggle");
    if (langBtn) langBtn.addEventListener("click", function () { applyAll(); });
  });
})();
