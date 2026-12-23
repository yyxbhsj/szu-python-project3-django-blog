/*
 * Orbital Notebook — scroll & page motion
 * ---------------------------------------
 * Small, dependency-free enhancements. The site is fully readable without
 * this file: the inline head script only adds `.js` when motion is welcome,
 * and removes it again if this module never reports that it started.
 */
(function () {
  "use strict";

  var root = document.documentElement;
  var reduceQuery = window.matchMedia
    ? window.matchMedia("(prefers-reduced-motion: reduce)")
    : null;

  if (
    !root.classList.contains("js") ||
    (reduceQuery && reduceQuery.matches) ||
    !("IntersectionObserver" in window)
  ) {
    root.classList.remove("js");
    window.__orbitalMotionReady = true;
    return;
  }

  var revealTargets = Array.prototype.slice.call(
    document.querySelectorAll("[data-reveal]")
  );

  function revealEverything() {
    revealTargets.forEach(function (target) {
      target.classList.add("is-revealed");
    });
  }

  // 1. Reveal the second and third acts as they scroll into view.
  var revealObserver = new IntersectionObserver(
    function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-revealed");
        revealObserver.unobserve(entry.target);
      });
    },
    {
      root: null,
      rootMargin: "0px 0px -8% 0px",
      threshold: 0.12,
    }
  );

  revealTargets.forEach(function (target) {
    revealObserver.observe(target);
  });

  // 2. The thin telemetry rail at the top shows reading progress.
  var progressBar = document.querySelector("[data-scroll-progress]");
  var progressQueued = false;

  function updateProgress() {
    progressQueued = false;
    if (!progressBar) return;
    var doc = document.documentElement;
    var max = doc.scrollHeight - window.innerHeight;
    var y = window.pageYOffset || doc.scrollTop || 0;
    var ratio = max > 0 ? Math.min(1, Math.max(0, y / max)) : 0;
    progressBar.style.transform = "scaleX(" + ratio.toFixed(4) + ")";
  }

  function queueProgress() {
    if (progressQueued) return;
    progressQueued = true;
    window.requestAnimationFrame(updateProgress);
  }

  window.addEventListener("scroll", queueProgress, { passive: true });
  window.addEventListener("resize", queueProgress);
  window.addEventListener("load", queueProgress, { once: true });
  updateProgress();

  // 3. Respect a live switch to "reduce motion" without a reload.
  if (reduceQuery) {
    var onPreferenceChange = function (event) {
      if (!event.matches) return;
      revealObserver.disconnect();
      revealEverything();
      root.classList.remove("js");
    };
    if (typeof reduceQuery.addEventListener === "function") {
      reduceQuery.addEventListener("change", onPreferenceChange);
    } else if (typeof reduceQuery.addListener === "function") {
      reduceQuery.addListener(onPreferenceChange);
    }
  }

  // Tell the inline safety timer that motion is up and observing.
  window.__orbitalMotionReady = true;
})();
