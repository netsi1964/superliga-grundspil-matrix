#!/usr/bin/env python3
"""Opdaterer index.html med aktuel stilling og spillede kampe fra superstats.dk,
beregner CELLS og PATHS (kræver `pip install ortools`) og committer + pusher til GitHub.

Brug (kør i repoets mappe):
    python3 opdater.py               # hent, opdater, commit og push
    python3 opdater.py --dry-run     # vis hvad der ville ske, uden at skrive
    python3 opdater.py --no-push     # opdater og commit, men push ikke
    python3 opdater.py --fil side.html   # læs en gemt kopi i stedet for at hente
    python3 opdater.py --force       # skriv også selv om intet er ændret

Stopper uden at røre filen, hvis data ikke består valideringen.
"""
import argparse, html.parser, json, os, re, subprocess, sys, urllib.request
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "https://superstats.dk/program"
INDEX = os.path.join(HERE, "index.html")

# kort -> (navn i DATA.pts, navn på superstats)
TEAMS = {
    "FCM": ("FC Midtjylland", "FC Midtjylland"),
    "FCK": ("FC København", "FC København"),
    "VFF": ("Viborg FF", "Viborg FF"),
    "FCN": ("FC Nordsjælland", "FC Nordsjælland"),
    "BIF": ("Brøndby IF", "Brøndby IF"),
    "OB":  ("OB", "OB"),
    "ACH": ("AC Horsens", "AC Horsens"),
    "AGF": ("AGF", "AGF"),
    "SIF": ("Silkeborg IF", "Silkeborg IF"),
    "RFC": ("Randers FC", "Randers FC"),
    "LBK": ("Lyngby Boldklub", "Lyngby BK"),
    "SJF": ("Sønderjyske", "Sønderjyske"),
}
# Kampprogram (hjemme-ude) pr. runde. Skal være ens med FIX i cells.py.
FIX = {
    16: "SJF-BIF RFC-ACH LBK-VFF FCK-FCM SIF-AGF OB-FCN",
    17: "AGF-RFC FCM-SIF FCN-LBK BIF-OB ACH-FCK VFF-SJF",
    18: "SJF-AGF FCK-VFF LBK-BIF FCM-OB SIF-RFC FCN-ACH",
    19: "OB-LBK RFC-SJF BIF-FCN VFF-SIF AGF-FCK ACH-FCM",
    20: "OB-AGF FCK-RFC LBK-ACH FCM-VFF SIF-BIF FCN-SJF",
    21: "SJF-LBK FCK-SIF RFC-FCM VFF-BIF AGF-FCN ACH-OB",
    22: "OB-RFC LBK-FCK FCM-AGF BIF-ACH SIF-SJF FCN-VFF",
}
MONTHS = ["januar", "februar", "marts", "april", "maj", "juni", "juli",
          "august", "september", "oktober", "november", "december"]
DASH = r"\s*[–—-]\s*"


class Text(html.parser.HTMLParser):
    """HTML -> linjer. Rækker/overskrifter bliver til linjer, celler adskilles med ' | '."""
    BLOCK = {"tr", "h1", "h2", "h3", "h4", "h5", "li", "p", "div", "br", "table", "section"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
        elif tag in self.BLOCK:
            self.out.append("\n")
        elif tag in ("td", "th"):
            self.out.append(" | ")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip = max(0, self.skip - 1)
        elif tag in self.BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(re.sub(r"\s+", " ", data))  # linjeskift i HTML'en er ikke rækkeskift

    def lines(self):
        text = "".join(self.out).replace("\xa0", " ")
        ud = []
        for l in text.split("\n"):
            l = re.sub(r"\s+", " ", l)
            l = re.sub(r"(\|\s*)+", "| ", l).strip(" |")  # tomme celler og ledende/afsluttende streger væk
            if l:
                ud.append(l)
        return ud


def hent(fil):
    if fil:
        with open(fil, encoding="utf-8") as f:
            return f.read()
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def find_par(linje):
    """Find 'HJEMME–UDE' via kortnavne. Kun kampprogrammet har dem; sidebokse som 'Seneste kampe' bruger fulde navne og ignoreres."""
    ab = "|".join(TEAMS)
    m = re.search(r"\b(%s)%s(%s)\b" % (ab, DASH, ab), linje)
    if m:
        return m.group(1), m.group(2), m.end()
    return None


def parse(side):
    linjer = Text()
    linjer.feed(side)
    linjer = linjer.lines()
    runde, kampe, stilling = None, {}, {}
    navn_til_kort = {v[1]: k for k, v in TEAMS.items()}
    navne = "|".join(re.escape(n) for n in sorted(navn_til_kort, key=len, reverse=True))
    for l in linjer:
        m = re.fullmatch(r"(?:#+\s*)?Runde (\d+)", l)
        if m:
            runde = int(m.group(1))
            continue
        # stillingstabel: "1. FC Midtjylland | 16 | 10 | 6 | 0 | 31-17 | 36"
        m = re.search(r"^\d+\.?\s*\|?\s*(%s)\b\s*\|?\s*(\d+)\s*\|?\s*(\d+)\s*\|?\s*(\d+)\s*\|?\s*(\d+)\s*\|?\s*\d+\s*[–-]\s*\d+\s*\|?\s*(\d+)\s*$" % navne, l)
        if m:
            stilling[navn_til_kort[m.group(1)]] = (int(m.group(2)), int(m.group(6)))
            continue
        if runde is None:
            continue
        par = find_par(l)
        if not par:
            continue
        rest = l[par[2]:]
        s = re.search(r"(?<![\d./:])(\d{1,2})\s*[–-]\s*(\d{1,2})(?![\d./:])", rest)
        if s:
            kampe[(runde, par[0], par[1])] = (int(s.group(1)), int(s.group(2)))
    return kampe, stilling


def valider(kampe, stilling):
    fejl = []
    if set(stilling) != set(TEAMS):
        fejl.append("stillingen har %d hold (mangler: %s)" % (len(stilling), ", ".join(sorted(set(TEAMS) - set(stilling))) or "-"))
        return fejl, None, None
    played = min(k for k, _ in stilling.values())
    done = []
    for (r, h, u), _ in sorted(kampe.items()):
        if r <= played:
            continue
        kode = "%s-%s" % (h, u)
        if kode not in FIX.get(r, "").split():
            fejl.append("kampen %s i runde %d findes ikke i kampprogrammet" % (kode, r))
        else:
            done.append(kode)
    tæl = {k: played for k in TEAMS}
    for kode in done:
        h, u = kode.split("-")
        tæl[h] += 1
        tæl[u] += 1
    for k, (kampe_spillet, _) in stilling.items():
        if kampe_spillet != tæl[k]:
            fejl.append("%s: stillingen siger %d kampe, kampene giver %d" % (k, kampe_spillet, tæl[k]))
    return fejl, played, done


def dansk_dato(d):
    return "%d. %s %d" % (d.day, MONTHS[d.month - 1], d.year)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-push", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--fil")
    a = ap.parse_args()

    kampe, stilling = parse(hent(a.fil))
    fejl, played, done = valider(kampe, stilling)
    if fejl:
        print("Validering fejlede, intet er ændret:")
        for f in fejl:
            print(" -", f)
        sys.exit(1)

    pts = {TEAMS[k][0]: stilling[k][1] for k in TEAMS}
    with open(INDEX, encoding="utf-8") as f:
        linjer = f.read().split("\n")
    def find_line(prefiks):
        return next((i for i, l in enumerate(linjer) if l.startswith(prefiks)), None)
    di = find_line("  var DATA=")
    ci = find_line("  var CELLS=")
    pi = find_line("  var PATHS=")
    si = find_line("  var SIM=")
    gammel = json.loads(re.match(r"  var DATA=(.*);$", linjer[di]).group(1))
    sig = str(played) + "|" + ",".join(sorted(done))
    gammel_paths = json.loads(re.match(r"  var PATHS=(.*);$", linjer[pi]).group(1)) if pi is not None else None
    gammel_sim = json.loads(re.match(r"  var SIM=(.*);$", linjer[si]).group(1)) if si is not None else None
    if played < 22:
        paths_ok = (gammel_paths or {}).get("sig") == sig
        sim_ok = (gammel_sim or {}).get("sig") == sig
    else:
        paths_ok = pi is not None and linjer[pi].strip() == "var PATHS=null;"
        sim_ok = si is not None and linjer[si].strip() == "var SIM=null;"
    if not a.force and gammel["played"] == played and sorted(gammel["done"]) == sorted(done) and gammel["pts"] == pts and paths_ok and sim_ok:
        print("Ingen ændringer (played=%d, done=%s). Stopper." % (played, done))
        return

    print("played=%d  done=%s" % (played, done))
    print("point:", ", ".join("%s %d" % (k, stilling[k][1]) for k in sorted(stilling, key=lambda k: -stilling[k][1])))

    if played >= 22:
        cells = None
        paths_data = None
        sim_data = None
    else:
        sys.path.insert(0, HERE)
        try:
            from cells import ORDER, run, paths as paths_fun
        except ImportError as e:
            print("Dataene er gyldige, men beregningen kræver ortools.")
            print("Installér med:  pip3 install ortools   (detaljer: %s)" % e)
            sys.exit(1)
        print("Beregner CELLS, det kan tage et par minutter …")
        r = run({k: stilling[k][1] for k in TEAMS}, played, done)
        cells = {"sig": str(played) + "|" + ",".join(sorted(done)), "order": ORDER, "cells": r}
        print("Beregner PATHS (vejen til en slutplacering) …")
        paths_data = {"sig": sig, "order": ORDER,
                      "lv": paths_fun({k: stilling[k][1] for k in TEAMS}, played, done)}
        print("Simulerer 10.000 sæsoner (sandsynligheder) …")
        from sim import run as sim_run
        sim_data = sim_run({k: stilling[k][1] for k in TEAMS}, played, done)

    data = {"asof": dansk_dato(date.today()), "played": played, "done": done, "pts": pts}
    ny_data = "  var DATA=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";"
    ny_cells = "  var CELLS=" + (json.dumps(cells, ensure_ascii=False, separators=(",", ":")) if cells else "null") + ";"
    ny_paths = "  var PATHS=" + (json.dumps(paths_data, ensure_ascii=False, separators=(",", ":")) if paths_data else "null") + ";"
    ny_sim = "  var SIM=" + (json.dumps(sim_data, ensure_ascii=False, separators=(",", ":")) if sim_data else "null") + ";"
    if a.dry_run:
        print("Dry run: ville skrive\n", ny_data, "\n", ny_cells, "\n  var PATHS=… (%d tegn)" % len(ny_paths),
              "\n  var SIM=… (%d tegn)" % len(ny_sim))
        return
    linjer[di], linjer[ci] = ny_data, ny_cells
    pi = find_line("  var PATHS=")
    if pi is None:
        linjer[ci + 1:ci + 1] = [
            "  /* PATHS: bedste og dårligste slutplacering pr. udfaldssekvens af holdets egne kampe,"
            " beregnet af det planlagte job. Ret kun denne linje. */",
            ny_paths,
        ]
        pi = ci + 1
    else:
        linjer[pi] = ny_paths
    si = find_line("  var SIM=")
    if si is None:
        linjer[pi + 1:pi + 1] = [
            "  /* SIM: sandsynlighed pr. placering og Top 6-chance fra 10.000 simulerede sæsoner,"
            " beregnet af det planlagte job. Ret kun denne linje. */",
            ny_sim,
        ]
    else:
        linjer[si] = ny_sim
    with open(INDEX, "w", encoding="utf-8") as f:
        f.write("\n".join(linjer))
    print("index.html opdateret.")

    def git(*args):
        subprocess.run(["git", *args], cwd=HERE, check=True)
    git("add", "index.html")
    git("commit", "-m", "Opdater stilling pr. " + data["asof"])
    if a.no_push:
        print("Ikke pushet (--no-push).")
    else:
        git("push")
        print("Pushet. GitHub Pages opdateres om cirka et minut.")


if __name__ == "__main__":
    main()
