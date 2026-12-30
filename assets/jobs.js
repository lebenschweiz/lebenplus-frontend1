/* lebenplus-jobs.ch – Liste, Suche, Detail und Bewerbungs-Anfrage.
   Einstellungen kommen aus <body data-feed data-mode data-cat>.
   Bewerbungen gehen an die Lebenplus-App (Versand über Brevo), nicht mehr
   über EmailJS/Gmail. */
(function () {
  "use strict";

  var API = "https://app.lebenplus-community.ch/api/jobs-bewerbung";
  var TEAM = "lebenschweizconsulting@gmail.com";
  var PAGE = 25;
  var MAX_FILE = 5 * 1024 * 1024;

  var body = document.body;
  var feed = body.getAttribute("data-feed");
  var mode = body.getAttribute("data-mode") || "apply"; // apply = Anfrage-Formular, link = Original-Inserat
  var cat = body.getAttribute("data-cat") || "";

  var $ = function (id) { return document.getElementById(id); };
  var listEl = $("list"), countEl = $("count"), moreBtn = $("more"), qEl = $("q"), ortEl = $("ort"), sortEl = $("sort");

  var all = [], filtered = [], shown = 0, newest = 0;

  var ICON = {
    pin: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>',
    cal: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>',
    money: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="20" height="14" x="2" y="5" rx="2"/><path d="M2 10h20"/></svg>',
    arrow: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M12 5l7 7-7 7"/></svg>',
    ext: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 3h6v6M10 14 21 3M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/></svg>',
  };

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function norm(s) {
    return String(s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  }
  function time(d) { var t = Date.parse(d); return isNaN(t) ? 0 : t; }
  function fmtDate(t) {
    return t ? new Date(t).toLocaleDateString("de-CH", { day: "2-digit", month: "2-digit", year: "numeric" }) : "";
  }
  function safeUrl(u) { return /^https?:\/\//i.test(u || "") ? u : ""; }
  // Merkmale aus Titel und Text ableiten (Careerjet liefert keine eigenen Felder dafür)
  var LANGS = [["deutsch", "Deutsch"], ["englisch", "Englisch"], ["english", "Englisch"], ["französisch", "Französisch"], ["franzosisch", "Französisch"], ["français", "Französisch"], ["italienisch", "Italienisch"]];
  function tags(j) {
    var t = String(j.title || "") + "\n" + String(j.text || "");
    var low = t.toLowerCase(), out = [];
    var m = t.match(/(\d{2,3})\s*(?:%\s*)?(?:-|–|bis)\s*(\d{2,3})\s*%/) || t.match(/\b(\d{2,3})\s*%/);
    if (m) {
      var a = +m[1], b = m[2] ? +m[2] : 0;
      if (a >= 10 && a <= 100 && (!b || (b >= a && b <= 100))) out.push("Pensum " + a + (b && b !== a ? "–" + b : "") + " %");
    }
    if (/\b(praktikum|praktikant|internship)/i.test(low)) out.push("Praktikum");
    else if (/\b(lehrstelle|lernende[rn]?|ausbildungsplatz)\b/i.test(low)) out.push("Lehrstelle");
    else if (/(temporär|temporaer|befristet|temporary|freelance)/i.test(low)) out.push("Temporär / befristet");
    else if (/(festanstellung|unbefristet|permanent)/i.test(low)) out.push("Festanstellung");
    if (/(home.?office|remote|hybrid)/i.test(low)) out.push("Homeoffice möglich");
    var e = t.match(/(\d{1,2})\s*\+?\s*(?:-\s*\d+\s*)?jahre?n?\s*(?:\w+\s+){0,3}(?:berufs)?erfahrung/i) || t.match(/(\d{1,2})\+?\s*years?\s+(?:of\s+)?experience/i);
    if (e && +e[1] > 0 && +e[1] < 30) out.push("ab " + e[1] + " J. Erfahrung");
    var langs = [];
    LANGS.forEach(function (l) { if (low.indexOf(l[0]) !== -1 && langs.indexOf(l[1]) === -1) langs.push(l[1]); });
    if (langs.length) out.push(langs.join(", "));
    return out;
  }
  // Careerjet-Auszüge beginnen oft mit dem (mehrfach wiederholten) Titel: den weglassen.
  function tidy(text, title) {
    var t = String(text || "").replace(/\s*\.\.\.\s*/g, " … ").trim();
    var words = {};
    String(title || "").toLowerCase().split(/[\s/,()]+/).forEach(function (w) { if (w) words[w] = 1; });
    var parts = t.split(/\s+/), i = 0;
    while (i < parts.length) {
      var w = parts[i].toLowerCase().replace(/^[("]+|[)",:]+$/g, "");
      if (!w || words[w] || /^(\(?[mwfdx]\/[mwfdx](\/[mwfdx])?\)?|\d{1,3}%?|[-–:%()|…/&+]+|\(a\)|:in|\*in|in)$/.test(parts[i].toLowerCase()) || /^\d{1,3}%$/.test(w)) i++;
      else break;
    }
    var out = parts.slice(i).join(" ").replace(/^[\s…:,–-]+/, "");
    if (/^[a-zäöü]/.test(out)) out = "… " + out;
    return out && !/[.!?…]$/.test(out) ? out + " …" : out;
  }
  function salary(j) {
    var per = { Y: "pro Jahr", M: "pro Monat", W: "pro Woche", D: "pro Tag", H: "pro Stunde" }[j.stype] || "";
    var cur = j.scur || "CHF";
    var f = function (n) { return Math.round(+n).toLocaleString("de-CH"); };
    if (j.smin && j.smax && +j.smax > +j.smin) return cur + " " + f(j.smin) + " – " + f(j.smax) + (per ? " " + per : "");
    if (j.smin || j.smax) return cur + " " + f(j.smin || j.smax) + (per ? " " + per : "");
    return j.salary || "";
  }

  function initial(s) { var m = String(s || "").match(/[A-Za-zÀ-ÿ0-9]/); return m ? m[0].toUpperCase() : "•"; }

  // ---------- Laden ----------
  function load() {
    listEl.innerHTML = '<div class="skeleton"></div><div class="skeleton"></div><div class="skeleton"></div>';
    fetch(feed + "?t=" + Math.floor(Date.now() / 36e5), { cache: "no-cache" })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (data) {
        var seen = {};
        all = (data.jobs || []).filter(function (j) {
          // Gleiche Stelle kommt oft mehrfach (verschiedene Tracking-Links): nur einmal zeigen.
          var k = norm([j.title, j.company, j.locations].join("|"));
          if (seen[k]) return false;
          seen[k] = 1;
          return true;
        }).map(function (j) {
          j._t = time(j.date);
          j.text = tidy(j.text, j.title);
          j._s = norm([j.title, j.company, j.locations, j.text].join(" "));
          j._tags = tags(j);
          j._sal = salary(j);
          j._l = norm(j.locations);
          return j;
        });
        newest = all.reduce(function (m, j) { return Math.max(m, j._t); }, 0);
        $("total").textContent = all.length.toLocaleString("de-CH");
        $("updated").textContent = data.updated ? String(data.updated).split(" ")[0] : "–";
        buildChips();
        readUrl();
        apply();
      })
      .catch(function () {
        countEl.textContent = "";
        listEl.innerHTML = stateHtml("Die Stellen konnten nicht geladen werden", "Bitte lade die Seite neu. Klappt es weiterhin nicht, findest du in der Lebenplus-App weitere Hilfen zur Jobsuche.", true);
      });
  }

  function buildChips() {
    var box = $("chips");
    if (!box || !all.length) return;
    var count = {};
    all.forEach(function (j) {
      var city = String(j.locations || "").split(/,| - /)[0].trim();
      if (city && city !== "Schweiz") count[city] = (count[city] || 0) + 1;
    });
    var top = Object.keys(count).sort(function (a, b) { return count[b] - count[a]; }).slice(0, 7);
    box.innerHTML = top.map(function (c) {
      return '<button type="button" class="chip" data-city="' + esc(c) + '" aria-pressed="false">' + esc(c) + "</button>";
    }).join("");
    box.addEventListener("click", function (e) {
      var b = e.target.closest(".chip");
      if (!b) return;
      ortEl.value = b.getAttribute("aria-pressed") === "true" ? "" : b.getAttribute("data-city");
      apply(true);
    });
  }

  // ---------- Filtern ----------
  function readUrl() {
    var p = new URLSearchParams(location.search);
    if (p.get("q")) qEl.value = p.get("q");
    if (p.get("ort")) ortEl.value = p.get("ort");
  }
  function writeUrl() {
    var p = new URLSearchParams();
    if (qEl.value.trim()) p.set("q", qEl.value.trim());
    if (ortEl.value.trim()) p.set("ort", ortEl.value.trim());
    var s = p.toString();
    history.replaceState(null, "", location.pathname + (s ? "?" + s : ""));
  }

  function apply(fromUser) {
    var words = norm(qEl.value).split(/\s+/).filter(Boolean);
    var ort = norm(ortEl.value.trim());
    filtered = all.filter(function (j) {
      if (ort && j._l.indexOf(ort) === -1) return false;
      for (var i = 0; i < words.length; i++) if (j._s.indexOf(words[i]) === -1) return false;
      return true;
    });
    var sort = sortEl ? sortEl.value : "neu";
    filtered.sort(sort === "az"
      ? function (a, b) { return String(a.title).localeCompare(String(b.title), "de"); }
      : function (a, b) { return b._t - a._t; });

    document.querySelectorAll(".chip").forEach(function (c) {
      c.setAttribute("aria-pressed", String(norm(c.getAttribute("data-city")) === ort));
    });
    countEl.textContent = filtered.length.toLocaleString("de-CH") + (filtered.length === 1 ? " Stelle" : " Stellen");
    shown = 0;
    listEl.innerHTML = "";
    if (fromUser) writeUrl();
    if (!all.length) {
      listEl.innerHTML = stateHtml("Gerade sind hier keine Stellen online", "Wir aktualisieren die Liste jede Woche. Schau bald wieder vorbei – oder bereite in der Zwischenzeit deine Bewerbung mit der Lebenplus-App vor.", true);
      moreBtn.hidden = true;
      return;
    }
    if (!filtered.length) {
      listEl.innerHTML = stateHtml("Keine passenden Stellen", "Versuch es mit einem anderen Stichwort oder lass den Ort leer.", false, true);
      moreBtn.hidden = true;
      return;
    }
    more();
  }

  function more() {
    var next = filtered.slice(shown, shown + PAGE);
    listEl.insertAdjacentHTML("beforeend", next.map(function (j, k) { return card(j, shown + k); }).join(""));
    shown += next.length;
    moreBtn.hidden = shown >= filtered.length;
    moreBtn.textContent = "Weitere Stellen laden (" + (filtered.length - shown).toLocaleString("de-CH") + ")";
  }

  function card(j, i) {
    var isNew = newest && j._t && newest - j._t < 3 * 864e5;
    var facts =
      "<span>" + ICON.pin + esc(j.locations || "Schweiz") + "</span>" +
      (j._t ? "<span>" + ICON.cal + fmtDate(j._t) + "</span>" : "") +
      (j._sal ? "<span>" + ICON.money + esc(j._sal) + "</span>" : "") +
      (isNew ? '<span class="new">Neu</span>' : "");
    var tagHtml = j._tags.length ? '<div class="tags">' + j._tags.slice(0, 3).map(function (t) { return "<span>" + esc(t) + "</span>"; }).join("") + "</div>" : "";
    var excerpt = j.text ? '<p class="excerpt">' + esc(j.text.replace(/\n/g, " ")) + "</p>" : "";
    var inner =
      '<div class="logo" aria-hidden="true">' + esc(initial(j.company)) + "</div>" +
      "<div><h3>" + esc(j.title) + '</h3><div class="co">' + esc(j.company || "Unternehmen") + "</div>" + excerpt + tagHtml + '<div class="facts">' + facts + "</div></div>" +
      '<span class="go">' + (mode === "link" ? "Inserat " + ICON.ext : "Details " + ICON.arrow) + "</span>";
    var url = safeUrl(j.url);
    if (mode === "link" && url) {
      return '<a class="card" href="' + esc(url) + '" target="_blank" rel="noopener noreferrer nofollow">' + inner + "</a>";
    }
    return '<button type="button" class="card" data-i="' + i + '">' + inner + "</button>";
  }

  function stateHtml(title, text, promo, reset) {
    return '<div class="state"><h3>' + esc(title) + "</h3><p>" + esc(text) + '</p><div class="btns">' +
      (reset ? '<button type="button" class="btn btn-ghost" data-reset>Suche zurücksetzen</button>' : "") +
      (promo ? '<a class="btn btn-gold" href="https://app.lebenplus-community.ch">Zur Lebenplus-App</a>' : "") +
      "</div></div>";
  }

  // ---------- Detail + Anfrage ----------
  var dlg = $("sheet"), form = $("applyForm"), current = null;

  function open(j) {
    current = j;
    $("dLogo").textContent = initial(j.company);
    $("dTitle").textContent = j.title || "";
    $("dCo").textContent = j.company || "";
    $("dPills").innerHTML =
      '<span class="pill">' + ICON.pin + esc(j.locations || "Schweiz") + "</span>" +
      (j._t ? '<span class="pill">' + ICON.cal + "ausgeschrieben am " + fmtDate(j._t) + "</span>" : "") +
      (j._sal ? '<span class="pill">' + ICON.money + esc(j._sal) + "</span>" : "") +
      j._tags.map(function (t) { return '<span class="pill">' + esc(t) + "</span>"; }).join("");
    var d = $("dText");
    if (j.text) {
      d.hidden = false;
      d.querySelector("div").textContent = j.text;
    } else d.hidden = true;
    form.reset();
    form.hidden = false;
    $("done").hidden = true;
    $("formErr").hidden = true;
    fileLabel();
    if (dlg.showModal) dlg.showModal(); else dlg.setAttribute("open", "");
    dlg.querySelector(".sheet-inner").scrollTop = 0;
    document.documentElement.style.overflow = "hidden";
  }
  function close() {
    if (dlg.close) dlg.close(); else dlg.removeAttribute("open");
  }
  if (dlg) {
    dlg.addEventListener("close", function () { document.documentElement.style.overflow = ""; });
    dlg.addEventListener("click", function (e) { if (e.target === dlg) close(); });
    dlg.querySelectorAll("[data-close]").forEach(function (b) { b.addEventListener("click", close); });
  }

  function fileLabel() {
    var input = form.querySelector("input[type=file]");
    var f = input.files && input.files[0];
    var box = input.closest(".file");
    box.classList.toggle("has", !!f);
    box.querySelector("span").textContent = f ? "📎 " + f.name : "Lebenslauf auswählen (PDF oder Word, max. 5 MB)";
  }

  function showErr(t) {
    var e = $("formErr");
    e.textContent = t;
    e.hidden = false;
    e.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }

  if (form) {
    form.querySelector("input[type=file]").addEventListener("change", function () {
      var f = this.files && this.files[0];
      if (f && f.size > MAX_FILE) { this.value = ""; showErr("Die Datei ist grösser als 5 MB. Bitte eine kleinere Datei wählen."); }
      else if (f && !/\.(pdf|docx?)$/i.test(f.name)) { this.value = ""; showErr("Bitte nur PDF oder Word (DOC/DOCX)."); }
      else $("formErr").hidden = true;
      fileLabel();
    });

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!current) return;
      $("formErr").hidden = true;
      var fd = new FormData(form);
      fd.set("stelle", current.title || "");
      fd.set("unternehmen", current.company || "");
      fd.set("ort", current.locations || "");
      fd.set("kategorie", cat);
      fd.set("link", safeUrl(current.url));
      var btn = $("submitBtn");
      btn.disabled = true;
      btn.textContent = "Wird gesendet …";
      fetch(API, { method: "POST", body: fd })
        .then(function (r) {
          return r.json().catch(function () { return {}; }).then(function (d) {
            if (!r.ok || !d.ok) throw new Error(d.error || "Das Senden hat leider nicht geklappt.");
          });
        })
        .then(function () {
          form.hidden = true;
          $("done").hidden = false;
          dlg.querySelector(".sheet-inner").scrollTop = 0;
        })
        .catch(function (err) {
          var m = err && err.message && !/fetch|network|load failed/i.test(err.message)
            ? err.message
            : "Keine Verbindung. Bitte prüfe dein Internet und versuch es nochmal – oder schreib uns an " + TEAM + ".";
          showErr(m);
        })
        .then(function () {
          btn.disabled = false;
          btn.textContent = "Anfrage senden";
        });
    });
  }

  // ---------- Ereignisse ----------
  var timer;
  function later() { clearTimeout(timer); timer = setTimeout(function () { apply(true); }, 180); }
  qEl.addEventListener("input", later);
  ortEl.addEventListener("input", later);
  if (sortEl) sortEl.addEventListener("change", function () { apply(); });
  $("searchForm").addEventListener("submit", function (e) {
    e.preventDefault();
    apply(true);
    document.querySelector(".results").scrollIntoView({ behavior: "smooth" });
    if (document.activeElement) document.activeElement.blur();
  });
  moreBtn.addEventListener("click", more);
  listEl.addEventListener("click", function (e) {
    if (e.target.closest("[data-reset]")) { qEl.value = ""; ortEl.value = ""; apply(true); return; }
    var c = e.target.closest("button.card");
    if (c) open(filtered[+c.getAttribute("data-i")]);
  });

  load();
})();
