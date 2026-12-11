(function () {
  "use strict";
  var box = document.getElementById("quiz");
  var dataEl = document.getElementById("quiz-data");
  if (!box || !dataEl) return;
  var qs = JSON.parse(dataEl.textContent);
  var done = 0, good = 0, scoreEl;

  function norm(s) {
    return String(s).toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "")
      .replace(/[.,;:!?"'„”()]/g, " ").replace(/\s+/g, " ").trim();
  }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function feedback(card, ok, q, rightText) {
    var fb = el("div", "fb " + (ok ? "ok" : "no"));
    fb.setAttribute("role", "status");
    var head = el("strong", null, ok ? "✔ Helyes! " : "✘ Nem egészen. ");
    fb.appendChild(head);
    if (!ok && rightText) fb.appendChild(document.createTextNode("A jó válasz: " + rightText + ". "));
    if (q.explain) fb.appendChild(document.createTextNode(q.explain));
    card.appendChild(fb);
    done++; if (ok) good++;
    update();
  }
  function update() {
    scoreEl.firstChild.textContent = "Eredmény: " + good + " / " + qs.length + " jó" +
      (done === qs.length ? (good === qs.length ? " – Hibátlan! 🎉" : " – Kész! Nézd át a hibásakat.") : " (" + done + " megválaszolva)");
  }
  function choice(card, q, labels, rightIdx) {
    var btns = [];
    labels.forEach(function (lab, i) {
      var b = el("button", "opt", lab);
      b.type = "button";
      b.addEventListener("click", function () {
        btns.forEach(function (x) { x.disabled = true; });
        btns[rightIdx].classList.add("right");
        if (i !== rightIdx) b.classList.add("wrong");
        feedback(card, i === rightIdx, q, labels[rightIdx]);
      });
      btns.push(b); card.appendChild(b);
    });
  }
  function render() {
    box.innerHTML = ""; done = 0; good = 0;
    qs.forEach(function (q, n) {
      var card = el("div", "q");
      card.appendChild(el("div", "qn", (n + 1) + ". kérdés" + ({ tf: " · igaz vagy hamis?", fill: " · írd be", match: " · párosítsd" }[q.type] || "")));
      card.appendChild(el("div", "qt", q.q));
      if (q.type === "mc") {
        choice(card, q, q.options, q.answer);
      } else if (q.type === "tf") {
        choice(card, q, ["Igaz", "Hamis"], q.answer ? 0 : 1);
      } else if (q.type === "fill") {
        var row = el("div", "row");
        var inp = el("input", "fill"); inp.type = "text"; inp.autocomplete = "off"; inp.setAttribute("autocapitalize", "off");
        inp.setAttribute("aria-label", "Válasz");
        var b = el("button", "check", "Ellenőrzés"); b.type = "button";
        var go = function () {
          if (!inp.value.trim()) { inp.focus(); return; }
          var v = norm(inp.value);
          var ok = q.answers.some(function (a) { return norm(a) === v; });
          inp.disabled = true; b.disabled = true;
          inp.style.borderColor = ok ? "var(--ok)" : "var(--bad)";
          feedback(card, ok, q, q.answers[0]);
        };
        b.addEventListener("click", go);
        inp.addEventListener("keydown", function (e) { if (e.key === "Enter") go(); });
        row.appendChild(inp); row.appendChild(b); card.appendChild(row);
      } else if (q.type === "match") {
        var rights = q.pairs.map(function (p) { return p[1]; });
        var opts = rights.slice().sort(function (a, b) { return a.localeCompare(b, "hu"); });
        var sels = [];
        q.pairs.forEach(function (p, i) {
          var w = el("div", "pair");
          var id = "m" + n + "_" + i;
          var lab = el("label", null, p[0]); lab.htmlFor = id;
          var s = el("select"); s.id = id;
          var o0 = el("option", null, "– válassz –"); o0.value = ""; s.appendChild(o0);
          opts.forEach(function (r) { var o = el("option", null, r); o.value = r; s.appendChild(o); });
          w.appendChild(lab); w.appendChild(s); card.appendChild(w); sels.push(s);
        });
        var mb = el("button", "check", "Ellenőrzés"); mb.type = "button";
        mb.addEventListener("click", function () {
          if (sels.some(function (s) { return !s.value; })) { alert("Minden sorhoz válassz valamit!"); return; }
          var ok = true;
          sels.forEach(function (s, i) {
            var r = s.value === rights[i]; if (!r) ok = false;
            s.style.borderColor = r ? "var(--ok)" : "var(--bad)"; s.disabled = true;
          });
          mb.disabled = true;
          feedback(card, ok, q, ok ? "" : q.pairs.map(function (p) { return p[0] + " → " + p[1]; }).join("; "));
        });
        card.appendChild(mb);
      }
      box.appendChild(card);
    });
    scoreEl = el("div", "score");
    scoreEl.appendChild(el("span", null, ""));
    var r = el("button", "reset", "↺ Újrakezdés"); r.type = "button";
    r.addEventListener("click", function () { render(); box.scrollIntoView({ behavior: "smooth" }); });
    scoreEl.appendChild(r);
    box.appendChild(scoreEl);
    update();
  }
  render();
})();
