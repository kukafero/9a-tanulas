#!/usr/bin/env python3
"""Statikus oldalak előállítása a content/*.json fájlokból.
Futtatás a tároló gyökeréből:  python3 tools/build.py
Csak a Python 3 alapcsomagja kell hozzá, semmi más."""
import json, os, glob, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPDATED = "2026. december 11."
TODAY = "2026-12-11"  # ehhez képest jelöli a lejárt határidőket

SUBJECTS = [
    ("magyar", "Magyar nyelv és irodalom", "📖"),
    ("tortenelem", "Történelem", "🏰"),
    ("angol", "Angol", "🇬🇧"),
    ("biologia", "Biológia", "🧬"),
    ("matek", "Matematika", "➗"),
    ("fizika", "Fizika", "⚙️"),
]
SUBJ = {k: (n, i) for k, n, i in SUBJECTS}
HONAP = ["január", "február", "március", "április", "május", "június", "július",
         "augusztus", "szeptember", "október", "november", "december"]

def hdate(d):
    y, m, dd = d.split("-")
    return f"{y}. {HONAP[int(m)-1]} {int(dd)}."

def esc(s):
    return html.escape(s, quote=True)

def head(title, css):
    return f"""<!doctype html>
<html lang="hu">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#121417">
<title>{esc(title)}</title>
<link rel="stylesheet" href="{css}">
<link rel="icon" href="{css.replace('style.css', 'favicon.svg')}" type="image/svg+xml">
<script data-goatcounter="https://9a-tanulas.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</head>
<body>
"""

def load():
    topics = []
    for f in sorted(glob.glob(os.path.join(ROOT, "content", "*.json"))):
        with open(f, encoding="utf-8") as fh:
            topics.append(json.load(fh))
    topics.sort(key=lambda t: (t["date"], t["id"]))
    return topics

def topic_page(t):
    sname, sicon = SUBJ[t["subject"]]
    o = [head(f'{t["title"]} – 9. osztály tanulás', "../assets/style.css")]
    o.append('<a class="skip" href="#mirol">Ugrás a tartalomra</a>')
    o.append('<header class="top"><a class="btn back" href="../index.html">← Főoldal</a></header>')
    o.append('<main>')
    o.append(f'<p class="badge">{sicon} {esc(sname)} · {hdate(t["date"])}</p>')
    o.append(f'<h1>{esc(t["title"])}</h1>')
    if t.get("lead"):
        o.append(f'<p class="lead">{t["lead"]}</p>')
    if t.get("deadline"):
        d = t["deadline"]
        o.append(f'<div class="deadline"><strong>⏰ Határidő: {hdate(d["date"])}</strong><br>{d["text"]}</div>')
    nav = ['<a class="btn" href="#mirol">Miről szól?</a>', '<a class="btn" href="#gyakorlas">Gyakorlás</a>']
    if t.get("homework"):
        nav.append(f'<a class="btn" href="#hazi">{esc(t["homework"].get("nav", "Segítség a házihoz"))}</a>')
    o.append('<nav class="jump" aria-label="Részek">' + "".join(nav) + '</nav>')
    # Miről szól
    o.append('<section id="mirol"><h2>Miről szól?</h2>')
    for s in t.get("sections", []):
        o.append(f'<h3>{esc(s["h"])}</h3>{s["html"]}')
    if t.get("terms"):
        o.append('<h3>Fontos fogalmak</h3><dl class="terms">')
        for term, d in t["terms"]:
            o.append(f'<dt>{esc(term)}</dt><dd>{d}</dd>')
        o.append('</dl>')
    if t.get("remember"):
        o.append('<div class="remember"><h3>Ezt jegyezd meg!</h3><ul>')
        o.extend(f'<li>{x}</li>' for x in t["remember"])
        o.append('</ul></div>')
    if t.get("links"):
        o.append('<h3>Hasznos linkek</h3><ul class="links">')
        o.extend(f'<li><a href="{esc(l["href"])}" rel="noopener">{esc(l["text"])}</a></li>' for l in t["links"])
        o.append('</ul>')
    o.append('</section>')
    # Gyakorlás
    o.append('<section id="gyakorlas"><h2>Gyakorlás</h2>')
    o.append('<p class="hint">Válaszolj a kérdésekre! Rögtön látod, jó-e, és miért. Bármikor újrakezdheted.</p>')
    o.append('<div id="quiz" class="quiz"><noscript>A gyakorláshoz a böngészőben a JavaScriptnek bekapcsolva kell lennie.</noscript></div>')
    qjson = json.dumps(t["quiz"], ensure_ascii=False).replace("</", "<\\/")
    o.append(f'<script type="application/json" id="quiz-data">{qjson}</script>')
    o.append('</section>')
    # Házi
    hw = t.get("homework")
    if hw:
        o.append(f'<section id="hazi"><h2>{esc(hw.get("title", "Segítség a házi feladathoz"))}</h2>')
        note = hw.get("note") or ('✍️ <strong>Fontos:</strong> a tanár <strong>kézzel írt</strong> megoldást kér. '
                 'Ez az oldal csak abban segít, hogy megértsd a feladatot. Olvasd el, gondold végig, aztán '
                 '<strong>a saját szavaiddal, kézzel</strong> írd le a füzetedbe vagy a feladatlapra. Ne másold ki és ne nyomtasd ki beadásra.')
        o.append(f'<div class="handwrite">{note}</div>')
        if hw.get("intro"):
            o.append(f'<p>{hw["intro"]}</p>')
        for k in hw["tasks"]:
            o.append('<article class="task">')
            o.append(f'<h3>{esc(k["n"])}</h3>')
            if k.get("ask"):
                o.append(f'<p><strong>Mit kérdeznek?</strong> {k["ask"]}</p>')
            if k.get("how"):
                o.append(f'<p><strong>Hogyan fogj hozzá?</strong> {k["how"]}</p>')
            if k.get("hints"):
                o.append('<ul class="hints">' + "".join(f'<li>{h}</li>' for h in k["hints"]) + '</ul>')
            if k.get("steps"):
                o.append(f'<details><summary>A megoldás menete (csak ha elakadtál)</summary><div class="steps">{k["steps"]}</div></details>')
            o.append('</article>')
        o.append('</section>')
    o.append('<p class="bottomnav"><a class="btn back" href="../index.html">← Vissza a főoldalra</a> <a class="btn" href="#">↑ Az oldal tetejére</a></p>')
    o.append('</main>')
    o.append('<footer><p>Nem hivatalos, saját készítésű tanulási segédlet. Ha hibát találsz, szólj!</p></footer>')
    o.append('<script src="../assets/quiz.js"></script>\n</body>\n</html>\n')
    return "\n".join(o)

TYPE_LABEL = {"orarend-valtozas": "Órarend-változás", "hatarido": "Határidő", "kozlemeny": "Közlemény", "dolgozat": "Dolgozat"}
NAPOK = {1: "hétfő", 2: "kedd", 3: "szerda", 4: "csütörtök", 5: "péntek", 6: "szombat", 7: "vasárnap"}

def load_json(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as fh:
        return json.load(fh)

def inline_json(el_id, data):
    s = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/json" id="{el_id}">{s}</script>'

def hirek_items(hirek, only=None):
    items = sorted(hirek, key=lambda h: h["date"], reverse=True)
    if only:
        items = [h for h in items if h["type"] == only]
    o = []
    for h in items:
        link = f' <a href="{esc(h["link"])}">Részletek →</a>' if h.get("link") else ""
        o.append(f'<li class="hir t-{esc(h["type"])}" data-type="{esc(h["type"])}"><span class="h-meta">{hdate(h["date"])} · '
                 f'{TYPE_LABEL.get(h["type"], h["type"])}</span><strong class="h-title">{esc(h["title"])}</strong>'
                 f'<span class="h-text">{esc(h["text"])}{link}</span></li>')
    return "\n".join(o) or "<li>Nincs bejegyzés.</li>"

def week_card():
    return ('<section id="ezen-a-heten" class="week" aria-live="polite"><h2>📅 Ezen a héten</h2>'
            '<div id="week-box"><p>Az órarend kiszámításához a JavaScriptnek bekapcsolva kell lennie. '
            'Nézd meg az <a href="orarend.html">órarendet</a>.</p></div>'
            '<p class="small">Az A/B hét automatikusan számolódik. Szünetek és ünnepek eltolhatják a sorrendet – '
            '<strong>mindig az osztálycsoportban megírt információ a döntő.</strong></p>'
            '<a class="btn" href="orarend.html">🗓️ Teljes órarend</a></section>')

def index_page(topics, hirek, orarend):
    o = [head("9. osztály – tanulási segédlet", "assets/style.css")]
    o.append('<main>')
    o.append('<h1>9. osztály – tanulási segédlet</h1>')
    o.append('<p class="lead">Az órai anyagok egyszerű magyarázattal, gyakorló kérdésekkel és segítséggel a házi feladathoz. '
             'Felnőtt tanulóknak, telefonon is kényelmesen.</p>')
    o.append('<div class="handwrite">✍️ A házi feladatokat <strong>kézzel</strong> kell megírni. Ez az oldal a megértésben segít, nem beadásra való.</div>')
    o.append('<nav class="jump" aria-label="Gyors elérés"><a class="btn" href="#ezen-a-heten">📅 Ezen a héten</a>'
             '<a class="btn" href="#hirek">📰 Hírek</a><a class="btn" href="#hataridok">⏰ Határidők</a>'
             '<a class="btn" href="#tantargyak">📚 Tantárgyak</a><a class="btn" href="orarend.html">🗓️ Órarend</a><a class="btn" href="9a-tanulas.apk" download>📱 Android app (APK)</a></nav>')
    o.append(week_card())
    # Hírek
    o.append('<section id="hirek"><h2>📰 Közérdekű infók, hírek</h2>')
    o.append('<div class="filters" role="group" aria-label="Szűrés típus szerint">'
             '<button type="button" class="chip on" data-filter="">Mind</button>' +
             "".join(f'<button type="button" class="chip" data-filter="{k}">{v}</button>' for k, v in TYPE_LABEL.items()) +
             '</div>')
    o.append(f'<ul id="hir-list" class="hir-list">{hirek_items(hirek)}</ul></section>')
    dls = sorted([t for t in topics if t.get("deadline")], key=lambda t: t["deadline"]["date"])
    o.append('<section id="hataridok"><h2>⏰ Határidők</h2><ul class="dl-list">')
    for t in dls:
        d = t["deadline"]
        past = ' class="past"' if d["date"] < TODAY else ""
        note = " (lejárt)" if past else ""
        o.append(f'<li{past}><span class="dl-date">{hdate(d["date"])}{note}</span> '
                 f'<a href="{esc(t["page"])}">{esc(SUBJ[t["subject"]][0])}: {esc(t["title"])}</a>'
                 f'<span class="dl-note">{d.get("short", "")}</span></li>')
    o.append('</ul></section>')
    o.append('<h2 id="tantargyak">📚 Tantárgyak</h2>')
    o.append('<nav class="jump" aria-label="Tantárgyak">' + "".join(
        f'<a class="btn" href="#{k}">{i} {esc(n.split(" ")[0])}</a>' for k, n, i in SUBJECTS
        if any(t["subject"] == k for t in topics)) + '</nav>')
    for k, n, i in SUBJECTS:
        ts = [t for t in topics if t["subject"] == k]
        if not ts:
            continue
        o.append(f'<section id="{k}"><h3 class="subj">{i} {esc(n)}</h3><ul class="topics">')
        for t in sorted(ts, key=lambda t: (t["date"], t["id"]), reverse=True):
            tag = ' <span class="tag">házi</span>' if t.get("homework") else ""
            o.append(f'<li><a class="card" href="{esc(t["page"])}"><span class="t-title">{esc(t["title"])}{tag}</span>'
                     f'<span class="t-date">{hdate(t["date"])}</span></a></li>')
        o.append('</ul>')
        if k == "biologia":
            o.append('<p><strong>A tankönyv leckéi (nkp.hu):</strong></p><ul class="links">')
            for j, l in enumerate(["lecke_02_004", "lecke_02_05", "lecke_02_006", "lecke_02_008"], 1):
                o.append(f'<li><a href="https://www.nkp.hu/tankonyv/biologia_9_10_i_nat2020_b/{l}" rel="noopener">Biológia 9–10. tankönyv – {j}. lecke ({l})</a></li>')
            o.append('</ul>')
        o.append('</section>')
    o.append(f'<p class="updated">Utoljára frissítve: {UPDATED}</p>')
    o.append('</main>')
    o.append('<footer><p>Nem hivatalos, saját készítésű tanulási segédlet az órai anyagok alapján.</p></footer>')
    o.append(inline_json("orarend-data", orarend))
    o.append(inline_json("hirek-data", hirek))
    o.append('<script src="assets/home.js"></script>\n</body>\n</html>\n')
    return "\n".join(o)

def orarend_page(hirek, orarend):
    o = [head("Órarend – 9. osztály", "assets/style.css")]
    o.append('<header class="top"><a class="btn back" href="index.html">← Főoldal</a></header>')
    o.append('<main><h1>🗓️ Órarend</h1>')
    o.append('<p class="lead">Az órák 16:00 és 20:10 között vannak, kéthetente váltakozva: <strong>A-hét</strong> és <strong>B-hét</strong>. '
             'A tantárgyak az osztálynak küldött hivatalos órarend alapján.</p>')
    o.append(week_card().replace('<a class="btn" href="orarend.html">🗓️ Teljes órarend</a>', ''))
    for w in ("A", "B"):
        days = sorted(orarend["weeks"][w].keys(), key=int)
        o.append(f'<section id="het-{w}" class="tt"><h2>{w}-hét</h2><div class="tbl"><table class="timetable"><tr><th>Idő</th>' +
                 "".join(f'<th>{NAPOK[int(d)].capitalize()}</th>' for d in days) + '</tr>')
        for i, slot in enumerate(orarend["slots"]):
            o.append(f'<tr><td class="slot">{slot}</td>' + "".join(
                f'<td>{esc(orarend["weeks"][w][d][i]) or "–"}</td>' for d in days) + '</tr>')
        o.append('</table></div></section>')
    o.append('<p class="small">Szünetek, ünnepek és elmaradó órák miatt változhat. Mindig az osztálycsoportban megírt információ a döntő.</p>')
    o.append('<section id="valtozasok"><h2>Órarend-változások</h2>')
    o.append(f'<ul class="hir-list">{hirek_items(hirek, "orarend-valtozas")}</ul></section>')
    o.append('<p class="bottomnav"><a class="btn back" href="index.html">← Vissza a főoldalra</a></p></main>')
    o.append('<footer><p>Nem hivatalos, saját készítésű tanulási segédlet.</p></footer>')
    o.append(inline_json("orarend-data", orarend))
    o.append('<script src="assets/home.js"></script>\n</body>\n</html>\n')
    return "\n".join(o)

def main():
    topics = load()
    hirek = load_json("hirek.json")
    orarend = load_json("orarend.json")
    os.makedirs(os.path.join(ROOT, "temak"), exist_ok=True)
    for t in topics:
        t["page"] = f'temak/{t["id"]}.html'
        with open(os.path.join(ROOT, t["page"]), "w", encoding="utf-8") as fh:
            fh.write(topic_page(t))
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(index_page(topics, hirek, orarend))
    with open(os.path.join(ROOT, "orarend.html"), "w", encoding="utf-8") as fh:
        fh.write(orarend_page(hirek, orarend))
    lst = [{"id": t["id"], "subject": t["subject"], "date": t["date"], "title": t["title"],
            "page": t["page"], **({"deadline": t["deadline"]["date"]} if t.get("deadline") else {})} for t in topics]
    with open(os.path.join(ROOT, "data", "anyagok.json"), "w", encoding="utf-8") as fh:
        json.dump(lst, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print(f"{len(topics)} téma, {len(hirek)} hír kész.")

if __name__ == "__main__":
    main()
