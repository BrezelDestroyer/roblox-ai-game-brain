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
- Eigenes privates GitHub-Repository erstellt: `https://github.com/l6333831-tech/roblox-ai-game-brain` (verknüpft mit **Graphify Pro Workspace**: `https://app.graphify.com/luca-s-workspace` — aktiv indiziert!).
- Spielentscheidung getroffen: **Idee 5 — DUO DINO SANCTUARY** ([[GDD_And_Colleague_Pitch]]) im **Cozy Neo-Stud Hybrid**-Style ([[Art_Direction_And_Blender_QC]]).
- **Asset #01 (`Baby_TRex_Gardener`) — v6 Studio Master (10/10)**: Über 6 strenge Blender-5.3-QC-Iterationen (v1 → v6) perfektioniert: 10 sauber benannte Sub-Meshes, 11.512 Tris, 0 Non-Manifold-Kanten, 2×-supersampled gebackene PNG-Texturen für **alle 10 MeshParts** (messerscharfe stilisierte Bauch-/Kinn-Kontur, Karamell-Bauch-Rillen, kräftige Flecken, gewebtes Bandana, nahtloser 2-Blatt-Keimling), 13 `Bone_*`-Knochen, 5 Animationen (`Idle`, `Walk`, `Watering`, `Happy_Jump`, `Sleep`) + H.264-MP4-Showcase mit live Bone-getracktem Wasserstrahl aus den 7 Brauselöchern → [[QC_Log]] & [[Blender_5_3_Roblox_Pipeline_Cheatsheet]]!
- **Live Roblox Studio MCP Verbunden & Verifiziert!**: `Roblox_Studio` MCP läuft live gegen Place `133461452170175`. Altes Modell sauber gegen das neue v6 `Baby_TRex_Gardener` (alle 10 `MeshPart`s mit eigenen `TextureID`s!) getauscht, `ReplicatedStorage.DinoAnimator` + `Workspace.Baby_TRex_Gardener.DinoAnimationPlayer` installiert und beide Animationen live im Playtest verifiziert:
  - `Idle` = `rbxassetid://83549947039682` (`2.50 s`, Looped ✅)
  - `Walk` = `rbxassetid://130161025084419` (`1.00 s`, Looped ✅)
- **Cozy Dino Animation Test Panel (2026 Roblox UI Styling + Zero-Trust Server Authority)**:
  - Direkt per MCP in Live-Studio installiert und lokal in `game/src/` gespiegelt: `DinoAnimationsConfig.luau`, erweitertes `DinoAnimator.luau`, Server-Controller `DinoAnimationDemo.server.luau` (mit `typeof`/Whitelist/`NaN`/Range-Validierung + `0.08s`-Rate-Limit + Live-Attribut-Replikation) & Client-UI `DinoAnimTestPanel.client.luau` (natives 2026 `StyleSheet`/`StyleRule`/`StyleLink` + `:Hover`/`:Press` + `CollectionService`-Tags!).
  - Live-Playtest verifiziert: alle 14 StyleRules aktiv (`#FAF4E6` Cream Card, `#E06D53` Coral Aktiv, `#6AA878` Sage Bereit, `#D9D2C5` Gesperrt), **alle 5 nativen `KeyframeSequence`-Animationen** (`Idle`, `Walk`, `Watering`, `Happy_Jump`, `Sleep`) direkt über `S_y`-Konjugation (`0.00°`-exakt, ohne FBX `-90°`-Boden-Bug!) in `ReplicatedStorage.DinoAnimClips` + `ServerStorage.RBX_ANIMSAVES.Baby_TRex_Gardener` installiert & per `AnimationClipProvider:RegisterAnimationClip` auf Server+Client registriert!
  - Live-Höhen-Telemetrie bestätigt für alle 5 Clips (100 % aufrecht, kein Einsinken in den Boden) + **`0.25x` Ultra-Slow-Mo** (`0.25x | 0.5x | 1x | 1.5x`), `Loop AN/AUS`, `Auto-Cycle`, `Stop` & Einklappen komplett fehlerfrei!
- **Obsidian Mega-Vault Upgrade (100 % Echte Daten)**:
  - Alle **15 offiziellen 2026 Roblox Studio AI-Skills** live per Studio MCP + **6 offizielle 2026 Roblox LLM-/Anti-Halluzinations-Feeds** (`best-practices.json`, `deprecated.md`, `releases.md`, `llms.txt` für Docs, Engine API & Open Cloud) in [[MOC_Official_Studio_Skills]] gesichert (mit GitHub & Graphify Pro synchronisiert!).
  - Neue 2026er Engine-Standards (`PartyId` für Duo-Pairing, `PolicyService` + %-Chancen für Dino-Eier, `TextService` 60s-Filter für Pet-Namen, `StyleSheet`, `InputContext`, `AudioPlayer`, `User_{UserId}` RTBF-Keys) direkt in `AGENTS.md` und [[Architecture_Decisions]] verankert.
  - **Lokale Offline-Mega-Wissensdatenbank (`vault/90_External_Knowledge_Base/`, `.gitignored`)**: Jetzt auf **15,91 GB (`16.293,2 MB`) echte Daten über 62 offizielle Quellen & 172.069 echte Dateien** ausgebaut (`6.982` Docs, `34.030` Code-Dateien, `45.614` API/JSON/YAML/XML-Specs, `33.503` Diagramme/3D-Rigs/PBR/HDRIs; 0 Bytes `.git`-Overhead; `356,91 GB` weiterhin frei auf `C:`): Komplettes offizielles `Roblox/creator-docs` (10,36 GB), Live `Roblox-Client-Tracker` (963 MB / 77.895 Dateien), `Roblox/avatar` (582 MB), `Roblox/FlashTex` (388 MB), `Blender_Official_Manual` (284 MB), lokales Roblox Studio 2026 Live-Engine-Dump (272 MB / 5.307 Dateien), `Roblox/cube` (141 MB), `Roblox/gear` (49.789 Dateien), `Roblox/resources` (70 MB), **Blender 5.3.0 Live Python API** (2.574 `bpy.ops` + 4.119 `bpy.types`), `luau-lang/luau` + RFCs, `Game Programming Patterns`, über 30 produktive Luau/Roblox-Frameworks — **plus das neue +2,87 GB Mapbau Mega-Pack!**
- **Dediziertes Mapbau & Environment Art Mega-Pack (+2,87 GB / 2.809 echte Dateien)**:
  - **Kuratierte Mapbau-Blueprints** (in Git & Graphify Pro): [[MOC_Map_Building]], [[Roblox_Map_Building_Architecture_2026]] (`ProceduralModel`, `SLIM`, `MaterialVariant`, `WindShake`, `StreamingEnabled`, Performance-Budgets) und [[Duo_Dino_Sanctuary_World_Blueprint]] (Mermaid-Karte, Stud-Maße, 4 Wetter-/Mutations-Lighting-Presets, Art-First-Bauplan).
  - **Lokales Offline-Pack (`90_External_Knowledge_Base/09_Map_Building_Mega_Pack/`, [[90_External_Knowledge_Base/09_Map_Building_Mega_Pack/MOC_Map_Building_Atlas|Atlas]])**: **`2,87 GB` (`2.943,1 MB`)** | **2.809 echte Dateien**:
    - **9 Open-Source Map-/Terrain-/Placement-/Shader-Repos** (`105,6 MB`, `1.767` Dateien): `WindShake`, `PlacementService`, `roblox-procedural-worlds`, `genesis` (Voxel Terrain), `redblobgames/mapgen4`, `WaveFunctionCollapse`, `FastNoiseLite`, `TheBookOfShaders`, `Hydraulic-Erosion`.
    - **89 CC0 2K PBR-Umgebungsmaterialien** (`1.083,3 MB`, `534` Dateien — Gras, Erde, Moos, Fels, Rinde, Holz, Stein, Kopfsteinpflaster, Sand; je mit Albedo/Normal/Roughness/AO + Preview + Obsidian-Karte für Roblox `MaterialVariant` & Blender).
    - **54 CC0 3D-Umgebungs-Props & Natur-Modelle** (`931,3 MB`, `420` Dateien — `.gltf` + `.bin` + 2K Texturen + Obsidian-Karte).
    - **22 CC0 Outdoor Sky- & Wetter-Lighting-HDRIs** (`823,0 MB`, `88` Dateien — `.hdr` + `sky_preview.jpg` + Obsidian-Karte).
  - In `vault/.obsidian/graph.json` neue Smaragdgrün-Farbgruppe für `08_Map_Building` angelegt und `AGENTS.md` (Section 0 Vault-First Rule) um den Mapbau-Pfad erweitert.

- **Asset #02 (`Stud_Farm_Plot` v3 Studio Master — 9.9/10) & Asset #03 (`Prehistoric_Egg_Nest` v2 Studio Master — 10/10)** streng nach Vault & 1:1 im Stil von `Baby_TRex_Gardener` v6 (Cozy Neo-Stud Hybrid, **null Hyperrealismus!**) einzeln nacheinander in Blender 5.3 gebaut, visuell über mehrere QC-Runden verfeinert, neben dem Baby-T-Rex im gemeinsamen **Hero-Trio-Showcase** (`assets/blender/hero_trio_style_showcase.png`) geprüft und per automatisiertem **FBX-Roundtrip-Import-Test** (`4/4` eingebettete 2×-gebackene PNG-Texturen, `0` Non-Manifold, `MIN Z = 0.0000`) verifiziert → [[QC_Log]]:
  - `Stud_Farm_Plot` v3 (`6×6` Studs): `6.800` Tris — dient als spezielles **Duo Co-op-Bonus-Beet** (z. B. auf der Brücke!).
  - **`Grow_Garden_Plot` v1 (`18×12` Studs, *Grow a Garden*-Hauptfeld)**: `7.376` Tris, `0` Non-Manifold, `4/4` 2×-PNGs, niedriger begehbarer Rand (`Z = 0.44`), `16.6×10.6` freie Pflanz-Erde (`Garden_PlantableSoil`), Holz-Einstiegsstufe & großes Besitzerschild (`Garden_HardwareSign` bereit für `SurfaceGui`), verifiziert mit 5,5-Stud-Roblox-Dummy + Baby-T-Rex!
  - `Prehistoric_Egg_Nest` v2: `7.076` Tris, achteckiger Butter-Sandstein-Neo-Stud-Sockel, geflochtenes goldenes Strohnest, **separates Hero-Dino-Ei** (wackel-/schlüpfbereit in Luau!), wärmende Messing-Brutlaterne & Ei-Emaille-Schild.

- **Sanctuary World Map v3 LIVE IN ROBLOX STUDIO gebaut, visuell über 3 Runden poliert (v1 → v2 → v3), live playgetestet & als Place Version 22 gespeichert ✅**:
  - Echte importierte Blender-Assets (`Stud_Farm_Plot` & `Prehistoric_Egg_Nest`) sicher verankert als Master-Templates in `ReplicatedStorage.AssetTemplates` abgelegt und direkt auf der Map verbaut (`9×` `Prehistoric_Egg_Nest` auf Hatchery + 6 Farm-Inseln, `3×` `Stud_Farm_Plot` als Co-op-Bonus-Beete mitten auf den 3 Duo-Brücken!).
  - Komplette Welt in `Workspace.SanctuaryMap` (`6.978` Gesamt-Instanzen): Endloser `2048×2048` Kristall-Fluss, Central Sanctuary Plaza (`Ø 76` mit Kompass-Medaillon, `SpawnLocation`, `Baby_TRex_Gardener`, 4 Bänken, Wegweiser), Egg Hatchery + kontrastreicher `Weather_Totem_Shrine` + freiliegender 2-stufiger Wasserfall-Canyon, `Cozy_Seed_Shop` (West), `Amber_Harvest_Market` (Ost + `SellPad`), **3 überlappungsfreie Twin-Player Duo-Inseln** (`12×` getaggte `PlantableSoil` `18×12` Grow-a-Garden-Felder) und 360° gestufte Urzeit-Mesa-Berge!
  - **Live 4-Wetter-Lighting-System (`--!strict` + Zero-Trust Server Authority + 2026 UI Styling)**: `game/src/shared/SanctuaryWeatherConfig.luau`, `game/src/server/SanctuaryWeatherService.server.luau`, `game/src/client/SanctuaryWeatherPanel.client.luau` — schaltet live zwischen `SunnyMeadow` (`1×`), `AmberDawn` (`2×`), `MeteorTwilight` (`4×`) & `AuroraNight` (`6×`) inkl. dynamischem Totem-Kristall & `48` Laternen!
  - **Wichtiges Studio-Lighting-Learning**: Bei hellen Cozy-Pastell-Plazas in Roblox immer `Lighting.Brightness <= 1.7`, `ExposureCompensation ≈ -0.22`, `Bloom.Threshold >= 2.1` und Tages-Laternen auf `Brightness ≈ 0.45` setzen (erst bei Twilight/Night hochdrehen!) — verhindert 100 % überstrahlte weiße Flächen!

- **Asset #04 (`Sanctuary_Cozy_Tree` v2 Studio Master — 10/10)** in Blender 5.3 gebaut & **LIVE auf der kompletten Roblox-Map ausgerollt (Place Version 24 ✅)**:
  - Nahtlos Voxel+QuadriFlow-gesculpteter Stamm mit 5 Wurzeln & Moos, wolkig-wellige gesculptete Laubkrone, 6 frei hängende Bernstein-Früchte, 2-Blatt-Keimling am Seitenast & korallfarbene Wurzel-Pilze (`8.016` Tris, `0` Non-Manifold, `MIN Z = 0.0000`, `3/3` eingebettete 2×-PNGs im FBX-Roundtrip-Test verifiziert ✅) → [[QC_Log]].
  - Sauber als Master-Template in `ReplicatedStorage.AssetTemplates.Sanctuary_Cozy_Tree` (inkl. unsichtbarem `TrunkCollider`-Zylinder `Ø 2.2 × H 6.2` für flüssiges Laufen unter Ästen) abgelegt und **alle 78 / 78 Platzhalter-Bäume** (`4` Plaza-Planter, `12` Duo-Inseln, `4` Shops, `4` Ufer, `54` Valley-Mesas) per Raycast-Bodenerkennung + **4-Wurzel-Klippen-Audit** (`78/78` 100 % bodenfest, `0` Überhänge, `0` alte Bäume übrig) ersetzt & visuell per `screen_capture` abgenommen!

- **100 % Blender Map-Overhaul gestartet (eins nach dem anderen!) — Asset #05 (`Prehistoric_Mesa_Cliff` v3 Studio Master — 10/10)** in Blender 5.3 gebaut (ersetzt alle **22** kahlen Zylinder-Berge & Wasserfall-Kliffs rund ums Tal!): asymmetrischer 3-Terrassen-Sandstein-Monolith (`Cliff_SculptedRock`), überhängende Moos-Kappen (`Cliff_LushMossCaps`) im exakten `Sanctuary_Cozy_Tree`-Grün & fels-anliegende Urzeit-Ranken, Bernstein-Kristalle + bemooste Randsteine (`Cliff_CozyAccents`) — über 3 QC-Runden (v1→v2→v3) auf **`9.160` Tris | `0` Non-Manifold | `MIN Z = 0.0000` | `3/3` FBX Round-Trip** poliert → [[QC_Log]].

- **360°-Voll-Audit der Live-Map (Place v26, 12 Kamera-Winkel + Geometrie-/Raycast-Check)**:
  - **5 Kritische Bugs gefunden**: (1) Schwebende braune `WaterfallUpperPool`-Scheibe + in den Himmel ragender Cyan-Wasserfallblock + schwebende Neon-Kristalle, (2) Plaza-Wegweiser-Pfosten schneidet Text durch + falsche Pfeile auf Rückseite, (3) `23×` schwebende & `9×` eingegrabene Brücken-Laternen + Plaza-Laternenarm sticht in `Sanctuary_Cozy_Tree`, (4) `SharedDuoBridge` clippt in alle `GrowPlot`-Ecken & `Stud_Farm_Plot` blockiert Durchgang, (5) `12×` `PrehistoricFern` `-1.76` versunken & `4×` Plaza-Büsche im Baumstamm verschluckt.
  - **88,3 % Studio-Klötze (`2.628` Parts vs. `348` Blender-MeshParts)** erzeugen den harten Stilbruch gegen unsere 10/10 Blender-Assets (`Baby_TRex_Gardener`, `Sanctuary_Cozy_Tree`, `Prehistoric_Mesa_Cliff`, `Prehistoric_Egg_Nest`, `Stud_Farm_Plot`).

## Nächste Schritte (Offen — 100 % Blender Map-Overhaul, eins nach dem anderen!)
- [x] **Asset #01–#04**: `Baby_TRex_Gardener` v6 + `Stud_Farm_Plot` v3 + `Grow_Garden_Plot` v1 + `Prehistoric_Egg_Nest` v2 + `Sanctuary_Cozy_Tree` v2 (78/78 live in Place Version 24 ✅)
- [x] **Map-Overhaul #1 — Asset #05 (`Prehistoric_Mesa_Cliff` v3 — 10/10 ✅)**: **LIVE in Place Version 26 ausgerollt** — alle **22 / 22** Kliff-Zylinder ersetzt + alle **54 / 54** Kliff-Bäume per Plateau-Raycast neu verankert (**78/78** Bäume 100 % bodenfest)!
- [ ] **Bonus-Swap**: `Grow_Garden_Plot.fbx` (`02b_grow_garden_plot/`, `18×12`) importieren → tauscht alle **12** Farmfelder auf den Duo-Inseln!
- [x] **Studio-Hotfix (Place Version 29 ✅)**: Schwebender Wasserfall-Pool/Drop & 2 schwebende Kristalle behoben, Wegweiser-Pfosten & Rückseiten-Pfeile korrigiert, 4 Plaza-Büsche & 4 Plaza-Laternen bereinigt, 23 Brücken-Laternen bodenfest gesetzt, 12 Farne angehoben & Horizont-Dunst bereinigt!
- [x] **Map-Overhaul #2 — Asset #06 (`Weather_Totem_Shrine` v3 — 10/10 ✅)**: Fertig für Studio-Import (`Weather_Totem_Shrine.fbx`, `4/4` Texturen, alle 4 Säulen-Füße 100 % vollflächig auf dem Podium, `WeatherHeroCore` + `WeatherAccentCrystal` separat für Live-4-Wetter-Script!) → [[QC_Log]]!
- [x] **Map-Overhaul #3 — Asset #07 (`Cozy_Seed_Shop` v1 — 10/10 ✅)**: `Cozy_Seed_Shop.fbx` (`9.400` Tris, `4/4` FBX ✅)
- [x] **Map-Overhaul #4 — Asset #08 (`Amber_Harvest_Market` v1 — 10/10 ✅)**: `Amber_Harvest_Market.fbx` (`9.100` Tris, `5/5` FBX ✅, inkl. `Market_SellPad`)
- [x] **Map-Overhaul #5 — Asset #09 (`Cozy_Stone_Lantern` v2 — 10/10 ✅)**: `Cozy_Stone_Lantern.fbx` (`1.382` Tris, `2/2` FBX ✅, separates `Lantern_GlowCore` für alle **40** Laternen)
- [x] **Map-Overhaul #6 — Asset #10 (`Cozy_Wooden_Bridge_Kit` + `Duo_Welcome_Arch` v2 — 10/10 ✅)**: `Cozy_Bridge_Section.fbx` (`3.784` Tris) & `Duo_Welcome_Arch.fbx` (`1.378` Tris)
- [x] **Map-Overhaul #7 — Asset #11 (`Cozy_Water_Well` v2 — 10/10 ✅)**: `Cozy_Water_Well.fbx` (`4.898` Tris, `3/3` FBX ✅, ersetzt alle **6** Brunnen)
- [x] **Map-Overhaul #8 — Asset #12 (`Cozy_Plaza_Furniture_Pack` v1 — 10/10 ✅)**: `Cozy_Park_Bench.fbx`, `Cozy_Plaza_Planter.fbx`, `Sanctuary_Signpost.fbx`
- [x] **Map-Overhaul #9 — Asset #13 (`Prehistoric_Foliage_And_Rocks` v1 — 10/10 ✅)**: `Prehistoric_Fern.fbx`, `Cozy_Flower_Bush.fbx`, `Cozy_Mossy_Boulder.fbx`, `Amber_Crystal_Cluster.fbx`
- [x] **Map-Overhaul #10 — Asset #14 (`Waterfall_And_Fence_Pack` v2 — 10/10 ✅)**: `Sanctuary_Waterfall_Rock.fbx` (`3.202` Tris, `3/3` FBX ✅) & `Cozy_Fence_Segment.fbx` (`976` Tris, `1/1` FBX ✅)
- [ ] **1-Batch Studio-Import & Vollautomatischer 100 %-Map-Swap** (User zieht die 15 fertigen `.fbx`-Dateien in Roblox Studio → Luau tauscht die komplette Map aus!)
- [ ] **Spielbarer Farm-Core-Loop (`--!strict` Luau + `ProfileStore`)** & **Asset (`Glowing_Amber_Berry_Plant`, 3 Wachstumsstufen)**!
