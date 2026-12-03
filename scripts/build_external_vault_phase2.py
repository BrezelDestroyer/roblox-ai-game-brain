"""
DUO DINO SANCTUARY — Phase 2 Real-Data Obsidian Mega-Vault Harvester
Adds:
  - Additional official Roblox org repositories (Avatar 3D rigs, Blender plugin,
    Resources/Templates, Open-Source Levels, Gear, Cube 3D AI, FlashTex, LibMP,
    React-Luau, Jest-Roblox, Rodux, t, Focus-Navigation)
  - Top battle-tested Roblox production frameworks (ZonePlus, TopbarPlus, Reflex,
    Charm, Ripple, Promise, spr, Knit, Chickynoid, Lyra, ByteNet, StyLua, Darklua, Asphalt)
  - Official Blender Reference Manual (projects.blender.org/blender/blender-manual)
  - Game Programming Patterns book (munificent/game-programming-patterns)
  - Khronos Official glTF 2.0 PBR/Skinning/Rigging Sample Assets (only if needed / fits cleanly)
  - Full master MOC Atlas generator covering ALL folders in `90_External_Knowledge_Base/`
    (including Phase 1 repos, Blender 5.3 Live Python API, and Local Roblox Studio Live Engine!)

Maintains a strict C: drive safety floor of >= 10.0 GB free at all times.
"""

import os
import shutil
import stat
import subprocess
from datetime import datetime

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT_DIR = os.path.join(REPO_ROOT, "vault", "90_External_Knowledge_Base")
MIN_FREE_GB = 10.0

PHASE2_REPOS = [
    # (Category, FolderName, CloneURL, Label, Description)
    ("01_Official_Roblox_Docs", "Roblox_Avatar_Templates",
     "https://github.com/Roblox/avatar.git", "Roblox/avatar",
     "Official Roblox 3D avatar templates, reference rigs, cage meshes & character specs"),
    ("01_Official_Roblox_Docs", "Roblox_Blender_Plugin",
     "https://github.com/Roblox/roblox-blender-plugin.git", "Roblox/roblox-blender-plugin",
     "Official Roblox Open Cloud Blender Add-on for direct rigged 3D uploads"),
    ("01_Official_Roblox_Docs", "Roblox_Official_Resources",
     "https://github.com/Roblox/resources.git", "Roblox/resources",
     "Official Roblox reference experiences, Studio templates & reusable Luau packages"),
    ("01_Official_Roblox_Docs", "Roblox_Open_Source_Levels",
     "https://github.com/Roblox/Old-Open-Source-Levels.git", "Roblox/Old-Open-Source-Levels",
     "Official Roblox open-source playable levels"),
    ("01_Official_Roblox_Docs", "Roblox_Official_Gear",
     "https://github.com/Roblox/gear.git", "Roblox/gear",
     "Source representation of official Roblox gear scripts"),
    ("01_Official_Roblox_Docs", "Roblox_Cube_3D_AI",
     "https://github.com/Roblox/cube.git", "Roblox/cube",
     "Roblox Foundation Model for 3D Mesh Intelligence"),
    ("01_Official_Roblox_Docs", "Roblox_FlashTex_3D_Texturing",
     "https://github.com/Roblox/FlashTex.git", "Roblox/FlashTex",
     "Roblox Fast Relightable 3D Mesh Texturing research & pipeline"),
    ("01_Official_Roblox_Docs", "Roblox_LibMP_Performance",
     "https://github.com/Roblox/libmp.git", "Roblox/libmp",
     "Official Roblox performance data processing engine"),
    ("01_Official_Roblox_Docs", "Roblox_React_Luau",
     "https://github.com/Roblox/react-luau.git", "Roblox/react-luau",
     "Official Roblox React port for declarative Luau UI"),
    ("01_Official_Roblox_Docs", "Roblox_Jest_Luau",
     "https://github.com/Roblox/jest-roblox.git", "Roblox/jest-roblox",
     "Official Jest unit testing framework for Roblox Luau"),
    ("01_Official_Roblox_Docs", "Roblox_Rodux",
     "https://github.com/Roblox/rodux.git", "Roblox/rodux",
     "Official Redux-style state management for Luau"),
    ("01_Official_Roblox_Docs", "Roblox_t_Typechecker",
     "https://github.com/Roblox/t.git", "Roblox/t",
     "Official runtime type validation library for Luau"),
    ("01_Official_Roblox_Docs", "Roblox_Focus_Navigation",
     "https://github.com/Roblox/focus-navigation.git", "Roblox/focus-navigation",
     "Official Gamepad/Console UI focus navigation library"),

    ("03_Production_Frameworks", "ZonePlus",
     "https://github.com/1ForeverHD/ZonePlus.git", "1ForeverHD/ZonePlus",
     "High-performance spatial zone/biome/plot trigger library"),
    ("03_Production_Frameworks", "TopbarPlus",
     "https://github.com/1ForeverHD/TopbarPlus.git", "1ForeverHD/TopbarPlus",
     "Industry-standard Roblox topbar HUD icons & dropdowns"),
    ("03_Production_Frameworks", "Reflex_State",
     "https://github.com/littensy/reflex.git", "littensy/reflex",
     "Deterministic state container with client-server sync for Luau"),
    ("03_Production_Frameworks", "Charm_Atoms",
     "https://github.com/littensy/charm.git", "littensy/charm",
     "Atomic reactive state management for Luau"),
    ("03_Production_Frameworks", "Ripple_Springs",
     "https://github.com/littensy/ripple.git", "littensy/ripple",
     "Spring & tween motion library for Luau UI & 3D"),
    ("03_Production_Frameworks", "Roblox_Lua_Promise",
     "https://github.com/evaera/roblox-lua-promise.git", "evaera/roblox-lua-promise",
     "Production Promise/A+ async library for Roblox Luau"),
    ("03_Production_Frameworks", "Spr_Springs",
     "https://github.com/Fraktality/spr.git", "Fraktality/spr",
     "Critically-damped spring animation engine for Roblox instances"),
    ("03_Production_Frameworks", "Knit_Framework",
     "https://github.com/Sleitnick/Knit.git", "Sleitnick/Knit",
     "Classic lightweight service/controller architecture reference"),
    ("03_Production_Frameworks", "Chickynoid_ServerAuth",
     "https://github.com/EasyGG/Chickynoid.git", "EasyGG/Chickynoid",
     "Server-Authoritative character controller & rollback physics"),
    ("03_Production_Frameworks", "Lyra_DataStore",
     "https://github.com/paradoxum-games/lyra.git", "paradoxum-games/lyra",
     "Modern ACID transaction DataStore library for Roblox"),
    ("03_Production_Frameworks", "ByteNet_Networking",
     "https://github.com/ffrostfall/ByteNet.git", "ffrostfall/ByteNet",
     "Buffer-packed low-bandwidth Roblox networking library"),

    ("04_Toolchain_And_LSP", "StyLua_Formatter",
     "https://github.com/JohnnyMorganz/StyLua.git", "JohnnyMorganz/StyLua",
     "Opinionated Luau code formatter"),
    ("04_Toolchain_And_LSP", "Darklua_Transformer",
     "https://github.com/seaofvoices/darklua.git", "seaofvoices/darklua",
     "Luau AST transformer, bundler & minifier"),
    ("04_Toolchain_And_LSP", "Asphalt_AssetSync",
     "https://github.com/jackTabsCode/asphalt.git", "jackTabsCode/asphalt",
     "Automated Roblox Open Cloud asset uploader & Luau codegen"),

    ("08_Blender_And_GameDev_References", "Blender_Official_Manual",
     "https://projects.blender.org/blender/blender-manual.git", "blender/blender-manual",
     "Complete Official Blender Reference Manual (Modeling, Sculpting, Rigging, UV, Cycles/EEVEE Baking, Animation)"),
    ("08_Blender_And_GameDev_References", "Game_Programming_Patterns",
     "https://github.com/munificent/game-programming-patterns.git", "munificent/game-programming-patterns",
     "Complete 'Game Programming Patterns' book by Robert Nystrom (Object Pool, State, ECS, Spatial Partition, Game Loop)"),
]


def free_gb(path: str) -> float:
    return shutil.disk_usage(path).free / (1024 ** 3)


def force_remove_readonly(func, path, exc_info):
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except Exception:
        pass


def _win_long(path: str) -> str:
    ap = os.path.abspath(path)
    if os.name == "nt" and not ap.startswith("\\\\?\\"):
        return "\\\\?\\" + ap
    return ap


def dir_stats(root_dir: str):
    total_bytes = 0
    total_files = 0
    md_files = 0
    code_files = 0
    json_yaml_files = 0
    media_files = 0
    for dp, _, fns in os.walk(_win_long(root_dir)):
        for fn in fns:
            fp = os.path.join(dp, fn)
            try:
                total_bytes += os.path.getsize(fp)
            except OSError:
                continue
            total_files += 1
            ext = os.path.splitext(fn)[1].lower()
            if ext in (".md", ".mdx", ".txt", ".rst"):
                md_files += 1
            elif ext in (".lua", ".luau", ".rs", ".py", ".ts", ".js", ".cpp", ".h", ".c"):
                code_files += 1
            elif ext in (".json", ".yaml", ".yml", ".toml", ".xml"):
                json_yaml_files += 1
            elif ext in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".mp4", ".svg", ".fbx", ".glb", ".gltf", ".bin", ".hdr", ".exr", ".blend", ".rbxl", ".rbxm"):
                media_files += 1
    return total_bytes, total_files, md_files, code_files, json_yaml_files, media_files


def clone_phase2():
    print(f"[PHASE2 START] Free space on C: {free_gb(REPO_ROOT):.2f} GB (Safety floor: {MIN_FREE_GB:.1f} GB)", flush=True)
    for cat, folder, url, label, _desc in PHASE2_REPOS:
        cur_free = free_gb(REPO_ROOT)
        if cur_free < MIN_FREE_GB:
            print(f"[GUARD] Stopping clones: free space {cur_free:.2f} GB < {MIN_FREE_GB:.1f} GB", flush=True)
            break

        target = os.path.join(EXT_DIR, cat, folder)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        if os.path.exists(target) and any(os.scandir(target)):
            print(f"[SKIP] {cat}/{folder}", flush=True)
            continue

        print(f"[CLONE] {label} -> {cat}/{folder} ...", flush=True)
        cmd = ["git", "-c", "core.longpaths=true", "clone", "--depth", "1", "--single-branch", "--quiet", url, target]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            print(f"  [WARN] Failed {label}: {r.stderr.strip()[:180]}", flush=True)
            if os.path.exists(target):
                shutil.rmtree(target, onerror=force_remove_readonly)
            continue

        git_dir = os.path.join(target, ".git")
        if os.path.exists(git_dir):
            shutil.rmtree(git_dir, onerror=force_remove_readonly)

        b, nf, nmd, ncode, njy, nmed = dir_stats(target)
        print(f"  [OK] {folder:30s} | {b/(1024**2):6.1f} MB | {nf:5d} files ({nmd} docs, {ncode} code, {njy} data, {nmed} media/3D)", flush=True)


def rebuild_master_atlas():
    # Scan EVERY top-level category & sub-collection in EXT_DIR for exact, verified totals!
    rows = []
    for cat in sorted(os.listdir(EXT_DIR)):
        cat_path = os.path.join(EXT_DIR, cat)
        if not os.path.isdir(cat_path):
            continue
        # Special flat collections (06_Blender_5_3_Live_API, 07_Local_Roblox_Studio_Live_Engine)
        if cat in ("06_Blender_5_3_Live_API", "07_Local_Roblox_Studio_Live_Engine"):
            b, nf, nmd, ncode, njy, nmed = dir_stats(cat_path)
            rows.append((cat, cat, b / (1024 ** 2), nf, nmd, ncode, njy, nmed, True))
        else:
            for sub in sorted(os.listdir(cat_path)):
                sub_path = os.path.join(cat_path, sub)
                if not os.path.isdir(sub_path):
                    continue
                b, nf, nmd, ncode, njy, nmed = dir_stats(sub_path)
                rows.append((cat, sub, b / (1024 ** 2), nf, nmd, ncode, njy, nmed, False))

    tot_mb = sum(r[2] for r in rows)
    tot_gb = tot_mb / 1024.0
    tot_files = sum(r[3] for r in rows)
    tot_md = sum(r[4] for r in rows)
    tot_code = sum(r[5] for r in rows)
    tot_jy = sum(r[6] for r in rows)
    tot_med = sum(r[7] for r in rows)
    rem_gb = free_gb(REPO_ROOT)

    atlas_path = os.path.join(EXT_DIR, "MOC_External_Knowledge_Atlas.md")
    lines = [
        "---",
        "title: External Roblox, Luau & Blender Mega-Knowledge Atlas (100% Echte Daten)",
        "type: moc",
        "tags: [moc, knowledge-atlas, roblox-docs, luau, api-dump, blender-5-3, frameworks]",
        f"updated: {datetime.now().strftime('%Y-%m-%d')}",
        "---",
        "",
        "# External Roblox, Luau & Blender Mega-Knowledge Atlas (100% Echte Daten)",
        "",
        f"Deine lokale, **100% offline in Obsidian durchsuchbare** Wissensdatenbank (`Ctrl+Shift+F` durchsucht alle **{tot_files:,} echten Dateien** blitzschnell!).",
        "",
        f"- **Gesamtgröße (reine Daten ohne `.git`-Overhead)**: **{tot_gb:.2f} GB** (**{tot_mb:,.1f} MB**)",
        f"- **Wissensquellen gesamt**: **{len(rows)}** verifizierte offizielle Repositories, Live-Studio-Engine-Dumps & Blender-5.3-APIs",
        f"- **Echte Dateien gesamt**: **{tot_files:,}**",
        f"  - 📄 **{tot_md:,}** Markdown / RST / Docs-Dateien",
        f"  - 💻 **{tot_code:,}** Luau / Lua / Python / Rust / C++-Quellcodedateien",
        f"  - 🧩 **{tot_jy:,}** JSON / YAML / XML API-Definitionen & Schemas",
        f"  - 🎨 **{tot_med:,}** Offizielle Diagramme, Screenshots, 3D-Rigs, Texturen & Beispiel-Medien",
        f"- **Verbleibender freier Speicher auf `C:`**: **{rem_gb:.2f} GB**",
        "",
        "> [!TIP] Performance-Hinweis für Obsidian",
        "> `90_External_Knowledge_Base/` liegt bewusst in `.gitignore` (GitHub hat ein 2-GB-Limit und Graphify Pro indiziert unseren kuratierten Vault + Spielcode sauber & schnell). In Obsidian ist der Ordner in der **Graph View** ausgeblendet (`-path:90_External_Knowledge_Base`), aber in der **Volltextsuche (`Ctrl+Shift+F`)** zu 100% durchsuchbar!",
        "",
        "## Schnellzugriff auf die wichtigsten Live-Engines & Spezial-Packs",
        "- [[06_Blender_5_3_Live_API/MOC_Blender_5_3_API|Blender 5.3.0 Live Python API Reference (`bpy.ops`, `bpy.types`, `bmesh`, `mathutils`)]]",
        "- `07_Local_Roblox_Studio_Live_Engine/` — Direkt aus deiner installierten Roblox Studio 2026-Version (`api_docs/`, `LuaPackages/`, `ComponentTypes.d.luau`, `ReflectionMetadata.xml`)",
        "- [[09_Map_Building_Mega_Pack/MOC_Map_Building_Atlas|Mapbau & Environment Art Mega-Pack (+2 GB CC0 PBR-Texturen, 3D-Props, Sky-HDRIs & Map-Repos)]]",
        "",
        "## Vollständiges Verzeichnis aller Wissensquellen",
        "",
        "| Kategorie | Quelle | Größe (MB) | Dateien | Docs | Code | API/Data | Media/3D |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for cat, sub, mb, nf, nmd, ncode, njy, nmed, is_flat in rows:
        if is_flat:
            moc_cand = os.path.join(EXT_DIR, cat, "MOC_Blender_5_3_API.md")
            link = f"[[{cat}/MOC_Blender_5_3_API|{sub}]]" if os.path.exists(moc_cand) else f"`{sub}`"
        else:
            readme_abs = os.path.join(EXT_DIR, cat, sub, "README.md")
            link = f"[[{cat}/{sub}/README|{sub}]]" if os.path.exists(readme_abs) else f"`{sub}`"
        lines.append(f"| `{cat}` | {link} | {mb:,.1f} | {nf:,} | {nmd:,} | {ncode:,} | {njy:,} | {nmed:,} |")

    lines.extend(["", "Zurück zu [[00_Home]].", ""])
    with open(atlas_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print("\n" + "=" * 78, flush=True)
    print(f"MASTER MEGA-VAULT READY: {len(rows)} sources | {tot_gb:.2f} GB ({tot_mb:,.1f} MB) | {tot_files:,} real files!", flush=True)
    print(f"  Docs: {tot_md:,} | Code: {tot_code:,} | API/Data: {tot_jy:,} | Media/3D: {tot_med:,}", flush=True)
    print(f"  Free space remaining on C: {rem_gb:.2f} GB", flush=True)
    print(f"  Atlas written: {atlas_path}", flush=True)
    print("=" * 78, flush=True)


if __name__ == "__main__":
    import sys
    if "--atlas-only" in sys.argv:
        rebuild_master_atlas()
    elif "--clone-only" in sys.argv:
        clone_phase2()
    else:
        clone_phase2()
        rebuild_master_atlas()
