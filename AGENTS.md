# AGENTS.md — AI Coding Rules for Roblox Luau, Obsidian Vault & Graphify

Read this file before writing or modifying any code or documentation in this repository.

## 0. VAULT-FIRST RULE (IMPORTANT)

**Before answering technical questions, writing Luau code, using Roblox Studio APIs, or creating Blender assets, consult the relevant documentation in the local Obsidian Vault first. Never guess when project documentation is available.**

1. **Project Rules & Current State:** Start with `vault/00_Home.md`. Then consult relevant files in `vault/05_Session_Knowledge/` and `vault/06_Duo_Dino_Sanctuary/`.
2. **Roblox Studio Standards:** Consult relevant documentation in `vault/07_Official_Roblox_Skills/`. For specific APIs, verify current behavior against official Roblox documentation when necessary.
3. **Map Building & Level Design:** Consult relevant files in `vault/08_Map_Building/` and relevant Roblox skill documents.
4. **Blender & 3D Assets:** Consult the relevant pipeline documentation in `vault/01_AI_Tutorials/` and project QC documents before creating or editing assets.
5. **External Knowledge Base:** `vault/90_External_Knowledge_Base/` is optional and may not exist on every computer. If it is missing, do not assume its contents are available. Continue using the local Vault and official documentation. Clearly mention when a requested reference is unavailable.
6. **Missing Documentation:** Never invent files, APIs, project decisions, or documentation contents. If an expected file is missing, report that and use the best available verified source.
7. **Write-Back Rule:** Record important new findings, bug fixes, asset QC results, and architecture decisions in the appropriate folder under `vault/05_Session_Knowledge/`. Use Obsidian `[[wikilinks]]` where useful. Do not commit or push changes unless explicitly requested by the user.

**Graphify is optional.** The project must remain usable without Graphify, Graphify Cloud, or Graphify Pro.

## 1. Repository Layout
- `vault/` — Persistent Obsidian Knowledge Base (Markdown + `[[wikilinks]]` + YAML frontmatter). Always log new technical learnings, decisions, and system specs here (`vault/05_Session_Knowledge/`).
- `game/` — Roblox Studio project managed via **Rojo** (`src/server`, `src/client`, `src/shared`).
- `graphify-out/` — Optional, locally generated Graphify output. The repository works without Graphify.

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

## 4. Knowledge Base & Optional Graphify Workflow

- Start with `vault/00_Home.md` and consult relevant Vault documents before making project changes.
- Use `vault/07_Official_Roblox_Skills/` for relevant Roblox development guidance.
- The external knowledge base at `vault/90_External_Knowledge_Base/` is optional and may be absent.
- Graphify and Graphify Cloud are optional tools, not project requirements.
- After solving a non-trivial bug, completing a system, or making an architecture decision, document the result in `vault/05_Session_Knowledge/` and add relevant `[[wikilinks]]`.
- Only commit or push changes when the user explicitly requests it.
