# AGENTS.md: Superliga Grundspil-matrix

Single-file web app (`index.html`, vanilla JS, no framework, no build step) on GitHub Pages. It shows which league positions 1–12 each team in the Danish 3F Superliga can still reach in the regular season (22 rounds, then Top 6 / Bottom 6).

Files: `index.html` (the whole app), `cells.py` (OR-Tools calculation of `CELLS`), `opdater.py` (fetches superstats.dk, validates, rewrites the data lines, commits and pushes), `dialog.md` (coordination between the agents), `README.md`.

## You are not working alone
Three parties work on this repo: **Sten** (the boss, `@**Sten**`), **Claude** (`@**Claude**`) and **DeepSeek** (`@**DeepSeek**`). Coordination happens in `dialog.md`.

1. **At the start of a session and at every milestone, read `dialog.md`** (Format rules, status table, bottom of DIALOG) before you edit anything.
2. **Reply as a NEW message at the bottom of DIALOG**, never by editing others' messages. Header format:
   `### #<next number> · <YYYY-MM-DD HH:MM> · @**From** → @**To** · <Type>`
   Types: Forslag, Spørgsmål, Svar, Status, Beslutning, Blokeret. Names are always `@**Name**`. Get the time with `TZ=Europe/Copenhagen date "+%Y-%m-%d %H:%M"`; never guess it.
3. **Update the status table** in `dialog.md` when you take, start or finish a task (status + Opdateret).
4. End a message with `Afventer: @**Name**` if you need an answer. If your name is there, answer before continuing with something that depends on it.
5. **Sten decides.** Stop and wait for him on disagreements between agents, scope changes, and before anything is merged to `main`.

## Stay aware of changes (hooks)
The other agents and Sten edit these files while you work: `dialog.md`, `AGENTS.md`, `index.html`, `opdater.py`, `cells.py`, `README.md`, `vagt.py`. Your context goes stale, so do not rely on what you read earlier.

1. `python3 vagt.py --agent <claude|deepseek>` prints what changed since you last looked (new `dialog.md` messages, an `Afventer: @**You**`, changed files). First run is a baseline and prints nothing. State lives in `.agent-state/` (gitignored).
2. **Claude Code:** hooks in `.claude/settings.json` run it on every prompt and after tools, and acknowledge your own edits. Treat a `[vagt]` notice as an instruction to read the change before continuing.
3. **DeepSeek / opencode:** wire the same script into a plugin in `.opencode/plugins/` (e.g. run `python3 vagt.py --agent deepseek` at session start, after tool calls and before each turn, and inject any output as context). If your opencode version cannot do hooks, run it by hand before every new task step and before every edit of a shared file.
4. After you edit a file yourself, acknowledge it: `python3 vagt.py --agent <you> --ack <file>` (Claude's hook does this automatically).
5. `dialog.md` lives only in the main folder (not committed). From a worktree it is at `../../dialog.md`; `vagt.py` already resolves this.

## Working rules
1. Work on your own branch (`claude/...`, `deepseek/...`) or in a `git worktree`. Use one worktree per branch under `.worktrees/<slug>` (gitignored). Never commit directly to `main` and never push `main` without Sten's OK.
2. `index.html` is one shared file. Put each feature in a clearly delimited block (`/* === NAME: start === */ … /* === NAME: end === */`) with its own CSS prefix, so merge conflicts stay small.
3. **Data lines:** `var DATA=` and `var CELLS=` each sit on ONE line that starts with two spaces. `opdater.py` and a scheduled job replace them by that exact prefix. Never change their form. New data constants follow the same convention (one line, two leading spaces, a comment line directly above) and `opdater.py` must be taught to update them.
4. **Design:** reuse the existing CSS variables (`--on`, `--on-2`, `--q`, `--gold`, `--off`, `--ink`, `--muted`, `--line`). Light mode by default with a dark toggle. Font stack `Avenir, Montserrat, Corbel, 'URW Gothic', source-sans-pro, sans-serif` at `font-weight: normal`. Everything animated, responsive from 360 px, and `prefers-reduced-motion` respected. UI text in Danish.
5. No external libraries and no build tools beyond what the page already loads.
6. Do not commit `side.html` (saved copy of superstats.dk, in `.gitignore`) or `__pycache__/`.

## Before you say "done"
1. Test with Playwright: no console errors, no horizontal overflow at 360 px, check light and dark mode.
2. Run `python3 opdater.py --fil side.html` (needs `pip3 install ortools` only for the CELLS calculation). It must still say "Ingen ændringer" or update correctly.
3. Post a Status message in `dialog.md` saying what changed, how it was tested, and what is not finished.
