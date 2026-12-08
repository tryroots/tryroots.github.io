// Content pages: store links carry where the visitor came from, and an
// anonymous page funnel goes to the app's PostHog (EU), like the home page.
(function () {
  var ua = navigator.userAgent || "";
  var isiOS = /iPhone|iPad|iPod/i.test(ua) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  var isAndroid = /Android/i.test(ua);
  var page = document.body.getAttribute("data-page") || "page";
  var lang = document.body.getAttribute("data-lang") || "en";
  var params = new URLSearchParams(location.search);

  // Where from: ?src= / ?utm_source= first (ChatGPT adds utm_source=chatgpt.com),
  // then the referring site, then the page itself.
  var refHost = "";
  try { refHost = document.referrer ? new URL(document.referrer).hostname.replace(/^www\./, "") : ""; } catch (e) {}
  function fromName(s) {
    s = (s || "").toLowerCase();
    if (/chatgpt|openai/.test(s)) return "ai-chatgpt";
    if (/perplexity/.test(s)) return "ai-perplexity";
    if (/gemini|bard/.test(s)) return "ai-gemini";
    if (/copilot/.test(s)) return "ai-copilot";
    if (/claude/.test(s)) return "ai-claude";
    if (/deepseek/.test(s)) return "ai-deepseek";
    if (/^google\.|\.google\./.test(s)) return "seo-google";
    if (/bing\.com/.test(s)) return "seo-bing";
    if (/duckduckgo/.test(s)) return "seo-ddg";
    return "";
  }
  var given = params.get("src") || params.get("utm_source");
  var src = (given ? (fromName(given) || given) : (fromName(refHost) || ("web-" + page)))
    .replace(/[^\w-]/g, "").slice(0, 40);

  var PKG = "com.fineasbn.roots", APPLE_ID = "6808912952";
  var play = "https://play.google.com/store/apps/details?id=" + PKG +
             "&referrer=" + encodeURIComponent("utm_source=" + src + "&utm_medium=" + page);
  var apple = "https://apps.apple.com/app/apple-store/id" + APPLE_ID + "?pt=129407612&ct=" + encodeURIComponent(src) + "&mt=8";

  var os = isAndroid ? "android" : isiOS ? "ios" : "desktop";
  var browser = /musical_ly|BytedanceWebview|TikTok/i.test(ua) ? "tiktok" : /Instagram/i.test(ua) ? "instagram" :
                /FBAN|FBAV/i.test(ua) ? "facebook" : "browser";
  var vid = "web-" + Math.random().toString(36).slice(2) + Date.now().toString(36);
  function track(event, extra) {
    if (/bot|crawl|spider|slurp|preview|lighthouse/i.test(ua)) return;
    var props = { src: src, os: os, browser: browser, page: page, lang: lang, ref_host: refHost, $current_url: location.origin + location.pathname };
    for (var k in extra || {}) props[k] = extra[k];
    var body = JSON.stringify({ api_key: "phc_BVU4MYK2sDFCTsyh7SNQWvnqr5ScGSyUaB5fofZYBEEC", event: event, distinct_id: vid, properties: props });
    try {
      if (!(navigator.sendBeacon && navigator.sendBeacon("https://eu.i.posthog.com/capture/", new Blob([body], { type: "text/plain" }))))
        fetch("https://eu.i.posthog.com/capture/", { method: "POST", body: body, keepalive: true });
    } catch (e) {}
  }

  var links = document.querySelectorAll("a[data-store]");
  for (var i = 0; i < links.length; i++) {
    var a = links[i], store = a.getAttribute("data-store");
    a.href = store === "ios" ? apple : play;
    if ((store === "ios" && isiOS) || (store === "android" && isAndroid)) {
      a.classList.add("primary");
      a.parentNode.insertBefore(a, a.parentNode.firstChild);
    }
    a.addEventListener("click", (function (s) { return function () { track("landing_button", { store: s }); }; })(store));
  }
  track("landing_view", { content_page: true });
})();
