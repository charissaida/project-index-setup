## Project Map & Token-Saving Rules

### Architecture Overview
<!-- Keep concise (aim for < 2 KB for this section, well under rule size caps) -->
- **Stack**: <language / framework / package manager>
- **Entry Points**: <main files, routes, CLI entry>
- **Core Modules**:
  - `<dir/>`: <responsibility>
- **Build / Test / Lint**: `<commands>`

### Codebase Navigation (Token Optimization)
1. **Check the graph before scanning raw files**: Read `graphify-out/GRAPH_REPORT.md` or run `graphify query "<topic>"`, `graphify explain "<symbol>"`, or `graphify path "<from>" "<to>"` before doing broad greps or multi-file reads.
2. **Targeted reads only**: After locating the exact file or symbol, read only the relevant line range instead of loading entire large files into context.
3. **Keep the index fresh**: Run `graphify update .` after major structural edits (or rely on git hooks / session hooks if configured).
