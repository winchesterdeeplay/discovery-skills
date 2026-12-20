"""Idea board: an append-only ledger of typed notes that moves a discovery run through its phases.

  python3 board.py init "problem" --axis source=a,b --axis timing=x,y [--min-ideas 6]
  python3 board.py write KIND "key=value | key=value" [--by LENS]
  python3 board.py read | gaps | phase [ideate|classify|test|decide]

The board lives in $DISCOVERY_DIR, else ./runs/discovery. Every refusal prints its reason and exits 1.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

PHASES = ("ideate", "classify", "test", "decide")
# kind: (label prefix, required fields)
KINDS = {
    "TABOO": ("T", ("mechanism", "origin")),  # a mechanism already tried or known: generators must not repeat it
    "IDEA": ("I", ("mechanism", "cell", "kill_test")),
    "VERDICT": ("V", ("idea", "overlap")),  # the judge's: does the idea repeat a TABOO or an earlier IDEA
    "CLAIM": ("C", ("idea",)),  # who is testing which idea now
    "FAIL": ("F", ("idea", "evidence")),  # the idea was falsified
    "RESULT": ("R", ("idea", "evidence", "metric")),  # the idea survived its kill test
}
OVERLAPS = ("none", "marginal", "large", "complete")
REPEATS = ("large", "complete")
LENS_STRIKES = 2  # a lens judged to repeat known mechanisms this often is retired, not replaced
FIELD_CAP = 300
PLACEHOLDERS = ("tbd", "todo", "pending", "unverified", "not verified", "should work", "should pass",
                "looks right", "looks correct", "seems to work", "to be verified", "will verify", "n/a")


def home():
    return Path(os.environ.get("DISCOVERY_DIR", "runs/discovery"))


def load_state():
    path = home() / "state.json"
    if not path.exists():
        sys.exit("no board: run `board.py init` first")
    return json.loads(path.read_text())


def save_state(state):
    (home() / "state.json").write_text(json.dumps(state, indent=1))


def notes():
    path = home() / "board.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def parse(text):
    fields = {}
    for part in text.split("|"):
        key, sep, value = part.partition("=")
        if not sep:
            raise ValueError(f"not key=value: {part.strip()!r}")
        fields[key.strip()] = value.strip()[:FIELD_CAP]
    return fields


def placeholder(value):
    norm = value.strip().lower()
    return not norm or any(norm == p or (norm.startswith(p) and not norm[len(p):][:1].isalpha())
                           for p in PLACEHOLDERS)


def norm(text):
    return re.sub(r"\W+", " ", text.lower()).strip()


def struck_lenses(board):
    ideas = {n["label"]: n for n in board if n["kind"] == "IDEA"}
    strikes = {}
    for n in board:
        if n["kind"] == "VERDICT" and n["fields"]["overlap"] in REPEATS and n["fields"]["idea"] in ideas:
            lens = ideas[n["fields"]["idea"]]["by"]
            strikes[lens] = strikes.get(lens, 0) + 1
    return {lens for lens, count in strikes.items() if count >= LENS_STRIKES}


def refuse_write(kind, fields, by, board, state):
    """The reason the note is refused, or None."""
    _, required = KINDS[kind]
    missing = [k for k in required if not fields.get(k)]
    if missing:
        return f"{kind} needs {', '.join(missing)}"
    labels = {n["label"] for n in board}
    if kind == "IDEA":
        if state["phase"] != "ideate":
            return "IDEA only in phase ideate: reopen it with `phase ideate`"
        if not by:
            return "IDEA needs --by LENS"
        if by in struck_lenses(board):
            return f"lens {by} is retired: its ideas repeated known mechanisms {LENS_STRIKES} times"
        cell = dict(p.split(":", 1) for p in fields["cell"].split(",") if ":" in p)
        unknown = [a for a in cell if a not in state["axes"]]
        if unknown or not cell:
            return f"cell must be axis:value,... over axes {sorted(state['axes'])}"
    if kind in ("VERDICT", "CLAIM", "FAIL", "RESULT") and fields["idea"] not in labels:
        return f"no note {fields['idea']}"
    if kind == "VERDICT":
        if fields["overlap"] not in OVERLAPS:
            return f"overlap must be one of {OVERLAPS}"
        if fields["overlap"] != "none" and fields.get("with") not in labels:
            return "a repeat names the note it repeats: with=T<n>|I<n>"
    if kind in ("FAIL", "RESULT") and placeholder(fields["evidence"]):
        return "evidence is a placeholder: state what was run and what it printed"
    if kind in ("TABOO", "IDEA"):
        for n in board:
            if n["kind"] in ("TABOO", "IDEA") and norm(n["fields"]["mechanism"]) == norm(fields["mechanism"]):
                return f"duplicate of {n['label']}"
    return None


def survivors(board):
    """Ideas whose latest verdict is none or marginal."""
    latest = {}
    for n in board:
        if n["kind"] == "VERDICT":
            latest[n["fields"]["idea"]] = n["fields"]["overlap"]
    return [n for n in board if n["kind"] == "IDEA" and latest.get(n["label"]) in ("none", "marginal")]


def refuse_phase(target, board, state):
    if target != "ideate" and PHASES.index(target) != PHASES.index(state["phase"]) + 1:
        return f"{state['phase']} moves only to the next phase or back to ideate"
    ideas = [n for n in board if n["kind"] == "IDEA"]
    if target == "classify":
        lenses = {n["by"] for n in ideas}
        if len(ideas) < state["min_ideas"] or len(lenses) < 2:
            return f"classify needs {state['min_ideas']} ideas from 2+ lenses: have {len(ideas)} from {len(lenses)}"
    if target == "test":
        judged = {n["fields"]["idea"] for n in board if n["kind"] == "VERDICT"}
        unjudged = [n["label"] for n in ideas if n["label"] not in judged]
        if unjudged:
            return f"test needs a VERDICT on every idea: missing {', '.join(unjudged)}"
    if target == "decide":
        tested = {n["fields"]["idea"] for n in board if n["kind"] in ("FAIL", "RESULT")}
        if not tested & {n["label"] for n in survivors(board)}:
            return "decide needs a FAIL or RESULT on at least one surviving idea"
    return None


def covered_cells(board):
    cells = []
    for n in board:
        if n["kind"] in ("IDEA", "TABOO") and n["fields"].get("cell"):
            cells.append(dict(p.split(":", 1) for p in n["fields"]["cell"].split(",") if ":" in p))
    return cells


def gaps(board, state):
    """Axis values no idea or taboo touches yet, then the pairs of values never combined."""
    cells = covered_cells(board)
    lines = []
    for axis, values in state["axes"].items():
        empty = [v for v in values if not any(c.get(axis) == v for c in cells)]
        if empty:
            lines.append(f"{axis}: untouched {', '.join(empty)}")
    axes = list(state["axes"])
    for i, a in enumerate(axes):
        for b in axes[i + 1:]:
            for va in state["axes"][a]:
                for vb in state["axes"][b]:
                    if not any(c.get(a) == va and c.get(b) == vb for c in cells):
                        lines.append(f"{a}:{va},{b}:{vb}")
    return lines


def render(board, state):
    out = [f"PROBLEM {state['problem']}", f"PHASE {state['phase']}"]
    retired = struck_lenses(board)
    if retired:
        out.append(f"RETIRED LENSES {', '.join(sorted(retired))}")
    for kind in KINDS:
        rows = [n for n in board if n["kind"] == kind]
        if rows:
            out.append(f"## {kind}")
            out += [f"{n['label']}{' @' + n['by'] if n.get('by') else ''} {n['text']}" for n in rows]
    tested = {n["fields"]["idea"] for n in board if n["kind"] in ("FAIL", "RESULT")}
    untested = [n["label"] for n in survivors(board) if n["label"] not in tested]
    if untested:
        out.append(f"UNTESTED SURVIVORS {', '.join(untested)}")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    init = sub.add_parser("init")
    init.add_argument("problem")
    init.add_argument("--axis", action="append", required=True, help="name=v1,v2,...")
    init.add_argument("--min-ideas", type=int, default=6)
    write = sub.add_parser("write")
    write.add_argument("kind", choices=KINDS)
    write.add_argument("text")
    write.add_argument("--by", default="")
    sub.add_parser("read")
    sub.add_parser("gaps")
    phase = sub.add_parser("phase")
    phase.add_argument("target", nargs="?", choices=PHASES)
    args = parser.parse_args()

    if args.cmd == "init":
        home().mkdir(parents=True, exist_ok=True)
        if (home() / "state.json").exists():
            sys.exit(f"board exists in {home()}: set DISCOVERY_DIR for a new run")
        axes = {}
        for spec in args.axis:
            name, _, values = spec.partition("=")
            axes[name.strip()] = [v.strip() for v in values.split(",") if v.strip()]
        save_state({"problem": args.problem, "phase": "ideate", "axes": axes, "min_ideas": args.min_ideas})
        print(f"board {home()} phase ideate axes {axes}")
        return
    state, board = load_state(), notes()
    if args.cmd == "write":
        try:
            fields = parse(args.text)
        except ValueError as err:
            sys.exit(f"refused: {err}")
        reason = refuse_write(args.kind, fields, args.by, board, state)
        if reason:
            sys.exit(f"refused: {reason}")
        prefix = KINDS[args.kind][0]
        label = f"{prefix}{sum(n['kind'] == args.kind for n in board) + 1}"
        note = {"label": label, "kind": args.kind, "by": args.by, "text": args.text, "fields": fields}
        with open(home() / "board.jsonl", "a") as f:
            f.write(json.dumps(note) + "\n")
        print(f"{label} written")
    elif args.cmd == "read":
        print(render(board, state))
    elif args.cmd == "gaps":
        print("\n".join(gaps(board, state)) or "no gaps")
    elif args.cmd == "phase":
        if args.target is None:
            print(state["phase"])
            return
        reason = refuse_phase(args.target, board, state)
        if reason:
            sys.exit(f"refused: {reason}")
        state["phase"] = args.target
        save_state(state)
        print(f"phase {args.target}")


if __name__ == "__main__":
    main()
