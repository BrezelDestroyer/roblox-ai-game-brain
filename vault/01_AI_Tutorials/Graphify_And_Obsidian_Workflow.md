---
title: Graphify + Obsidian + GitHub Workflow (AI Second Brain)
type: tutorial
tags: [graphify, obsidian, github, knowledge-graph, mcp, ai-memory]
created: 2026-12-03
source: https://graphify.com
---

# Graphify + Obsidian + GitHub — Unser AI Second Brain

**Graphify** (`https://graphify.com` | Docs: `https://docs.graphify.com` | Repo: `https://github.com/Graphify-Labs/graphify`) löst das größte Problem beim Arbeiten mit AI-Coding-Agents: **„AI Agent Amnesia“** und explodierende Token-Kosten.

Statt bei jeder Session dutzende Dateien blind neu zu lesen, baut Graphify aus unserem gesamten GitHub-Repository (Luau-Code + Obsidian-Notizen + Architektur + Trend-Daten) einen **strukturierten, abfragbaren Wissensgraphen**.

Verwandte Notizen: [[MOC_AI_Workflows]], [[AI_And_MCP_Repos]], [[Session_Log_2026-12-03]]

---

## 1. Die zwei Betriebsmodi von Graphify (Verifiziert auf graphify.com)

### A) Graphify Cloud Web App (`https://app.graphify.com`) + Hosted MCP
- **Kostenloser Plan ($0, ohne Kreditkarte)**: Bis zu **3 GitHub-Repositories**, 25.000 Nodes pro Repo, 15 PR-Reviews/Monat.
- **Wie du unser GitHub-Repo dort anlegst**:
  1. Öffne `https://app.graphify.com/login` und melde dich mit deinem **GitHub-Account** an.
  2. Gehe im Dashboard auf **Repositories → Add GitHub repositories**.
  3. Installiere die **Graphify GitHub App** und wähle unser neues Roblox-Repository aus.
  4. **Ab sofort automatisch**: Bei jedem `git push` auf den Default-Branch indiziert Graphify unseren Code + unseren Obsidian Vault automatisch neu, pflegt ein Cross-Repo-Wiki & Team-Memory!
- **Hosted MCP URL**: `https://api.graphify.com/mcp` (Streamable HTTP + OAuth, kein API-Key nötig).

### B) Open-Source CLI (`graphifyy`, Apache 2.0, 100% lokal ohne Account)
- Läuft lokal auf Windows via `uv` (Python 3.11.5–3.14), parst ~40 Sprachen deterministisch per `tree-sitter` AST (`--code-only` komplett ohne LLM/API-Key!) sowie Markdown/Docs/PDFs/Bilder.
- Erzeugt `graphify-out/` mit:
  - `graph.json` (abfragbarer Graph)
  - `graph.html` (interaktive visuelle Graph-Ansicht im Browser)
  - `GRAPH_REPORT.md` (Zusammenfassung, God-Nodes & Cluster)
  - Optional: Obsidian-Export (`notes` + `graph.canvas`)

---

## 2. Exakte CLI- & Setup-Befehle (Windows / PowerShell)

### Installation (Achtung: Paketname auf PyPI ist `graphifyy` mit zwei `y`!)
```powershell
# Empfohlen via uv (auf diesem PC bereits installiert!)
uv tool install "graphifyy[mcp,watch]"

# Update auf neueste Version
uv tool upgrade graphifyy
```

### Lokalen Wissensgraphen bauen & aktuell halten
```powershell
# Graph für das gesamte Repo extrahieren
graphify extract .

# Nur Code deterministisch (ohne LLM)
graphify extract . --code-only

# Änderungen inkrementell updaten oder live beobachten
graphify update .
graphify watch .

# Git-Hook installieren (aktualisiert Graph bei Commits)
graphify hook install
```

### Graph abfragen (statt Dateien blind zu greppen!)
```powershell
graphify query "Welche Systeme greifen auf ProfileStore zu?"
graphify god-nodes
graphify path "InventoryService" "ShopController"
graphify affected "PlayerDataSchema"
graphify cycles
```

### Export nach Obsidian / HTML / Wiki
```powershell
# In einen eigenen Obsidian-Export-Ordner schreiben (inkl. graph.canvas)
graphify export obsidian --dir "c:\Users\Shadow\Downloads\RobloxGame\vault\98_Graphify_Auto"

# Interaktive HTML-Visualisierung & Wiki erzeugen
graphify export html
graphify export wiki
```

---

## 3. MCP & AI-Agent-Integration
- **Agent-Skill / Regeln installieren**:
  - `graphify install` (Claude Code)
  - `graphify install --platform cursor|codex|copilot|gemini`
  - `graphify install --project --platform codex` (im Repo committbar!)
- **Lokaler MCP-Server (`graphify-mcp`, ohne Account)**:
  ```powershell
  graphify-mcp "c:\Users\Shadow\Downloads\RobloxGame\graphify-out\graph.json" --transport http --port 8099
  ```
- **Hosted MCP (`https://api.graphify.com/mcp`)**:
  - Cursor (`~/.cursor/mcp.json`): `{"mcpServers": {"graphify": {"url": "https://api.graphify.com/mcp"}}}`
  - Claude Code: `claude mcp add --transport http --scope user graphify https://api.graphify.com/mcp`
  - Gemini CLI: `gemini mcp add --transport http graphify https://api.graphify.com/mcp`

---

## 4. Unser Workflow in dieser & allen künftigen Sitzungen
1. **Alles, was wir lernen**, landet strukturiert als Markdown-Notiz mit `[[Wikilinks]]` in `vault/` (besonders in `05_Session_Knowledge/`).
2. **Jeder neue Meilenstein** wird sauber in unserem GitHub-Repo committed & gepusht.
3. **Graphify Cloud** (auf `app.graphify.com`) und/oder **Graphify CLI** lokal verwandelt Repo + Vault in einen durchsuchbaren Wissensgraphen.
4. **Obsidian** zeigt uns jederzeit visuell in der Graph View alle Zusammenhänge zwischen Trends, Spielideen, Luau-Modulen und Learnings.

Zurück zu [[MOC_AI_Workflows]] | [[00_Home]].
