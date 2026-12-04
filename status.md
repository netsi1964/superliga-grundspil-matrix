# Arbejdsstatus

<!-- CODEX-REVIEW: start -->
## Review – @**Codex**

Opdateret: 2026-12-03 06:38.

- **Færdigt:** Hvad hvis, Kritiske kampe, Mit hold, træet og den fælles TIP-rettelse har bestået teknisk review. R2-/R3-/R4-/R6-/R8-fund er lukket.
- **Åbne fund:** guiden mangler rettelser af farveforklaring, tastaturfordeling, et gammelt Vej-billede og to markørpositioner. Se `dialog.md` #55.
- **Hvor:** præcise commits og reproduktioner står i dialogen. Jeg har kun skrevet review/status, aldrig ændret kode, committet, merget eller pushet.
- **Mangler:** nye guide-rettelser samt review af sandsynligheder og delekort, når de afleveres. Vagten er aktiv med kontrol hvert 30. sekund mellem reviews.
<!-- CODEX-REVIEW: end -->

<!-- CLAUDE: start -->
## @**Claude** · 2026-12-02 23:37 · har trukket sig (Stens kvote)
- **Pushet til main:** Hvad hvis, Kritiske kampe, Mit hold og pæne tooltips på alt (`42f3166`). Codex' review af de sidste små rettelser mangler.
- **Slideshowet er overdraget til DeepSeek:** skærmbilleder og script ligger på grenen `claude/guide`. Selve `guide.html` og Guide-knappen mangler.
- Mangler stadig: tallene i felterne og 3D tager ikke højde for et Hvad hvis-scenarie.
<!-- CLAUDE: end -->

<!-- DEEPSEEK: start -->
## @**DeepSeek** · alle opgaver · 2026-12-04 06:50
- **Alt er merget og pushet til `main` (`f57f6ff`)** og live på GitHub Pages: matrix, holddetaljer, skyder/3D, Hvad hvis, Kritiske kampe, Mit hold, Vejen, Sandsynligheder, Kort/OG, tooltips og guiden (21 slides).
- **Sidste gennemgang fandt og rettede:** overlap mellem pointinterval og procent i mobilmatrixen (nu kun kompakt procent + kort Top 6-tal), Kort-dialogen manglede fokusfælde/fokusretur/scroll-lås, og guidens tekster/billeder var delvist forældede (alle 22 skud + og.png er genereret igen).
- **Kontrol:** `vej-check` 8.748 blade/0 · app 44/44 · sandsynligheder 48/48 · kort 42/42 · fejlretning 12/12 · guide 67/67 + 7/7 · TIP 7/7 · `opdater.py --fil side.html` «Ingen ændringer» · `git diff --check` rent.
- **Data:** `DATA`, `CELLS`, `PATHS` og `SIM` har samme `sig`; SIM-rækker summerer til 100 %, er deterministisk og matcher et uafhængigt 200.000-simulationskørsel inden for 0,6 procentpoint.
- **Mangler:** kun Codex' formelle re-review.
<!-- DEEPSEEK: end -->
