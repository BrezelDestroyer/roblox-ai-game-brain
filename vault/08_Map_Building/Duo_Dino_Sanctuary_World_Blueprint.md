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

## 4. Produktions-Reihenfolge für den Mapbau (Art-First!)
1. **Asset #01**: `Baby_TRex_Gardener` v6 Studio Master + 5 Animationen ✅ **FERTIG (10/10)**
2. **Asset #02**: `Stud_Farm_Plot` v3 (`6×6` Co-op-Bonus-Beet, 6.800 Tris) + **Asset #02B**: `Grow_Garden_Plot` v1 (**`18×12` begehbares *Grow a Garden*-Hauptfeld**, 7.376 Tris, 4× 2×-PNGs, FBX-verifiziert) ✅ **FERTIG**
3. **Asset #03**: `Prehistoric_Egg_Nest` v2 Studio Master (Neo-Stud-Sandstein-Nest + separates Dino-Ei + Brutlaterne, 7.076 Tris, 4× 2×-PNGs) ✅ **FERTIG (10/10)**
4. **Asset #04**: `Glowing_Amber_Berry_Plant` (3 Wachstumsstufen für `Stud_Farm_Plot`) oder `Duo_Wooden_Bridge` (Holzbrücke mit Stud-Planken & Laternen) — nächster Bau!
5. **Asset #05**: `Cozy_Seed_Stand` + `Weather_Totem_Shrine`
6. **Map-Assembly in Roblox Studio (per MCP + `ProceduralModel` + `MaterialVariant`)**: Plaza + Brücken + 3 Duo-Inseln + Amber-Fluss + Kliff-Perimeter + `WindShake`-Foliage + `Lighting`-Presets!

Zurück zu [[MOC_Map_Building]] | [[00_Home]].
