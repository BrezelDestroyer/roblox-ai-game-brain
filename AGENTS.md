# AGENTS.md — AI Coding Rules for Roblox Luau, Obsidian Vault & Graphify

Read this file before writing or modifying any code or documentation in this repository.

## 0. MANDATORY VAULT-FIRST RULE (ALWAYS OBEY FIRST!)
**Before answering technical questions, writing Luau code, using Roblox Studio APIs, or building Blender 5.3 3D assets, ALWAYS pull your instructions, API specs, patterns, and project decisions from our Obsidian Vault (`vault/`) FIRST — never rely on memory or guess!**
1. **Project Rules, ADRs & Current State**: Read `vault/00_Home.md`, `vault/05_Session_Knowledge/Architecture_Decisions.md`, `vault/05_Session_Knowledge/Session_Log_2026-12-03.md`, and `vault/06_Duo_Dino_Sanctuary/` (GDD, Art Direction, QC Log, Rig Guide).
2. **2026 Roblox Studio Standards & Anti-Hallucination**: Read `vault/07_Official_Roblox_Skills/MOC_Official_Studio_Skills.md`, the relevant `rbx-*.md` skill, `Official_LLMS_Indexes/roblox_ai_best_practices_2026.md`, and `roblox_deprecated_apis_2026.md`.
3. **Map Building, Terrain & Level Design**: Read `vault/08_Map_Building/MOC_Map_Building.md`, `Roblox_Map_Building_Architecture_2026.md`, `Duo_Dino_Sanctuary_World_Blueprint.md`, `vault/07_Official_Roblox_Skills/simulator-map-design.md`, and browse/search `vault/90_External_Knowledge_Base/09_Map_Building_Mega_Pack/` (**2.87 GB** of 9 map/terrain/wind/placement repos, 89 CC0 2K PBR materials, 54 CC0 3D environment props, and 22 CC0 sky/weather HDRIs).
4. **Blender 5.3 3D / Rigging / Baking**: Read `vault/01_AI_Tutorials/Blender_5_3_Roblox_Pipeline_Cheatsheet.md`, `vault/06_Duo_Dino_Sanctuary/QC_Log.md`, and verify exact Blender 5.3 APIs inside `vault/90_External_Knowledge_Base/06_Blender_5_3_Live_API/` or `08_Blender_And_GameDev_References/Blender_Official_Manual/`.
5. **Deep Engine APIs, Luau Specs & Frameworks (15.91 GB Offline Atlas)**: Search `vault/90_External_Knowledge_Base/` (indexed in `MOC_External_Knowledge_Atlas.md`) for official `Roblox_Creator_Docs`, `Roblox_Client_Tracker`, `07_Local_Roblox_Studio_Live_Engine`, `09_Map_Building_Mega_Pack`, `Luau_Official`, `Luau_RFCs`, `ProfileStore`, `Blink`, `Jecs`, `Vide`, `Fusion`, `NevermoreEngine`, etc.
6. **Write-Back Rule**: Every new finding, asset QC result, animation ID, bug fix, or decision MUST be written back into `vault/` and pushed to `main` (GitHub + Graphify Pro).

## 1. Repository Layout
- `vault/` — Persistent Obsidian Knowledge Base (Markdown + `[[wikilinks]]` + YAML frontmatter). Always log new technical learnings, decisions, and system specs here (`vault/05_Session_Knowledge/`).
- `game/` — Roblox Studio project managed via **Rojo** (`src/server`, `src/client`, `src/shared`).
- `graphify-out/` — Generated locally by Graphify (`graphify extract .`) for low-token structural queries.

## 2. Mandatory Roblox Luau Standards (AI-for-AI Rules)
1. **Strict Typing Everywhere**: Every `.luau` file MUST start with `--!strict`. Explicitly annotate function parameters, return types, and `export type` definitions. Avoid `any`.
2. **Modern Luau APIs Only**: NEVER use deprecated Lua 5.1 globals (`wait()`, `spawn()`, `delay()`). ALWAYS use `task.wait()`, `task.spawn()`, `task.delay()`, `task.defer()`.
3. **Zero-Trust Server Authority**:
   - NEVER trust client input. All currency, inventory, damage, hit detection, RNG rolls, purchases, and DataStore writes MUST execute and validate on the server (`ServerScriptService`).
   - Validate every `RemoteEvent` / `Blink` payload on the server: check `typeof`, range, `NaN` (`val == val`), `math.huge`, player state, and per-player rate limits/debounces.
4. **Memory Leak Prevention**:
   - Always track `RBXScriptConnection`s, temporary `Instance`s, and spawned tasks using `Trove` (or `Janitor`).
   - Every class/controller MUST expose a `:Destroy()` method that calls `self._trove:Destroy()`.
5. **Safe Persistence & External Calls**:
   - Use **ProfileStore** (`MadStudioRoblox/ProfileStore`) with session-locking for player persistence — never raw `DataStoreService:SetAsync()` in production.
   - Wrap all `MarketplaceService`, `TeleportService`, and `HttpService` calls in `pcall()` with retry/backoff.
6. **Performance Hygiene**:
   - Use colon syntax (`obj:Method()`) for Luau fastcalls; keep metatables flat.
   - Use `--!native` selectively on math/physics-heavy hot modules only, never blindly on all scripts.
   - Avoid per-frame table/closure allocations inside `RunService.Heartbeat` / `RenderStepped`; use object pooling for projectiles/VFX and `UnreliableRemoteEvent` for high-frequency cosmetic replication.
7. **2026 Roblox Engine & Compliance Standards** (see `vault/07_Official_Roblox_Skills/`):
   - **Paid Random Items (Eggs/Crates)**: Always `pcall(PolicyService:GetPolicyInfoForPlayerAsync(player))` (`ArePaidRandomItemsRestricted`, `IsPaidItemTradingAllowed`) and display exact % odds summing to 100% before purchase.
   - **Non-Chat User Text (Pet Names / Signs)**: Always filter server-side via `TextService:FilterStringAsync` + `GetNonChatStringForBroadcastAsync()` with a strict 1 submission / 60s / player rate limit.
   - **Modern Platform APIs**: Prefer `InputContext`/`InputAction`/`InputBinding` (not `ContextActionService`), `UserInputService.PreferredInput`, `StyleSheet`/`StyleRule`/`StyleLink`, `AudioPlayer`/`Wire`/`AudioEmitter`, `Player.PartyId` for Duo pairing, and `User_{UserId}` DataStore keys for RTBF compliance.

## 3. Blender 5.3 → Roblox 3D Asset Standards
- Consult `vault/01_AI_Tutorials/Blender_5_3_Roblox_Pipeline_Cheatsheet.md` before generating/editing 3D assets.
- Build **one 3D asset at a time** with automated mesh audit (`0` non-manifold edges, `0` zero-area faces, `MIN Z = 0.0000`) + multi-angle visual QC.
- Bake **2× supersampled PNG Albedo textures** for EVERY `MeshPart` (never rely on untextured Blender multi-materials).
- Use `Bone_*` prefixes (never colliding with MeshPart names), max 4 normalized bone weights/vertex, and `path_mode='AUTO', embed_textures=False` on animation-only FBXs.

## 4. Knowledge Base & Graphify Workflow
- Before scanning many files blindly, consult `vault/00_Home.md`, `vault/07_Official_Roblox_Skills/MOC_Official_Studio_Skills.md`, or the local offline Mega-Atlas (`vault/90_External_Knowledge_Base/MOC_External_Knowledge_Atlas.md`, gitignored) / Graphify Pro.
- After solving a non-trivial bug, completing a system, or making an architecture decision, update `vault/05_Session_Knowledge/` and link related notes via `[[wikilinks]]`, then commit to Git so Graphify Cloud / local Graphify stays synced.
