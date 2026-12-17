(function () {
  var rail = document.querySelector("[data-da-product-rail]");
  if (!rail) return;

  var slides = Array.prototype.slice.call(rail.querySelectorAll("[data-da-product-slug]"));
  if (!slides.length) return;

  var prevBtn = document.querySelector("[data-da-product-prev]");
  var nextBtn = document.querySelector("[data-da-product-next]");
  var dots = Array.prototype.slice.call(document.querySelectorAll("[data-da-product-dot]"));
  var urlPattern = document.body.getAttribute("data-da-product-url-pattern") || "";
  var startSlug = document.body.getAttribute("data-da-product-start") || "";
  var current = 0;
  var locked = false;
  var clearTimer = null;
  var reduceMotion = false;

  try {
    reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  } catch (e) {}

  function slugFromPath() {
    var path = (window.location.pathname || "").replace(/\/+$/, "");
    var parts = path.split("/");
    return parts.length ? parts[parts.length - 1] : "";
  }

  if (!startSlug) {
    startSlug = slugFromPath();
  }

  function clampIndex(index) {
    if (index < 0) return 0;
    if (index > slides.length - 1) return slides.length - 1;
    return index;
  }

  function syncDots(index) {
    dots.forEach(function (dot, i) {
      var on = i === index;
      dot.classList.toggle("is-active", on);
      dot.setAttribute("aria-current", on ? "true" : "false");
    });
  }

  function syncWatermark(index) {
    var slide = slides[index];
    var cat = slide ? (slide.getAttribute("data-da-product-cat") || "") : "";
    if (cat) {
      document.body.setAttribute("data-da-wm-cat", cat);
    } else {
      document.body.removeAttribute("data-da-wm-cat");
    }
  }

  function syncEdgeButtons() {
    if (prevBtn) {
      prevBtn.disabled = false;
      prevBtn.setAttribute("aria-disabled", "false");
    }
    if (nextBtn) {
      nextBtn.disabled = false;
      nextBtn.setAttribute("aria-disabled", "false");
    }
  }

  function syncUrl(slug) {
    if (!slug || !urlPattern || !window.history || !window.history.replaceState) return;
    var url = urlPattern.replace("__SLUG__", encodeURIComponent(slug));
    if (url.indexOf("__SLUG__") !== -1) return;
    if (window.location.pathname === url) return;
    window.history.replaceState({ daProduct: slug }, "", url);
    var titleBase = document.title.split(" - ").slice(0, 1).join(" - ") || "Gadly";
    var slide = slides.find(function (el) {
      return el.getAttribute("data-da-product-slug") === slug;
    });
    var name = slide ? (slide.getAttribute("aria-label") || slug) : slug;
    document.title = titleBase + " - " + name;
  }

  function isMobileProducts() {
    try {
      return window.matchMedia("(max-width: 900px)").matches;
    } catch (e) {
      return false;
    }
  }

  /* Solo telefono: tablet (601–900) e desktop restano come sono */
  function isPhoneProducts() {
    try {
      return window.matchMedia("(max-width: 600px)").matches;
    } catch (e) {
      return false;
    }
  }

  function resetCopyScroll() {
    slides.forEach(function (slide) {
      var copy = slide.querySelector(".da-product-slide__copy");
      if (copy) copy.scrollTop = 0;
    });
  }

  function withEachSlideMeasured(fn) {
    var prevActive = null;
    slides.forEach(function (slide) {
      if (slide.classList.contains("is-active")) prevActive = slide;
    });

    slides.forEach(function (slide) {
      slides.forEach(function (s) {
        s.classList.remove(
          "is-active",
          "is-exit-left",
          "is-exit-right",
          "is-prep-left",
          "is-prep-right"
        );
        s.style.transition = "none";
        s.style.transform = "none";
        s.style.visibility = "hidden";
      });
      slide.classList.add("is-active");
      slide.style.visibility = "hidden";
      fn(slide);
    });

    slides.forEach(function (s) {
      s.classList.remove("is-active");
      s.style.transition = "";
      s.style.transform = "";
      s.style.visibility = "";
      s.setAttribute("aria-hidden", "true");
    });
    if (prevActive) {
      prevActive.classList.add("is-active");
      prevActive.setAttribute("aria-hidden", "false");
    } else if (slides[current]) {
      slides[current].classList.add("is-active");
      slides[current].setAttribute("aria-hidden", "false");
    }
  }

  /* Base (tablet/desktop invariati): quote alte senza names/prose */
  var SECTION_SELS = [
    ".da-product-brochure__title",
    ".da-product-brochure__price",
    ".da-product-brochure__format",
    ".da-product-brochure__desc",
    ".da-product-brochure__box-label"
  ];

  /* Telefono: title→format + desc + box equalizzati (stessa quota al cambio).
   * Desc con align-content:end in CSS → blurb corto attaccato a «Cosa ricevi»,
   * lo spazio extra resta SOPRA il blurb, non sotto. */
  var SECTION_SELS_PHONE = [
    ".da-product-brochure__title",
    ".da-product-brochure__price",
    ".da-product-brochure__format",
    ".da-product-brochure__desc",
    ".da-product-brochure__box"
  ];

  var CLEAR_SELS = SECTION_SELS.concat(SECTION_SELS_PHONE).concat([
    ".da-product-brochure__box-label",
    ".da-product-brochure__names",
    ".da-product-brochure__prose",
    ".da-product-brochure__box"
  ]);

  function clearSectionMins() {
    slides.forEach(function (slide) {
      CLEAR_SELS.forEach(function (sel) {
        var el = slide.querySelector(sel);
        if (el) {
          el.style.minHeight = "";
          el.style.marginTop = "";
          el.style.marginBottom = "";
          el.style.paddingTop = "";
        }
      });
      var spacer = slide.querySelector("[data-da-copy-spacer]");
      if (spacer) spacer.parentNode.removeChild(spacer);
      var copy = slide.querySelector(".da-product-slide__copy");
      if (copy) {
        copy.style.height = "";
        copy.style.minHeight = "";
        copy.style.maxHeight = "";
        copy.style.justifyContent = "";
        copy.style.overflowY = "";
      }
    });
    rail.style.removeProperty("--da-copy-stable-h");
  }

  /*
   * Ogni blocco (cat→prose) + copy: min-height = max tra le slide.
   * Telefono: lo slot copy è absolute (CSS); equalizziamo solo le sezioni
   * e scegliamo center vs flex-start in base a overflow.
   */
  function equalizeLayout() {
    /* Nascondi durante clear+measure: altrimenti su resize (URL bar iOS)
       si vede un frame con altezze naturali = salto. */
    document.body.classList.remove("da-copy-equalized");
    clearSectionMins();

    var phone = isPhoneProducts();
    /* Soft-launch: form in pagina → niente equalize/centro (composizione in flusso) */
    var softLaunch = !!document.querySelector(".da-product-preorder-form");
    if (softLaunch && phone) {
      document.body.classList.add("da-copy-equalized");
      return;
    }
    var sels = phone ? SECTION_SELS_PHONE : SECTION_SELS;

    var maxH = {};
    sels.forEach(function (sel) {
      maxH[sel] = 0;
    });

    withEachSlideMeasured(function (slide) {
      sels.forEach(function (sel) {
        var el = slide.querySelector(sel);
        if (!el) return;
        if (getComputedStyle(el).display === "none") return;
        void el.offsetHeight;
        var h = el.getBoundingClientRect().height;
        if (h > maxH[sel]) maxH[sel] = h;
      });
    });

    slides.forEach(function (slide) {
      sels.forEach(function (sel) {
        var el = slide.querySelector(sel);
        if (!el || !maxH[sel]) return;
        if (getComputedStyle(el).display === "none") return;
        el.style.minHeight = Math.ceil(maxH[sel]) + "px";
      });
    });

    var maxCopy = 0;
    withEachSlideMeasured(function (slide) {
      var copy = slide.querySelector(".da-product-slide__copy");
      if (!copy) return;
      /* Su telefono il copy è absolute: misura in static altrimenti
         scrollHeight = altezza slot, non del contenuto. */
      var prev = {
        position: copy.style.position,
        top: copy.style.top,
        bottom: copy.style.bottom,
        left: copy.style.left,
        right: copy.style.right,
        height: copy.style.height,
        maxHeight: copy.style.maxHeight,
        minHeight: copy.style.minHeight
      };
      if (phone) {
        copy.style.position = "static";
        copy.style.top = "auto";
        copy.style.bottom = "auto";
        copy.style.left = "auto";
        copy.style.right = "auto";
      }
      copy.style.height = "auto";
      copy.style.minHeight = "";
      copy.style.maxHeight = "none";
      void copy.offsetHeight;
      var h = copy.scrollHeight;
      if (h > maxCopy) maxCopy = h;
      copy.style.position = prev.position;
      copy.style.top = prev.top;
      copy.style.bottom = prev.bottom;
      copy.style.left = prev.left;
      copy.style.right = prev.right;
      copy.style.height = prev.height;
      copy.style.maxHeight = prev.maxHeight;
      copy.style.minHeight = prev.minHeight;
    });

    if (maxCopy > 0) {
      var copyPx = Math.ceil(maxCopy) + "px";
      rail.style.setProperty("--da-copy-stable-h", copyPx);
      slides.forEach(function (slide) {
        var copy = slide.querySelector(".da-product-slide__copy");
        if (!copy) return;
        if (phone) {
          /* Slot absolute: centra se ci sta (tolleranza ~1 riga); altrimenti top + scroll */
          void copy.offsetHeight;
          var slot = copy.getBoundingClientRect().height;
          var overflow = maxCopy - slot;
          if (slot > 0 && overflow <= 16) {
            copy.style.justifyContent = "center";
            copy.style.overflowY = overflow > 1 ? "hidden" : "";
          } else {
            copy.style.justifyContent = "flex-start";
            copy.style.overflowY = "auto";
          }
        } else {
          copy.style.minHeight = copyPx;
        }
      });
    }
  }

  function clearMotionClasses() {
    slides.forEach(function (slide) {
      var active = slide.classList.contains("is-active");
      /* Spegnere transition PRIMA di togliere exit/prep: altrimenti la slide
         rientra da -100% a 110% (~0.5s dopo) e “salta” di nuovo. */
      slide.style.transition = "none";
      if (!active) {
        slide.style.visibility = "hidden";
      }
      slide.classList.remove(
        "is-exit-left",
        "is-exit-right",
        "is-prep-left",
        "is-prep-right"
      );
      void slide.offsetWidth;
      slide.style.transition = "";
      if (!active) {
        slide.style.visibility = "";
      }
    });
  }

  function resetClasses(activeIndex) {
    slides.forEach(function (slide, n) {
      slide.classList.remove(
        "is-active",
        "is-exit-left",
        "is-exit-right",
        "is-prep-left",
        "is-prep-right"
      );
      if (n === activeIndex) {
        slide.classList.add("is-active");
        slide.setAttribute("aria-hidden", "false");
      } else {
        slide.setAttribute("aria-hidden", "true");
      }
    });
  }

  function finishMotion() {
    if (clearTimer) {
      window.clearTimeout(clearTimer);
      clearTimer = null;
    }
    clearMotionClasses();
    locked = false;
  }

  function goTo(index, animate, dirHint) {
    if (!slides.length) return;
    var i = clampIndex(index);
    if (
      i === current &&
      slides[i].classList.contains("is-active") &&
      !slides[i].classList.contains("is-prep-left") &&
      !slides[i].classList.contains("is-prep-right")
    ) {
      syncDots(i);
      syncWatermark(i);
      syncEdgeButtons();
      return;
    }

    /* Telefono: swap istantaneo — niente slide orizzontale (percepita come salto) */
    if (animate === false || reduceMotion || i === current || isPhoneProducts()) {
      finishMotion();
      current = i;
      resetClasses(i);
      resetCopyScroll();
      syncUrl(slides[i].getAttribute("data-da-product-slug"));
      syncDots(i);
      syncWatermark(i);
      syncEdgeButtons();
      return;
    }

    if (locked) {
      finishMotion();
      resetClasses(current);
    }

    locked = true;

    var from = current;
    var dir = dirHint === 1 || dirHint === -1 ? dirHint : i > from ? 1 : -1;
    var fromEl = slides[from];
    var toEl = slides[i];
    current = i;

    slides.forEach(function (slide, n) {
      if (n !== from && n !== i) {
        slide.classList.remove(
          "is-active",
          "is-exit-left",
          "is-exit-right",
          "is-prep-left",
          "is-prep-right"
        );
        slide.setAttribute("aria-hidden", "true");
      }
    });

    toEl.style.transition = "none";
    toEl.classList.remove("is-active", "is-exit-left", "is-exit-right");
    toEl.classList.add(dir > 0 ? "is-prep-right" : "is-prep-left");
    void toEl.offsetWidth;
    toEl.style.transition = "";

    fromEl.classList.remove("is-active", "is-prep-left", "is-prep-right");
    fromEl.classList.add(dir > 0 ? "is-exit-left" : "is-exit-right");
    fromEl.setAttribute("aria-hidden", "true");

    toEl.classList.remove("is-prep-left", "is-prep-right");
    toEl.classList.add("is-active");
    toEl.setAttribute("aria-hidden", "false");

    resetCopyScroll();

    syncUrl(toEl.getAttribute("data-da-product-slug"));
    syncDots(i);
    syncWatermark(i);
    syncEdgeButtons();

    clearTimer = window.setTimeout(function () {
      clearMotionClasses();
      resetCopyScroll();
      locked = false;
      clearTimer = null;
    }, 520);
  }

  function step(delta) {
    if (!slides.length) return;
    var next = current + delta;
    if (next < 0) next = slides.length - 1;
    else if (next > slides.length - 1) next = 0;
    goTo(next, true, delta > 0 ? 1 : -1);
  }

  if (prevBtn) prevBtn.addEventListener("click", function () { step(-1); });
  if (nextBtn) nextBtn.addEventListener("click", function () { step(1); });

  dots.forEach(function (dot) {
    dot.addEventListener("click", function () {
      var raw = parseInt(dot.getAttribute("data-da-product-dot"), 10);
      if (isNaN(raw)) return;
      goTo(raw, true);
    });
  });

  document.addEventListener("keydown", function (event) {
    if (event.key === "ArrowLeft") {
      event.preventDefault();
      step(-1);
    } else if (event.key === "ArrowRight") {
      event.preventDefault();
      step(1);
    }
  });

  var startIndex = 0;
  if (startSlug) {
    var found = slides.findIndex(function (slide) {
      return slide.getAttribute("data-da-product-slug") === startSlug;
    });
    if (found >= 0) startIndex = found;
  }

  /* Marca ready SUBITO: contenuto server già con .is-active — niente attesa font/JS */
  document.documentElement.classList.add("da-fonts-ready");
  document.body.classList.add("da-products-ready");

  current = startIndex;
  goTo(startIndex, false);

  function applyEqualizeAndReveal() {
    equalizeLayout();
    resetCopyScroll();
    document.body.classList.add("da-copy-equalized");
  }

  var eqTimer = null;
  function scheduleEqualize(fromResize) {
    if (eqTimer) window.clearTimeout(eqTimer);
    eqTimer = window.setTimeout(function () {
      eqTimer = null;
      if (fromResize) {
        equalizeLayout();
        resetCopyScroll();
        document.body.classList.add("da-copy-equalized");
      } else {
        applyEqualizeAndReveal();
      }
    }, fromResize ? 80 : 0);
  }

  /* Equalizza dopo font (o max 450ms), poi rivela — niente salto al refresh / cambio slide */
  document.body.classList.remove("da-copy-equalized");
  var booted = false;
  function bootEqualize() {
    if (booted) return;
    booted = true;
    applyEqualizeAndReveal();
  }
  var fontsDone = document.fonts && document.fonts.ready
    ? document.fonts.ready.catch(function () {})
    : Promise.resolve();
  var timeoutDone = new Promise(function (resolve) {
    window.setTimeout(resolve, isMobileProducts() ? 450 : 200);
  });
  Promise.race([fontsDone, timeoutDone]).then(bootEqualize);

  var lastEqWidth = window.innerWidth || 0;
  window.addEventListener("resize", function () {
    var w = window.innerWidth || 0;
    /* Telefono: ignora resize solo-altezza (barra URL iOS) che rifaceva equalize a vista */
    if (isPhoneProducts() && lastEqWidth && Math.abs(w - lastEqWidth) < 2) {
      return;
    }
    lastEqWidth = w;
    scheduleEqualize(true);
  });
  try {
    window.matchMedia("(max-width: 900px)").addEventListener("change", function () {
      document.body.classList.remove("da-copy-equalized");
      scheduleEqualize(false);
    });
    window.matchMedia("(max-width: 600px)").addEventListener("change", function () {
      document.body.classList.remove("da-copy-equalized");
      scheduleEqualize(false);
    });
  } catch (e) {}
})();

/* Mobile: dopo blur email riporta la pagina in alto (iOS lascia lo scroll della tastiera). */
(function () {
  var inputs = Array.prototype.slice.call(
    document.querySelectorAll('.da-product-preorder-form input[type="email"]')
  );
  if (!inputs.length) return;

  function isMobileProducts() {
    try {
      return window.matchMedia("(max-width: 900px)").matches;
    } catch (e) {
      return true;
    }
  }

  function resetPageScroll() {
    if (!isMobileProducts()) return;
    try {
      window.scrollTo(0, 0);
    } catch (e) {}
    if (document.documentElement) document.documentElement.scrollTop = 0;
    if (document.body) document.body.scrollTop = 0;
    var nodes = document.querySelectorAll(
      ".da-wrap, .da-panel, .da-product-browser, .da-product-rail, .da-product-slide, .da-product-slide__copy, .da-product-slide__inner"
    );
    for (var i = 0; i < nodes.length; i++) {
      if (nodes[i].scrollTop) nodes[i].scrollTop = 0;
    }
  }

  inputs.forEach(function (input) {
    input.addEventListener("blur", function () {
      resetPageScroll();
      setTimeout(resetPageScroll, 50);
      setTimeout(resetPageScroll, 280);
    });
  });

  if (window.visualViewport) {
    var lastH = window.visualViewport.height;
    window.visualViewport.addEventListener("resize", function () {
      var h = window.visualViewport.height;
      if (h > lastH + 50) resetPageScroll();
      lastH = h;
    });
  }
})();

/* Preordine: errore/notice nell’email scompare al digita / focus (o dopo 4s). */
(function () {
  var wraps = Array.prototype.slice.call(
    document.querySelectorAll(".da-product-preorder-form .da-checkout-email-wrap.has-error")
  );
  if (!wraps.length) return;

  wraps.forEach(function (wrap) {
    var form = wrap.closest(".da-product-preorder-form");
    var err = wrap.querySelector(".da-checkout-email-error.is-visible");
    var input = wrap.querySelector('input[type="email"]');
    if (!err) return;

    var hideTimer = null;
    function hideError() {
      if (!err.classList.contains("is-visible")) return;
      err.classList.remove("is-visible", "is-ok");
      err.removeAttribute("role");
      err.setAttribute("aria-hidden", "true");
      err.textContent = "";
      wrap.classList.remove("has-error");
      if (input) input.classList.remove("is-invalid");
      clearTimeout(hideTimer);
    }

    hideTimer = setTimeout(hideError, 4000);
    if (input) {
      input.addEventListener("input", hideError, { once: true });
      input.addEventListener("focus", hideError, { once: true });
    }
    if (form) {
      form.addEventListener(
        "submit",
        function () {
          /* lascia l’errore fino al nuovo response server */
          clearTimeout(hideTimer);
        },
        { once: true }
      );
    }
  });
})();

/* Mock kit: 3 sguardi (focus / priorità / chiusura) — soft-launch ha 1 solo prodotto. */
(function () {
  var decks = Array.prototype.slice.call(document.querySelectorAll("[data-da-mock-deck]"));
  if (!decks.length) return;
  var STORAGE_KEY = "da-gadly-mock-view";
  /* Pagina preview: al rientro sempre slide 0 (niente memoria tra visite) */
  var isKitPreview = document.body.classList.contains("da-preview-page--kit");

  decks.forEach(function (deck, deckIndex) {
    var views = Array.prototype.slice.call(deck.querySelectorAll("[data-da-mock-view]"));
    var dots = Array.prototype.slice.call(deck.querySelectorAll("[data-da-mock-dot]"));
    var prev = deck.querySelector("[data-da-mock-prev]");
    var next = deck.querySelector("[data-da-mock-next]");
    var caption = deck.querySelector("[data-da-mock-caption]");
    if (views.length < 2) return;
    var storeKey = STORAGE_KEY + ":" + deckIndex;
    var index = 0;

    function readStored() {
      if (isKitPreview) return 0;
      try {
        var raw = sessionStorage.getItem(storeKey);
        if (raw == null) return 0;
        var n = parseInt(raw, 10);
        if (isNaN(n) || n < 0 || n >= views.length) return 0;
        return n;
      } catch (e) {
        return 0;
      }
    }

    function writeStored(n) {
      if (isKitPreview) {
        try {
          sessionStorage.removeItem(storeKey);
        } catch (e) {}
        return;
      }
      try {
        sessionStorage.setItem(storeKey, String(n));
      } catch (e) {}
    }

    function show(i) {
      if (i < 0) i = views.length - 1;
      if (i >= views.length) i = 0;
      index = i;
      views.forEach(function (view, n) {
        var on = n === index;
        view.classList.toggle("is-active", on);
        if (on) {
          view.removeAttribute("hidden");
          view.setAttribute("aria-hidden", "false");
        } else {
          view.setAttribute("hidden", "");
          view.setAttribute("aria-hidden", "true");
        }
      });
      dots.forEach(function (dot, n) {
        var on = n === index;
        dot.classList.toggle("is-on", on);
        dot.setAttribute("aria-current", on ? "true" : "false");
      });
      if (caption) {
        var text = views[index].getAttribute("data-da-mock-caption-text") || "";
        if (text) caption.textContent = text;
      }
      writeStored(index);
    }

    if (prev) {
      prev.addEventListener("click", function (e) {
        e.preventDefault();
        e.stopPropagation();
        show(index - 1);
      });
    }
    if (next) {
      next.addEventListener("click", function (e) {
        e.preventDefault();
        e.stopPropagation();
        show(index + 1);
      });
    }
    dots.forEach(function (dot) {
      dot.addEventListener("click", function (e) {
        e.preventDefault();
        e.stopPropagation();
        var n = parseInt(dot.getAttribute("data-da-mock-dot") || "0", 10);
        if (!isNaN(n)) show(n);
      });
    });

    /* pointer-events on stage is none — enable on deck controls */
    deck.style.pointerEvents = "auto";

    function syncFromStore() {
      var stored = readStored();
      /* Evita ripaint inutile se lo script inline ha già la slide giusta */
      if (deck.getAttribute("data-da-mock-ready") === "1") {
        var active = deck.querySelector("[data-da-mock-view].is-active");
        var cur = active ? parseInt(active.getAttribute("data-da-mock-view") || "0", 10) : -1;
        if (cur === stored) {
          index = stored;
          return;
        }
      }
      show(stored);
    }

    if (isKitPreview) {
      show(0);
    } else {
      syncFromStore();
    }
    /* bfcache: preview → sempre slide 0; prodotto → ripristina store */
    window.addEventListener("pageshow", function (ev) {
      if (isKitPreview) {
        show(0);
        return;
      }
      if (ev.persisted) syncFromStore();
    });
  });

  /* Torna indietro dalla preview: azzera memoria slide */
  if (isKitPreview) {
    document.querySelectorAll(".da-product-pdf-mock__back a").forEach(function (link) {
      link.addEventListener("click", function () {
        try {
          Object.keys(sessionStorage).forEach(function (k) {
            if (k.indexOf(STORAGE_KEY) === 0) sessionStorage.removeItem(k);
          });
        } catch (e) {}
      });
    });
  }
})();
