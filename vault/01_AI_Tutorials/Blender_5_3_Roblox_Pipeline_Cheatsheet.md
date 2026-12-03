---
title: Blender 5.3 → Roblox Studio Master Cheat Sheet (AI-for-AI Rules)
type: tutorial
tags: [blender-5-3, roblox-studio, fbx, rigging, baking, skinned-mesh, ai-rules]
created: 2026-12-03
---

# Blender 5.3 → Roblox Studio Master Cheat Sheet

Verifizierte, in Live-Playtests bewiesene Regeln für prozedurale 3D-Asset-Erstellung in **Blender 5.3.0** mit 1:1-Import in **Roblox Studio**.

Verwandte Notizen: [[QC_Log]], [[Art_Direction_And_Blender_QC]], [[Roblox_Rig_And_Animation_Import_Guide]], [[rbx-import-asset]], [[MOC_AI_Workflows]]

---

## 1. Blender 5.3 CLI & API-Besonderheiten (Verifiziert)
- **Executable**: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`
- **Echtes Python**: `C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe` (niemals WindowsApps-Stub `python.exe` nutzen!).
- **Slotted Actions (Blender 5.x)**: Actions nutzen `action.slots` statt direktem `action.fcurves`.
- **H.264 MP4 Video-Rendering**: Zuerst `scene.render.image_settings.media_type = 'VIDEO'` setzen, erst danach `file_format = 'FFMPEG'` (`ffmpeg.format = 'MPEG4'`, `ffmpeg.codec = 'H264'`).
- **ColorRamp-Falle**: Immer **zuerst** `elements[0]` und `elements[1]` setzen, danach erst `elements.new(...)` — sonst verschiebt sich der Default-Weißpunkt auf `elements[2]`.
- **Rendering Headless**: `CYCLES` (CPU + OpenImageDenoise + `AgX - Punchy`) und `BLENDER_EEVEE` laufen vollautomatisch mit `--background`.

## 2. Geometrie & Topologie für Roblox
- **0 Non-Manifold-Kanten, 0 Zero-Area-Faces** vor Export automatisiert prüfen!
- **Skala & Bodenkontakt**: 1 Blender-Meter = 1 Roblox-Stud; `MIN Z = 0.0000` exakt; Front zeigt in Blender auf `-Y` (`FBX_SCALE_UNITS`, `-Z Forward`, `Y Up`).
- **Organische Helden (Dinos/Pets)**: Überlappende Anatomie-Volumen → `Voxel Remesh` → `Smooth` → `QuadriFlow Remesh` → wasserdichte Loft-Rohre mit integrierten Endkappen (`0` Non-Manifold). Keine Lego-Studs auf organische Tiere!
- **Architektur & Farm-Props**: Bewusster **Cozy Neo-Stud Hybrid** — klassische Roblox-Studs gehören sauber auf Farm-Beete, Brücken, Zäune, Sockel und Holz-Strukturen.

## 3. Texturen & 2× Supersampling (Pflicht für 1:1 Roblox-Farben!)
- **JEDES MeshPart** (auch Props & Accessoires!) braucht eine **gebackene PNG-Albedo-Textur** (`CYCLES` `DIFFUSE`, `use_pass_direct=False`, `use_pass_indirect=False`). Untexturierte Multi-Materialien importieren im Roblox 3D Importer sonst als leeres Grau!
- **2× Supersampling**: Auf `2048×2048` (Hero-Body) bzw. `1024×1024` (Props) backen und mit Lanczos sauber auf `1024` / `512` runterskalieren.
- **Crisp Stylized Borders**: Für Comic-/Nintendo-/Pixar-Look enge Ramp-Übergänge (`softness <= 0.03`) nutzen, keine breiten verwaschenen Airbrush-Verläufe.

## 4. Rigging, Skinning & Animation-Export für Roblox
- **Knochen-Namen**: Niemals identisch zu `MeshPart`-Namen → konsequent `Bone_*`-Prefix (`Bone_Root`, `Bone_Pelvis`, `Bone_Torso`, `Bone_Head`, …).
- **Max 4 Bone-Weights pro Vertex**: Alle Vertex-Gewichte glätten, auf max. 4 Einflüsse begrenzen und auf Summe `1.0` normalisieren (Roblox GPU-Skinning-Limit).
- **Animations-Only FBXs & der `-90°` Studio-Import-Bug (WICHTIG!)**:
  - Beim Importieren von `.fbx`-Animationen über den Roblox Animation Editor auf einen Custom-Rig mit `InitialPoses` kann Studio die Rest-Rotationen (`Bone_Root = -90°`, `Bone_Leg = -156°`) **doppelt** in die `Pose.CFrame` einbacken → der Charakter liegt dann kopfüber im Boden!
  - **Bewährter Zero-Bug-Standard**: Animationen direkt über `scripts/export_roblox_keyframes.py` mit der mathematisch exakten Konjugation **`M_roblox = S_y @ pb.matrix_basis @ S_y`** (`S_y = diag(-1, +1, -1, +1)`, 0,00° Abweichung!) als native Roblox-`KeyframeSequence`s direkt nach `ServerStorage.RBX_ANIMSAVES.<Model>` & `ReplicatedStorage.DinoAnimClips` bauen!
  - Im Studio-Playtest lassen sich diese Clips sofort per **`AnimationClipProvider:RegisterAnimationClip(kfs)`** (auf Server **und** Client registrieren!) live testen — und für den permanenten Cloud-Upload öffnet man im Animation Editor einfach **`... → Load → <ClipName>` → `... → Publish to Roblox`** (kein FBX-Import nötig!).
  - *(Für reine FBX-Backups weiterhin `path_mode='AUTO', embed_textures=False` nutzen, um Windows-Defender `Errno 22` zu vermeiden.)*
- **Studio Live Setup (Non-Humanoid Pets)**:
  - `AnimationController` → Child `Animator`
  - `RootPart.Anchored = true`, alle geskinnten `MeshPart`s `Anchored = false`
  - Im `--!strict` Luau-Code `track.Looped` und `track.Priority` explizit setzen (überschreibt vergessene Editor-Toggles zuverlässig).

---

*Vollständige Live-Referenz aller 2.574 `bpy.ops` und 4.119 `bpy.types` deiner installierten Blender-5.3.0-Version*: [[90_External_Knowledge_Base/06_Blender_5_3_Live_API/MOC_Blender_5_3_API|Blender 5.3.0 Live Python API Reference]].
