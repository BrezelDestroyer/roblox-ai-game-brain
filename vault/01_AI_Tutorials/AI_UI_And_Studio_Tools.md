---
title: AI-UI & Studio-Ökosystem Tools (2026)
type: tutorial
tags: [ai, ui, figma, roblox-studio, tools, tiktok-dev-meta]
created: 2026-12-03
---

# AI-UI & Studio-Tools aus der `#robloxdev`-Szene (2026)

Aus unserem Live-TikTok-Scan (`#robloxdev`, [[Live_TikTok_Scan_2026-12-03]]) und der GitHub-Recherche haben sich vier spezialisierte Werkzeuge und Workflows als aktueller Standard für Solo-Devs und kleine AI-gestützte Teams herauskristallisiert:

Verwandte Notizen: [[MOC_AI_Workflows]], [[AI_And_MCP_Repos]], [[Live_TikTok_Scan_2026-12-03]]

---

## 1. Figma → Roblox UI Pipeline (`Framewisp` + AI-Code)
- **Tool**: **Framewisp** (`framewisp.com`) — spezialisiertes Figma-zu-Roblox-Konvertierungs-Plugin.
- **Warum das viral in `#robloxdev` ist**: UI-Design direkt in Roblox Studio zu klicken ist extrem langsam und sieht oft nach „Slop“ aus. In Figma lassen sich moderne, saubere HUDs, Shop-Karten und Luck-Anzeigen blitzschnell gestalten und dann automatisch als native Roblox-Instances (`Frame`, `UICorner`, `UIGradient`, `TextLabel`) importieren.
- **AI-Verbindung**: Danach bindet der AI-Agent die reaktive Logik mit **Vide** (`centau/vide`) oder **Fusion** (`Elttob/Fusion`) sauber an die UI-Struktur an.

---

## 2. Lemonade AI (`lemonade.gg`)
- **Was es ist**: Ein auf Roblox Studio spezialisierter AI-Coding-Assistant mit eigenem Studio-Plugin (auf TikTok mit 477K+ Views viral).
- **Stärke**: Extrem schnelles Prototyping einzelner Mechaniken (Timer, Spawner, Jump-Pads) direkt per Natural-Language-Prompt im Studio.
- **Einordnung für uns**: Gut als Inspiration/Schnell-Prototyper, aber unser **Rojo + Git + Studio MCP + Obsidian/Graphify**-Setup ist deutlich mächtiger, versionierbar, kostenlos/open-source-basiert und skaliert für ein echtes Produktionsspiel ohne Vendor-Lock-in.

---

## 3. Roblox Studio Built-in Assistant („Plan Mode“)
- **Best Practice**: Bei mehrstufigen Mechaniken den Assistant-Modus auf **Plan** (`/plan`) stellen, damit er erst eine bearbeitbare Markdown-Roadmap erstellt, bevor er Instanzen im DataModel anfasst.
- **Explizite Pfade**: Immer exakte Instanznamen und Parent-Pfade angeben (`Workspace.Lobby.SpawnPad`).

---

## 4. Spezialisierte Agent-Skills & Audits aus GitHub
- **`andrian-syh/roblox-optimum`**: Bietet fertige Roblox-Engineering-Standards, Subagent-Rollen (`luau-scripter`, `luau-reviewer`) und einen Zero-Dependency CLI/MCP-Checker, der automatisch auf Server-Authority-Lücken, Memory-Leaks und unsichere Lifecycle-Patterns prüft.
- **`andrian-syh/roblox-best-practices-skill`**: Verpackt moderne Roblox-Luau-Standards als wiederverwendbaren Agent-Skill.
- **40GB+ Obsidian Vault Trend (`@lihfolk` auf TikTok)**: Zeigt, wohin die Szene geht — Creator bauen sich riesige lokale Wissensdatenbanken (Docs, Patterns, eigene Module, Trend-Analysen) in **Obsidian**, damit AI-Coding-Agents sofort vollen Kontext haben, statt jedes Mal bei Null anzufangen. Genau das setzen wir hier noch smarter mit **Graphify** um!

Zurück zu [[MOC_AI_Workflows]] | [[00_Home]].
