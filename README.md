# Superliga Grundspil-matrix

Hvor kan hvert hold i 3F Superligaen stadig ende i grundspillet (Top 6 / Bund 6)?
Interaktiv matrix og 3D-visning i én HTML-fil, uden build-trin.

- `index.html` er hele webappen. `DATA` (stilling), `CELLS` (beregnede slutpoint), `PATHS` (vejen til en slutplacering) og `SIM` (sandsynligheder) er fire linjer i scriptet.
- `cells.py` beregner `CELLS` og `PATHS` med OR-Tools, og `sim.py` simulerer 10.000 sæsoner: `echo '{"played":16,"done":[],"pts":{"FCM":36,...}}' | python3 cells.py > cells.json`

Hostes på GitHub Pages fra `main` / rod.

## Vejen til en slutplacering

Klik på et felt i matrixen, og vælg fanen **Vejen** i bund-sheetet. Træet viser holdets
resterende kampe i rundeorden: hvert niveau er en kamp, hver gren et udfald (S/U/T), og
hvert blad er holdets slutpoint i det scenarie. Kun grene, hvor den valgte placering
stadig er mulig, er fremhævet; resten kan vises dæmpet med **Vis alle grene**.

Vælg en gren for at se, hvad der ellers skal til: de andre kampe, hvor et bestemt resultat
er afgørende ("RFC må ikke vinde"), og hvilke hold der ikke må vinde alle deres kampe.
Teksten skelner mellem, hvornår placeringen er **mulig**, og hvornår den er **sikret**.

Alt er forudberegnet: `PATHS[hold]` er en streng med to base36-tegn pr. udfaldssekvens
(bedste og dårligste placering). `opdater.py` skriver linjen sammen med `DATA` og `CELLS`,
så `PATHS` og `CELLS` altid har samme `sig` (spillede runder + udsatte kampe). Passer
`sig` ikke, vises fanen ikke, og siden siger, at tallene bliver regnet igen. Fanen er også
skjult i et "Hvad hvis"-scenarie, fordi `PATHS` er regnet på dagens data.

Kontrollen af browserberegningen mod `PATHS` for alle 8.748 blade:

```
node vej-check.js
```

## Sandsynligheder

`sim.py` kører 10.000 simulerede sæsoner af de resterende kampe og skriver `var SIM=` (én linje,
samme `sig` som `DATA`/`CELLS`/`PATHS`). Matrixen viser så procent pr. felt og Top 6-chance under
holdets point; tallene skjules, når stillingen ikke er dagens, og i et Hvad hvis-scenarie.

Modellen er med vilje enkel og står også på siden: hvert holds styrke er point pr. kamp i den
aktuelle stilling, hjemmeholdet får et fast løft, og udfaldet trækkes fra en logistisk fordeling
(3/1/0). Der indgår ingen mål, form, skader eller transfers — så tallene er et groft bud, ikke en
betting-model. Ved pointlighed fordeles rækkefølgen tilfældigt, fordi indbyrdes opgør og mål ikke
kan forudsiges. Simuleringen er deterministisk pr. `sig` (fast seed), så tallene ikke hopper mellem
to kørsler med samme data.

## Delekort og Open Graph

**Kort**-knappen i topbaren tegner et færdigt 1200 × 630-billede på et canvas: stillingen,
Top 6-chancerne (eller det valgte felt, hvis et felt er åbent) og datoen. Billedet kan hentes
som `superliga-top6.png` eller deles som fil, hvis browseren understøtter `navigator.share` med
filer. Det er tegnet med sidens egne data — `SIM` når sandsynlighederne er gyldige, ellers
`CELLS`/`PATHS`-intervallerne.

`og.png` er det samme kort i 1200 × 630 og bruges i `og:image` på både `index.html` og `guide.html`,
så et delt link ser rigtigt ud. Det genereres med:

```
npm i --no-save playwright
node guide/og.js     # skriver og.png og guide/og-lys.png / guide/og-moerk.png
```

Kør scriptet igen, når data er opdateret; det kræver kun Playwright og bruger samme `window.KORT`
som siden.

## Guide

`guide.html` er en guidet gennemgang af appen i samme design, lys som standard og mørk med knappen.
Der er adgang fra "Guide"-knappen i appens topbar og fra linket i bunden. Slideren bygges af `SLIDES`
i bunden af filen (højst 2 slides pr. funktion), og navigationen virker med ←/→, Home/End, swipe,
prikker og dybe links som `guide.html#5`.

Skærmbillederne ligger i `guide/<navn>-lys.png` og `guide/<navn>-moerk.png`. De laves med
udviklingsscriptet `guide/skud.js`, som også skriver `guide/skud-data.js` med billedmål og
markørernes placering i procent (`window.SKUD`). Kør kun det, når appen har ændret sig:

```
npm i --no-save playwright
node guide/skud.js
```

Siden selv bruger ingen biblioteker; kun scriptet kræver Playwright.

## Opdatér data lokalt

```
pip install ortools
python3 opdater.py            # henter superstats.dk, beregner, committer og pusher
python3 opdater.py --dry-run  # vis kun hvad der ville ske
```

`opdater.py` læser stilling og spillede kampe, validerer dem (12 hold, kampe passer med stillingen),
beregner `CELLS` og `PATHS` og erstatter linjerne `var DATA=`, `var CELLS=` og `var PATHS=` i `index.html`.
`CELLS` tager et par minutter, `PATHS` cirka halvandet minut. Er intet ændret, stopper det uden at
skrive. Fejler valideringen, røres filen ikke.
