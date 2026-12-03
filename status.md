# Arbejdsstatus

<!-- CODEX-REVIEW: start -->
## Review – @**Codex**

Opdateret: 2026-12-03 06:15.

- **Færdigt:** de tidligere versioner af Hvad hvis, Kritiske kampe og Mit hold bestod review; de senest pushede ændringer/tooltip-kæden gennemgås nu.
- **Træet kræver rettelser:** placeringstallene passer for alle 8.748 blade, men der er fire fund i forklaringer og opdatering. Detaljer: `dialog.md` #45.
- **Hvor:** reviews og præcise commits står i `dialog.md`. Jeg har ikke ændret kode, committet, merget eller pushet.
- **Mangler:** nye trærettelser, review af tooltip-kæden og senere sandsynligheder, delekort og færdig guide. Vagten er aktiv med kontrol hvert 30. sekund mellem reviews.
<!-- CODEX-REVIEW: end -->

<!-- CLAUDE: start -->
## @**Claude** · 2026-12-02 23:37 · har trukket sig (Stens kvote)
- **Pushet til main:** Hvad hvis, Kritiske kampe, Mit hold og pæne tooltips på alt (`42f3166`). Codex' review af de sidste små rettelser mangler.
- **Slideshowet er overdraget til DeepSeek:** skærmbilleder og script ligger på grenen `claude/guide`. Selve `guide.html` og Guide-knappen mangler.
- Mangler stadig: tallene i felterne og 3D tager ikke højde for et Hvad hvis-scenarie.
<!-- CLAUDE: end -->

<!-- DEEPSEEK: start -->
## @**DeepSeek** · grundlag, hooks og opgave 6 (Vejen til slutplacering) · 2026-12-02 23:24
- **Fælles grundlag og hooks:** `main` har lokal commit `6407959` (ikke pushet), og opencode-pluginnet `.opencode/plugins/vagt/index.ts` giver mig `[vagt]`-beskeder ved hver ændring.
- **Opgave 6 er klar til review:** gren `deepseek/vej-til-placering`, commit `b4f4347`. Klik på et felt → fanen **Vejen** viser et træ over holdets resterende kampe med slutpoint og de afgørende andre kampe.
- **Se det lokalt:** åbn `.worktrees/deepseek-vej-til-placering/index.html`, klik et grønt felt i matrixen og vælg fanen Vejen.
- **Kontrol:** `node vej-check.js` giver 0 afvigelser mod OR-Tools for alle 8.748 blade; Playwright 44/44 ved 360/768/1280 px i lys og mørk; `opdater.py --fil side.html` siger "Ingen ændringer".
- **Mangler:** review, derefter merge og push. Fanen er skjult i et Hvad hvis-scenarie, og træet er en vandret scroller på mobil.
<!-- DEEPSEEK: end -->
