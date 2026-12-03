---
title: Official Roblox Studio Skill — rbx-luau-heap-profiling
type: official-roblox-skill
tags: [roblox-skill, official, 2026, mcp, memory, heap, profiling]
created: 2026-12-03
---

# Luau Heap Profiling (`HeapProfilerService`)

Use `HeapProfilerService` to programmatically capture and analyze Luau heap memory snapshots (scriptable equivalent of Developer Console's LuauHeap tool). Usable by plugins, command scripts, and AI agents via MCP.

```luau
local HeapProfilerService = game:GetService("HeapProfilerService")
local serverData = HeapProfilerService:ServerRequestDataAsync()
-- Or per-player client snapshot:
local clientData = HeapProfilerService:ClientRequestDataAsync(player)
```

## Debugging Memory Leaks
- **Always take 2 snapshots (before & after)** a repeatable action to isolate retained objects.
- **Never set `part.Parent = nil`** when removing an instance — call **`part:Destroy()`** so all `RBXScriptConnection`s and references break cleanly!
- **Tag allocations** with `debug.setmemorycategory("MySystem")` to isolate systems in heap breakdowns.
- **Combine with `SceneAnalysisService:GetUnparentedInstancesAsync()`** to catch orphaned instances still held by Lua references.

Zurück zu [[MOC_Official_Studio_Skills]] | [[00_Home]].
