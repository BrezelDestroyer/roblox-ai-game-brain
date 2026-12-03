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

## ADR-003: Spielkonzept-Auswahl — DUO DINO SANCTUARY
- **Status**: Beschlossen (03.12.2026)
- **Entscheidung**: Wir bauen **Idee 5: [[Idea_5_Cozy_Prehistoric_Duo_Farm|DUO DINO SANCTUARY]]** (2-Spieler Cozy Urzeit-Farm mit Baby-Dinos, Offline-Wachstum & Wetter-Mutationen).
- **Produktionsreihenfolge**: **Art-First in Blender 5.3** — wir erstellen zuerst alle Kern-3D-Modelle **einzeln nacheinander** mit mehrstufiger visueller & technischer Qualitätskontrolle ([[Art_Direction_And_Blender_QC]]), bevor wir das Rojo-Gameplay-Coding starten.
- **Details**: [[GDD_And_Colleague_Pitch]] & [[Art_Direction_And_Blender_QC]].

## ADR-004: Zwei-Schichten Obsidian Mega-Vault (GitHub/Graphify + Lokaler 10+ GB Offline-Atlas)
- **Status**: Beschlossen & umgesetzt (03.12.2026)
- **Entscheidung**:
  1. **Kuratiertes Projekt-Wissen (`vault/00_Home.md` bis `07_Official_Roblox_Skills/`)** + eigener Spielcode (`game/`) + Blender-Skripte (`assets/blender/`) liegen in **GitHub** (`l6333831-tech/roblox-ai-game-brain`) und werden automatisch von **Graphify Pro** indiziert.
  2. **Lokale Mega-Wissensdatenbank (`vault/90_External_Knowledge_Base/`)** liegt in `.gitignore` (respektiert GitHubs 2-GB-Limit & Graphify-Node-Budget), bleibt in **Obsidian** aber zu 100 % offline über `Ctrl+Shift+F` durchsuchbar (während `graph.json` sie per `-path:90_External_Knowledge_Base` aus der visuellen Graph View ausblendet, damit der Graph blitzschnell bleibt).
- **Quellen**: Komplette offizielle `Roblox/creator-docs`, Live `Roblox-Client-Tracker`, lokales Roblox Studio 2026 Engine-Dump (`api_docs` + `LuaPackages`), Blender 5.3 Live `bpy` Python API, Offizielles Blender Reference Manual, `Roblox/avatar`, `Roblox/resources`, `Roblox/cube`, `Roblox/FlashTex`, `luau-lang/luau` + RFCs und 40+ produktive Roblox/Luau-Frameworks.

## ADR-005: Native Late-2026 Roblox Engine APIs für DUO DINO SANCTUARY
- **Status**: Beschlossen (03.12.2026, auf Basis von [[Official_LLMS_Indexes/roblox_ai_best_practices_2026|Roblox 2026 AI Agent Best Practices]])
- **Entscheidung**: Beim Start der Luau-MVP-Phase nutzen wir konsequent die aktuellen 2026er Roblox-Standard-APIs statt veralteter Legacy-Patterns:
  - **Automatisches Duo-Farm-Pairing**: `Player.PartyId` + `SocialService:GetPlayersByPartyId()` (Freunde in einer Roblox Party landen automatisch auf derselben 2-Spieler-Farm!).
  - **Regelkonforme Dino-Eier & Trading**: `PolicyService:GetPolicyInfoForPlayerAsync()` (`ArePaidRandomItemsRestricted`, `IsPaidItemTradingAllowed`) + exakte Prozent-Chancen (Summe 100 %) vor jedem Robux-Egg-Kauf.
  - **Sichere Dino-Namen & Farm-Schilder**: Server-seitiges `TextService:FilterStringAsync()` + `GetNonChatStringForBroadcastAsync()` mit strengem Rate-Limit (max. 1 Eingabe / 60 s / Spieler).
  - **Cozy UI & Cross-Platform**: Natives **UI Styling** (`StyleSheet`, `StyleRule`, `StyleLink`, `SetPropertyTransitions`), **`InputContext`/`InputAction`/`InputBinding`** (statt `ContextActionService`) und `UserInputService.PreferredInput`.
  - **Spatial Cozy Audio**: Moderne **Audio API** (`AudioPlayer` → `Wire` → `AudioEmitter` / `AudioDeviceOutput`).
  - **DSGVO / RTBF-sichere DataStore-Keys**: Festes `User_{UserId}`-Schema inkl. `{player.UserId}`-Metadaten in `ProfileStore` + natives `OrderedDataStore` für Friends/Global Platform Leaderboards.

## ADR-006: Verbindliche „Vault-First“-Regel für alle AI-Agents
- **Status**: Beschlossen & dauerhaft in `AGENTS.md` (Regel #0) + `CLAUDE.md` verankert (03.12.2026)
- **Entscheidung**: Ab sofort ziehen AI-Agents **alle** Anweisungen, 2026er Roblox-APIs, Blender-5.3-Befehle, Framework-Patterns und Projekt-Entscheidungen **zuerst aus dem Obsidian Vault (`vault/`)** statt aus altem Trainingswissen zu raten:
  1. Projekt-Kontext & Regeln: [[00_Home]], [[Architecture_Decisions]], [[QC_Log]], [[GDD_And_Colleague_Pitch]]
  2. Offizielle 2026 Studio-Skills & Anti-Halluzination: [[MOC_Official_Studio_Skills]], `roblox_ai_best_practices_2026.md`, `roblox_deprecated_apis_2026.md`
  3. Blender-5.3-Pipeline & Live-API: [[Blender_5_3_Roblox_Pipeline_Cheatsheet]] + `90_External_Knowledge_Base/06_Blender_5_3_Live_API/`
  4. Tiefensuche (13,04 GB Offline-Atlas): `90_External_Knowledge_Base/` (`Roblox_Creator_Docs`, `Roblox_Client_Tracker`, `07_Local_Roblox_Studio_Live_Engine`, `Blender_Official_Manual`, Luau & 30+ Frameworks).
- **Wirkung**: Da `AGENTS.md` in jeder zukünftigen Session automatisch als oberste System-Regel geladen wird, bleibt diese Regel dauerhaft aktiv!
