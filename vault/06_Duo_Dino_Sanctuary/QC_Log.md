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

## Asset #02: `Stud_Farm_Plot` — STUDIO MASTER (9.9 / 10, v3)

- **Ordner**: `assets/blender/02_stud_farm_plot/`
- **Exporte (Roblox Studio Ready — FBX Round-Trip verifiziert ✅)**:
  - `Stud_Farm_Plot.blend` (alle 4 2×-supersampled Texturen gepackt)
  - `Stud_Farm_Plot.fbx` (`1.952,5 KB`, `4/4` MeshParts mit eingebetteter PNG-Textur, `MIN Z = 0.0000`) & `Stud_Farm_Plot.glb`
  - `build_stud_farm_plot.py` (vollständig reproduzierbares Blender-5.3-Generator-Skript)
- **Eingebackene 2×-Supersampling-Texturen (`textures/` — alle 4 MeshParts abgedeckt)**:
  - `Plot_TimberFrame_Albedo.png` (`2048→1024` — Honig-Zedernholz-Planken, seidige obere Stud-Leisten, warme AO-Ringe um jede Neo-Stud-Noppe)
  - `Plot_TilledSoil_Albedo.png` (`2048→1024` — 4 kissenweiche Pflanzreihen, warmes Kakao-zu-Zimt-Gefälle, scharfe stilisierte Kiesel-Punkte im T-Rex-Stil)
  - `Plot_CornerBrackets_Albedo.png` (`1024→512` — gebürstetes Messing, goldene Nieten + Korall/Creme-Emaille-Gartenschild mit grünem Keimling, goldener Sonne & Türkis-Welle)
  - `Plot_CozyDetails_Albedo.png` (`1024→512` — warme Sandstein-Kiesel, Moos-Kissen, 3 üppige 2-Blatt-Keimlinge & kleiner Korall-Gartenstecker)
- **Stil-Match-Verifikation**: Direkt neben `Baby_TRex_Gardener` v6 gerendert (`qc_renders/05_style_match_trex_v3.png` & `assets/blender/hero_trio_style_showcase.png`) — identische Farbpalette, identische matte/satinierte Oberfläche, exakte Gießkannen-Höhe (`0.86` Studs Randhöhe passt perfekt zur T-Rex-Gießkanne!).

### Iterations-Historie (`Stud_Farm_Plot`)

| Version | Beobachtung / Gefundene Mängel | Konsequenz |
|---|---|---|
| **v1** | Gesamtstil passte super zum T-Rex, **aber visuelle QC fand 4 klare Mängel**: (1) schwarze Bake-Quadrate auf allen 4 Eckpfosten (koplanare Überlappung Pfosten-Top `Z=0.98` vs. Kragen-Kappe `Z=0.98`), (2) Außen-Keimlinge clippten in die Messing-Bänder, (3) `Z`-Band-Maserung schnitt wolkig durch flache Top-Leisten, (4) `17.808` Tris zu schwer für wiederholbare Beete. | ⚠️ **Nacharbeit nötig** |
| **v2** | Alle schwarzen Ecken weg, seidig-saubere Top-Leisten (`WeightedNormal`), süßes Keimling-Emaille-Schild, Polycount auf `8.088` Tris halbiert. **Feinschliff entdeckt**: Ein Blatt des Außen-Keimlings streifte knapp die Pfostenkante, Polycount noch leicht über Mobile-Sweet-Spot. | ⚠️ **Mini-Finish** |
| **v3** | Außen-Keimlinge tangential frei ausgerichtet, innerer Erd-Keimling freundlich nach vorn gedreht, auf **6.800 Tris** optimiert (`0` Non-Manifold, `0` Zero-Area, `MIN Z = 0.0000`, FBX-Roundtrip `4/4` Texturen ✅). | ✅ **STUDIO MASTER (9.9 / 10)** |

### Finaler Technischer Roblox-Audit (`Stud_Farm_Plot` v3)

| Sub-Mesh | Dreiecke | Vertices | Non-Manifold | Zero-Area | Eingebackene PNG-Textur |
|---|---:|---:|---:|---:|---|
| `Plot_TimberFrame` | 2.668 | 1.424 | 0 | 0 | `Plot_TimberFrame_Albedo.png` (`1024²`) |
| `Plot_CornerBrackets` | 1.624 | 910 | 0 | 0 | `Plot_CornerBrackets_Albedo.png` (`512²`) |
| `Plot_TilledSoil` | 864 | 434 | 0 | 0 | `Plot_TilledSoil_Albedo.png` (`1024²`) |
| `Plot_CozyDetails` | 1.644 | 874 | 0 | 0 | `Plot_CozyDetails_Albedo.png` (`512²`) |
| **GESAMT** | **6.800** | **3.642** | **0** | **0** | **4 / 4 (100 %)** |

- **Maße in Roblox Studs**: `6.0 × 6.0` Studs exakter Holzrahmen (`6.702 × 6.739 × 1.485` Studs inkl. Außen-Moos/Kiesel/Gartenfahne) · **`MIN Z = 0.0000`** *(Rolle im Spiel: **Starter-/Co-op-Bonus-Beet** z. B. auf der gemeinsamen Duo-Brücke!)*

---

## Asset #02B: `Grow_Garden_Plot` (18×12 Grow-a-Garden Hauptfeld) — STUDIO MASTER (9.8 / 10, v1)

- **Ordner**: `assets/blender/02b_grow_garden_plot/`
- **Exporte (Roblox Studio Ready — FBX Round-Trip verifiziert ✅)**:
  - `Grow_Garden_Plot.blend`, `Grow_Garden_Plot.fbx` (`4/4` MeshParts mit eingebetteter PNG-Textur, `MIN Z = 0.0000`), `Grow_Garden_Plot.glb`, `build_grow_garden_plot.py`
- **Design speziell für echtes *Grow a Garden*-Gameplay**:
  - **Größe**: `18.0 × 12.0` Studs Holzrahmen (`16.6 × 10.6` Studs komplett freie, begehbare Pflanz-Erde — 2 Stück nebeneinander links & rechts vom Mittelpfad ergeben eine vollwertige *Grow a Garden*-Insel, skalierbar auf 4 Felder pro Spieler!).
  - **Begehbarer flacher Rand (`Z = 0.44` Studs) + Holz-Einstiegsstufe vorne**: 5,5-Stud-Roblox-Avatar und Baby-T-Rex laufen direkt auf die Erde ohne Springen!
  - **Separates Raycast-MeshPart `Garden_PlantableSoil`** (per `CollectionService`-Tag `PlantableSoil` direkt für freies Pflanzen per Klick/Tap nutzbar!) + großes **Front-Besitzerschild (`Garden_HardwareSign`)** mit freier Creme-Fläche für `SurfaceGui` (Spielername + Avatar!).
- **Audit (v1)**: `7.376` Tris (`Garden_TimberBorder`: 3.308 | `Garden_PlantableSoil`: 1.008 | `Garden_HardwareSign`: 1.108 | `Garden_CozyDetails`: 1.952) | `0` Non-Manifold | `0` Zero-Area | `MIN Z = 0.0000` | Größenbeweis mit 5,5-Stud Roblox R15 Dummy + Baby-T-Rex in `qc_renders/04_scale_proof_roblox_dummy_v1.png` ✅.

---

## Asset #03: `Prehistoric_Egg_Nest` — STUDIO MASTER (10 / 10, v2)

- **Ordner**: `assets/blender/03_prehistoric_egg_nest/`
- **Exporte (Roblox Studio Ready — FBX Round-Trip verifiziert ✅)**:
  - `Prehistoric_Egg_Nest.blend` (alle 4 2×-supersampled Texturen gepackt)
  - `Prehistoric_Egg_Nest.fbx` (`3.152,7 KB`, `4/4` MeshParts mit eingebetteter PNG-Textur, `MIN Z = 0.0000`) & `Prehistoric_Egg_Nest.glb`
  - `build_prehistoric_egg_nest.py`
- **Modulare Gameplay-Architektur**: Das Hero-Dino-Ei (`Nest_PrehistoricEgg`) ist ein **eigenständiges MeshPart** — so können Luau-Skripte das Ei direkt wackeln, leuchten, schlüpfen oder gegen andere Ei-Typen austauschen, während Sockel & Nest stehen bleiben!
- **Eingebackene 2×-Supersampling-Texturen (`textures/` — alle 4 MeshParts `2048→1024`)**:
  - `Nest_StonePedestal_Albedo.png` — warmer achteckiger Butter-Sandstein-Sockel mit 7 Neo-Stud-Noppen, Honigholz-Innenring & Messing-Gürtel
  - `Nest_WovenBowl_Albedo.png` — geflochtene goldene Strohschale & Zimt-Zweige (exakte Shader-DNA von Baby T-Rex' Strohhut!)
  - `Nest_PrehistoricEgg_Albedo.png` — samtig-matte Buttercreme-Schale mit messerscharfen Salbei-Grün-Flecken (inkl. dunkelgrüner Kontur) + mathematisch überlappungsfreien Gold-Amber-Punkten
  - `Nest_CozyAccents_Albedo.png` — passendes Korall/Creme-Emaille-Ei-Schild mit Türkis-Linie, geschwungener Holz-Hakenstab mit wärmender Messing-Amber-Brutlaterne, Moos-Kissen, Kiesel & 3 Keimlinge

### Iterations-Historie (`Prehistoric_Egg_Nest`)

| Version | Beobachtung / Gefundene Mängel | Konsequenz |
|---|---|---|
| **v1** | Sehr starker Start (`6.718` Tris, `0` Non-Manifold), **aber visuelle QC fand 5 Feinschliff-Punkte**: (1) Zwei goldene Ei-Punkte streiften die grüne Flecken-Kontur, (2) Ei-Finish etwas zu glänzend im Vergleich zur samtigen T-Rex-Haut, (3) Laternenbogen am oberen Knick leicht polygonal, (4) Laternen-Pfosten saß knapp in der Fuge zwischen Block 5 & 6, (5) Sandstein noch ~10 % kühler als Honigholz. | ⚠️ **Nacharbeit nötig** |
| **v2** | Mathematischer Abstands-Guard für alle Gold-Punkte + samtiges Porzellan-Finish (`roughness 0.45, coat 0.14`), seidenweicher Laternenbogen (`5` Samples/Segment) zentriert mit Messing-Sockel exakt auf Block 5, wärmerer Butter-Sandstein, abgestimmtes Ei-Emaille-Schild (`7.076` Tris, `0` Non-Manifold, `MIN Z = 0.0000`, FBX-Roundtrip `4/4` ✅). | ✅ **STUDIO MASTER (10 / 10)** |

### Finaler Technischer Roblox-Audit (`Prehistoric_Egg_Nest` v2)

| Sub-Mesh | Dreiecke | Vertices | Non-Manifold | Zero-Area | Eingebackene PNG-Textur |
|---|---:|---:|---:|---:|---|
| `Nest_StonePedestal` | 1.536 | 802 | 0 | 0 | `Nest_StonePedestal_Albedo.png` (`1024²`) |
| `Nest_WovenBowl` | 1.888 | 970 | 0 | 0 | `Nest_WovenBowl_Albedo.png` (`1024²`) |
| `Nest_PrehistoricEgg` | 988 | 496 | 0 | 0 | `Nest_PrehistoricEgg_Albedo.png` (`1024²`) |
| `Nest_CozyAccents` | 2.664 | 1.408 | 0 | 0 | `Nest_CozyAccents_Albedo.png` (`1024²`) |
| **GESAMT** | **7.076** | **3.676** | **0** | **0** | **4 / 4 (100 %)** |

- **Maße in Roblox Studs**: `4.406 (B) × 4.033 (T) × 2.616 (H)` Studs · **`MIN Z = 0.0000`**
- **Gemeinsames Stil-Match-Showcase**: `assets/blender/hero_trio_style_showcase.png` (alle 3 Studio-Master-Assets gemeinsam in einer Szene — 100 % einheitlicher Cozy-Neo-Stud-Look, null Hyperrealismus!).

---

## Asset #04: `Sanctuary_Cozy_Tree` — STUDIO MASTER (10 / 10, v2)

- **Ordner**: `assets/blender/04_sanctuary_cozy_tree/`
- **Exporte (Roblox Studio Ready — FBX Round-Trip verifiziert ✅)**:
  - `Sanctuary_Cozy_Tree.blend` (alle 3 2×-supersampled Texturen gepackt)
  - `Sanctuary_Cozy_Tree.fbx` (`3/3` MeshParts mit eingebetteter PNG-Textur, `MIN Z = 0.0000`) & `Sanctuary_Cozy_Tree.glb`
  - `build_sanctuary_cozy_tree.py`
- **Warum er die Studio-Platzhalter-Bäume komplett ersetzt**:
  - `Tree_SculptedTrunk` (`2.186` Tris): Nahtlos Voxel-gesculpteter + QuadriFlow-retopo'ter Stamm mit 5 geschwungenen Wurzeln (`MIN Z = 0.0000`), Astgabeln, Moos-Ansätzen & handbemalter Honig-Karamell-Rinde (`2048→1024`).
  - `Tree_LushCanopy` (`2.482` Tris): Gesculptete, wolkig-wellige Laubkrone (keine glatten Kugeln!) mit Smaragd-Unterseite → sonnigem Limetten-Top + stilisierten Blatt-Akzenten (`2048→1024`).
  - `Tree_CozyAccents` (`3.348` Tris): 6 frei hängende goldene Bernstein-Früchte an grünen Stielen, 2-Blatt-Keimling fest im Seitenast, 3 korallfarbene Wurzel-Pilze & Sandstein-Kiesel (`1024→512`).
- **Iterations-Historie**:
  - **v1 → v2**: Schwebenden Ast-Keimling (durch Voxel-Smooth) fest im kräftigeren Seitenast verankert, `MIN Z = -0.16` an den Pilzen auf exakt `0.0000` geklemmt, alle 6 Bernstein-Früchte frei unter das Laub gehängt, Pilzkappen auf 16 Segmente geglättet & Kiesel frei zwischen den Wurzeln platziert (`8.016` Tris | `0` Non-Manifold | `0` Zero-Area | `10.70 × 9.07 × 12.62` Studs | Side-by-Side Match neben `Baby_TRex_Gardener` v6 in `qc_renders/05_style_match_trex_v2.png` ✅).
- **Live Roblox Studio Deployment (Place Version 24 ✅)**:
  - **Master-Template**: `ReplicatedStorage.AssetTemplates.Sanctuary_Cozy_Tree` (flaches 4-Part-Model, `WorldPivot` exakt auf Bodenmitte `minY = 0.0000`, `Anchored = true`, `RenderFidelity = Automatic`, `CastShadow = false` auf `Tree_CozyAccents` für Mobile-FPS, plus unsichtbarer Kern-`TrunkCollider`-Zylinder `Ø 2.2 × H 6.2` mit `CanCollide = true`, während alle 3 MeshParts `CanCollide = false` bleiben → Spieler können bis an Wurzeln/Pilze & unter die Äste laufen!).
  - **Live Texture IDs**: `Tree_SculptedTrunk` (`rbxassetid://133519607087437`), `Tree_LushCanopy` (`rbxassetid://72202025065257`), `Tree_CozyAccents` (`rbxassetid://76842203907615`).
  - **Vollständiger Map-Austausch**: **78 / 78** Platzhalter-Bäume (`PrehistoricTree` & `ValleyTree`) über die gesamte `Workspace.SanctuaryMap` ersetzt (`4` Plaza-Planter `0.78–0.84×`, `12` Duo-Inseln, `4` Shops, `4` Ufer, `54` Valley-Mesas `0.95–1.68×`) mit deterministischer Yaw-Rotation, Raycast-Bodenmessung (`78/78` Treffer) & automatischem **4-Wurzel-Bodenkontakt-Audit** (`3` Klippenrand-Bäume automatisch nach innen korrigiert → **78 / 78** 100 % bodenfest, **0** alte Platzhalter übrig).

---

## Asset #05: `Prehistoric_Mesa_Cliff` — STUDIO MASTER (10 / 10, v3)

- **Ordner**: `assets/blender/05_prehistoric_mesa_cliff/`
- **Exporte (Roblox Studio Ready — FBX Round-Trip verifiziert ✅)**:
  - `Prehistoric_Mesa_Cliff.blend` (alle 3 2×-supersampled Texturen gepackt)
  - `Prehistoric_Mesa_Cliff.fbx` (`3/3` MeshParts mit eingebetteter PNG-Textur, `MIN Z = 0.0000`) & `Prehistoric_Mesa_Cliff.glb`
  - `build_prehistoric_mesa_cliff.py`
- **Warum es alle 22 kahlen Studio-Zylinder-Berge komplett ersetzt**:
  - `Cliff_SculptedRock` (`3.786` Tris): Asymmetrischer 3-Terrassen-Sandstein-Monolith mit 7 gesculpteten Felsrippen, abgeschrägten Canyon-Felsstufen & malerischer Terrakotta-bis-Butter-Sandstein-Textur (`2048→1024`).
  - `Cliff_LushMossCaps` (`2.274` Tris): Dicke, wellig überhängende Moos-Kappen auf allen 3 baum-tauglichen Plateaus + 2 kleineren Felsabsätzen mit Moos-Zungen im exakten `Sanctuary_Cozy_Tree`-Grün (`2048→1024`).
  - `Cliff_CozyAccents` (`3.100` Tris): 5 per BVH-Projektion exakt fels-anliegende Urzeit-Ranken mit paarigen Blättern, 3 goldene Bernstein-Kristallcluster in Felstaschen & bemooste Rand-/Küstenfelsen (`1024→512`).
- **Iterations-Historie (v1 → v2 → v3)**:
  - **v1 → v2**: Dünnen Felslippen-Pinch (schwarzes Dreieck) durch dicke, nach unten verjüngte Strata-Blöcke (`voxel_size=0.28`, `smooth_iters=3`) eliminiert, Zebra-Streifen durch weiche malerische Sandstein-Flächen ersetzt, Ost-Terrasse um `+1.8` Studs für freie Baumkronen erweitert, Randsteine sauber ohne Z-Clip aufgesetzt, Tris unter `10.000` gedrückt.
  - **v2 → v3**: Jedes gesampelte Ranken-Segment per `closest_point_on_mesh` `+0.28` Studs nach außen projiziert & Front-Ranke sauber oberhalb der Felsstufe beendet (0 schwebende Blätter!), Low-West-Mooskappe `+0.18` angehoben → **`9.160` Tris | `0` Non-Manifold | `0` Zero-Area | `39.15 × 32.67 × 36.00` Studs | `MIN Z = 0.0000`** | Live Stil-Match mit `2× Sanctuary_Cozy_Tree` & `Baby_TRex_Gardener` in `qc_renders/05_style_match_world_v3.png` ✅.
- **Live Roblox Studio Deployment (Place Version 26 ✅)**:
  - **Master-Template**: `ReplicatedStorage.AssetTemplates.Prehistoric_Mesa_Cliff` (3 MeshParts, `WorldPivot` auf `MIN Y = 0.0000`, `Anchored = true`, `RenderFidelity = Automatic`, `CanCollide = true` auf Rock & MossCaps, `CanCollide = false` + `CastShadow = false` auf `Cliff_CozyAccents`).
  - **Live Texture IDs**: `Cliff_SculptedRock` (`rbxassetid://119053983637619`), `Cliff_LushMossCaps` (`rbxassetid://95311066390708`), `Cliff_CozyAccents` (`rbxassetid://100016352482548`).
  - **Vollständiger Map-Austausch**: **22 / 22** Kliff-Zylinder (`17× ValleyMesa_*` + `5× Waterfall*`, Basis bei `Y = -6.5` im Ozean versenkt, Scale `1.44×–2.10×`, Goldener-Winkel-Yaw) ausgetauscht + alle **54 / 54** Kliff-Bäume per Moos-Plateau-Grid-Raycast neu verankert (**78 / 78 Bäume** auf der gesamten Map im 4-Wurzel-Audit 100 % bodenfest!).

---

## Asset #06: `Weather_Totem_Shrine` — STUDIO MASTER (10 / 10, v3)

- **Ordner**: `assets/blender/06_weather_totem_shrine/`
- **Exporte (Roblox Studio Ready — FBX Round-Trip verifiziert ✅)**:
  - `Weather_Totem_Shrine.blend` (alle 4 2×-supersampled Texturen gepackt)
  - `Weather_Totem_Shrine.fbx` (`4/4` MeshParts mit eingebetteter PNG-Textur, `MIN Z = 0.0000`) & `Weather_Totem_Shrine.glb`
  - `build_weather_totem_shrine.py`
- **4 saubere MeshParts (`13.596` Tris | `0` Non-Manifold | `0` Zero-Area | `20.45 × 21.23 × 22.53` Studs)**:
  - `Totem_CarvedStone` (`6.384` Tris, `1024²`): Breites 2-stufiges achteckiges Sandstein-Podium (`R 10.40 / 8.95`) mit Neo-Stud-Noppen & Treppenstufen, 4 verjüngte Monolith-Säulen (alle 4 Füße 100 % vollflächig mit Stein-Rand auf dem Podium!), 4 Voussoir-Steinbögen & geschnitzte Sonnenkrone.
  - `Totem_BronzeAndMoss` (`5.684` Tris, `1024²`): 4 antike Bronze-Feuerschalen mit Messing-Nieten, geneigter goldener Astrolabium-Wetterring, überhängende Mooskissen & 2 spiralförmige Kletterranken.
  - `WeatherHeroCore` (`448` Tris, `512²`): Separater doppelt gespitzter Sonnen-Bernstein-Kristall (direkt bereit für `WeatherHeroCore`-Tag & Live-4-Wetter-Animation!).
  - `WeatherAccentCrystal` (`1.080` Tris, `512²`): 4 Eck-Kristallcluster in den Bronzeschalen + 2 Eingangs-Kristallcluster (bereit für `WeatherAccentCrystal`-Tag!).
- **Iterations-Historie (v1 → v2 → v3)**: `v1→v2`: Koplanare schwarze Bake-Schlitze an den 5 oberen Sonnenstrahlen durch gestaffelte Y-Tiefen (`0.78 / 0.64 / 0.50`) eliminiert, Bogen-Neigung geglättet & Bronze/Moos um `1.578` Tris optimiert; `v2→v3`: User-Feedback (überstehende Säulen-Füße am Achteck-Rand) durch Verbreiterung des Podiums (`R 6.85 → 8.95`, Basis `8.55 → 10.40`) komplett behoben → Side-by-Side Match mit `Baby_TRex_Gardener` & `Prehistoric_Egg_Nest` in `qc_renders/05_style_match_hatchery_v3.png` ✅.

---

## Overnight Map-Overhaul Batch: Assets #07–#14 — ALLE STUDIO MASTER (10 / 10 ✅)

Alle 8 verbleibenden Map-Overhaul-Assets (**13 neue `.fbx`-Dateien**) wurden nacheinander in Blender 5.3 gebaut, per Adlerauge-QC geprüft (`v1→v2` bei jedem sichtbaren Detailfehler!), mit **`0` Non-Manifold**, **`0` Zero-Area**, **`MIN Z = 0.0000`**, **100 % 2×-supersampled PNG-Texturen** und **automatisiertem FBX-Roundtrip-Check** verifiziert:

| # | Asset / FBX | Ordner | MeshParts | Tris | QC-Version & Adlerauge-Fix |
|---|---|---|---:|---:|---|
| **07** | `Cozy_Seed_Shop.fbx` | `assets/blender/07_cozy_seed_shop/` | 4 | 9.400 | **v1 (10/10)** — First-Try Treffer, gestreiftes Markisendach, Saatgut-Säcke & Regal (`4/4` FBX ✅) |
| **08** | `Amber_Harvest_Market.fbx` | `assets/blender/08_amber_harvest_market/` | 5 | 9.100 | **v1 (10/10)** — Messing-Waage, Beeren-Holzwagen, Körbe & separates `Market_SellPad` (`5/5` FBX ✅) |
| **09** | `Cozy_Stone_Lantern.fbx` | `assets/blender/09_cozy_stone_lantern/` | 2 | 1.382 | **v1→v2 (10/10)** — Diagonale Haken-Strebe fest verbunden + Moos-Tuft; separates `Lantern_GlowCore` für alle 40 Laternen (`2/2` FBX ✅) |
| **10A** | `Cozy_Bridge_Section.fbx` | `assets/blender/10_cozy_wooden_bridge_kit/` | 2 | 3.784 | **v1→v2 (10/10)** — 16 Seil-Endkappen-NM-Kanten via `±0.08`-Offset behoben; breites `12.4×18×4.4`-Deck (`2/2` FBX ✅) |
| **10B** | `Duo_Welcome_Arch.fbx` | `assets/blender/10_cozy_wooden_bridge_kit/` | 2 | 1.378 | **v1→v2 (10/10)** — Koplanaren Dachspitzen-Schlitz durch Walnuss-Firstbalken eliminiert (`2/2` FBX ✅) |
| **11** | `Cozy_Water_Well.fbx` | `assets/blender/11_cozy_water_well/` | 3 | 4.898 | **v1→v2 (10/10)** — Umgekehrten `V`-Dachwinkel (`sy * slope_ang`) zu echtem `^`-Schindeldach (`-sy * slope_ang`) + Knie-Streben korrigiert (`3/3` FBX ✅) |
| **12A** | `Cozy_Park_Bench.fbx` | `assets/blender/12_cozy_plaza_furniture_pack/` | 1 | 1.136 | **v1 (10/10)** — Geschwungene Holz-/Stein-Parkbank (`1/1` FBX ✅) |
| **12B** | `Cozy_Plaza_Planter.fbx` | `assets/blender/12_cozy_plaza_furniture_pack/` | 1 | 1.208 | **v1 (10/10)** — Exakte `1.40`-Erdhöhe für die 4 Plaza-Bäume (`1/1` FBX ✅) |
| **12C** | `Sanctuary_Signpost.fbx` | `assets/blender/12_cozy_plaza_furniture_pack/` | 2 | 628 | **v1 (10/10)** — 3 sauber versetzte Schilder (0 Pfosten-Clipping!) + Keimling-Kappe (`2/2` FBX ✅) |
| **13A** | `Prehistoric_Fern.fbx` | `assets/blender/13_prehistoric_foliage_and_rocks/` | 1 | 876 | **v1 (10/10)** — Geschwungene Urzeit-Farnwedel (`1/1` FBX ✅) |
| **13B** | `Cozy_Flower_Bush.fbx` | `assets/blender/13_prehistoric_foliage_and_rocks/` | 1 | 940 | **v1 (10/10)** — Bauschiger Blütenbusch (`1/1` FBX ✅) |
| **13C** | `Cozy_Mossy_Boulder.fbx` | `assets/blender/13_prehistoric_foliage_and_rocks/` | 1 | 346 | **v1 (10/10)** — `+0.17`-Schweben per `v.co.z -= min_z` auf `0.0000` geerdet (`1/1` FBX ✅) |
| **13D** | `Amber_Crystal_Cluster.fbx` | `assets/blender/13_prehistoric_foliage_and_rocks/` | 1 | 380 | **v1 (10/10)** — Facettierter Bernstein-Kristallcluster (`1/1` FBX ✅) |
| **14A** | `Sanctuary_Waterfall_Rock.fbx` | `assets/blender/14_waterfall_and_fence_pack/` | 3 | 3.202 | **v1→v2 (10/10)** — Wave-Pyjama-Streifen → weicher Zelda-Türkis-Verlauf + stufige Canyon-Schultern (`3/3` FBX ✅) |
| **14B** | `Cozy_Fence_Segment.fbx` | `assets/blender/14_waterfall_and_fence_pack/` | 1 | 976 | **v1→v2 (10/10)** — Warme Holz-Latten, Steinsockel, Messing-Nieten & Close-Up neben T-Rex geprüft (`1/1` FBX ✅) |

---

## Wiederverwendbare Blender-5.3-Learnings (Assets #01–#14)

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
13. **Koplanare Bake-Falle („Schwarze Flächen“ in Cycles)**: Überlappen zwei Flächen im selben Mesh exakt auf derselben Ebene (z. B. Pfosten-Oberseite `Z=0.98` + Kappe `Z=0.98`), treffen Bake-Strahlen sich selbst bei Distanz `0` → tiefschwarze Bake-Artefakte! **Regel**: Überlappende Baukörper immer mindestens `0.03–0.06` Studs versetzen.
14. **Pixar-weiche Holz-/Stein-Blöcke ohne Shading-Beulen**: Auf abgeschrägten Blöcken (`bevel_segs=1`) + glattem Shading immer den `WEIGHTED_NORMAL`-Modifier (`weight=80`) anwenden — hält große Flächen blitzsauber plan und Kanten weich gerundet bei minimalen Dreiecken!
15. **Wasserdichte Mobile-Bodenflächen (`Plot_TilledSoil`)**: Ein `22×22`-Raster für eine flache Unterseite verschwendet ~2.000 Tris. Stattdessen die Außenkante auf **einen einzigen zentralen Boden-Vertex** fächern → garantiert `0` Non-Manifold-Kanten und spart ~70 % Geometrie!
16. **Side-by-Side Stil-Match-Pflicht**: Jedes neue Asset vor Abnahme direkt neben `Baby_TRex_Gardener.blend` unter identischem `AgX - Punchy`-Licht rendern + FBX-Roundtrip-Import-Test (`4/4` Texturen, `MIN Z = 0.0000`) automatisiert laufen lassen!
17. **Overnight-Batch-Regeln (Assets #07–#14)**:
    - **Wasserdichte Seile/Röhren**: Zwei angrenzende `add_watertight_tube`-Segmente niemals auf denselben End-Vertex legen (`remove_doubles` verschmilzt interne Endkappen zu Non-Manifold-Kanten!) — Endpunkte immer um `±0.08` im Pfosten versetzen (`Cozy_Bridge_Section`).
    - **Rechte-Hand-Regel bei Satteldächern**: Rotation um `+X` bei `+Y` mit `+angle` kippt das Dach nach oben (`V`-Form)! Für ein echtes `^`-A-Frame-Dach immer `-sy * slope_ang` nutzen (`Cozy_Water_Well`).
    - **Felsen-Boden-Snap**: Nach dem Abflachen einer Icosphere immer `min_z = min(v.co.z)` über den gesamten BMesh abziehen (`Cozy_Mossy_Boulder`).
    - **Stilisierter Wasserfall-Shader**: Keine hochfrequente `ShaderNodeTexWave` (ergibt Pyjama-Streifen!), sondern sanfter Z-Verlauf (`#B4F6FF` Gischt → `#2EBCE2` Tief-Türkis → `#4CD8F2` Aqua → `#A4F2FF` Lippe) mit schwachem breitem Schimmer (`Scale = 0.14`, Kontrast `0.22`).
