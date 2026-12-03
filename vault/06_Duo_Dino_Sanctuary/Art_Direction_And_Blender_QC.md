---
title: DUO DINO SANCTUARY — Art Direction & Blender 5.3 QC Pipeline
type: art-direction
tags: [blender, art-direction, stud-style, qc, 3d-models, roblox, duo-dino-sanctuary]
created: 2026-12-03
status: active
---

# Art Direction & Blender 5.3 Qualitätskontrolle (QC)

Verwandte Notizen: [[GDD_And_Colleague_Pitch]], [[00_Home]], [[Live_TikTok_Scan_2026-12-03]]

---

## 1. Style-Vergleich & Empfehlung

### Option A: Pure Classic Stud Style
- **Look**: Alles besteht aus harten, eckigen Blöcken mit klassischen Roblox-Stud-Noppen auf fast allen Oberseiten.
- **Vorteil**: Sofort als „Roblox“ erkennbar, sehr hohe TikTok-Scroll-Stop-Wirkung (*Grow a Garden*, *Throw a Seed*).
- **Nachteil**: Bei süßen **Baby-Dinos** wirken rein blockige Minecraft/Classic-Klötze oft steif und austauschbar — schwerer, echte „Aww, wie süß!“-Emotionen und Sammel-Liebe auszulösen.

### Option B: Soft Low-Poly Cozy (ohne Studs)
- **Look**: Abgerundete, organische Low-Poly-Formen wie *Adopt Me* / *Animal Crossing*.
- **Vorteil**: Extrem charmante Charaktere und gemütliche Stimmung.
- **Nachteil**: Verliert den nostalgischen, trendstarken 2026-Roblox-Stud-Charme, der auf TikTok gerade extrem gut klickt.

### Option C (Empfehlung!): **„Cozy Neo-Stud Hybrid“ (Stud-Welt × Chunky-Beveled Hero-Dinos)**
- **Welt, Architektur & Farm-Props = Knackiger Stud-Style**:
  - Insel-Basisplatten, Beet-Umrandungen, Holzbrücke zwischen den Duo-Inseln, Zäune, Holzkisten, Verkaufsstand, Egg-Nest-Sockel, Steinpfade → **echte, saubere 3D-Stud-Noppen & klares Raster** + warme, leicht abgeschrägte Kanten (1-Segment-Bevel für weiche Lichtkanten).
- **Baby-Dinos, Eier & Pflanzen = Chunky Stylized Low-Poly mit subtilen Stud-Akzenten**:
  - Klobige, super-lesbare, runde/abgeschrägte Silhouette (großer Kopf, kurze Ärmchen, ausdrucksstarke Augen + dezenter Stud-Knopf z. B. als Rückenzacken-Noppen, Halsband-Plakette oder auf der Gießkanne/Eierschale!).
- **Farbpalette**: Warme Pastell-Naturtöne (Salbeigrün, warmes Honigholz, Creme, Terrakotta) + knackige leuchtende Akzentfarben für seltene Mutationen (Bernstein-Gold, Meteor-Violett, Nordlicht-Türkis).
- **Warum diese Mischung gewinnt**: Verbindet 100% den viralen **Stud-Style** mit echter **#antislop-Qualität** und extrem hohem „Will-ich-sammeln“-Faktor!

---

## 2. Technische Blender 5.3 → Roblox Studio Standards
- **Skalierung**: `1 Blender-Meter = 1 Roblox Stud`. Vor Export immer `Apply All Transforms` (`Scale = 1, Rotation = 0`).
- **Pivot / Origin**: Exakt mittig auf dem Boden `(0, 0, 0)` (Front zeigt entlang `-Y` bzw. Export `-Z Forward, Y Up`).
- **Export-Formate**: Immer `.blend` (Quelle) + `.glb` (mit eingebetteten Farben/Materialien) + `.fbx` (`apply_unit_scale=True`, `path_mode='COPY'`, `embed_textures=True`, `add_leaf_bones=False`).
- **Dreiecks-Budget (Mobile-First!)**:
  - Kleine Props / Pflanzen / Eier: **300 – 1.500 Tris**
  - Hero Baby-Dinos: **1.200 – 4.500 Tris** (harte Roblox-Grenze: 20.000 Tris/MeshPart)
  - Große Gebäude / Duo-Brücke: **1.500 – 6.000 Tris**
- **Farb-Workflow**: Saubere Material-Slots / Palette-Farben (Low-Roughness-Studs vs. Matte-Pastel-Body), keine 4K-Texturen (max. 1024×1024).

---

## 3. Verbindliche 6-Punkte-Qualitätskontrolle (QC) pro Modell
Jedes einzelne Modell wird **nacheinander** gebaut und darf erst als **FERTIG** markiert werden, wenn alle 6 Prüfungen bestanden sind:

1. **Automatisierter Mesh-Audit (Python in Blender)**:
   - Dreiecksanzahl im Budget?
   - Keine losen Vertices / degenerierten Faces / Zero-Area-Polygone?
   - Normalen korrekt nach außen (`recalculate_outside`)?
   - Bounding-Box-Maße in Roblox Studs plausibel (Vergleich mit 5-Stud-Roblox-Dummy)?
   - Pivot exakt auf Boden-Mitte `(0, 0, 0)`?
2. **Multi-Angle QC-Render-Sheet (4 Ansichten via Blender Cycles/EEVEE)**:
   - Front 3/4 (Hero-Winkel), Rückseite 3/4, Profilseite (Silhouette), Top-Down / Stud-Check.
3. **Visuelle Selbstkontrolle (Bildprüfung mit eigenen Augen)**:
   - **Silhouette (min. 8.5/10)**: Ist das Objekt aus der Ferne sofort erkennbar?
   - **Proportionen & Charme (min. 8.5/10)**: Nichts schwebt, nichts clippt hässlich, Gesicht/Form wirkt sympathisch & gewollt?
   - **Stud-Style-Konsistenz (min. 8.5/10)**: Passen Kanten, Bevels, Noppen-Abstand (`1 Stud Grid`) und Farbpalette zusammen?
   - **Roblox-Readiness**: Saubere benannte Sub-Meshes (z. B. `Dino_Body`, `Dino_Head`, `Dino_Eyes`, `WateringCan`) für spätere Animation!
4. **Iterieren bei Mängeln**: Fällt auch nur ein Punkt unter 8.5/10 → Skript verbessern, neu rendern, erneut visuell prüfen!
5. **QC-Report im Vault speichern**: Render-Bilder + Messwerte + Score in `vault/06_Duo_Dino_Sanctuary/QC_Log.md` festhalten.
6. **Git Commit + Push**: `.blend`, `.glb`, `.fbx`, Generator-Skript & QC-Renders sauber ins GitHub-Repo pushen (Graphify synct mit!).

---

## 4. Asset-Roadmap (streng eins nach dem anderen!)
1. **Asset #01**: `Baby_TRex_Gardener` (Hero-Maskottchen: rundlicher Baby-T-Rex mit kleiner Stud-Gießkanne!)
2. **Asset #02**: `Prehistoric_Egg_Nest` (Stud-Holz/Stein-Nest mit gesprenkeltem Urzeit-Ei + optionaler Riss-Variante)
3. **Asset #03**: `Stud_Farm_Plot` (Erhöhtes 6×6-Stud-Holzbeet mit Erde, Ecken und sichtbaren Noppen)
4. **Asset #04**: `Glowing_Amber_Berry_Plant` (3 Wachstumsstufen: Spross → Busch → leuchtende Urzeit-Frucht)
5. **Asset #05**: `Duo_Wooden_Bridge` (Die ikonische Holzbrücke, die zwei Spieler-Inseln verbindet — mit Stud-Planken & Laternen!)
6. **Asset #06**: `Baby_Crystal_Triceratops` (Zweiter Sammel-Dino mit Kristall-Hörnern & Stud-Nackenkragen)
7. **Asset #07**: `Cozy_Seed_Stand` (Kleiner Marktstand mit gestreiftem Dach für Samen-Shop & Verkaufs-NPC)
8. **Asset #08**: `Weather_Totem_Shrine` (Wetter-Totem für Meteor-/Bernstein-/Nordlicht-Server-Events)
