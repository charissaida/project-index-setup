# project-index-setup

A cross-agent skill that gives any repository a **persistent, token-saving local codebase index** — so AI coding agents know your architecture immediately on session start without re-scanning raw files on every prompt.

Works across **Google Antigravity**, **Gemini CLI**, **Claude Code**, **OpenAI Codex**, **Cursor**, **OpenCode**, **GitHub Copilot**, and other Agent Skills-compatible tools.

## How It Works

1. **Zero-LLM AST Knowledge Graph (`graphify`)**: Runs `graphify update .` locally to generate `graphify-out/graph.json` and `graphify-out/GRAPH_REPORT.md` (modules, call/import edges, central hubs) using zero LLM tokens.
2. **Universal `AGENTS.md` Architecture Map**: Creates a compact project map + graph-first navigation rules in `AGENTS.md`, with lightweight adapters for `GEMINI.md`, `CLAUDE.md`, `.cursor/rules/project-index.mdc`, or `.github/copilot-instructions.md` when needed.
3. **Automatic Index Sync**:
   - Universal git hooks (`graphify hook install`) refresh the graph on `post-commit`, `post-checkout`, `post-merge`, and `post-rewrite` for every editor/agent.
   - Antigravity `SessionStart` hook (`.agents/hooks.json` + `session_index_sync.py`) syncs the graph and injects a short reminder when a new session starts.

## Prerequisites

- Python 3.10+
- [`graphifyy`](https://pypi.org/project/graphifyy/) CLI:
  ```bash
  pip install graphifyy
  # or
  uv tool install graphifyy
  ```

## Installation

### Option 1: Install via Skills CLI (after publishing to GitHub)

```bash
npx skills add <your-github-username>/project-index-setup -g
```

### Option 2: Manual Install (Copy `skills/project-index-setup`)

Copy `skills/project-index-setup/` into your agent's global or project skills folder:

| Agent / Tool | Global Path | Project Path |
| :--- | :--- | :--- |
| **Antigravity** | `~/.gemini/config/skills/project-index-setup/` | `.agents/skills/project-index-setup/` |
| **Claude Code** | `~/.claude/skills/project-index-setup/` | `.claude/skills/project-index-setup/` |
| **Codex / OpenCode / Universal** | `~/.agents/skills/project-index-setup/` | `.agents/skills/project-index-setup/` |
| **Cursor** | `~/.cursor/skills/project-index-setup/` | `.cursor/skills/project-index-setup/` |

## Usage

Open any project in your AI coding agent and ask:

> "Run the `project-index-setup` skill for this project."

## Repository Structure

```text
.
├── LICENSE
├── README.md
└── skills/
    └── project-index-setup/
        ├── SKILL.md
        ├── resources/
        │   ├── AGENTS_TEMPLATE.md
        │   └── CURSOR_RULE_TEMPLATE.mdc
        └── scripts/
            └── session_index_sync.py
```

## License

MIT
