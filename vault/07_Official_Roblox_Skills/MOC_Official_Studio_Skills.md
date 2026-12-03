---
title: MOC — Offizielle 2026 Roblox Studio Skills (Live aus Studio)
type: moc
tags: [moc, roblox-skills, official, 2026, mcp, ai-dev]
created: 2026-12-03
---

# MOC: Offizielle 2026 Roblox Studio AI-Skills

Direkt aus deiner laufenden **Roblox Studio 2026**-Instanz per MCP in unseren Obsidian Vault (und damit auch in **GitHub + Graphify Pro**!) übernommen — brandaktuelle offizielle Engine-APIs, Performance-Audits, Monetarisierungs-Checks & Map-Bau-Standards:

## 3D, Maps & UI
- [[rbx-import-asset]] — Offizielle 4-Phasen-Pipeline für Blender/FBX/GLB → Studio (Skala, Texturen, Orientierung, Placement)
- [[simulator-map-design]] — Simulator Spawn Hubs, Plazas, Shops, Sell Stations, Lighting & Layered Architecture
- [[rbx-device-simulator-lua]] — UI automatisiert über Mobile/Tablet/Desktop-Auflösungen testen

## Performance, Debugging & Qualität
- [[rbx-perf-profiling]] — MicroProfiler CPU/GPU-Bottlenecks & Frame-Spikes analysieren
- [[rbx-luau-heap-profiling]] — `HeapProfilerService` für automatische Memory-Leak-Erkennung
- [[rbx-scene-analysis]] — `SceneAnalysisService` (Rendering, Instanz-Counts, verwaiste Objekte)
- [[rbx-debug]] — Laufzeit-Breakpoints & Thread-Inspektion
- [[rbx-unit-test]] — Automatisierte Luau-Unit-Tests für `ModuleScript`s
- [[rbx-network-simulator]] — Latenz, Packet-Loss & 3G/4G-Lag testen

## Moderne Engine-Systeme & Live-Ops
- [[rbx-input-action-system]] — Neues Roblox Input Action System (Keyboard, Mouse, Gamepad, Touch)
- [[rbx-convert-to-streaming]] — `StreamingEnabled` sauber umsetzen ohne Streaming-Bugs
- [[rbx-configs-experimentation]] — `ConfigService` für Feature-Flags, A/B-Tests & Live-Ops ohne Neustart
- [[rbx-instrument-analytics]] — `AnalyticsService` für Economy-, Funnel- & Retention-Tracking
- [[rbx-process-receipt-misuse]] — Sicherheits-Audit für `MarketplaceService.ProcessReceipt` (keine verlorenen Robux-Käufe!)
- [[rbx-open-cloud-usage]] — Open Cloud APIs sicher per MCP nutzen

## Offizielle 2026 Roblox LLM Documentation Indexes & Anti-Halluzinations-Feeds
- [[Official_LLMS_Indexes/roblox_ai_best_practices_2026|Roblox 2026 AI Agent Best Practices]] (`create.roblox.com/docs/best-practices.json`)
- [[Official_LLMS_Indexes/roblox_deprecated_apis_2026|Roblox 2026 Deprecated API Inventory]] (`create.roblox.com/docs/reference/engine/deprecated.md`)
- [[Official_LLMS_Indexes/roblox_release_rollouts_2026|Roblox 2026 Studio Release & Rollout Statuses]] (`create.roblox.com/docs/releases.md`)
- [[Official_LLMS_Indexes/roblox_docs_llms|Roblox Creator Docs LLM Index]] (`create.roblox.com/docs/llms.txt`)
- [[Official_LLMS_Indexes/roblox_engine_api_llms|Roblox Engine API LLM Index]] (`create.roblox.com/docs/reference/engine/llms.txt`)
- [[Official_LLMS_Indexes/roblox_open_cloud_llms|Roblox Open Cloud LLM Index]] (`create.roblox.com/docs/cloud/llms.txt`)

---

## Lokale Mega-Wissensdatenbank (13,04 GB · 58 Quellen · 169.260 echte Dateien!)
- [[90_External_Knowledge_Base/MOC_External_Knowledge_Atlas|External Roblox, Luau & Blender Mega-Knowledge Atlas]] — Vollständige offizielle `Roblox/creator-docs` (10,36 GB), Live `Roblox-Client-Tracker` (963 MB / 77.895 Dateien), lokales Roblox Studio 2026 Live-Engine-Dump (`api_docs`, `LuaPackages`, `ComponentTypes.d.luau`), **Blender 5.3 Live `bpy` Python API** (2.574 `bpy.ops`, 4.119 `bpy.types`), **Offizielles Blender Reference Manual** (283,7 MB), `Roblox/avatar` (582,3 MB), `Roblox/FlashTex` (387,7 MB), `Roblox/cube` (141,4 MB), `Roblox/gear` (49.789 Dateien), `Roblox/resources`, `luau-lang/luau` + RFCs, `Game Programming Patterns` sowie über 30 produktive Luau/Roblox-Frameworks (100% offline in Obsidian durchsuchbar per `Ctrl+Shift+F`!)

Zurück zu [[00_Home]].
