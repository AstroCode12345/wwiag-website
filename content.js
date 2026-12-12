/* WWIAG: fill in the parts of the site that change, from /content.json.

   content.json is the file the admin page edits. Every page fetches it on
   load. The HTML already holds what was true when tools/build.py last ran,
   so a failed fetch, or no JavaScript, still leaves a sensible page.

   - Upcoming events (home and Programs): dated today or later, soonest
     first. When none are left, the placeholder shows instead.
   - Past events: content.json events dated before today join the archive
     under their year. So an event moves itself the day after it happens,
     with no one having to edit anything.
   - Our structure: the Planning Group, sorted by last name, reading left to
     right.

   Dates are stored as YYYY-MM-DD and read as local dates (new Date("2026-
   11-29") would be midnight in London, which is still the 28th here).
   For testing, ?today=YYYY-MM-DD makes the page pretend it is that day.
   tools/build.py writes the same markup; keep the two in step. */
(function () {
  "use strict";

  var MONTHS = ["January", "February", "March", "April", "May", "June", "July",
    "August", "September", "October", "November", "December"];
  var DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];

  function parseDate(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || "").trim());
    return m ? new Date(+m[1], +m[2] - 1, +m[3]) : null;
  }

  var today = parseDate(new URLSearchParams(location.search).get("today"));
  if (!today) {
    today = new Date();
    today.setHours(0, 0, 0, 0);
  }

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  // Straight quotes to curly ones, the same rule as smart() in tools/build.py.
  function smart(s) {
    return String(s == null ? "" : s)
      .replace(/(^|[\s(\[{\u2013\u2014\u2018])"/g, "$1\u201c")
      .replace(/"/g, "\u201d")
      .replace(/(^|[\s(\[{\u201c\u2013\u2014])'(?=[A-Za-z0-9])/g, "$1\u2018")
      .replace(/'/g, "\u2019");
  }

  // Text people read: curly quotes, then escaped.
  function txt(s) {
    return esc(smart(s));
  }
  // Links from content.json: only web and email addresses, so a bad paste
  // in the admin page can never become a javascript: link.
  function safeUrl(u) {
    var s = String(u || "").trim();
    return /^(https?:|mailto:)/i.test(s) ? esc(s) : "";
  }
  function safeImg(u) {
    var s = String(u || "").trim();
    return /^https?:\/\//i.test(s) || /^\/[^/]/.test(s) ? esc(s) : "";
  }
  function longDate(d) {
    return DAYS[d.getDay()] + ", " + MONTHS[d.getMonth()] + " " + d.getDate() + ", " + d.getFullYear();
  }
  function shortDate(d) { return MONTHS[d.getMonth()] + " " + d.getDate(); }
  function lines(text) {
    return String(text || "").split("\n").map(function (l) { return l.trim(); }).filter(Boolean);
  }
  function cmp(a, b) {
    return String(a || "").localeCompare(String(b || ""), "en", { sensitivity: "base" });
  }

  // ------------------------------------------------------------ events

  function eventCard(e) {
    var ev = e.ev, flyer = safeImg(ev.flyer), signup = safeUrl(ev.signupUrl);
    var desc = lines(ev.description).map(txt).join("<br>");
    return '<article class="event' + (flyer ? "" : " event--text") + '">' +
      (flyer ? '<a class="event__flyer" href="' + flyer + '" target="_blank" rel="noopener" aria-label="Open the flyer full size">' +
        '<img src="' + flyer + '" alt="' + esc(ev.flyerAlt || "Flyer for " + ev.title) + '" loading="lazy"></a>' : "") +
      '<div class="event__body">' +
        '<p class="event__when"><span>' + longDate(e.d) + "</span>" + (ev.time ? "<span>" + txt(ev.time) + "</span>" : "") + "</p>" +
        "<h3>" + txt(ev.title) + "</h3>" +
        (ev.place ? '<p class="event__place">' + txt(ev.place) + "</p>" : "") +
        (desc ? '<p class="event__desc">' + desc + "</p>" : "") +
        (signup ? '<div class="btns"><a class="btn btn--solid" href="' + signup + '" target="_blank" rel="noopener">' +
          txt(ev.signupLabel || "Sign up") + "</a></div>" : "") +
      "</div></article>";
  }

  function emptyState(form, last) {
    return '<div class="event-empty">' +
      "<h3>No upcoming programs right now.</h3>" +
      '<p><a href="' + esc(form) + '" target="_blank" rel="noopener">Join our email list</a> to hear about the next one.</p>' +
      (last ? '<a class="event-empty__last" href="/events/#y' + last.d.getFullYear() + '">' +
        '<span class="tag">Most recent program</span>' +
        '<span class="event-empty__title">' + txt(last.ev.title) + "</span>" +
        '<span class="event-empty__date">' + longDate(last.d) + "</span></a>" : "") +
      "</div>";
  }

  function archiveItem(e) {
    var ls = lines(e.ev.description);
    if (e.ev.place) ls.push(String(e.ev.place).trim());
    return '<article class="ev" data-c><div class="ev__date">' + shortDate(e.d) + "</div>" +
      '<div><h3 class="ev__title">' + txt(e.ev.title) + "</h3>" +
      (ls.length ? '<p class="ev__lines">' + ls.map(function (l) { return "<span>" + txt(l) + "</span>"; }).join("") + "</p>" : "") +
      "</div></article>";
  }

  // The archive's decades: 1988 to 2000 (the first page of the old site),
  // then 2001 to 2010 and so on. The one still running says "Since 2021".
  function decadeStart(y) { return y <= 2000 ? 1988 : Math.floor((y - 1) / 10) * 10 + 1; }
  function decadeLabel(start) {
    var end = start === 1988 ? 2000 : start + 9;
    return end >= today.getFullYear() ? "Since " + start : start + " to " + end;
  }

  function findDecade(root, start) {
    var dec = root.querySelector('.decade[data-start="' + start + '"]');
    if (dec) return dec;
    dec = document.createElement("section");
    dec.className = "decade";
    dec.id = "d" + start;
    dec.setAttribute("data-start", start);
    dec.setAttribute("data-c", "");
    dec.innerHTML = '<h2 class="decade__title"><span></span> <small></small></h2>';
    var before = null;
    root.querySelectorAll(".decade").forEach(function (d) {
      if (!before && +d.getAttribute("data-start") < start) before = d;
    });
    root.insertBefore(dec, before);
    var bar = document.querySelector(".decades__in");
    if (bar) {
      var chip = document.createElement("a");
      chip.href = "#d" + start;
      chip.setAttribute("data-c", "");
      bar.insertBefore(chip, before ? bar.querySelector('a[href="#' + before.id + '"]') : null);
    }
    return dec;
  }

  function findYear(root, y) {
    var el = root.querySelector('.year[data-year="' + y + '"]');
    if (el) return el;
    var dec = findDecade(root, decadeStart(y));
    el = document.createElement("section");
    el.className = "year";
    el.id = "y" + y;
    el.setAttribute("data-year", y);
    el.setAttribute("data-c", "");
    el.innerHTML = '<div class="year__num">' + y + '</div><div class="items"></div>';
    var before = null;
    dec.querySelectorAll(".year").forEach(function (yr) {
      if (!before && parseInt(yr.getAttribute("data-year"), 10) < y) before = yr;
    });
    dec.insertBefore(el, before);
    return el;
  }

  function placeInArchive(root, past) {
    // Take out what the build put in from content.json, then put back what
    // is true today. Running this twice gives the same page.
    document.querySelectorAll("[data-c]").forEach(function (el) { el.remove(); });
    past.forEach(function (e) {
      findYear(root, e.d.getFullYear()).querySelector(".items").insertAdjacentHTML("beforeend", archiveItem(e));
    });
    var end = 0;
    root.querySelectorAll(".decade").forEach(function (dec) {
      var start = +dec.getAttribute("data-start"), label = decadeLabel(start);
      var n = dec.querySelectorAll("article.ev").length;
      dec.querySelector(".decade__title span").textContent = label;
      dec.querySelector(".decade__title small").textContent = n + " program" + (n === 1 ? "" : "s");
      var chip = document.querySelector('.decades__in a[href="#d' + start + '"]');
      if (chip) chip.textContent = label;
    });
    root.querySelectorAll(".year").forEach(function (yr) {
      if (yr.querySelector("article.ev")) end = Math.max(end, parseInt(yr.getAttribute("data-year"), 10));
    });
    document.querySelectorAll("[data-archive-end]").forEach(function (el) { if (end) el.textContent = end; });
    document.querySelectorAll("[data-archive-total]").forEach(function (el) {
      el.textContent = root.querySelectorAll("article.ev").length;
    });
  }

  // ------------------------------------------------------------ apply

  function apply(c) {
    var all = (Array.isArray(c.events) ? c.events : [])
      .map(function (ev) { return { ev: ev || {}, d: parseDate(ev && ev.date) }; })
      .filter(function (e) { return e.d && e.ev.title; })
      .sort(function (a, b) { return a.d - b.d; });
    var upcoming = all.filter(function (e) { return e.d >= today; });
    var past = all.filter(function (e) { return e.d < today; });

    document.querySelectorAll("[data-upcoming]").forEach(function (box) {
      box.innerHTML = upcoming.length
        ? upcoming.map(eventCard).join("")
        : emptyState(box.getAttribute("data-form") || "", past[past.length - 1]);
    });

    var root = document.querySelector("[data-archive]");
    if (root) {
      placeInArchive(root, past);
    } else {
      // Home page: the archive's own count, plus what has moved in since.
      document.querySelectorAll("[data-archive-total][data-base]").forEach(function (el) {
        el.textContent = +el.getAttribute("data-base") + past.length;
      });
    }

    var pg = c.planningGroup, list = document.querySelector("[data-planning]");
    if (list && pg && Array.isArray(pg.members)) {
      var people = pg.members.filter(function (m) { return m && (m.first || m.last); }).slice()
        .sort(function (a, b) { return cmp(a.last, b.last) || cmp(a.first, b.first); });
      list.innerHTML = people.map(function (m) {
        var name = [m.title, m.first, m.last].map(function (s) { return String(s || "").trim(); }).filter(Boolean).join(" ");
        return "<li>" + txt(name) + (m.honorary ? "*" : "") + "</li>";
      }).join("");
      if (pg.year) document.querySelectorAll("[data-planning-year]").forEach(function (el) { el.textContent = pg.year; });
      document.querySelectorAll("[data-planning-honorary]").forEach(function (el) {
        el.hidden = !people.some(function (m) { return m.honorary; });
      });
    }

    document.dispatchEvent(new Event("wwiag:content"));
  }

  document.querySelectorAll("[data-this-year]").forEach(function (el) { el.textContent = today.getFullYear(); });

  fetch("/content.json", { cache: "no-store" })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(apply)
    .catch(function () { /* keep the HTML from the last build */ });
})();
