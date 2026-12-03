---
title: Roblox Mapbau-Architektur 2026 — Engineering & Art Bibel
type: guide
tags: [map-building, level-design, roblox, lighting, streaming, slim, procedural-model, pbr]
created: 2026-12-03
---

# Roblox Mapbau-Architektur 2026 — Engineering & Art Bibel

Komprimierte Best-Practices aus unseren offiziellen 2026er Roblox-Skills ([[simulator-map-design]], [[rbx-convert-to-streaming]], [[rbx-scene-analysis]], [[Official_LLMS_Indexes/roblox_ai_best_practices_2026|Roblox 2026 Best Practices]]) und unserer [[Art_Direction_And_Blender_QC|Cozy Neo-Stud Art Direction]].

Verwandte Notizen: [[MOC_Map_Building]], [[Duo_Dino_Sanctuary_World_Blueprint]], [[Blender_5_3_Roblox_Pipeline_Cheatsheet]]

---

## 1. Maßstab & Player-Proportionen (Studs-Goldstandard)
- **R15-Avatar-Höhe**: ~`5.5 Studs` (Breite ~`2.5 Studs`).
- **Hero Baby-Dinos**: `2.5 – 3.2 Studs` Höhe (perfekt auf Knie-/Hüfthöhe des Spielers, z. B. `Baby_TRex_Gardener` = `2.79 Studs`).
- **Standard-Wege & Brücken**:
  - Hauptpfade (Spawn Plaza → Shops): **`10 – 14 Studs`** breit (2 Spieler + Baby-Dinos passen locker nebeneinander).
  - Duo-Farm-Brücke (`Duo_Wooden_Bridge`): **`8 Studs`** breit, **`16 – 20 Studs`** lang.
  - Beet-Raster (`Stud_Farm_Plot`): **`6 × 6 Studs`** (exakt auf `1-Stud`-Grid mit sichtbaren Stud-Noppen!).
- **Stufen & Fundamente**: **Jedes** Gebäude, jeder Stand und jede Plattform sitzt auf einem gestuften Sockel/Curb (`0.25 – 0.8 Studs` über dem Gras) → **niemals Z-Fighting** mit dem Boden!

## 2. Drei-Schichten-Komposition (Macro → Meso → Micro)
1. **Macro (Sichtlinien & Orientierung aus 100+ Studs)**:
   - Ein einziges klares **Hero-Landmark** in Sichtweite des Spawns (z. B. das große **Weather Totem / Hatchery Arch** direkt voraus).
   - **Perimeter-Rahmen statt flacher Wände**: Niemals langweilige flache Plastik-Boxen als Kartenrand! Immer abgestufte Fels-Terrassen, Urzeit-Farne, Wasserfälle, Kiefern-/Palmen-Silhouetten und leicht getönten Tiefennebel (`Atmosphere.Density`).
2. **Meso (Architektur, Zonen & Wege aus 15–80 Studs)**:
   - Klare **Farbcodierung pro Zone**: Warmes Honigholz + Korall-Markisen am Shop, Salbei + Terrakotta auf den Farm-Plots, Bernstein-Gold + Stein am Egg Hatchery.
   - Gehwege leicht erhöht (`+0.15 Studs`) mit Randsteinen, Laternen alle `16–24 Studs` und lesbaren Wegweisern.
3. **Micro (Cozy Neo-Stud Details aus 1–15 Studs)**:
   - Bewusste `1-Stud`-Noppen auf Holz, Sockeln, Beeten und Brücken.
   - Kleingruppen-Clustern nach der **3er-Regel** (1 großer Felsen + 1 mittlerer + 1 kleiner + 2 Farne = wirkt sofort organisch statt geklont!).

## 3. Moderne 2026 Roblox Mapbau-APIs (Pflichtstandards!)
- **`ProceduralModel`** (2026 Stable): Für wiederholbare Map-Elemente wie Zäune, Treppen, Holzstege, Garten-Beete und Steinmauern — skaliert dynamisch nach `Size` & Attributen statt Copy-Paste-Teile-Chaos!
- **`SLIM` (`Enum.ModelLevelOfDetail.SLIM`)** (2026): Cloud-generierte Multi-LOD-Stand-ins für statische Umgebungs-Models (`StreamingEnabled = true`), damit entfernte Felsen, Bäume und Inseln bei minimaler GPU-Last sichtbar bleiben! *(Nur für statische Models ohne Humanoid/Animationen.)*
- **`MaterialVariant` unter `MaterialService`**: Unsere **CC0 2K PBR-Texturen** aus `09_Map_Building_Mega_Pack/02_CC0_PBR_Map_Textures/` direkt als Custom-PBR-Materialien (`ColorMap`, `NormalMap`, `RoughnessMap`) anlegen — perfekt für warmes Gras, feuchte Beeterde, Moosfelsen & Honigholz!
- **Foliage-Bewegung (`WindShake`)**: Client-seitiges `WindShake` (`01_Map_And_Terrain_Repos/WindShake_Foliage`) mit `Workspace.GlobalWind` lässt hunderte Bäume/Farne bei minimaler CPU-Last lebendig im Wind wiegen.
- **`StreamingEnabled` + `ModelStreamingMode`**:
  - Wichtigste Interaktions-Zonen (Spawn, lokale Farm-Signale) sauber mit `Atomic` oder `Persistent` absichern, restliche Deko normal streamen (siehe [[rbx-convert-to-streaming]]).

## 4. Lighting, Atmosphäre & Wetter-System (Cozy Golden Hour)
- **`Lighting.Technology`**: `Future` (oder `ShadowMap` für ultra-stabile Mobile-FPS; immer im Device-Simulator testen!).
- **Basis-Cozy-Stimmung**:
  - `ClockTime = 16.2` (warme späte Nachmittagssonne, lange gemütliche Schatten)
  - `Atmosphere`: `Density = 0.28`, `Offset = 0.25`, warmer Creme-Sonnen-`Glare` & sanfter Horizont-`Haze`
  - `BloomEffect`: `Intensity = 0.25`, `Threshold = 1.6`, `Size = 24` (nur leuchtende Mutationen, Laternen & Bernstein-Früchte glühen weich!)
  - `ColorCorrectionEffect`: `Saturation = 0.12`, leichte warme `TintColor` (`#FFF8EE`)
- **Wetter-Events als Server-Spektakel**: Sanfte `TweenService`-Übergänge auf `Lighting` + `Atmosphere` + `Clouds` für *Amber Dawn*, *Meteor Shower* und *Northern Lights* (Mutation-Multiplikatoren!).

## 5. Mobile-First Performance & Kollisions-Regeln
- **CollisionFidelity**:
  - Deko (Blätter, Blumen, kleine Steine, Laternen): `CanCollide = false`, `CanQuery = false`, `CanTouch = false`!
  - Einfache Props/Beete/Mauern: `CollisionFidelity = Box` oder `Hull` (niemals `PreciseConvexDecomposition` auf tausenden Deko-Meshes!).
- **`CastShadow`**: Bei kleinen Grashalmen, Blumen und Mikro-Props `CastShadow = false` setzen — spart massiv GPU-Schatten-Zeit!
- **Instancing**: Identische Bäume/Felsen/Zäune immer als identische `MeshPart`-Asset-ID wiederverwenden (nur `CFrame` + `Size` + leichte Farb-Variation ändern), damit Roblox sie in einem Draw-Call batched!
- **Audit vor Release**: Immer [[rbx-scene-analysis]] (`SceneAnalysisService`) + [[rbx-perf-profiling]] + [[rbx-device-simulator-lua]] ausführen!

Zurück zu [[MOC_Map_Building]] | [[00_Home]].
