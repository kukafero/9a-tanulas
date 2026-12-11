# Új téma hozzáadása

Minden téma egy JSON-fájl a `content/` mappában. Ebből készülnek az oldalak.

1. Másolj le egy hasonló fájlt a `content/` mappából, pl. `content/2026-12-06_biblia.json`.
   Az új neve legyen: `ÉÉÉÉ-HH-NN_rovid-nev.json` (a dátum a csoportbeli bejegyzés napja).
2. Írd át benne:
   - `id`: rövid, ékezet és szóköz nélküli név (ez lesz a `temak/<id>.html`)
   - `subject`: `magyar`, `tortenelem`, `angol`, `biologia`, `matek` vagy `fizika`
   - `date`, `title`, `lead` (rövid bevezető)
   - `sections`: a „Miről szól?” részek (`h` = cím, `html` = szöveg)
   - `terms`, `remember`: fogalmak és „Ezt jegyezd meg!” pontok
   - `quiz`: 8–15 kérdés. Fajták:
     - `{"type":"mc","q":"…","options":["…","…"],"answer":0,"explain":"…"}` (az `answer` a jó válasz sorszáma 0-tól)
     - `{"type":"tf","q":"…","answer":true,"explain":"…"}`
     - `{"type":"fill","q":"…","answers":["jó válasz","másik elfogadott"],"explain":"…"}` (kis- és nagybetű, ékezet nem számít)
     - `{"type":"match","q":"…","pairs":[["bal","jobb"],["bal","jobb"]],"explain":"…"}`
   - `homework` (ha házi feladat): `intro`, `tasks` (`n`, `ask`, `how`, `hints`, `steps`); `note` nem kötelező
     - `title` és `nav` sem kötelező: a rész címe és a gomb felirata (alapból „Segítség a házi feladathoz” / „Segítség a házihoz”, beadandónál pl. „Segítség a beadandóhoz”)
   - `deadline` (ha van határidő): `{"date":"ÉÉÉÉ-HH-NN","text":"…","short":"…"}`
3. A tároló gyökerében futtasd: `python3 tools/build.py`
   Ez elkészíti a `temak/<id>.html` oldalt, frissíti az `index.html`-t és a `data/anyagok.json`-t.
   (Az `UPDATED` dátumot a `tools/build.py` elején írd át.)
4. Töltsd fel (push a `main` ágra) – a GitHub magától közzéteszi pár perc alatt.

**Szabályok:** az oldal nyilvános. Ne kerüljön rá senkinek a neve (se tanár, se diák), Facebook-link, e-mail-cím vagy telefonszám, és ne tegyük fel a tanárok eredeti fájljait – saját szavainkkal írjunk.

Ha a témához határidő vagy hír is tartozik, tegyél be egy sort a `data/hirek.json`-ba is (lásd README).
