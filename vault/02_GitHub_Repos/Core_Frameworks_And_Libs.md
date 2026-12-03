---
title: GitHub Repos — Core Frameworks & Luau Libraries
type: reference
tags: [github, luau, profilestore, blink, jecs, vide, fusion, trove]
created: 2026-12-03
---

# Core Frameworks & Luau Libraries (GitHub)

Bewährte Produktions-Bibliotheken für Datenspeicherung, Networking, reaktive UI, Entity Component Systems und sauberes Speichermanagement.

Verwandte Notizen: [[MOC_GitHub_Repos]], [[Luau_Rules_For_AI_Agents]], [[MOC_Game_Ideas]]

---

## 1. Datenspeicherung (DataStores)
- **ProfileStore** — `https://github.com/MadStudioRoblox/ProfileStore`
  - *Nachfolger von ProfileService (loleris)*. Bietet automatisches Session-Locking (verhindert Datenverlust & Trading-Dupes), Auto-Save, Reconcile-Schemas und moderne Luau-Typisierung. **Standardwahl für unser Spiel.**

## 2. Networking (High-Performance Remotes)
- **Blink** — `https://github.com/1Axen/Blink`
  - *Zweck*: Schema-basierter Netzwerk-Compiler für Roblox. Generiert extrem kompakten, typisierten Luau-Buffer-Code für Client-Server-Kommunikation (minimale Bandbreite & Latenz — ideal für Action, Co-op-Physik und hohe Spielerzahlen).

## 3. Reaktive UI-Frameworks
- **Vide** — `https://github.com/centau/vide`
  - *Zweck*: Ultraleichtes, feingranulares reaktives UI-Framework für Luau (inspiriert von SolidJS). Sehr performant und modern.
- **Fusion** — `https://github.com/Elttob/Fusion` (auch `dphfox/Fusion`)
  - *Zweck*: Deklaratives, zustandsgetriebenes UI-Framework mit Tween/Spring-Animationen (ideal für saftige TikTok-taugliche UI-Animationen & RNG-Cutscenes).
- **Iris** — Immediate-Mode Debug-UI (wie *Dear ImGui*) für interne Entwickler-Menüs und Balance-Slider im Playtest.

## 4. Entity Component Systems (ECS)
- **Jecs** — `https://github.com/Ukendio/jecs`
  - *Zweck*: Schnelles, portables ECS für Luau. Perfekt, wenn wir viele gleichzeitig aktive Entitäten (Monster, Beute-Objekte, Dinos, Trümmer, Projektile) sauber und cache-freundlich verwalten wollen.

## 5. Lifecycle, Events & Admin-Konsole
- **RbxUtil (`Trove`, `Signal`, `Comm`, `Timer`)** — `https://github.com/Sleitnick/RbxUtil`
  - *Zweck*: Produktionsreife Hilfsmodule von Sleitnick. `Trove` verhindert Memory Leaks; `Signal` ersetzt schwergewichtige `BindableEvent`s.
- **Janitor** — `https://github.com/howmanysmall/Janitor`
  - *Zweck*: Flexible Alternative zu `Trove` für Objekt- und Connection-Cleanup.
- **Roblox Signals** — `https://github.com/Roblox/signals`
  - *Zweck*: Offizielles reaktives Signal-/State-Paket von Roblox.
- **Cmdr** — `https://github.com/evaera/Cmdr`
  - *Zweck*: Erweiterbare Entwickler- & Admin-Konsole im Spiel (extrem hilfreich für schnelles Testen von Items, Runden, Events und Live-Ops).

## 6. Kuratierte Sammlungen & Alternativen
- **Awesome Roblox** — `https://github.com/PhoenixCausesOof/awesome-roblox` & `https://github.com/sebattfg/awesome-roblox-1`
  - *Zweck*: Ständig aktualisierte Linksammlungen zu Frameworks, Plugins, Math-/Physik-Libs und Dev-Tools.
- **roblox-ts + Flamework** — Alternative für Entwickler, die TypeScript nach Luau kompilieren wollen (für reine AI-Luau-Workflows ist natives `--!strict` Luau + Rojo oft direkter und fehlerärmer).

Zurück zu [[MOC_GitHub_Repos]] | [[00_Home]].
