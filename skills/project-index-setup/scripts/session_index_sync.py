#!/usr/bin/env python3
"""Cross-platform session hook helper: syncs local graphify AST index and emits a short reminder."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys


def resolve_workspace(payload: dict) -> str:
    script_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    workspace_paths = payload.get("workspacePaths") or []
    normalized_script_root = os.path.normcase(os.path.normpath(script_root))

    for path in workspace_paths:
        if path and os.path.normcase(os.path.normpath(path)) == normalized_script_root and os.path.isdir(path):
            return path

    workspace = workspace_paths[0] if workspace_paths else payload.get("cwd")
    if workspace and os.path.isdir(workspace):
        return workspace
    return script_root


def find_graphify(workspace: str) -> str | None:
    found = shutil.which("graphify")
    if found:
        return found

    candidates = [
        os.path.join(workspace, ".venv", "Scripts", "graphify.exe"),
        os.path.join(workspace, ".venv", "bin", "graphify"),
        os.path.expanduser(os.path.join("~", ".local", "bin", "graphify.exe")),
        os.path.expanduser(os.path.join("~", ".local", "bin", "graphify")),
    ]
    for candidate in candidates:
        if os.path.isfile(candidate):
            return candidate
    return None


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
    graphify_bin = find_graphify(workspace)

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
    if os.path.isfile(report_path) or os.path.isfile(graph_path):
        status_note = "ready at graphify-out/GRAPH_REPORT.md"
    elif not graphify_bin:
        status_note = "graphify CLI not found in PATH or .venv"
    else:
        status_note = "not indexed yet"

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
