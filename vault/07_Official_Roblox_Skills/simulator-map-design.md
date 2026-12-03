---
title: Official Roblox Studio Skill — simulator-map-design
type: official-roblox-skill
tags: [roblox-skill, official, 2026, mcp, simulator-map-design, map-design]
created: 2026-12-03
---

# Simulator Map & Spawn Hub Builder Skill

## Overview
Use this skill whenever building, redesigning, or polishing a Simulator-style Spawn Hub, Plaza, Shop Area, Sell Zone, Rebirth Shrine, or Mine Entrance in Roblox Studio.

## Core Design Principles
1. **Preserve Gameplay Contracts First:**
   - Never rename, delete, or break scripted interaction parts (`Workspace.Hub.SpawnLocation`, `Workspace.Hub.SellPad`, `Workspace.Hub.Shaft`, etc.).
   - Keep `SpawnLocation` unobstructed and `SellPad` touchable (`CanCollide = true`) at its expected world position.
2. **Layered Architectural Hierarchy (No Flat Floating Boxes):**
   - Every landmark (Spawn Plaza, Sell Station, Pickaxe Shop, Rebirth Shrine, Mine Entrance) must sit on a stepped foundation or curb (`0.25–0.8` studs above grass) so it never z-fights with ground planes.
   - Connect every landmark to the central Spawn Plaza with raised stone/cobblestone walkways bordered by stone curbstones, lanterns, and directional signposts.
3. **Rich Simulator Landmarks:**
   - **Spawn Plaza:** Multi-ring compass medallion around `SpawnLocation`, stone corner planters with stylized trees/flowers, warm wrought-iron & timber lanterns with `PointLight`s, benches, and directional signposts.
   - **Mine Entrance & Quarry Rim:** Heavy timber & stone portal archway with cross-bracing, hanging iron lanterns, ore carts on iron rails, crystal clusters, and a sturdy stone/timber parapet wall around the mine shaft perimeter.
   - **Sell Ores Refinery:** Stone & gold collector platform around `SellPad`, flanked by a brick/timber smelter furnace with glowing molten core, chimney, treasure chests, gold bullion stacks, and an overhead archway sign.
   - **Pickaxe Shop Emporium:** Timber-framed market pavilion with pitched striped awning roof, stone deck, blacksmith anvil & forge, weapon rack displaying tiered pickaxes, crates/barrels of gems, and warm lighting.
   - **Rebirth Sanctuary / Temple:** Stepped marble & gold circular temple dais, rune rings, ornate pillars with glowing crystal braziers, arched crown, and floating Starstone crystal core with orbiting shards.
4. **Canyon Backdrop & Lighting:**
   - Avoid uniform flat plastic boxes for perimeter walls; vary rock/slate shades, add rocky ledges, waterfalls/crystals, and pine silhouettes along cliff tops.
   - Use warm golden-hour simulator lighting (`Atmosphere`, soft `Bloom`, warm `PointLight`s on lanterns and crystals) and verify every angle with `screen_capture`.

Zurück zu [[MOC_Official_Studio_Skills]] | [[00_Home]].
