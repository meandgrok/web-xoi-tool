/* webxoi (emme.wxo) nav bar. Injected by Deck Host (--caption-js) after the caption,
   on every page. Row 2 under #deck-host-caption: back, forward, reload, home, URL bar.
   Idempotent. Talks only to pywebview.api.nav_* (Deck Host browser mode). */
(function () {
  function api() { return window.pywebview && window.pywebview.api; }
  function call(name, arg) {
    var a = api();
    if (!a || typeof a[name] !== "function") return null;
    try { return arguments.length > 1 ? a[name](arg) : a[name](); } catch (e) { return null; }
  }
  function build(tries) {
    var bar = document.getElementById("deck-host-caption");
    if (!bar) {
      if (tries < 40) setTimeout(function () { build(tries + 1); }, 150);
      return;
    }
    if (document.getElementById("wxo-nav")) return;
    var nav = document.createElement("div");
    nav.id = "wxo-nav";
    function btn(label, title, fn) {
      var b = document.createElement("button");
      b.type = "button"; b.className = "dh-cap-btn wxo-btn"; b.textContent = label; b.title = title;
      b.addEventListener("click", function (e) { e.preventDefault(); e.stopPropagation(); fn(); });
      nav.appendChild(b);
    }
    btn("\u2190", "Back", function () { call("nav_back"); });
    btn("\u2192", "Forward", function () { call("nav_forward"); });
    btn("\u21bb", "Reload", function () { call("nav_reload"); });
    btn("\u2302", "Home", function () { call("nav_home"); });
    var input = document.createElement("input");
    input.id = "wxo-url"; input.type = "text"; input.spellcheck = false; input.autocomplete = "off";
    input.placeholder = "URL or search";
    var here = "";
    try { here = location.href; } catch (e) {}
    input.value = /^https?:/i.test(here) ? here : "";
    input.addEventListener("focus", function () { input.select(); });
    input.addEventListener("keydown", function (e) {
      e.stopPropagation();
      if (e.key === "Enter") { e.preventDefault(); var v = input.value.trim(); if (v) call("nav_go", v); }
      else if (e.key === "Escape") { input.value = /^https?:/i.test(location.href) ? location.href : ""; input.blur(); }
    });
    nav.appendChild(input);
    bar.parentNode.insertBefore(nav, bar.nextSibling);
    document.documentElement.classList.add("wxo");
  }
  if (!window.__wxoKeys) {
    window.__wxoKeys = true;
    document.addEventListener("keydown", function (e) {
      if ((e.ctrlKey && (e.key === "l" || e.key === "L")) || (e.altKey && e.key === "d")) {
        var i = document.getElementById("wxo-url");
        if (i) { e.preventDefault(); i.focus(); }
      } else if (e.altKey && e.key === "ArrowLeft") { call("nav_back"); }
      else if (e.altKey && e.key === "ArrowRight") { call("nav_forward"); }
      else if (e.key === "F5") { e.preventDefault(); call("nav_reload"); }
    }, true);
  }
  build(0);
  return "wxo-nav";
})();
