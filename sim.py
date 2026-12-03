#!/usr/bin/env python3
"""Monte Carlo-simulering af de resterende kampe i 3F Superligaens grundspil.

Bruges af opdater.py: tallet skrives som én datalinje `var SIM=` i index.html, sammen med
`var DATA=`, `var CELLS=` og `var PATHS=` (samme `sig`, så gamle tal aldrig vises som nye).

Modellen er med vilje enkel og forklarlig: hvert holds styrke er point pr. kamp i den
aktuelle stilling, hjemmeholdet får et fast løft, og udfaldet af en kamp trækkes fra en
logistisk fordeling (sejr / uafgjort / nederlag). Der indgår ingen mål, form, skader,
transfers eller andet, som ikke står i tabellen, så tallene er et groft bud — ikke en
betting-model. Ved pointlighed fordeles rækkefølgen tilfældigt, fordi indbyrdes opgør og
mål ikke kan forudsiges; det er den samme regel som resten af siden viser som «både
bedste og dårligste udfald».

Kør i hånden (samme format som cells.py):

    echo '{"played":16,"done":[],"pts":{"FC Midtjylland":36,...}}' | python3 sim.py
"""
import json, math, random, sys, zlib

from cells import ORDER, FIX

N_SIM = 10000
B36 = '0123456789abcdefghijklmnopqrstuvwxyz'


def _kamp_probs(ppg_h, ppg_a, hjemmefordel=0.30):
    """P(hjemmesejr), P(uafgjort), P(udesejr) ud fra point pr. kamp."""
    d = (ppg_h - ppg_a) + hjemmefordel
    pd = max(0.12, 0.26 - 0.06 * min(abs(d), 2.0))   # uafgjort falder, når forskellen vokser
    rest = 1.0 - pd
    ph = rest / (1.0 + math.exp(-2.4 * d))
    return ph, pd, rest - ph


def _par(v):
    """Per mille (0-1000) som to base36-tegn."""
    v = max(0, min(1000, int(v)))
    return B36[v // 36] + B36[v % 36]


def simuler(pts, played, done, n=N_SIM, seed=None):
    """Returnerer {hold: 24 tegn} med sandsynlighed i per mille pr. placering 1-12."""
    idx = {a: i for i, a in enumerate(ORDER)}
    N = len(ORDER)
    p = [pts[a] for a in ORDER]
    ms = [(idx[s.split('-')[0]], idx[s.split('-')[1]])
          for r in range(played + 1, 23) for s in FIX[r].split() if s not in done]
    ppg = [x / max(1, played) for x in p]
    probs = [_kamp_probs(ppg[h], ppg[a]) for (h, a) in ms]
    sig = str(played) + '|' + ','.join(sorted(done))
    rnd = random.Random(seed if seed is not None else zlib.crc32(sig.encode()))

    pos = [[0] * N for _ in range(N)]   # pos[hold][plads-1]
    for _ in range(n):
        f = p[:]
        for (h, a), (ph, pd, _pa) in zip(ms, probs):
            x = rnd.random()
            if x < ph:
                f[h] += 3
            elif x < ph + pd:
                f[h] += 1
                f[a] += 1
            else:
                f[a] += 3
        # tilfældig tie-break blandt lige point: indbyrdes opgør kan gå begge veje
        raekke = sorted(range(N), key=lambda j: (-f[j], rnd.random()))
        for plads, j in enumerate(raekke):
            pos[j][plads] += 1

    out = {}
    for j, a in enumerate(ORDER):
        v = [round(pos[j][k] * 1000.0 / n) for k in range(N)]
        # ret afrunding, så summen altid er præcis 1000
        diff = 1000 - sum(v)
        if diff:
            k = max(range(N), key=lambda x: v[x])
            v[k] += diff
        out[a] = ''.join(_par(x) for x in v)
    return out


def run(pts, played, done, n=N_SIM, seed=None):
    sig = str(played) + '|' + ','.join(sorted(done))
    return {'sig': sig, 'order': ORDER, 'n': n,
            'pos': simuler(pts, played, done, n, seed)}


if __name__ == '__main__':
    d = json.load(sys.stdin)
    print(json.dumps(run(d['pts'], d['played'], d.get('done', [])),
                     ensure_ascii=False, separators=(',', ':')))
