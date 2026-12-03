---
title: DUO DINO SANCTUARY — Blender 5.3 3D Asset QC Log
type: qc-log
tags: [blender, qc, 3d-models, roblox, duo-dino-sanctuary, learnings]
created: 2026-12-03
---

# Blender 5.3 3D Asset Quality Control Log

Hier dokumentieren wir **jedes einzelne 3D-Modell** inkl. Iterationen, technischem Roblox-Audit, visueller Selbstkontrolle und wiederverwendbaren Blender-5.3-Learnings für unseren Knowledge Graph.

Verwandte Notizen: [[Art_Direction_And_Blender_QC]], [[GDD_And_Colleague_Pitch]], [[Session_Log_2026-12-03]], [[00_Home]]

---

## Asset #01: `Baby_TRex_Gardener` — STUDIO MASTER (10 / 10, v6)

- **Ordner**: `assets/blender/01_baby_trex_gardener/`
- **Exporte (Roblox Studio Ready)**:
  - `Baby_TRex_Gardener.blend` & `Baby_TRex_Gardener_Rigged.blend` (inkl. aller 10 gepackten 2×-supersampled Texturen)
  - `Baby_TRex_Gardener_Rigged.fbx` & `.glb` (13 `Bone_*`-Knochen, max. 4 Bone-Weights/Vertex, **alle 10 MeshParts mit eigener gebackener PNG-Textur** → live im Roblox 3D Importer zu 100% originalgetreu importiert!)
  - `animations/` — 5 separate 24-FPS Roblox-Animations-FBXs (`anim_01_Idle.fbx`, `anim_02_Walk.fbx`, `anim_03_Watering.fbx`, `anim_04_Happy_Jump.fbx`, `anim_05_Sleep.fbx`)
  - `Baby_TRex_Gardener_Animations_Showcase.mp4` (960×720, 24 FPS H.264 — alle 5 Animationen inkl. live Bone-getracktem Wasserstrahl aus den 7 Messing-Brauselöchern)
- **Eingebackene Texturen (`textures/` — alle 10 MeshParts abgedeckt, 2× Supersampling!)**:
  - `Baby_TRex_Body_Albedo.png` (`2048→1024` — scharfe stilisierte Salbeigrün/Buttercreme-Kontur, Karamell-Bauch-Rillen, kräftige Dino-Flecken, klare Korall-Bäckchen, scharfe Nasenlöcher)
  - `Gardener_Bandana_Albedo.png` (`1024→512` — gewebtes Korall-Stoffmuster)
  - `Gardener_Hat_Albedo.png` (`1024→512` — geflochtenes warmes Stroh mit AO)
  - `Gardener_HatTrim_Albedo.png` (`1024→512` — Korall-Hutband + nahtlos verwachsener 2-Blatt-Keimling)
  - `WateringCan_Albedo.png` (`1024→512` — Salbei-Emaille + Creme-Deckel + Messing-Brausekopf)
  - `Baby_TRex_Eyes_Albedo.png`, `Dino_EyeDetails_Albedo.png`, `Dino_DorsalPlates_Albedo.png`, `Dino_ClawsAndTeeth_Albedo.png`, `Bandana_Clasp_Albedo.png` (`512×512`)
- **Live-Verifikation in Roblox Studio (Place `133461452170175`)**:
  - Alle 10 `MeshPart`s im Workspace (`Workspace.Baby_TRex_Gardener`) mit eigenen `TextureID`s bestätigt!
  - `Idle` (`rbxassetid://83549947039682`, 2.50 s, Looped) + `Walk` (`rbxassetid://130161025084419`, 1.00 s, Looped) live im Playtest verifiziert!

### Iterations-Historie (Warum unsere strenge QC unverzichtbar ist!)

| Version | Beobachtung / Gefundene Mängel | Konsequenz |
|---|---|---|
| **v1** | Sah durch runde gelbe Stud-Scheiben am Kopf, eckige Füße und clippenden Gießkannen-Griff nach billigem Lego aus; 32 Non-Manifold-Kanten. | ❌ **Durchgefallen** — kompletter Stil- & Pipeline-Neustart! |
| **v2** | Riesensprung durch Voxel-Remesh + QuadriFlow + eingebackene Hand-Painted-Textur + Strohhut + Emaille-Gießkanne. **Aber QC fand 7 Mängel**: rechte Pfote schwebte neben Kanne, Nacken-Zacken clippte im Schal-Knoten, Lidbogen eckig, Iris-Kugeln clippten, 19.312 Tris & 336 Non-Manifold-Kanten. | ⚠️ **Nacharbeit nötig** |
| **v3** | 0 Non-Manifold-Kanten, perfekter 2-Hand-Griff, kein Schal-Clipping, Strohhut bündig + gebackene Stroh-Textur. **Aber QC fand 2 Augen-Bugs**: weißer `ColorRamp`-Endpunkt färbte obere Iris weiß; gedrehte Augen-Achse legte Lidbogen vertikal quer übers Auge; 2 Rückenzacken saßen etwas tief. | ⚠️ **Nacharbeit nötig** |
| **v4** | Exakte Orthonormalbasis `(n_out, u_horiz, u_up)` für beide Augen + korrekte Espresso/Bernstein-Iris + stolze 6-teilige Rückenzacken-Reihe + Mobile-Optimierung auf **11.152 Tris** & **0 Non-Manifold-Kanten**. | ✅ **BESTANDEN (9.5 / 10)** |
| **v5** | User-Close-Up-Fix: schwebende Keimling-Blätter durch echte geschwungene Blätter ersetzt, die nahtlos aus einer Stiel-Knospe wachsen + **alle 10 MeshParts mit gebackenen PNG-Texturen** versehen (Hutband Koralle + grüner Keimling, Emaille/Creme/Messing-Gießkanne, dunkle Wimpern + weiße Glanzpunkte; 11.512 Tris, 0 Non-Manifold). | ✅ **PASSED (9.7 / 10)** |
| **v6** | User-Textur-Upgrade gegen „verwaschene Übergänge“: **2× Supersampling (`2048→1024` Body, `1024→512` Props)** + engere UV-Inseln (`74°`, `margin 0.010`), **messerscharfe stilisierte Bauch-/Kinn-Kontur** + dünne Karamell-Bauch-Rillen, scharfe kräftige Dino-Flecken, klare Korall-Bäckchen-Ovale, scharfe Nasenlöcher & feine gewebte Bandana-Textur. | ✅ **STUDIO MASTER (10 / 10)** |

### Finaler Technischer Roblox-Audit (v4)

| Sub-Mesh | Dreiecke | Vertices | Non-Manifold | Zero-Area |
|---|---:|---:|---:|---:|
| `Dino_Body` | 3.296 | 1.650 | 0 | 0 |
| `WateringCan` | 2.320 | 1.184 | 0 | 0 |
| `Dino_DorsalPlates` | 960 | 492 | 0 | 0 |
| `Dino_EyeDetails` | 920 | 472 | 0 | 0 |
| `Dino_ClawsAndTeeth` | 832 | 440 | 0 | 0 |
| `Gardener_Hat` | 728 | 366 | 0 | 0 |
| `Gardener_HatTrim` | 712 | 362 | 0 | 0 |
| `Dino_Eyes` | 704 | 356 | 0 | 0 |
| `Gardener_Bandana` | 608 | 304 | 0 | 0 |
| `Bandana_Clasp` | 72 | 38 | 0 | 0 |
| **GESAMT** | **11.152** | **5.664** | **0** | **0** |

- **Maße in Roblox Studs**: `1.435 (B) × 2.949 (T) × 2.811 (H) Studs` (perfekte Knie-bis-Hüfthöhe neben einem 5,5-Stud R15-Avatar)
- **Bodenkontakt (`MIN Z`)**: `0.0000 Studs` exakt!

### Visuelle QC-Bewertung (v4)
- **Silhouette & Lesbarkeit**: **9.6 / 10**
- **Proportionen & „Aww“-Charme**: **9.5 / 10**
- **Hand-Painted Texturen & Materialien**: **9.3 / 10**
- **Kontakt- & Clipping-Freiheit**: **9.5 / 10**
- **Roblox-Export-Readiness**: **9.8 / 10**

---

## Wiederverwendbare Blender-5.3-Learnings (für Assets #02–#08!)

1. **Stud-Regel gegen „Lego-Look“**: Niemals runde Stud-Scheiben auf organische Tiere kleben! **Organische Dinos** bleiben weich gesculptet & liebevoll bemalt (Pixar/Nintendo-Qualität); **klassische Roblox Studs** gehören sauber & bewusst auf Welt-Architektur & Farm-Props (`Stud_Farm_Plot`, `Duo_Wooden_Bridge`, `Prehistoric_Egg_Nest`-Sockel, Zäune, Kisten).
2. **Nahtlose Charakter-Topologie**: Überlappende Anatomie-Volumen → `Voxel Remesh (0.017)` → `Smooth` → Boolean-Face-Carves → `QuadriFlow Remesh (~1.850 Quads)` ergibt einen nahtlosen, animationsbereiten Charakter mit 0 Non-Manifold-Kanten.
3. **Wasserdichte Röhren (`add_watertight_tube`)**: Halbkugel-Endkappen direkt in den Loft einbauen statt lose Kugeln dranzuhängen → garantiert **0 Non-Manifold-Kanten** und spart ~40% Dreiecke.
4. **Prozedurale Shader immer als PNG backen**: Roblox Studio übernimmt keine Blender-Shader-Nodes (`Noise`, `Voronoi`, `Wave`, `AO`). Immer per Cycles `DIFFUSE` (`Color only`, `use_pass_direct=False`, `use_pass_indirect=False`) in `512×512` oder `1024×1024` PNGs backen und direkt in `.glb`/`.fbx` einbetten.
5. **Blender `ColorRamp`-Falle**: Immer **zuerst** `elements[0]` und `elements[1]` setzen und erst **danach** Zwischenpunkte mit `elements.new()` anlegen — sonst rutscht der Standard-Weißpunkt auf `elements[2]`!
6. **Exakte Augen-Orthonormalbasis**: Bei `-Y`-Front immer eine explizite lokale Basis `(n_out, u_horiz, u_up)` aus der Wangen-Normale berechnen, damit Lidbögen und Glanzpunkte auf beiden Augen exakt symmetrisch und bündig sitzen.
7. **Blender 5.3 CLI-Besonderheiten**: `Material.use_nodes` / `World.use_nodes` ist ab Blender 5.3 standardmäßig aktiv (DeprecationWarning bei manuellem Setzen); `CYCLES` CPU + OpenImageDenoise + `AgX - Punchy` laufen vollautomatisch headless!
8. **Live Roblox Studio FBX-Farb-Regel (verifiziert via Studio MCP!)**:
   - Alle `MeshPart`s mit **gebackener PNG-Albedo-Textur** (`Dino_Body`, `Dino_Eyes`, `Gardener_Hat`) importierten sofort in voller, originalgetreuer Farbe!
   - Alle `MeshPart`s mit **reinen Blender-Flat-Materialien ohne PNG-Textur** (`WateringCan`, `Gardener_Bandana`, `Gardener_HatTrim`, `Dino_DorsalPlates`) importierten im Roblox 3D Importer zunächst **grau** (weil Roblox für untexturierte Multi-Materialien eine leere graue `SurfaceAppearance` anlegt).
   - **Pflicht-Standard ab Asset #02**: Ab sofort bekommt **JEDES** Blender-MeshPart (besonders mehrfarbige Props!) eine **sauber eingebackene PNG-Albedo-Textur (`512×512` oder `1024×1024`)**, damit es zu 100% originalgetreu ohne Nachfärben in Roblox Studio ankommt!
9. **Live Roblox Studio SkinnedMesh Anchoring-Regel**: Bei Custom-Rigs mit `RootPart` + `Bone_*` muss **`RootPart.Anchored = true`** (für stehende NPCs/Pets) und alle geskinnten `MeshPart`s **`Anchored = false`** sein — sonst kippt das Model beim Playtest um oder blockiert die `Motor6D`-Bewegung!
10. **2× Supersampling & scharfe Übergänge gegen „verwaschene Texturen“**: Prozedurale Charakter-Texturen immer in doppelter Auflösung backen (`2048→1024` Body, `1024→512` Props), anschließend mit Lanczos/Bicubic herunterskalieren und in Shadern knackige stilisierte Ramp-Übergänge (`softness <= 0.03`) statt breiter Airbrush-Übergänge nutzen.
11. **Windows-Defender-sicherer Animations-FBX-Export**: Auf Animations-Only-FBXs immer `path_mode='AUTO', embed_textures=False` setzen — sonst legt `path_mode='COPY'` redundante `.fbm`-Ordner an, die unter Windows zu `OSError: [Errno 22]` beim schnellen Batch-Export führen können.
12. **Walk-Bug „Dino geht in den Boden“ (Root-Ursache, live gemessen)**: Der Studio-Animation-Editor-Import der Walk-FBX speicherte `Bone_Root` mit `-90°` Rotation (`Imported Animation Clip`: `Bone_Root rotDeg=(-90,0,0)`) → Kopf-Bone sank auf `Y≈-0.55` (Dino lag/versank), während Idle (`Bone_Root=0°`) korrekt war. Zusätzlich tauchte Walk in Blender bis `MIN_Z=-0.063` ein. **Fix**: (a) Walk-Pose in `eval_walk` mit Fuß-/Pelvis-Kompensation neu gebaut (`MIN_Z` jetzt `-0.0047`), (b) `scripts/export_roblox_keyframes.py` exportiert die Blender-Posen mit exakter Konjugation `S_y @ matrix_basis @ S_y`, `S_y=diag(-1,1,-1)` (0.00° Abweichung zur funktionierenden Idle) nach `game/src/shared/DinoAnimClipsBuilder.luau` → native `KeyframeSequence`s ohne FBX-Import-Rotation. Live verifiziert: Walk `minHeadY=1.73`, `minLegBoneY=0.66`. **Regel**: Animationen NIE über den FBX-Import im Animation Editor hochladen, sondern als KeyframeSequence aus `DinoAnimClipsBuilder` bauen und publishen.
