---
title: GitHub Repos — Toolchain, Build & Luau Runtime
type: reference
tags: [github, rojo, rokit, pesde, wally, lune, selene, stylua]
created: 2026-12-03
---

# Toolchain, Build & Runtime Repositories

Diese Repositories bilden das Fundament, damit wir professionell mit **Git**, **VS Code / Antigravity** und **AI-Coding-Agents** statt im isolierten Studio-Editor entwickeln können.

Verwandte Notizen: [[MOC_GitHub_Repos]], [[Luau_Rules_For_AI_Agents]], [[Roblox_Studio_MCP_Guide]]

---

## 1. Projekt-Sync & Toolchain-Management
- **Rojo** — `https://github.com/rojo-rbx/rojo`
  - *Zweck*: Der Goldstandard für Roblox-Entwicklung. Synchronisiert lokale Dateien (`src/server`, `src/client`, `src/shared`) live in Roblox Studio und baut `.rbxl` / `.rbxlx` Files via `rojo build`.
  - *Warum für AI unverzichtbar*: AI-Agents können lokal lesen, diffen, testen, committen und Graphify darüber laufen lassen.
- **Rokit** — `https://github.com/rojo-rbx/rokit`
  - *Zweck*: Moderner Toolchain-Manager (Nachfolger von Aftman/Foreman). Über `rokit.toml` werden exakte Versionen von Rojo, Lune, Selene und StyLua installiert.

## 2. Package-Manager
- **Pesde** — `https://github.com/pesde-pkg/pesde` (`https://pesde.dev`)
  - *Zweck*: Moderner Multi-Runtime-Package-Manager speziell für Luau (unterstützt Roblox, Lune und reines Luau sowie Wally-Kompatibilität).
- **Wally** — `https://github.com/UpliftGames/wally`
  - *Zweck*: Bewährter Roblox-Package-Manager (inspiriert von Rusts Cargo) mit großem Ökosystem (`wally.toml`).

## 3. Standalone-Runtime & Testing
- **Lune** — `https://github.com/lune-org/lune`
  - *Zweck*: Eigenständige, in Rust geschriebene Luau-Runtime für die Kommandozeile. Ideal für Build-Skripte, lokale Unit-Tests, Place-Manipulation und CI/CD-Pipelines auf GitHub Actions — komplett ohne Roblox Studio zu öffnen.

## 4. Code-Qualität, Linting & Typprüfung
- **Luau LSP** — `https://github.com/JohnnyMorganz/luau-lsp`
  - *Zweck*: Language Server für Luau mit vollständiger Roblox-API-Typprüfung und Autocomplete.
- **Selene** — `https://github.com/Kampfkarren/selene`
  - *Zweck*: Schneller Linter für Roblox Luau (findet ungenutzte Variablen, Shadowing, veraltete APIs).
- **StyLua** — `https://github.com/JohnnyMorganz/StyLua`
  - *Zweck*: Einheitlicher Code-Formatter für Luau (verhindert Format-Konflikte zwischen Mensch und AI).

Zurück zu [[MOC_GitHub_Repos]] | [[00_Home]].
