---
title: Architecture Decision Records (ADRs)
type: decision-log
tags: [architecture, adr, decisions, roblox, tech-stack]
created: 2026-12-03
---

# Architecture Decision Records (ADRs)

Hier halten wir jede wichtige technische und spielerische Entscheidung fest, damit Mensch, AI-Agents und Graphify immer wissen, **warum** wir etwas so gebaut haben.

Verwandte Notizen: [[00_Home]], [[Session_Log_2026-12-03]], [[MOC_GitHub_Repos]]

---

## ADR-001: Monorepo für Obsidian Vault + Wissensgraph + Roblox-Spiel
- **Status**: Beschlossen (03.12.2026)
- **Entscheidung**: Ein gemeinsames GitHub-Repository enthält sowohl unseren Obsidian Vault (`vault/`), unsere AI-Agent-Regeln (`AGENTS.md`, `CLAUDE.md`) als auch später den Roblox-Spielcode (`game/`).
- **Begründung**: Wenn **Graphify** dieses eine GitHub-Repo indiziert, verknüpft der Wissensgraph automatisch unsere Spiel-Design-Dokumente, TikTok-Hooks und Luau-Module miteinander — Zero Context Loss!

## ADR-002: Natives `--!strict` Luau + Rojo + ProfileStore als Basis-Stack
- **Status**: Vorgeschlagen (bereit zur Bestätigung nach Spielauswahl)
- **Entscheidung**: Reines, strikt typisiertes Luau (`--!strict`) mit `Rojo` + `Rokit` + `Pesde`/`Wally` + `ProfileStore` + `Trove` + `Blink` (und `Vide` oder `Fusion` für UI).
- **Begründung**: Maximale AI-Code-Qualität ohne Transpiler-Reibung, volle Roblox-Studio-Kompatibilität, Schutz vor Datenverlust/Duping und minimale Netzwerklatenz.

## ADR-003: Spielkonzept-Auswahl
- **Status**: Offen — wartet auf Entscheidung aus [[MOC_Game_Ideas]]
- **Kandidaten**:
  1. [[Idea_1_Coop_Extraction_Horror|ABYSS REPO]]
  2. [[Idea_2_Tactile_Launch_Luck_Sim|HARPOON A MYTHIC]]
  3. [[Idea_3_In_This_Town_Rules_Horror|CURFEW TOWN]]
  4. [[Idea_4_AntiSlop_Coop_Job_Chaos|WRECK & FIX CO-OP]]
  5. [[Idea_5_Cozy_Prehistoric_Duo_Farm|DUO DINO SANCTUARY]]
