#!/usr/bin/env python3
"""Vagt: fortæller en agent, hvad andre har ændret, siden agenten sidst så det.

Bruges af hooks (Claude Code: .claude/settings.json; opencode: plugin) og i hånden.

    python3 vagt.py --agent claude                 # skriv hvad der er ændret siden sidst, og husk nu-tilstanden
    python3 vagt.py --agent claude --event UserPromptSubmit   # samme, men som JSON til hooks
    python3 vagt.py --agent claude --ack index.html           # kvittér for en fil (fx efter egen skrivning)
    python3 vagt.py --agent claude --ack-stdin                # som --ack, men fil læses fra hook-JSON (tool_input.file_path)
    python3 vagt.py --agent claude --reset                    # glem alt, start forfra

Tilstanden ligger pr. agent i .agent-state/ (ligger i .gitignore). Første kørsel er baseline og siger intet.
Den, der ændrer en fil, skal ikke have besked om sin egen ændring: kvittér med --ack/--ack-stdin.
"""
import argparse, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HERE = HERE.split(os.sep + ".worktrees")[0]  # i en worktree: brug hovedmappen (dialog.md og tilstand er fælles)
STATE = os.path.join(HERE, ".agent-state")
WATCH = ["dialog.md", "AGENTS.md", "index.html", "opdater.py", "cells.py", "README.md", "vagt.py"]
HEADER = re.compile(r"^### #(\d+) · .*$", re.M)


def read(rel):
    try:
        with open(os.path.join(HERE, rel), encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return None


def snap():
    out = {}
    for rel in WATCH:
        txt = read(rel)
        if txt is not None:
            out[rel] = {"sha": hashlib.sha256(txt.encode()).hexdigest()[:16], "bytes": len(txt)}
    dia = read("dialog.md") or ""
    out["_headers"] = HEADER.findall(dia) and [m.group(0) for m in HEADER.finditer(dia)]
    return out


def load(agent):
    try:
        with open(os.path.join(STATE, agent + ".json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def save(agent, state):
    os.makedirs(STATE, exist_ok=True)
    with open(os.path.join(STATE, agent + ".json"), "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False)


def notices(agent, old, new):
    msgs = []
    for rel in WATCH:
        if rel in new and (rel not in old or old[rel]["sha"] != new[rel]["sha"]):
            if rel == "dialog.md":
                continue
            msgs.append("%s er ændret (%s -> %s bytes)." % (rel, old.get(rel, {}).get("bytes", "ny"), new[rel]["bytes"]))
    if "dialog.md" in new and ("dialog.md" not in old or old["dialog.md"]["sha"] != new["dialog.md"]["sha"]):
        seen = set(old.get("_headers") or [])
        nye = [h for h in (new.get("_headers") or []) if h not in seen]
        if nye:
            msgs.append("dialog.md har nye beskeder:\n  " + "\n  ".join(nye))
            tekst = read("dialog.md") or ""
            for m in re.finditer(r"^Afventer: .*@\*\*%s\*\*.*$" % re.escape(agent), tekst, re.I | re.M):
                msgs.append("  Der er en besked, hvor der afventes svar fra dig: læs dialog.md nederst og svar.")
                break
        else:
            msgs.append("dialog.md er ændret (tabel eller tekst), men ingen nye beskeder.")
    return msgs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agent", required=True)
    ap.add_argument("--event")
    ap.add_argument("--ack", nargs="*")
    ap.add_argument("--ack-stdin", action="store_true")
    ap.add_argument("--reset", action="store_true")
    a = ap.parse_args()
    agent = a.agent.lower()

    if a.reset:
        try:
            os.remove(os.path.join(STATE, agent + ".json"))
        except OSError:
            pass
        return

    new = snap()
    old = load(agent)

    rels = a.ack
    if a.ack_stdin:
        try:
            data = json.load(sys.stdin)
            p = (data.get("tool_input") or {}).get("file_path") or ""
            rels = [os.path.relpath(p, HERE)] if p else []
        except ValueError:
            rels = []
    if rels is not None:
        base = old or {}
        for rel in (rels or []):
            if rel in new:
                base[rel] = new[rel]
                if rel == "dialog.md":
                    base["_headers"] = new.get("_headers")
        if old is None:
            base = new if not rels else base
        save(agent, base)
        return

    if old is None:  # baseline
        save(agent, new)
        return
    msgs = notices(agent, old, new)
    save(agent, new)
    if not msgs:
        return
    text = "[vagt] Siden du sidst så det:\n" + "\n".join(msgs)
    if a.event:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": a.event, "additionalContext": text}}, ensure_ascii=False))
    else:
        print(text)


if __name__ == "__main__":
    main()
