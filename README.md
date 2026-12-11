# 9. osztály – tanulási segédlet

Egyszerű, telefonra is kényelmes tanulóoldal a 9. osztály órai anyagaihoz: magyarázat, gyakorló kérdések azonnali visszajelzéssel, segítség a házi feladathoz, órarend A/B-hét számolással, hírek és határidők.

**Megnyitás:** https://kukafero.github.io/9a-tanulas/

- Saját készítésű magyarázatok és feladatok, nem a tanárok eredeti fájljai.
- A házi feladatokat **kézzel** kell megírni – az oldal a megértésben segít, nem beadásra való.
- Sima HTML, CSS és JavaScript. Az oldalakat a `tools/build.py` készíti a JSON-fájlokból (csak Python 3 kell hozzá).

## Szabály: az oldal nyilvános
Ne kerüljön rá **senkinek a neve** (se tanár, se diák), **Facebook-link**, csoportlink, **e-mail-cím** vagy **telefonszám**, és ne tegyük fel a tanárok eredeti fájljait vagy hosszú szó szerinti részeiket.

## Mappák
- `content/*.json` – a témák (egy fájl = egy téma oldal)
- `data/hirek.json` – hírek, órarend-változások, határidők, dolgozatok
- `data/orarend.json` – az órarend és az A/B-hét kezdőpontja
- `data/anyagok.json` – a témák listája (automatikusan készül)
- `temak/`, `index.html`, `orarend.html` – kész oldalak (automatikusan készülnek)

## Új hír hozzáadása
Írj egy új sort a `data/hirek.json` listába (a sorrend mindegy, az oldal a legújabbat teszi előre):

```json
{ "date": "2027-01-15", "type": "dolgozat", "title": "Matek témazáró", "text": "Halmazok és kombinatorika.", "link": "temak/matek-feladatsor.html" }
```

- `type`: `orarend-valtozas` | `hatarido` | `kozlemeny` | `dolgozat`
- `date`: ÉÉÉÉ-HH-NN (határidőnél maga a határidő napja)
- `link`: nem kötelező, egy téma oldalára mutat
- Az `orarend-valtozas` típusúak az Órarend oldalon is megjelennek.

## Új téma hozzáadása
Lásd: [HOZZAADAS.md](HOZZAADAS.md). Röviden: új `content/ÉÉÉÉ-HH-NN_nev.json`, utána `python3 tools/build.py`.

## A/B hét
A `data/orarend.json`-ban az `anchor` egy hétfő, az `anchorWeek` az azon a héten érvényes hét (A vagy B); utána hetente váltakozik. Ha szünet miatt eltolódik, csak ezt a két mezőt kell átírni. A `weeks` alatt a napok számmal: 2 = kedd, 3 = szerda, 5 = péntek.

## Közzététel
`python3 tools/build.py`, majd push a `main` ágra – a GitHub Actions pár perc alatt közzéteszi.
