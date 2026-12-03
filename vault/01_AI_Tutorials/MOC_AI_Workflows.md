---
title: MOC — AI-Workflows für Roblox-Entwicklung
type: moc
tags: [moc, ai, roblox, mcp, luau, workflow]
created: 2026-12-03
---

# MOC: AI-Tutorials speziell für AI-Coding-Agents (Roblox)

Moderne Roblox-Entwicklung mit AI-Agents (wie Antigravity, Claude Code, Cursor oder Codex) unterscheidet sich radikal von einfachem „Copy-Paste aus einem Chat“. Damit ein AI-Agent **produktionsreifen, exploit-sicheren und wartbaren Luau-Code** schreibt, braucht er drei Säulen:

1. **Direkten Werkzeugzugriff auf Roblox Studio & Dateisystem** → [[Roblox_Studio_MCP_Guide]] & [[Toolchain_And_Build]] (Rojo + MCP)
2. **Strikte, maschinenlesbare Luau-Regeln** → [[Luau_Rules_For_AI_Agents]] (`AGENTS.md` / `CLAUDE.md` / `.cursorrules`)
3. **Persistentes Langzeitgedächtnis als Wissensgraph** → [[Graphify_And_Obsidian_Workflow]] (Graphify + Obsidian Vault + GitHub)

---

## Die 5 Kern-Guides in diesem Bereich
- [[Roblox_Studio_MCP_Guide]] — Wie AI-Agents live mit Roblox Studio kommunizieren (Native MCP + Community-MCPs)
- [[Luau_Rules_For_AI_Agents]] — Vermeidung typischer AI-Fallen (Lua 5.1 Relikte, Memory Leaks, Client-Exploits)
- [[Graphify_And_Obsidian_Workflow]] — Codebase & Wissen als Graph speichern statt Context Window zu fluten
- [[AI_UI_And_Studio_Tools]] — Spezialisierte AI- & UI-Tools aus der `#robloxdev`-Szene (Lemonade AI, Framewisp, `roblox-optimum`)
- [[Blender_5_3_Roblox_Pipeline_Cheatsheet]] — Verifizierte Blender 5.3 → Roblox Studio 3D/Baking/Rigging/FBX-Regeln

---

## Empfohlener End-to-End AI-Dev-Loop
```mermaid
flowchart LR
    A[Idee / Feature in Obsidian] --> B[Planung mit AI-Agent]
    B --> C[Luau-Code lokal via Rojo & Git]
    C --> D[Live-Sync & Test via Studio MCP]
    D --> E[Playtest & MicroProfiler in Studio]
    E --> F[Learnings zurück in Vault + Graphify + GitHub]
    F --> A
```

Zurück zu [[00_Home]].
