(function () {
  document.addEventListener("click", function (event) {
    document.querySelectorAll("details.da-menu[open]").forEach(function (menu) {
      if (!menu.contains(event.target)) {
        menu.removeAttribute("open");
      }
    });
  });

  document.addEventListener("keydown", function (event) {
    if (event.key !== "Escape") return;
    document.querySelectorAll("details.da-menu[open]").forEach(function (menu) {
      menu.removeAttribute("open");
    });
  });

  function fitTitles() {
    document.querySelectorAll("[data-da-fit-title]").forEach(function (el) {
      var span = el.querySelector("span") || el;
      span.style.transform = "";
      span.style.fontSize = "";
      var available = el.clientWidth;
      if (!available) return;
      var size = parseFloat(window.getComputedStyle(el).fontSize) || 35;
      span.style.fontSize = size + "px";
      var guard = 0;
      while (span.scrollWidth > available && size > 12 && guard < 80) {
        size -= 0.5;
        span.style.fontSize = size + "px";
        guard += 1;
      }
    });
  }

  // Header/footer: altezza fissa in CSS (--da-chrome-h). Non ricalcolare
  // in JS: al cambio pagina faceva saltare nav e footer.

  function afterFonts() {
    /* Su prodotti il fit titoli non serve e contribuiva al “salto” dopo refresh */
    if (document.body.classList.contains("da-doc-page--products-browser")) return;
    fitTitles();
  }

  window.addEventListener("resize", function () {
    if (document.body.classList.contains("da-doc-page--products-browser")) return;
    fitTitles();
  });

  // Misura titoli dopo i webfont (pagine diverse da prodotti).
  var fontsDone = false;
  function afterFontsOnce() {
    if (fontsDone) return;
    fontsDone = true;
    afterFonts();
  }

  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(afterFontsOnce).catch(afterFontsOnce);
  } else {
    window.addEventListener("load", afterFontsOnce);
  }
  window.setTimeout(afterFontsOnce, 400);

  if (window.matchMedia && window.matchMedia("(display-mode: standalone)").matches) {
    document.documentElement.classList.add("da-standalone");
  }

  function clearTempFieldError(input) {
    if (!input) return;
    input.classList.remove("is-invalid");
    input.removeAttribute("aria-invalid");
    input.removeAttribute("data-da-temp-error");
    var normal = input.getAttribute("data-da-placeholder");
    if (normal) input.setAttribute("placeholder", normal);
  }

  document.querySelectorAll("input[data-da-temp-error]").forEach(function (input) {
    window.setTimeout(function () {
      clearTempFieldError(input);
    }, 2000);
    input.addEventListener(
      "input",
      function () {
        clearTempFieldError(input);
      },
      { once: true }
    );
  });

  /* Favicon linguetta = tinta categoria (file statici). Al load non ritoccare. */
  var faviconLink = document.querySelector("link[rel='icon'][data-da-favicon-base]");
  var faviconCat = document.body
    ? document.body.getAttribute("data-da-wm-cat") || ""
    : "";
  var faviconKnown = {
    productivity: 1,
    money: 1,
    wellbeing: 1,
    habits: 1,
    bundle: 1,
    "bundle-core": 1,
    "bundle-full": 1,
    study: 1,
  };

  function faviconHrefForCat(cat) {
    if (!faviconLink) return "";
    var base = faviconLink.getAttribute("data-da-favicon-base") || "/static/tools/images/";
    var ver = faviconLink.getAttribute("data-da-favicon-ver") || "8";
    var key = (cat || "").trim();
    if (!faviconKnown[key]) key = "default";
    return base + "favicon-cat-" + key + ".svg?v=" + ver;
  }

  function paintTabFavicon(cat) {
    if (!faviconLink) return;
    var href = faviconHrefForCat(cat);
    if (!href || faviconLink.getAttribute("href") === href) return;
    faviconLink.setAttribute("href", href);
  }

  if (window.MutationObserver && document.body && faviconLink) {
    new MutationObserver(function () {
      var next = document.body.getAttribute("data-da-wm-cat") || "";
      if (next === faviconCat) return;
      faviconCat = next;
      window.requestAnimationFrame(function () {
        paintTabFavicon(next);
      });
    }).observe(document.body, {
      attributes: true,
      attributeFilter: ["data-da-wm-cat"],
    });
  }

})();
