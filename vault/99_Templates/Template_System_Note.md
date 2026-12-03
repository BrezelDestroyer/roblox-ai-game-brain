---
title: "{{title}}"
type: system-spec
tags: [system, luau, architecture]
created: "{{date}}"
status: draft
---

# System: {{title}}

## Zweck & Spiel-Loop-Rolle
- Was löst dieses System im Spiel?

## Client / Server Grenzen (Zero-Trust)
- **Server (`ServerScriptService`)**:
- **Client (`StarterPlayerScripts`)**:
- **Remotes / Blink-Schema**:

## Datenmodell & Persistenz
- Welche Felder liegen in `ProfileStore`?

## Edge Cases, Exploit-Checks & Cleanup
- Rate-Limit / Validierung (`NaN`, Distanz, Cooldown):
- Cleanup via `Trove`:

## Verknüpfte Notizen
- [[Architecture_Decisions]]
- [[Luau_Rules_For_AI_Agents]]
