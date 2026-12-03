---
title: Roblox Studio Import & Animation Guide — Baby_TRex_Gardener
type: guide
tags: [roblox-studio, fbx, animation, skinned-mesh, luau, duo-dino-sanctuary, mcp]
created: 2026-12-03
---

# Roblox Studio Import & Animation Guide (`Baby_TRex_Gardener`)

Komplette Schritt-für-Schritt-Anleitung, um unser geriggtes Blender-Modell und alle **5 Animationen** (`Idle`, `Walk`, `Watering`, `Happy_Jump`, `Sleep`) sauber in **Roblox Studio** zu importieren und per `--!strict` Luau abzuspielen.

Verwandte Notizen: [[QC_Log]], [[Art_Direction_And_Blender_QC]], [[Roblox_Studio_MCP_Guide]], [[Luau_Rules_For_AI_Agents]]

---

## Live Roblox Studio MCP Status (AKTIV!)
Der native **Roblox Studio MCP-Server** ist live mit Place `133461452170175` verbunden!
- Das neue **v6 Studio Master**-Modell (`Workspace.Baby_TRex_Gardener`) ist inklusive aller 10 gebackenen Texturen sauber aufgestellt (`Root=(9, 0, 0)`, `bottomY=0.000`).
- `ReplicatedStorage.DinoAnimator` und `Workspace.Baby_TRex_Gardener.DinoAnimationPlayer` werden direkt per MCP aktualisiert — du musst neue Animationen nur noch im Animation Editor importieren, **Publish to Roblox** klicken und uns die ID schicken!

### Live-Status der 5 Animationen (`Baby_TRex_Gardener`)

Alle **5 Animationen** sind jetzt als **saubere, native Roblox-`KeyframeSequence`s** (0,00° exakte Konjugation aus Blender 5.3, garantiert ohne `-90°`-Boden-Bug!) direkt in `ReplicatedStorage.DinoAnimClips` **und** `ServerStorage.RBX_ANIMSAVES.Baby_TRex_Gardener` installiert und im Live-Playtest verifiziert!

| Animation | Studio Test-Panel (sofort per F5) | Permanente Cloud-ID (für Online-Server) |
|---|---|---|
| `Idle` | ✅ Live verifiziert (`HeadY=1.73..1.76`, `LegY>=0.62`) | ✅ `rbxassetid://83549947039682` (sauber!) |
| `Walk` | ✅ Live verifiziert (`HeadY=1.72..1.82`, `LegY>=0.65`) | ⚠️ Neu publishen via **Load → `BabyTRex_Walk`** *(alte FBX-ID `130161025084419` hatte `-90°`-Bug)* |
| `Watering` | ✅ Live verifiziert (`HeadY=1.57..1.70`, `LegY>=0.62`) | ⚠️ Neu publishen via **Load → `BabyTRex_Watering`** *(alte FBX-ID `125725788022289` hatte `-90°`-Bug)* |
| `Happy_Jump` | ✅ Live verifiziert (`HeadY=1.50..2.29`, `LegY>=0.64`) | ⚠️ Neu publishen via **Load → `BabyTRex_Happy_Jump`** *(alte FBX-ID `88900313646601` hatte `-90°`-Bug)* |
| `Sleep` | ✅ Live verifiziert (`HeadY=1.54..1.56`, `LegY>=0.62`) | ⚠️ Neu publishen via **Load → `BabyTRex_Sleep`** *(alte FBX-ID `127057911011780` hatte `-90°`-Bug)* |

> [!TIP] So veröffentlichst du die 4 sauberen Clips in 30 Sekunden OHNE Boden-Bug:
> **NICHT** mehr `Import → From FBX Animation` nutzen! Stattdessen im **Animation Editor** auf `Baby_TRex_Gardener` klicken → oben links **`...` → Load** → **`BabyTRex_Walk`** (usw.) auswählen → **`...` → Publish to Roblox** → fertige saubere ID kopieren!

---

## Teil 1: Das geriggte 3D-Modell in Roblox Studio importieren

1. Öffne **Roblox Studio** und dein Projekt (z. B. Baseplate).
2. Gehe oben im Menü auf den Tab **Avatar** (oder **Home**) → klicke **Import 3D**.
3. Wähle unsere geriggte Datei aus:
   `c:\Users\Shadow\Downloads\RobloxGame\assets\blender\01_baby_trex_gardener\Baby_TRex_Gardener_Rigged.fbx`
   *(Alternative mit eingebetteten Texturen: `Baby_TRex_Gardener_Rigged.glb`)*
4. Prüfe im **3D Importer**-Vorschaufenster:
   - **Rig Type**: `Custom` (alle 13 Bones heißen sauber `Bone_Root`, `Bone_Pelvis`, `Bone_Torso`, `Bone_Head`, `Bone_Hat`, `Bone_WateringCan`, … — kein Namenskonflikt mit den MeshParts!)
   - **File Scale**: `Studs` (bzw. Standard `1:1` → der Baby-T-Rex ist exakt ~2,8 Studs hoch, perfekt neben einem 5,5-Stud-Spieler!)
   - **Import as Model**: ✅ AN | **Merge Meshes**: ❌ AUS (damit alle 10 sauber benannten Sub-Meshes & 3 Texturen getrennt bleiben!)
5. Klicke **Import** → Im **Explorer** unter `Workspace` erscheint dein Model **`Baby_TRex_Gardener`** inklusive aller 10 `MeshPart`s, `Bone`s und Texturen!
6. **Wichtig für Custom Pets (kein Humanoid!)**:
   - Prüfe im Explorer unter `Baby_TRex_Gardener`, ob bereits ein **`AnimationController`** existiert.
   - Falls nicht: Rechtsklick auf `Baby_TRex_Gardener` → **Insert Object** → **`AnimationController`**.
   - Rechtsklick auf `AnimationController` → **Insert Object** → **`Animator`** *(Pflicht! Ohne `Animator`-Child lassen sich keine Tracks abspielen!)*.
   - Setze bei allen `MeshPart`s im Model **`Anchored = false`** — nur das Root-Part (oder `PrimaryPart`, falls dein Dino im Test still stehen soll) auf `Anchored = true`!

---

## Teil 2: Alle 5 Animationen importieren & veröffentlichen

Unsere 5 einzelnen Animations-FBX-Dateien liegen bereit in:
`c:\Users\Shadow\Downloads\RobloxGame\assets\blender\01_baby_trex_gardener\animations\`

| Datei | Animation | Länge (24 FPS) | Looping in Studio | Empfohlene Priority |
|---|---|---|---|---|
| `anim_01_Idle.fbx` | `Idle` (Atmen + neugieriges Kopfnicken + Schwanzwedeln) | 2,5 s (60 Fr.) | ✅ **AN** | `Idle` |
| `anim_02_Walk.fbx` | `Walk` (Bouncy Baby-Dino-Watschelgang) | 1,0 s (24 Fr.) | ✅ **AN** | `Movement` |
| `anim_03_Watering.fbx` | `Watering` (Gießkanne kippen + aufgeregtes Wedeln) | 3,0 s (72 Fr.) | ✅ **AN** | `Action` |
| `anim_04_Happy_Jump.fbx` | `Happy_Jump` (Freudensprung + Hut-Bounce) | 2,0 s (48 Fr.) | ❌ **AUS** | `Action2` |
| `anim_05_Sleep.fbx` | `Sleep` (Gemütliches Nickerchen mit tiefem Atmen) | 3,0 s (72 Fr.) | ✅ **AN** | `Idle` |

### Schritt-für-Schritt im Animation Editor (jeweils 15 Sekunden pro Clip):
1. Gehe oben auf den Tab **Avatar** → klicke **Animation Editor**.
2. Klicke im 3D-Viewport auf deinen importierten **`Baby_TRex_Gardener`** (vergib beim ersten Mal z. B. den Namen `Idle`).
3. Klicke oben links im Animation-Editor-Fenster auf die drei Punkte **`...`** → **Import** → **From FBX Animation**.
4. Wähle z. B. `anim_01_Idle.fbx` aus → alle Keyframes laden sofort auf die 13 Bones!
5. Klicke auf das **Loop-Symbol** (🔁) gemäß Tabelle oben (AN bei `Idle`, `Walk`, `Watering`, `Sleep`; AUS bei `Happy_Jump`) und drücke **Play** (▶) zum Prüfen!
6. Klicke oben links auf **`...`** → **Publish to Roblox** → Titel vergeben (z. B. `BabyTRex_Idle`) → **Submit**.
7. **Kopiere die angezeigte Asset-ID** (z. B. `1234567890123`)!
8. Wiederhole Schritte 3–7 für `anim_02_Walk.fbx`, `anim_03_Watering.fbx`, `anim_04_Happy_Jump.fbx` und `anim_05_Sleep.fbx`.

---

## Teil 3: Animationen in Roblox Studio abspielen (Copy-Paste `--!strict` Luau)

Wir haben dir bereits fertigen, strikt typisierten Produktionscode im Repo abgelegt:
- Wiederverwendbares Modul: `game/src/shared/DinoAnimator.luau`
- Sofort-Testscript für Studio: `game/src/server/DinoAnimationDemo.server.luau`

### Schnelltest direkt in Roblox Studio (ohne Rojo):
1. Erstelle im Explorer ein **`ModuleScript`** in `ReplicatedStorage`, nenne es **`DinoAnimator`** und kopiere den Code aus `game/src/shared/DinoAnimator.luau` hinein.
2. Erstelle ein **`Script`** direkt in deinem `Workspace.Baby_TRex_Gardener`, kopiere den Code aus `game/src/server/DinoAnimationDemo.server.luau` hinein und trage oben deine 5 kopierten `rbxassetid://...` IDs ein.
3. Drücke **F5 (Play)** — dein Baby-T-Rex spielt jetzt live alle 5 Animationen mit sanftem Cross-Fade hintereinander ab!

---

## Teil 4: Anfänger-FAQ (Loop & mehrere Animationen auf 1 Charakter)

### Wo stelle ich „Loop AN / AUS“ ein?
1. **Im Animation Editor**: Direkt neben den Play-Tasten (`|◄ ► ►|`) gibt es das **Kreispfeil-Symbol (🔁 *Toggle Looping Animation*)**. Blau = Loop AN (`Idle`, `Walk`, `Watering`, `Sleep`), Grau = Loop AUS (`Happy_Jump`). Danach auf **`...` → Publish to Roblox** klicken.
2. **Zusätzlich im Luau-Code (falls du den Button vergisst)**: Unser `DinoAnimator.luau` setzt `track.Looped = true/false` automatisch beim Laden — der Code überschreibt also im Zweifel alles sauber!

### Wie packe ich mehrere Animationen auf EINEN Charakter?
Man „klebt“ nicht mehrere Animationen im Editor ans Modell, sondern jede Animation bekommt durch **Publish to Roblox** eine eigene **ID-Nummer (`rbxassetid://...`)** — wie Songs in einer Playlist:
1. Erste `.fbx` importieren (`... → Import → From FBX Animation`) → Loop setzen → `... → Publish to Roblox` → **ID notieren**.
2. Für die nächste Animation im selben Editor einfach **`... → Create New`** klicken (die vorherige ist ja bereits auf Roblox gespeichert!), nächste `.fbx` importieren → Loop setzen → **Publish to Roblox** → **ID notieren**.
3. Alle 5 IDs einfach in `DinoAnimationDemo.server.luau` eintragen — das Script lädt alle 5 Tracks auf denselben `Animator` und blendet mit `Play("Walk", 0.2)` weich zwischen ihnen um!

---

## Teil 5: Blender 5.3 Technical Learnings (für unseren Knowledge Graph)
- **Roblox Bone-Naming-Regel**: Knochen dürfen **niemals** denselben Namen wie ein `MeshPart` haben → wir nutzen konsequent `Bone_*` (`Bone_Root`, `Bone_Pelvis`, `Bone_WateringCan` …).
- **Max 4 Bone-Influences pro Vertex**: Unser Python-Laplacian-Weight-Smoother normalisiert jeden Vertex automatisch auf maximal 4 Bones (100% kompatibel mit Roblox GPU-Skinning).
- **Blender 5.3 Slotted Actions & Video-Export**: In Blender 5.x haben Actions `action.slots` statt `action.fcurves`, und für H.264-MP4-Rendering muss `scene.render.image_settings.media_type = 'VIDEO'` vor `file_format = 'FFMPEG'` gesetzt werden.
