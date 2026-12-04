#!/usr/bin/env python3
"""Cross-platform session hook helper: syncs local graphify AST index and emits a short reminder."""

import argparse
import json
import os
import shutil
import subprocess
import sys


def resolve_workspace(payload: dict) -> str:
    workspace_paths = payload.get("workspacePaths") or []
    workspace = workspace_paths[0] if workspace_paths else payload.get("cwd")
    if workspace and os.path.isdir(workspace):
        return workspace
    # Fallback when invoked from <project>/.agents/scripts/
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync local graphify index on session start.")
    parser.add_argument(
        "--format",
        choices=["antigravity", "plain"],
        default="antigravity",
        help="Output format for stdout.",
    )
    args = parser.parse_args()

    payload = {}
    if not sys.stdin.isatty():
        try:
            raw = sys.stdin.read()
            if raw.strip():
                payload = json.loads(raw)
        except Exception:
            payload = {}

    workspace = resolve_workspace(payload)
    graphify_bin = shutil.which("graphify")

    if graphify_bin:
        try:
            subprocess.run(
                [graphify_bin, "update", "."],
                cwd=workspace,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=20,
                check=False,
            )
        except Exception:
            pass

    report_path = os.path.join(workspace, "graphify-out", "GRAPH_REPORT.md")
    graph_path = os.path.join(workspace, "graphify-out", "graph.json")
    status_note = (
        "ready at graphify-out/GRAPH_REPORT.md"
        if (os.path.isfile(report_path) or os.path.isfile(graph_path))
        else "not indexed yet"
    )

    msg = (
        f"Project index ({status_note}). "
        "Before grepping or reading multiple files, check AGENTS.md and "
        "graphify-out/GRAPH_REPORT.md or run `graphify query` / `graphify path` / "
        "`graphify explain`, then read only targeted line ranges."
    )

    if args.format == "plain":
        print(msg)
    else:
        print(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": msg}}]}))


if __name__ == "__main__":
    main()
