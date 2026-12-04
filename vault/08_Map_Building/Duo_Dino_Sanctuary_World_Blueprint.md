---
title: DUO DINO SANCTUARY — World Map & Biome Blueprint
type: design-doc
tags: [map-building, blueprint, duo-dino-sanctuary, level-design, biomes, lighting]
created: 2026-12-03
---

# DUO DINO SANCTUARY — World Map & Biome Blueprint

Konkreter Aufbau der zentralen Inselwelt für **DUO DINO SANCTUARY** (6 aktive Spieler = **3 Twin-Player Duo-Inseln** rund um die lebendige **Sanctuary Plaza** — skalierbar auf 6 Duo-Inseln / 12 Spieler).

Verwandte Notizen: [[MOC_Map_Building]], [[Roblox_Map_Building_Architecture_2026]], [[GDD_And_Colleague_Pitch]], [[Art_Direction_And_Blender_QC]]

---

## 1. World Layout (Top-Down Zonen-Flow)

```mermaid
flowchart TD
    Backdrop["Urzeit-Wasserfall & Amber-Kliff (Macro Landmark Norden)"] --> Hatchery["Prehistoric Egg Hatchery & Weather Totem Shrine"]
    Hatchery --> Plaza["Central Sanctuary Plaza (SpawnLocation & Kompass-Medaillon)"]
    Shop["Cozy Seed & Tool Stand (West)"] <--> Plaza
    Sell["Amber Harvest Sell & Trade Market (Ost)"] <--> Plaza
    Plaza --> Bridge1["Duo-Brücke Nord-West"]
    Plaza --> Bridge2["Duo-Brücke Süd-West"]
    Plaza --> Bridge3["Duo-Brücke Süd-Ost"]
    Bridge1 --> Duo1["Duo-Farm-Insel A (Spieler 1A + 1B via Holzbrücke)"]
    Bridge2 --> Duo2["Duo-Farm-Insel B (Spieler 2A + 2B via Holzbrücke)"]
    Bridge3 --> Duo3["Duo-Farm-Insel C (Spieler 3A + 3B via Holzbrücke)"]
```

---

## 2. Zonen-Spezifikation & Maße (in Roblox Studs)

| Zone | Grundfläche | Kern-Assets & Interaktionen | Sichtlinien-Ziel |
|---|---|---|---|
| **Central Sanctuary Plaza** | `Ø 68 Studs` | Kompass-Steinmedaillon um `SpawnLocation`, 4 Eck-Pflanzkübel mit Urzeit-Farnen, Laternen, Wegweiser, Demo-`Baby_TRex_Gardener` | Beim Spawn blickt Spieler direkt auf **Egg Hatchery + Weather Totem + Wasserfall** |
| **Cozy Seed & Tool Stand** | `24 × 18 Studs` | `Cozy_Seed_Stand` (Korall/Creme-Streifendach), Holzkisten, Saatgut-Regal, Gießkannen-Upgrade-Tisch | Links von der Plaza (`12 Studs` breiter Kopfsteinpfad) |
| **Sell & Trade Market** | `26 × 18 Studs` | Waage, Holzkarren voller Bernstein-Beeren, Verkaufs-NPC, Server-Leaderboard-Tafel (`OrderedDataStore`) | Rechts von der Plaza (klar getrennt vom Kauf-Shop) |
| **Egg Hatchery & Weather Totem** | `Ø 34 Studs` | Erhöhtes Stein-Podium (`+2.4 Studs`), `Prehistoric_Egg_Nest`-Auslage mit transparenten `%`-Chancen (`PolicyService`-konform!), zentrales `Weather_Totem_Shrine` | Nördliches Hero-Landmark — von jeder Duo-Farm aus sichtbar! |
| **Twin-Player Duo-Farm-Insel (×3–6)** | `2 × (48 × 48)` + `Duo_Wooden_Bridge` | Je Spieler **2–4 begehbare `Grow_Garden_Plot`s (`18×12` Studs, *Grow a Garden*-Stil!)** links & rechts vom Mittelpfad, eigenes `Prehistoric_Egg_Nest`, Wasserbrunnen + **1 gemeinsames `6×6` `Stud_Farm_Plot` Co-op-Bonus-Beet** in Brückenmitte | Kurzer Sprint (`~6 s`) von der Plaza; Partner sehen direkt die riesigen `Giant`-Pflanzen des anderen über den Fluss! |
| **Fluss & Kliff-Perimeter** | `~360 × 360 Studs` | Kristallklarer Amber-Fluss zwischen den Inseln, abgestufte Moos-Kliffs, Urzeit-Farne, Wasserfall-Partikel & sanfte Hintergrund-Berge (`SLIM` LOD!) | Kein sichtbares „Weltende“ — komplett umrahmtes Tal! |

---

## 3. Die 4 Wetter- & Mutations-Stimmungen (Lighting Presets)

| Event | `ClockTime` | `Atmosphere.Color` | Mutationen & Effekt | Passende CC0 HDRI-Referenz |
|---|---|---|---|---|
| **Sunny Meadow (Standard)** | `16.2` | `#FFEBD2` (Warm Cream) | Basis-Wachstum, goldene Schatten | `04_CC0_Sky_And_Weather_HDRIs/` (`clear` / `morning-afternoon`) |
| **Amber Dawn (2× Value)** | `6.4` | `#FFBE76` (Honig-Orange) | **Amber-Mutation** + warme Lichtstrahlen | `sunrise-sunset` HDRIs |
| **Meteor Twilight (4× Value)** | `19.6` | `#7A5AF8` (Urzeit-Violett) | **Meteor-Mutation** + Sternschnuppen-VFX am Himmel | `dusk` / `partly cloudy` HDRIs |
| **Aurora Night (6× Mythic)** | `22.5` | `#3CE6C8` (Nordlicht-Türkis) | **Crystal-Mutation** + leuchtendes `Weather_Totem_Shrine` | `night` HDRIs |

---

## 4. Produktions-Reihenfolge & Live-Status
1. **Asset #01**: `Baby_TRex_Gardener` v6 Studio Master + 5 Animationen ✅ **FERTIG (10/10)** — live auf der Plaza!
2. **Asset #02 / #02B**: `Stud_Farm_Plot` v3 (`6×6` Co-op-Bonus-Beet, auf allen 3 Duo-Brücken verbaut!) + `Grow_Garden_Plot` v1 (`18×12` begehbares *Grow a Garden*-Hauptfeld) ✅ **FERTIG**
3. **Asset #03**: `Prehistoric_Egg_Nest` v2 (3× auf der Egg Hatchery + 6× auf allen Duo-Inseln verbaut!) ✅ **FERTIG (10/10)**
4. **Sanctuary World Map v3 LIVE IN ROBLOX STUDIO (Place Version 22 gespeichert ✅)**:
   - Endloser Kristall-Ozean (`2048×2048`), Central Sanctuary Plaza (`Ø 76` mit Kompass-Medaillon, `SpawnLocation`, 4 Bänken, Wegweiser & `Baby_TRex_Gardener`), Nord Egg Hatchery + epischer `Weather_Totem_Shrine` + 2-stufiger Wasserfall-Canyon, West `Cozy_Seed_Shop` (Korall/Creme), Ost `Amber_Harvest_Market` (Türkis/Gold + `SellPad` + Bernstein-Karren), **3 überlappungsfreie Twin-Player Duo-Inseln** (`Radius 136`, `60°`-Abstand = `12× PlantableSoil` `18×12` Felder + `3×` echte `Stud_Farm_Plot`-Brückenbeete + `6×` echte `Prehistoric_Egg_Nest`s + Brunnen + Zäune), 360° gestufte Urzeit-Mesa-Berge & **Live 4-Wetter-System** (`SunnyMeadow`, `AmberDawn 2×`, `MeteorTwilight 4×`, `AuroraNight 6×`)!
   - **Visuelle Selbstverbesserung (v1 → v3)**: Lighting-Überbelichtung behoben (`Brightness 1.65`, `ExposureCompensation -0.22`, `Bloom.Threshold 2.15`, dynamische Laternen `0.45 → 2.55`), flache Rechteck-Berge durch 4-stufige Urzeit-Mesas ersetzt, Duo-Insel-Abstand exakt überlappungsfrei gerechnet (`28` Studs offener Fluss), Wasserfall-Canyon komplett freigelegt & Duo-Landing-Bögen ergänzt.
   - **Live-Playtest-Verifikation**: `0` Script-Fehler, `6.978` Gesamt-Instanzen, `12` `PlantableSoil`-Tags, `48` dynamische Laternen, alle 4 Wetter-Übergänge live über Server getestet!
5. **Nächste Ausbaustufen**: `Grow_Garden_Plot.fbx` importieren & gegen die 12 `18×12`-Pads tauschen + **Asset #04 (`Glowing_Amber_Berry_Plant`, 3 Wachstumsstufen)** + echtes Saatgut-Pflanzen & `ProfileStore`!

Zurück zu [[MOC_Map_Building]] | [[00_Home]].
