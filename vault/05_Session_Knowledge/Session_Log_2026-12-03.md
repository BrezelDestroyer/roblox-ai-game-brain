---
title: Session Log — 03.12.2026 (Kickoff, Research, Vault & Graphify Setup)
type: session-log
tags: [session-log, learnings, kickoff, research, graphify, tiktok]
created: 2026-12-03
---

# Session Log — 03.12.2026

Dieses Dokument sammelt **fortlaufend alles Wissen, das wir in dieser Sitzung lernen**, damit sowohl wir als auch **Graphify** und zukünftige AI-Sessions direkt darauf aufbauen können.

Verwandte Notizen: [[00_Home]], [[Architecture_Decisions]], [[Graphify_And_Obsidian_Workflow]], [[MOC_Game_Ideas]]

---

## Was wir heute gelernt & verifiziert haben

### 1. AI-Entwicklung für Roblox (State of the Art Ende 2026)
- **Studio MCP ist produktiv**: Roblox Studio hat einen nativen Built-in MCP Server (`Studio Settings → Assistant → MCP Servers`), ergänzt durch die offizielle Rust-Referenz (`Roblox/studio-rust-mcp-server`) und Community-MCPs (`boshyxd/robloxstudio-mcp`, `Chrrxs/robloxstudio-mcp`).
- **Rojo + Git bleibt unverzichtbar**: Code gehört lokal ins Git-Repo (`game/src/`) und wird per Rojo nach Studio synchronisiert — so funktionieren Diffs, Graphify-AST-Analyse und AI-Agents sauber ohne Datenverlust.
- **Anti-Halluzinations-Regeln für AI-Agents (`AGENTS.md` / `CLAUDE.md`)**: Immer `--!strict`, `task.*` statt `wait()`/`spawn()`, Zero-Trust-Server-Authority, `Trove`/`Janitor` gegen Memory Leaks, `ProfileStore` statt rohem `DataStoreService`, und gezieltes `--!native`.
- **Moderne Luau-Toolchain**: `Rokit` (Toolchain-Manager), `Pesde` (Multi-Runtime Package Manager), `Lune` (Offline-Luau-Runtime für CI/Tests), `Blink` (Buffer-Networking), `Vide`/`Fusion` (reaktive UI), `Jecs` (ECS).

### 2. Graphify (`https://graphify.com`) — Verifiziertes Live-Wissen
- **Zwei Wege**:
  1. **Hosted Cloud (`https://app.graphify.com`)**: Kostenloser Plan ($0, bis 3 GitHub-Repos, 25k Nodes/Repo). Erfordert GitHub-Login + Installation der **Graphify GitHub App**, indiziert danach automatisch jeden Push und bietet einen Hosted MCP (`https://api.graphify.com/mcp`).
  2. **Lokale Open-Source CLI (`graphifyy` auf PyPI, Apache 2.0)**: Läuft direkt über `uv tool install "graphifyy[mcp,watch]"`, komplett ohne Account, parst Code via `tree-sitter` + Docs/Markdown und exportiert nach `graphify-out/` (`graph.json`, `graph.html`, `GRAPH_REPORT.md`) oder direkt nach Obsidian (`graphify export obsidian`).
- **Wichtiges Detail**: Der PyPI-Paketname lautet `graphifyy` (mit doppeltem `y`), die installierten CLI-Befehle heißen `graphify` und `graphify-mcp`.

### 3. Live-TikTok-Trendanalyse (03.12.2026)
- **AI + Obsidian Vaults sind selbst ein riesiger `#robloxdev`-Trend** (Claude/Codex + Figma/`framewisp.com`, `lemonade.gg`, 40GB+ Obsidian Vaults).
- **5 heißeste Spiel-Muster**:
  1. Co-op Extraction & Survival Horror (*Repo Roblox* 1,3M, *Lost Currents* 4,6M, *Hitch a Hike* 1,7M, *99 Nights* / *Survive Alaska*, *Horror Stories [The Hob]*).
  2. Knallige Timing-Launch-Bar & Luck-Simulatoren (*Throw a Seed* 4,4M, *Harpoon for Animals* 1,1M, *Golf a Lucky Egg*, *Bow & Hatch* `x32.12 LUCK`, *Steal An Egg*).
  3. `#inthistown` Storytime-Trend (unheimliche Kleinstadt-Regeln) — riesige Reichweite, aber riesige Lücke für ein poliertes Multiplayer-Spiel!
  4. `#antislop` Hyper-Tactile Physik & Job-Sims (*Groundup* 5,2M, *Roadworks Simulator* 669K, Grappling/Ragdoll-Physik).
  5. Cozy 2-Spieler + Daily-Progress-Farms (*2-Player Co-op* 10,3M, *Prehistoric Farm* „DAY 47 + Discord“ 9,7M, *Grow a Garden*).
- **Algorithmus-Regel 2026**: Roblox RFY belohnt **D1/D7/D28-Retention × faire Monetarisierung (49–199 R$ Sweet Spot + Server-Broadcast-FOMO)**; TikTok belohnt **70% Completion Rate + Rewatch-Loops + 18+-Zielgruppe**.

---

## Was wir aufgebaut haben
- Vollständigen **Obsidian Vault** in `vault/` (mit Farbgruppen in `.obsidian/graph.json`, MOCs, Tutorials, GitHub-Katalog, TikTok-Analyse, 5 Spielkonzepten und Vorlagen).
- AI-Agent-Regeldateien (`AGENTS.md`, `CLAUDE.md`) im Repo-Root.
- Eigenes privates GitHub-Repository erstellt: `https://github.com/l6333831-tech/roblox-ai-game-brain` (verknüpft mit **Graphify Pro Workspace**: `https://app.graphify.com/luca-s-workspace`).

## Nächste Schritte (Offen)
- [x] Remote-GitHub-Repo erstellen (`l6333831-tech/roblox-ai-game-brain`)
- [ ] Repo pushen & in `https://app.graphify.com/luca-s-workspace` über die Graphify GitHub App verbinden & indizieren
- [ ] Eine der 5 Spielideen aus [[MOC_Game_Ideas]] auswählen (oder kombinieren!)
- [ ] Rojo-Projektstruktur + Game-Design-Doc in `game/` anlegen und ersten spielbaren Prototyp bauen!
