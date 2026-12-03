# CLAUDE.md

See `AGENTS.md` in the repository root for the authoritative Roblox Luau, Rojo, Studio MCP, Obsidian Vault, and Graphify engineering guidelines.

## Quick Reminders
- **VAULT-FIRST RULE (Mandatory)**: Always look up instructions, 2026 Roblox APIs, Blender 5.3 specs, frameworks, and project decisions inside `vault/` (`00_Home.md`, `06_Duo_Dino_Sanctuary/`, `07_Official_Roblox_Skills/`, `01_AI_Tutorials/`, and the 13.04 GB local atlas `90_External_Knowledge_Base/`) BEFORE coding, modeling, or guessing!
- Start every Luau script with `--!strict`.
- Never trust the client; enforce server authority and rate-limit all remotes.
- Use `task.*` (never `wait`/`spawn`/`delay`), `Trove` for cleanup, and `ProfileStore` for DataStores.
- Record all new learnings and architectural decisions inside `vault/05_Session_Knowledge/` with `[[wikilinks]]` and commit cleanly so GitHub + Obsidian + Graphify stay in sync.
