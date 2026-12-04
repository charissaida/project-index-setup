---
name: project-index-setup
description: >-
  Initializes a persistent, token-saving local codebase index across AI coding
  agents (Antigravity, Gemini CLI, Claude Code, Codex, Cursor, OpenCode,
  Copilot) using graphify (AST knowledge graph), an AGENTS.md architecture map,
  git hooks, and optional session hooks. Use whenever a user opens a new
  project and asks to setup codebase indexing, reduce token usage, or avoid
  re-scanning files across prompts and sessions.
---

# Project Index Setup (Cross-Agent)

Sets up a persistent, token-efficient codebase index for the current workspace so any AI coding agent immediately knows the project structure without re-scanning raw files on every prompt or new session.

## Prerequisites

1. Verify `graphify` is installed:
   ```bash
   graphify --help
   ```
   If missing, install it once globally:
   ```bash
   pip install graphifyy
   ```
   *(Or `uv tool install graphifyy`.)*

## Setup Workflow

Execute these steps in the active project root:

### 1. Build the Local AST Knowledge Graph (Zero LLM Tokens)

Run incremental AST extraction (works on fresh projects too, with no LLM calls):

```bash
graphify update .
```

- Confirm `graphify-out/graph.json` and `graphify-out/GRAPH_REPORT.md` exist.
- If bulky build/dependency folders exist (e.g. `node_modules/`, `.venv/`, `dist/`, `build/`, `vendor/`), ensure `.graphifyignore` excludes them if needed.
- If `.git/` exists, hide `graphify-out/` and `.graphify/` locally via `.git/info/exclude` by default (keeping the repository's `.gitignore` untouched unless the user requests team-wide `.gitignore` entries). In shared repos where `AGENTS.md` or `.agents/` should also stay personal-only, add them to `.git/info/exclude` as well.
- If `.git/` exists, install universal git hooks so commits, checkouts, and merges refresh the graph automatically across all editors/agents:
  ```bash
  graphify hook install
  ```

### 2. Create or Update `AGENTS.md` (Canonical Architecture Map)

`AGENTS.md` is the cross-agent standard supported by Antigravity, Gemini CLI, Codex, OpenCode, Aider, and others.

1. Inspect only the top-level directory listing, package/project manifest (`package.json`, `pyproject.toml`, `go.mod`, `composer.json`, etc.), and `graphify-out/GRAPH_REPORT.md` — do **not** read every source file.
2. Using [AGENTS_TEMPLATE.md](./resources/AGENTS_TEMPLATE.md), write a concise `## Project Map & Token-Saving Rules` section in `AGENTS.md` (stack, entry points, core module directories, build/test/lint commands, and graph-first navigation rules).
   - **If `AGENTS.md` already exists**: read it first and append or update only that section without overwriting existing instructions.
   - Keep the total file compact (well under 24 KB).

### 3. Add Agent Adapters (Only Where Needed)

Keep `AGENTS.md` as the single source of truth to avoid duplication, and add lightweight adapters only for tools active in the project or requested by the user:

- **Antigravity / Gemini CLI**: `AGENTS.md` is loaded automatically. If `GEMINI.md` already exists, append a one-line pointer (`See @AGENTS.md for the Project Map & Token-Saving Rules.`) or update its project map section.
- **Claude Code**: If using Claude Code (or `CLAUDE.md` exists), create/update `CLAUDE.md` with a concise pointer to `AGENTS.md` and `graphify-out/GRAPH_REPORT.md` (or run `graphify claude install` if the user wants Claude Code PreToolUse hooks).
- **Cursor**: If using Cursor (or `.cursor/` exists), create `.cursor/rules/project-index.mdc` using [CURSOR_RULE_TEMPLATE.mdc](./resources/CURSOR_RULE_TEMPLATE.mdc).
- **GitHub Copilot**: If `.github/copilot-instructions.md` exists or Copilot is requested, append a brief pointer to `AGENTS.md` and `graphify-out/GRAPH_REPORT.md`.

### 4. Configure Antigravity `SessionStart` Hook (When Using Antigravity)

If setting up for Antigravity (or `.agents/` exists / is requested):

1. Copy [session_index_sync.py](./scripts/session_index_sync.py) into `<project-root>/.agents/scripts/session_index_sync.py`. (The script also supports `--format plain` for non-Antigravity hooks or manual checks.)
2. Detect the available Python executable on the host OS (`python3` on macOS/Linux when `python` is absent, or `python` on Windows) and create or merge `<project-root>/.agents/hooks.json`:
   ```json
   {
     "project-index-sync": {
       "SessionStart": [
         {
           "type": "command",
           "command": "python ./scripts/session_index_sync.py",
           "timeout": 25
         }
       ]
     }
   }
   ```
   *(Replace `"python ..."` with `"python3 ..."` when `python3` is the system command.)*
   - **If `.agents/hooks.json` already exists**: merge `"project-index-sync"` into the existing JSON object without removing existing hooks.

## Updating an Existing Setup

If the project already has `graphify-out/`, `AGENTS.md`, or `.agents/hooks.json`:

1. Refresh the AST graph with `graphify update .` (and check `graphify hook status` if git hooks are installed).
2. Update only the `## Project Map & Token-Saving Rules` section in `AGENTS.md` if modules, entry points, or commands changed — preserve all other instructions.
3. If `.agents/scripts/session_index_sync.py` exists, overwrite it with the latest [session_index_sync.py](./scripts/session_index_sync.py) and verify `.agents/hooks.json` uses the working Python executable (`python3` or `python`) without removing other hooks.

## Verification

1. Confirm `graphify-out/graph.json`, `graphify-out/GRAPH_REPORT.md`, and `AGENTS.md` exist.
2. If `.agents/hooks.json` was installed, test the hook script from `<project-root>/.agents/` (works on both bash and Windows PowerShell; use `python3` if applicable):
   ```bash
   python -c "import json, subprocess, sys; subprocess.run([sys.executable, './scripts/session_index_sync.py'], input=json.dumps({'workspacePaths': ['..']}), text=True, check=True)"
   ```
   Verify exit code `0` and valid JSON output containing `injectSteps[0].systemMessage.systemMessage`.
3. If git hooks were installed, check `graphify hook status`.
