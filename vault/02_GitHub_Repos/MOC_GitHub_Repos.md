---
title: MOC — Kuratierte GitHub-Repositories (Roblox & AI)
type: moc
tags: [moc, github, repos, open-source, roblox, luau, ai]
created: 2026-12-03
---

# MOC: Kuratierte GitHub-Repositories für unseren Roblox AI-Stack

Statt Code von Grund auf neu zu erfinden (oder riskante Free-Models aus der Toolbox zu nutzen), bauen professionelle Roblox-Studios und AI-Workflows auf einem modularen Open-Source-Stack aus GitHub auf.

---

## Kategorien
1. [[Toolchain_And_Build]] — Sync, Package-Manager, Linting, Offline-Runtime (`Rojo`, `Rokit`, `Pesde`, `Wally`, `Lune`, `Selene`, `StyLua`, `Luau-LSP`)
2. [[Core_Frameworks_And_Libs]] — DataStores, Networking, ECS, UI & Lifecycle (`ProfileStore`, `Blink`, `Jecs`, `Vide`, `Fusion`, `Trove`, `Janitor`, `Cmdr`, `awesome-roblox`)
3. [[AI_And_MCP_Repos]] — Wissensgraphen, Studio-MCP-Server & AI-Agent-Regeln (`Graphify`, `studio-rust-mcp-server`, `robloxstudio-mcp`, `roblox-optimum`)

---

## Unser empfohlener Produktions-Stack (2026)

| Schicht | Tool / Repo | Warum wir es nutzen |
|---|---|---|
| **Toolchain-Versionierung** | `rojo-rbx/rokit` | Fixiert exakte Tool-Versionen (`rokit.toml`) |
| **Studio-Sync** | `rojo-rbx/rojo` | Git-Versionierung + lokales Coden für AI-Agents |
| **Package-Manager** | `pesde-pkg/pesde` (oder `Wally`) | Moderner Luau-Package-Manager (Multi-Runtime) |
| **DataStore** | `MadStudioRoblox/ProfileStore` | Session-Locking, Schutz vor Datenverlust & Duping |
| **Networking** | `1Axen/Blink` | Extrem schnelles, typisiertes Schema-Networking |
| **Lifecycle / Cleanup** | `Sleitnick/RbxUtil` (`Trove` + `Signal`) | Keine Memory Leaks bei Instanzen & Connections |
| **UI** | `centau/vide` oder `Elttob/Fusion` | Reaktive, saubere UI ohne `Instance.new`-Chaos |
| **ECS (optional)** | `Ukendio/jecs` | High-Performance für hunderte NPCs / Projektile |
| **Wissensgraph** | `Graphify-Labs/graphify` | Persistenter Graph + Obsidian-Export für AI-Agents |
| **Studio-Bridge** | Native Studio MCP / `Roblox/studio-rust-mcp-server` | Live-Inspektion & Ausführung in Roblox Studio |

Zurück zu [[00_Home]].
