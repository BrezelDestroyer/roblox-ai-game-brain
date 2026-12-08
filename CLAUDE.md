# CLAUDE.md

See `AGENTS.md` in the repository root for the authoritative Roblox Luau, Rojo, Obsidian Vault, and Blender development guidelines.

## Quick Reminders

- **VAULT-FIRST:** Read `vault/00_Home.md` and consult relevant local Vault documents before making project changes.
- **Missing files:** Never assume optional external knowledge-base files are available. Report missing documentation and continue with verified sources.
- **Luau:** Every `.luau` script must start with `--!strict`.
- **Security:** Never trust client input. Validate remote requests and keep important game logic server-authoritative.
- **Modern APIs:** Prefer `task.*` instead of deprecated `wait()`, `spawn()`, and `delay()`.
- **Cleanup:** Use the project's established cleanup framework, such as Trove or Janitor.
- **Persistence:** Follow the project's ProfileStore conventions.
- **Documentation:** Record important findings and decisions in `vault/05_Session_Knowledge/` using `[[wikilinks]]` where useful.
- **Git:** Only commit or push changes when explicitly requested by the user.
- **Graphify:** Optional. No Graphify Pro subscription is required.
