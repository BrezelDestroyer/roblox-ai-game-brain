# Roblox AI Game Dev — Obsidian Vault, Knowledge Graph & Game Repo

Dieses Repository ist unser zentrales **Second Brain + Roblox-Spielprojekt**, aufgebaut für die Zusammenarbeit zwischen Mensch, **AI-Coding-Agents**, **Obsidian** und **Graphify**.

## Struktur

```text
RobloxGame/
├── AGENTS.md                        # AI-for-AI Engineering Rules (Luau 2026, Blender 5.3, MCP, Obsidian)
├── CLAUDE.md                        # Spiegel/Einstiegspunkt für Claude Code & MCP-Clients
├── assets/blender/                  # Prozedurale Blender-5.3-Skripte, 3D-Rigs, Texturen & Animationen
├── scripts/                         # Automatisierte Mega-Vault Harvester & Blender-5.3 API-Dumper
├── vault/                           # Vollständiger Obsidian Vault (einfach in Obsidian öffnen!)
│   ├── 00_Home.md                   # Master Dashboard & Map of Content
│   ├── 01_AI_Tutorials/             # MCP, strikte Luau-Regeln, Graphify, Blender-5.3-Cheatsheet
│   ├── 02_GitHub_Repos/             # Kuratierter Roblox Open-Source Tech-Stack
│   ├── 03_TikTok_Trends/            # Verifizierter Live-TikTok-Scan (Dez 2026) & Playbook
│   ├── 04_Game_Ideas/               # 5 konkrete, trend-basierte Spielkonzepte
│   ├── 05_Session_Knowledge/        # Laufend wachsendes Session-Wissen & ADRs
│   ├── 06_Duo_Dino_Sanctuary/       # Aktives Spielprojekt: GDD, Art Direction, QC-Log & Import-Guide
│   ├── 07_Official_Roblox_Skills/   # 15 offizielle 2026 Roblox Studio AI-Skills + llms.txt & Best-Practices
│   ├── 08_Map_Building/             # Kuratierte 2026 Mapbau-Bibel, Welt-Blueprint & Environment-Standards
│   ├── 90_External_Knowledge_Base/  # Lokaler 15,91 GB Offline-Mega-Atlas inkl. 2,87 GB Mapbau-Pack (.gitignored)
│   └── 99_Templates/                # Vorlagen für neue Systeme, Learnings & TikTok-Hooks
└── game/                            # Roblox Rojo-Spielprojekt (`--!strict` Luau)
```

## Schnellstart

### 1. Obsidian Vault öffnen
1. Öffne **Obsidian** → **Open folder as vault** → wähle den Ordner `vault/`.
2. Starte bei `00_Home.md` und öffne die **Graph View** (`Ctrl+G`) für die farbcodierten Cluster.

### 2. GitHub & Graphify Anbindung
- **GitHub Repository**: `https://github.com/l6333831-tech/roblox-ai-game-brain`
- **Graphify Pro Workspace**: `https://app.graphify.com/luca-s-workspace`
- Jeder `git push` auf `main` aktualisiert automatisch den **Graphify Knowledge Graph** (inkl. vollständigem Obsidian Vault + Codebase dank Graphify Pro!).
- Optional lokal ohne Account mit `uv`:
  ```powershell
  uv tool install "graphifyy[mcp,watch]"
  graphify extract .
  ```

## Wissens-Update-Regel
Alles Neue, das wir während der Entwicklung lernen (Bugs, Luau-Patterns, Performance-Tricks, TikTok-Tests, Balancing), wird direkt in `vault/05_Session_Knowledge/` dokumentiert, verlinkt und ins GitHub-Repo committed — sodass **Obsidian** und **Graphify** immer auf dem neuesten Stand bleiben.
