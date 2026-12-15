/* Hostname-only embed attribution. No cookies, no storage, no path or query from the parent. */
function sanitizeEmbedHost(referrer) {
  if (!referrer || typeof referrer !== "string") return "";
  var hostname;
  try {
    hostname = new URL(referrer).hostname;
  } catch (e) {
    return "";
  }
  if (!hostname) return "";
  hostname = hostname.toLowerCase().replace(/\.$/, "");
  if (!hostname || hostname.length > 253 || hostname.indexOf("..") !== -1) return "";
  if (/^\d{1,3}(\.\d{1,3}){3}$/.test(hostname)) return "";
  if (hostname.indexOf(":") !== -1 || hostname.indexOf("[") !== -1) return "";
  var labels = hostname.split(".");
  if (labels.length < 2) return "";
  var i;
  for (i = 0; i < labels.length; i++) {
    var label = labels[i];
    if (!label || label.length > 63) return "";
    if (!/^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/.test(label)) return "";
  }
  if (!/^[a-z]{2,63}$/.test(labels[labels.length - 1])) return "";
  if (hostname === "assafch.github.io" || hostname === "localhost") return "";
  if (hostname.endsWith(".localhost") || hostname.endsWith(".local")) return "";
  return hostname;
}

function sitePrefix() {
  var path = location.pathname;
  if (path === "/lean-israel-pension" || path.indexOf("/lean-israel-pension/") === 0) {
    return "/lean-israel-pension";
  }
  return "";
}

function hostFromPath(pathname) {
  var marker = "/e/";
  var idx = pathname.indexOf(marker);
  if (idx < 0) return "";
  var raw = pathname.slice(idx + marker.length).replace(/\/+$/, "").split("/")[0] || "";
  try { raw = decodeURIComponent(raw); } catch (e) { return ""; }
  return sanitizeEmbedHost("https://" + raw + "/");
}

function isEmbedDocument() {
  if (document.documentElement.classList.contains("is-embed")) return true;
  if (/(?:^|\/)embed\.html$/.test(location.pathname)) return true;
  if (hostFromPath(location.pathname)) return true;
  return false;
}

function stampEmbedHost() {
  if (typeof document === "undefined" || !isEmbedDocument()) return;
  var prefix = sitePrefix();
  var params = new URLSearchParams(location.search);
  var host = hostFromPath(location.pathname) || sanitizeEmbedHost(document.referrer);
  if (!host) {
    if (!params.get("ref")) {
      params.set("ref", "embed");
      params.set("utm_source", "embed");
      params.set("utm_medium", "embed");
      history.replaceState({ embed: 1 }, "", location.pathname + "?" + params.toString() + location.hash);
    }
    return;
  }
  params.set("ref", "embed");
  params.set("utm_source", "embed");
  params.set("utm_medium", "embed");
  params.set("host", host);
  var path = prefix + "/e/" + host;
  var next = path + "?" + params.toString();
  var here = location.pathname.replace(/\/+$/, "");
  if (here === path) {
    if ((location.search || "") !== "?" + params.toString()) {
      history.replaceState({ embedHost: host }, "", next + location.hash);
    }
    return;
  }
  history.pushState({ embedHost: host }, "", next);
}

if (typeof document !== "undefined") stampEmbedHost();
