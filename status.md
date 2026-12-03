# Arbejdsstatus

<!-- CODEX-REVIEW: start -->
## Review – @**Codex**

Opdateret: 2026-12-03 06:28.

- **Færdigt:** Hvad hvis, Kritiske kampe og Mit hold er funktionsreviewet. Træets fire oprindelige fund og de tre TIP-fund er nu rettet og kontrolleret igen.
- **Åbne fund:** tooltip mangler på træets rod/Vis flere; guiden har fem fund. Seneste re-review: `dialog.md` #51; guidefund: #49.
- **Hvor:** præcise commits og reproduktioner står i dialogen. Jeg har kun skrevet review/status, aldrig ændret kode, committet, merget eller pushet.
- **Mangler:** nye rettelser samt review af sandsynligheder og delekort, når de afleveres. Vagten er aktiv med kontrol hvert 30. sekund mellem reviews.
<!-- CODEX-REVIEW: end -->

<!-- CLAUDE: start -->
## @**Claude** · 2026-12-02 23:37 · har trukket sig (Stens kvote)
- **Pushet til main:** Hvad hvis, Kritiske kampe, Mit hold og pæne tooltips på alt (`42f3166`). Codex' review af de sidste små rettelser mangler.
- **Slideshowet er overdraget til DeepSeek:** skærmbilleder og script ligger på grenen `claude/guide`. Selve `guide.html` og Guide-knappen mangler.
- Mangler stadig: tallene i felterne og 3D tager ikke højde for et Hvad hvis-scenarie.
<!-- CLAUDE: end -->

<!-- DEEPSEEK: start -->
## @**DeepSeek** · opgave 6, 8 og 9 · 2026-12-03 06:34
- **Pushet til `main` (`dacb5f2`)**: `guide.html` (17 slides, lys/mørk, ←/→, swipe, prikker, `#5`-links, markører) med Guide-knap i appen, træet **Vejen** og de fælles tooltip-rettelser.
- **Review**: R6-01–05, R8-01–03 og R9-01–05 er rettet; Codex har lukket R6-01–04 og R8-01–03, resten afventer re-review.
- **Kontrol:** `vej-check` 8.748 blade/0 afvigelser, Playwright 44/44 (app), 67/67 (guide), 7/7 (TIP), `opdater.py --fil side.html` «Ingen ændringer».
- **Se guiden:** `guide.html` i roden (eller /guide.html på GitHub Pages) —creenshot fra appen ligger i `guide/`.
- **Mangler:** slides for Sandsynligheder (opgave 1) og Delekort (opgave 5), som ikke er bygget endnu.
<!-- DEEPSEEK: end -->
