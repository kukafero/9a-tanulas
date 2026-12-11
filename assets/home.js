(function () {
  "use strict";
  function inline(id) { var e = document.getElementById(id); return e ? JSON.parse(e.textContent) : null; }
  var NAP = ["vasárnap", "hétfő", "kedd", "szerda", "csütörtök", "péntek", "szombat"];
  var HO = ["január", "február", "március", "április", "május", "június", "július", "augusztus", "szeptember", "október", "november", "december"];
  function ymd(s) { var p = s.split("-"); return new Date(+p[0], +p[1] - 1, +p[2]); }
  function monday(d) { var x = new Date(d.getFullYear(), d.getMonth(), d.getDate()); var wd = (x.getDay() + 6) % 7; x.setDate(x.getDate() - wd); return x; }
  function weekType(cfg, d) {
    var weeks = Math.round((monday(d) - ymd(cfg.anchor)) / (7 * 864e5));
    var even = ((weeks % 2) + 2) % 2 === 0;
    var other = cfg.anchorWeek === "A" ? "B" : "A";
    return even ? cfg.anchorWeek : other;
  }
  function lessons(cfg, d) {
    var w = weekType(cfg, d), day = cfg.weeks[w][String(d.getDay())];
    if (!day) return null;
    var idx = []; day.forEach(function (s, i) { if (s) idx.push(i); });
    if (!idx.length) return null;
    var first = cfg.slots[idx[0]].split("–")[0], last = cfg.slots[idx[idx.length - 1]].split("–")[1];
    var subj = []; idx.forEach(function (i) { if (subj.indexOf(day[i]) < 0) subj.push(day[i]); });
    return { week: w, start: first, end: last, subjects: subj };
  }
  function mins(hm) { var p = hm.split(":"); return +p[0] * 60 + +p[1]; }
  function fmt(d) { return d.getFullYear() + ". " + HO[d.getMonth()] + " " + d.getDate() + "., " + NAP[d.getDay()]; }
  function el(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  function renderWeek(cfg) {
    var box = document.getElementById("week-box");
    if (!box || !cfg) return;
    var now = new Date(), w = weekType(cfg, now), today = lessons(cfg, now);
    var nowM = now.getHours() * 60 + now.getMinutes();
    var html = '<p class="wk">Most <strong class="wk-' + w + '">' + w + '-hét</strong> van.</p>';
    var daysA = Object.keys(cfg.weeks[w]).map(function (k) { return NAP[+k]; }).join(", ");
    html += '<p>Ezen a héten órák: <strong>' + daysA + '</strong>, 16:00-tól.</p>';
    var startSearch = 1;
    if (today) {
      if (nowM < mins(today.end)) {
        html += '<div class="today yes">✅ <strong>Ma van óra</strong> (' + today.start + '–' + today.end + '): ' + esc(today.subjects.join(", ")) + '</div>';
        startSearch = 1;
      } else {
        html += '<div class="today no">Ma volt óra, már véget ért (' + today.start + '–' + today.end + ').</div>';
      }
    } else {
      html += '<div class="today no">❌ <strong>Ma nincs óra.</strong></div>';
    }
    for (var i = startSearch; i < 28; i++) {
      var d = new Date(now.getFullYear(), now.getMonth(), now.getDate() + i), l = lessons(cfg, d);
      if (l) { html += '<p>Következő óranap: <strong>' + fmt(d) + '</strong> (' + l.week + '-hét), ' + l.start + '–' + l.end + ': ' + esc(l.subjects.join(", ")) + '</p>'; break; }
    }
    box.innerHTML = html;
    var cur = document.getElementById("het-" + w);
    if (cur) { cur.classList.add("current"); var h = cur.querySelector("h2"); if (h) h.textContent += " – ez a hét"; }
  }

  var LABEL = { "orarend-valtozas": "Órarend-változás", "hatarido": "Határidő", "kozlemeny": "Közlemény", "dolgozat": "Dolgozat" };
  function hdate(s) { var d = ymd(s); return d.getFullYear() + ". " + HO[d.getMonth()] + " " + d.getDate() + "."; }
  function renderHirek(list) {
    var ul = document.getElementById("hir-list");
    if (!ul || !list) return;
    list = list.slice().sort(function (a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : 0; });
    ul.innerHTML = "";
    list.forEach(function (h) {
      var li = el("li", "hir t-" + h.type);
      li.setAttribute("data-type", h.type);
      li.innerHTML = '<span class="h-meta">' + hdate(h.date) + ' · ' + (LABEL[h.type] || esc(h.type)) + '</span><strong class="h-title">' + esc(h.title) + '</strong><span class="h-text">' + esc(h.text) +
        (h.link ? ' <a href="' + esc(h.link) + '">Részletek →</a>' : "") + '</span>';
      ul.appendChild(li);
    });
    applyFilter();
  }
  var current = "";
  function applyFilter() {
    var ul = document.getElementById("hir-list"); if (!ul) return;
    var shown = 0;
    [].forEach.call(ul.querySelectorAll("li.hir"), function (li) { var ok = !current || li.getAttribute("data-type") === current; li.hidden = !ok; if (ok) shown++; });
    var empty = ul.querySelector(".empty");
    if (!shown) { if (!empty) { empty = el("li", "empty", "Ebben a csoportban most nincs bejegyzés."); ul.appendChild(empty); } }
    else if (empty) empty.remove();
  }
  [].forEach.call(document.querySelectorAll(".chip"), function (b) {
    b.addEventListener("click", function () {
      current = b.getAttribute("data-filter") || "";
      [].forEach.call(document.querySelectorAll(".chip"), function (x) { x.classList.toggle("on", x === b); x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
      applyFilter();
    });
  });

  var cfg = inline("orarend-data"), hirek = inline("hirek-data");
  renderWeek(cfg); applyFilter();
  // Frissebb adat a data/ mappából (ha elérhető; helyi fájlként megnyitva a beágyazott adat marad).
  if (window.fetch && location.protocol !== "file:") {
    fetch("data/orarend.json", { cache: "no-cache" }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) { if (j) renderWeek(j); }).catch(function () {});
    if (hirek) fetch("data/hirek.json", { cache: "no-cache" }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) { if (j) renderHirek(j); }).catch(function () {});
  }
})();
