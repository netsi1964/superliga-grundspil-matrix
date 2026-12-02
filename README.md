# Superliga Grundspil-matrix

Hvor kan hvert hold i 3F Superligaen stadig ende i grundspillet (Top 6 / Bund 6)?
Interaktiv matrix og 3D-visning i én HTML-fil, uden build-trin.

- `index.html` er hele webappen. `DATA` (stilling) og `CELLS` (beregnede slutpoint) er to linjer i scriptet.
- `cells.py` beregner `CELLS` med OR-Tools: `echo '{"played":16,"done":[],"pts":{"FCM":36,...}}' | python3 cells.py > cells.json`

Hostes på GitHub Pages fra `main` / rod.
