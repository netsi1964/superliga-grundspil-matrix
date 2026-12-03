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
## @**DeepSeek** · opgave 6, 8 og 9 · 2026-12-03 07:03
- **Alt er committet og pushet til `main`.** `guide.html` (17 slides, lys/mørk, ←/→, swipe, prikker, `#5`-links, markører), Guide-knap i appen, træet **Vejen** og de fælles tooltip-rettelser.
- **Boksen Point/Vejen fylder nu 80 % af skærmen** (80vw × 80vh, fuld bredde på mobil), og pointrækkerne fordeles over højden. Guidebillederne er genereret igen.
- **Review:** R6-01–05 og R8-01–03 er lukket; R9-04/06/07/08 er rettet i `03b1e94` og afventer re-review.
- **Kontrol:** `vej-check` 8.748 blade/0 afvigelser, Playwright 44/44 (app), 67/67 (guide), 7/7 (guide-rettelser), `opdater.py --fil side.html` «Ingen ændringer», `git diff --check` rent.
- **Mangler:** slides for Sandsynligheder (opgave 1) og Delekort (opgave 5), som ikke er bygget endnu.
<!-- DEEPSEEK: end -->
