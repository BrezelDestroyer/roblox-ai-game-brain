---
title: Roblox Studio MCP Guide (für AI-Coding-Agents)
type: tutorial
tags: [ai, mcp, roblox-studio, tutorial, automation]
created: 2026-12-03
---

# Roblox Studio MCP Guide — AI direkt mit Studio verbinden

Das **Model Context Protocol (MCP)** ermöglicht es AI-Agents (Claude Code, Cursor, VS Code Copilot, Antigravity etc.), direkt mit einer laufenden **Roblox Studio**-Instanz zu kommunizieren: Hierarchien lesen, Scripts bearbeiten, Luau-Code im Studio ausführen, Playtests steuern und Assets inspizieren.

Verwandte Notizen: [[MOC_AI_Workflows]], [[AI_And_MCP_Repos]], [[Toolchain_And_Build]]

---

## Methode 1: Offizieller Built-in MCP Server in Roblox Studio (Empfohlen als Basis)
Roblox unterstützt MCP mittlerweile **nativ direkt in Roblox Studio** (Windows-Wrapper: `%LOCALAPPDATA%\Roblox\mcp.bat`):

1. Öffne **Roblox Studio** und lade einen **Place** (Startscreen reicht nicht!).
2. Öffne oben rechts das **Assistant**-Fenster → klicke **`…` (Manage MCP Servers)** → aktiviere **Enable Studio as MCP server**.
3. Trage in **Antigravity** (`C:\Users\Shadow\.gemini\config\mcp_config.json` bzw. über **`…` → MCP Servers**) ein:
```json
{
  "mcpServers": {
    "Roblox_Studio": {
      "command": "cmd.exe",
      "args": [
        "/c",
        "cd /d %LOCALAPPDATA%\\Roblox && .\\mcp.bat"
      ]
    }
  }
}
```
4. In Antigravity unter **`…` → MCP Servers** neu laden → der AI-Agent erhält Live-Werkzeuge wie `script_read`, `script_search` und Live-Luau-Evaluation direkt in deinem offenen Place!

---

## Methode 2: Offizielle Open-Source-Referenz (`Roblox/studio-rust-mcp-server`)
GitHub: `https://github.com/Roblox/studio-rust-mcp-server`

### Architektur
- **Rust-Binary (`rbx-studio-mcp`)**: Spricht per `stdio` mit dem AI-Client und startet lokal einen HTTP-Server (`axum`).
- **Studio-Plugin**: Pollt den lokalen Server und führt Kommandos (`run_code`, Hierarchie-Abfragen, Edits) direkt im offenen Place aus.

### Setup-Schritte (Windows)
1. Precompiled Binary (`rbx-studio-mcp.exe`) aus den GitHub Releases laden.
2. Einmalig ausführen → installiert automatisch das Companion-Plugin in `%LOCALAPPDATA%\Roblox\Plugins\`.
3. In einen festen Ordner verschieben (z. B. `C:\tools\rbx-studio-mcp.exe`).
4. In der MCP-Config des AI-Clients eintragen:
```json
{
  "mcpServers": {
    "roblox-studio": {
      "command": "C:\\tools\\rbx-studio-mcp.exe",
      "args": ["--stdio"]
    }
  }
}
```
5. AI-Client **und** Roblox Studio neu starten.

---

## Methode 3: Erweiterte Community-MCP-Server (35+ Tools, Debugging, Multiplayer)
Wenn der native MCP nicht ausreicht (z. B. für Viewport-Screenshots, Terrain-Editing, UI-Generierung oder Multiplayer-Playtest-Automatisierung):

| Repository | Stärke / Fokus |
|---|---|
| `boshyxd/robloxstudio-mcp` | Umfangreiches Toolset (Instance-Manipulation, UI, Terrain, sichere Script-Edits) via Node.js/TS + Studio-Plugin |
| `Chrrxs/robloxstudio-mcp` | Runtime-Debugging, Playtest-Steuerung, Multiplayer-Peer-Evaluation, Viewport-Screenshots |
| `hope1026/weppy-roblox-mcp` | Bidirektionaler Sync für Instances, Lighting & Assets mit Dashboard |
| `andrian-syh/roblox-optimum` | Zero-Dependency CLI/MCP-Auditor für Server-Authority, Memory-Leaks & Lifecycle-Safety |

---

## Goldene Regeln für AI-Agents beim Arbeiten mit Studio MCP
1. **Rojo bleibt Single Source of Truth für Code**: Scripts immer im Git-Repository (`game/src/`) pflegen und via Rojo syncen, statt sie nur lose im Studio zu ändern.
2. **Explizite Pfade statt vager Hinweise**: Immer vollständige Explorer-Pfade nennen (z. B. `ServerScriptService.Systems.InventoryService` statt „das Inventar-Script“).
3. **Backup vor Massen-Automation**: Vor großen MCP-Batch-Änderungen immer `git commit` + Place-Backup (`.rbxl`) speichern.
4. **Kontext begrenzen**: Nur die relevanten Module und Services abfragen, nicht den gesamten Workspace blind dumpen (dafür nutzen wir [[Graphify_And_Obsidian_Workflow]]).

Zurück zu [[MOC_AI_Workflows]] | [[00_Home]].
