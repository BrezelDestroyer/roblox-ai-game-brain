# CLAUDE.md

See `AGENTS.md` in the repository root for the authoritative Roblox Luau, Rojo, Studio MCP, Obsidian Vault, and Graphify engineering guidelines.

## Quick Reminders
- Start every Luau script with `--!strict`.
- Never trust the client; enforce server authority and rate-limit all remotes.
- Use `task.*` (never `wait`/`spawn`/`delay`), `Trove` for cleanup, and `ProfileStore` for DataStores.
- Record all new learnings and architectural decisions inside `vault/05_Session_Knowledge/` with `[[wikilinks]]` and commit cleanly so GitHub + Obsidian + Graphify stay in sync.
