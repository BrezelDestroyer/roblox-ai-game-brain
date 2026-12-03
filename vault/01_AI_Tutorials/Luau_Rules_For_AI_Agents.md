---
title: Luau-Regeln speziell für AI-Coding-Agents
type: tutorial
tags: [ai, luau, best-practices, security, performance, claude-md]
created: 2026-12-03
---

# Luau-Regeln speziell für AI-Coding-Agents

Standard-LLMs machen bei Roblox Luau regelmäßig dieselben kritischen Fehler: veraltete Lua-5.1-APIs (`wait()`, `spawn()`), unsichere Client-vertrauende `RemoteEvent`s, fehlende Typisierung und Memory Leaks.
Diese Regeln sind **direkt für AI-Agents** geschrieben und spiegeln sich auch in unserer Root-Datei `AGENTS.md` / `CLAUDE.md` wider.

Verwandte Notizen: [[MOC_AI_Workflows]], [[Core_Frameworks_And_Libs]], [[Toolchain_And_Build]]

---

## 1. Strict Typing & Modernes Luau (Pflicht!)
- **Jedes** Script und ModuleScript beginnt mit `--!strict`.
- Alle Funktionsparameter, Rückgabewerte und exportierten Strukturen werden explizit typisiert (`export type PlayerData = { ... }`).
- `any` vermeiden; lieber saubere Union-Types oder Generics nutzen.
- **Niemals veraltete Globals verwenden**:
  - ❌ `wait()`, `spawn()`, `delay()`
  - ✅ `task.wait()`, `task.spawn()`, `task.delay()`, `task.defer()`
- **Methodenaufrufe**: Immer Colon-Syntax (`obj:Method()`) für Luau-Fastcall-Optimierung; flache Metatable-Hierarchien bevorzugen.

```luau
--!strict
export type RewardPayload = {
	coins: number,
	itemId: string?,
}

local function applyMultiplier(baseValue: number, multiplier: number?): number
	local mult: number = multiplier or 1
	return math.floor(baseValue * mult)
end
```

---

## 2. Server-Authority & Exploit-Schutz (Zero-Trust-Client)
- **Regel #1**: Dem Client wird **niemals** vertraut. Exploiter können jedes `LocalScript` lesen, verändern und beliebige Daten über `RemoteEvent`s feuern.
- **Server (`ServerScriptService`, `ServerStorage`)** besitzt alleinige Autorität über:
  - Währung, Inventar, Schaden, Trefferprüfung (Distanz/Cooldown/Sichtlinie), Einkäufe, RNG-Rolls und DataStores.
- **Client (`StarterPlayerScripts`, `StarterCharacterScripts`)** ist strikt für:
  - UI-Rendering, Input-Erfassung, lokale Kamera-/Audio-Effekte und sofortiges visuelles Feedback (Client-Prediction).
- **Pflicht-Validierung bei jedem RemoteEvent**:
  1. Typ-Check (`typeof(arg) == "string"` etc. — Exploiter senden `NaN`, `inf`, `nil` oder riesige Tables!).
  2. Wertebereich prüfen (`amount > 0 and amount == amount and amount < math.huge`).
  3. Rate-Limiting / Debounce pro `Player` auf dem Server.
  4. Zustandsprüfung (ist der Spieler überhaupt lebendig / in Reichweite / im richtigen Match-Status?).

---

## 3. Memory-Leak-Prävention (Trove / Janitor Pattern)
Jede Verbindung (`RBXScriptConnection`), jedes temporäre `Instance` und jeder laufende Task muss beim Zerstören oder Respawn sauber aufgeräumt werden.

```luau
--!strict
local Trove = require(game.ReplicatedStorage.Packages.Trove)

local EnemyController = {}
EnemyController.__index = EnemyController

function EnemyController.new(model: Model)
	local self = setmetatable({}, EnemyController)
	self._trove = Trove.new()
	self._model = self._trove:Add(model)

	self._trove:Connect(model.AncestryChanged, function(_, parent)
		if parent == nil then
			self:Destroy()
		end
	end)

	return self
end

function EnemyController:Destroy()
	self._trove:Destroy()
end

return EnemyController
```

---

## 4. DataStores & Externe Calls (Immer Crash-sicher)
- **Niemals rohe `DataStoreService:SetAsync()`-Aufrufe ohne Session-Locking** in Produktionsspielen!
- Immer **ProfileStore** (`MadStudioRoblox/ProfileStore`) verwenden → schützt vor Datenverlust und Item-Duping beim Server-Hop.
- Alle `MarketplaceService`-, `TeleportService`- und `HttpService`-Aufrufe in `pcall()` + Retry mit Exponential Backoff kapseln.

---

## 5. Performance & Networking Regeln
- **`--!native`** gezielt nur für rechenintensive Mathematik-/Physik-/Pathfinding-Module nutzen (nicht blind überall, sonst steigt der Native-Memory-Verbrauch).
- **Zero-Allocation in `Heartbeat` / `RenderStepped`**: Keine neuen Tables/Closures pro Frame allokieren; für Projektile & VFX **Object Pooling** nutzen.
- **Netzwerk**:
  - Hochfrequente, unkritische Daten (Animationen, Partikel, Positions-Snapshots) über `UnreliableRemoteEvent` senden.
  - Schema-basierte Serialisierung wie **Blink** (`1Axen/Blink`) spart massiv Bandbreite gegenüber rohen String-Dictionaries.
  - Kleine State-Updates bündeln (Batching) statt pro Einzelevent ein Remote zu feuern.

---

## 6. Prompting-Strategie für komplexe Roblox-Systeme
1. **Erst Planen, dann Coden**: Für Multi-File-Systeme (z. B. Runden-Loop + Shop + Persistenz) immer zuerst einen kurzen Architektur-Plan (Datenmodell, Remotes, Server-Services, Client-Controller) erstellen.
2. **Modular schneiden**: Lieber 5 kleine, klar getrennte `ModuleScript`s als ein 1.000-Zeilen-Monolith.
3. **Audit vor Commit**: Code gegen Server-Authority, `--!strict`, Cleanup (`Trove`), und `NaN`-Checks prüfen (optional automatisiert mit `selene`, `stylua` und `roblox-optimum`).

Zurück zu [[MOC_AI_Workflows]] | [[00_Home]].
