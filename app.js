/* WWIAG: the phone menu and the archive's decade highlight. */
(function () {
  "use strict";

  // Phone menu: the nav opens in place under the banner.
  var top = document.querySelector(".top");
  var btn = document.querySelector(".menu-btn");
  if (top && btn) {
    btn.addEventListener("click", function () {
      var open = top.classList.toggle("is-open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      btn.textContent = open ? "Close" : "Menu";
    });
  }

  // Past events: mark the decade you are reading in the bar at the top.
  var chips = document.querySelectorAll(".decades a");
  if (chips.length && "IntersectionObserver" in window) {
    var byId = {};
    chips.forEach(function (c) { byId[c.getAttribute("href").slice(1)] = c; });
    var watch = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        chips.forEach(function (c) { c.classList.remove("is-here"); });
        var c = byId[e.target.id];
        if (c) {
          c.classList.add("is-here");
          c.parentNode.scrollTo({ left: c.offsetLeft - 16 });
        }
      });
    }, { rootMargin: "-30% 0px -60% 0px" });
    document.querySelectorAll(".decade").forEach(function (d) { watch.observe(d); });
  }
})();
