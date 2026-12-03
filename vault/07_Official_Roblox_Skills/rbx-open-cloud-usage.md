---
title: Official Roblox Studio Skill — rbx-open-cloud-usage
type: official-roblox-skill
tags: [roblox-skill, official, 2026, mcp, open-cloud]
created: 2026-12-03
---

# Open Cloud Usage (`open_cloud_invoke`)

Official Roblox MCP Open Cloud integration guide (2026):
- Use `open_cloud_invoke(method, endpoint, body, scopes, files)` under `https://apis.roblox.com`.
- Studio authenticates automatically via MCP Permissions — never hardcode API keys!
- **DataStores**: Do NOT use Open Cloud via MCP token; use `DataStoreService` through `execute_luau` (and `ProfileStore` in game code).
- **Memory Stores & MessagingService (`publishMessage`)**: Supported over Open Cloud.
- **Docs Discovery**: Fetch `https://create.roblox.com/docs/cloud/llms.txt` via `http_get` (only `.md` URLs).
- **Mandatory Consent**: Always confirm with the user before irreversible actions (creating Badges/GamePasses/DevProducts/Assets, spending Robux, wiping stores, publishing places, banning users).

Zurück zu [[MOC_Official_Studio_Skills]] | [[00_Home]].
