(function() {
    var key = "gadly-cookies-accepted";
    var banner = document.getElementById("cookie-banner");
    var btn = document.getElementById("cookie-accept");
    var refuseBtn = document.getElementById("cookie-refuse");
    if (!banner || !btn) return;

    var root = document.documentElement;

    function isOrientLocked() {
        return root.classList.contains("gadly-orient-locked") ||
            root.classList.contains("gadly-orient-settling");
    }

    function applyClosedState() {
        root.classList.add("gadly-cookie-accepted");
        root.classList.remove("gadly-cookie-prompt");
        root.classList.remove("gadly-cookie-banner-ready");
        banner.setAttribute("hidden", "");
        banner.classList.add("hidden");
    }

    function applyPromptState() {
        root.classList.remove("gadly-cookie-accepted");
        root.classList.add("gadly-cookie-prompt");
        /* Landscape lock: banner resta nascosto (niente FOUC font) */
        if (isOrientLocked()) {
            root.classList.remove("gadly-cookie-banner-ready");
            banner.setAttribute("hidden", "");
            banner.classList.add("hidden");
            return;
        }
        banner.removeAttribute("hidden");
        banner.classList.remove("hidden");
        root.classList.add("gadly-cookie-banner-ready");
    }

    function syncFromStorage() {
        var choice = null;
        try {
            choice = localStorage.getItem(key);
        } catch (e) {}
        /* "1" = accept, "0" = refuse: in entrambi i casi il banner si chiude */
        if (choice === "1" || choice === "0") {
            applyClosedState();
            return;
        }
        applyPromptState();
    }

    function wireChoice(el, value) {
        if (!el || el.dataset.gadlyCookieWired === "1") return;
        el.dataset.gadlyCookieWired = "1";
        el.addEventListener("click", function() {
            try {
                localStorage.setItem(key, value);
            } catch (e) {}
            applyClosedState();
        });
    }

    syncFromStorage();
    wireChoice(btn, "1");
    wireChoice(refuseBtn, "0");

    window.addEventListener("orientationchange", function () {
        setTimeout(syncFromStorage, 50);
        setTimeout(syncFromStorage, 250);
    });
    window.addEventListener("resize", function () {
        syncFromStorage();
    }, { passive: true });
    window.addEventListener("gadly-orient-unlocked", function () {
        syncFromStorage();
    });

    window.addEventListener("pageshow", function(ev) {
        if (!ev.persisted) return;
        syncFromStorage();
    });
})();
