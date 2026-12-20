"""Claude Code PreToolUse hook: while a discovery board is in phase ideate, outside lookup is blocked.

Ideas come from the problem, the local evidence and the board's TABOO list; known solutions are looked up in
phase classify, to label ideas, not to source them. Exit 2 blocks the call and shows the reason to the agent.
"""
import json
import os
import re
import sys
from pathlib import Path

LOOKUP_TOOLS = {"WebSearch", "WebFetch"}
LOOKUP_MCP = re.compile(r"^mcp__.*(fetch|search|brows|navigat|web)", re.I)
LOOKUP_SHELL = re.compile(r"\b(curl|wget|lynx|gh\s+search)\b")
ANCHORS = re.compile(r"references/cases\.md")  # worked examples anchor the generators


def blocked(call):
    tool, args = call.get("tool_name", ""), call.get("tool_input", {})
    if tool in LOOKUP_TOOLS or LOOKUP_MCP.search(tool):
        return f"{tool} is outside lookup"
    if tool == "Bash" and LOOKUP_SHELL.search(args.get("command", "")):
        return "the shell command reaches the network"
    if ANCHORS.search(json.dumps(args)):
        return "worked examples are read only after ideation"
    return None


def main():
    state = Path(os.environ.get("DISCOVERY_DIR", "runs/discovery")) / "state.json"
    if not state.exists() or json.loads(state.read_text()).get("phase") != "ideate":
        return
    reason = blocked(json.load(sys.stdin))
    if reason:
        print(f"discovery gate: phase ideate, {reason}. Write IDEA notes from your lens first "
              "(`board.py write IDEA ...`); lookup opens in phase classify.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
