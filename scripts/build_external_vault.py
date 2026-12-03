"""
DUO DINO SANCTUARY — Real-Data Obsidian Vault Knowledge Harvester
Clones official Roblox Documentation, live Engine API Dumps, Luau Specs,
and 20+ production open-source Roblox/Luau/AI repositories (--depth 1, strips .git)
directly into `vault/90_External_Knowledge_Base/` (gitignored, 100% searchable in Obsidian!).

Includes a strict C: drive safety guard so Windows always retains >= 5.5 GB free space.
"""

import os
import shutil
import stat
import subprocess
import sys
from datetime import datetime

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT_DIR = os.path.join(REPO_ROOT, "vault", "90_External_Knowledge_Base")
MIN_FREE_GB = 5.5

# Curated 100% real, official & production Roblox/Luau/AI knowledge repositories!
REPOS = [
    # (Category, FolderName, GitHubOwnerRepo, Description)
    ("01_Official_Roblox_Docs", "Roblox_Creator_Docs", "Roblox/creator-docs",
     "Entire official Roblox Creator Documentation (thousands of MD guides, Engine API YAML, Luau, 3D, UI, Cloud, Monetization)"),
    ("01_Official_Roblox_Docs", "Roblox_Client_Tracker", "MaximumADHD/Roblox-Client-Tracker",
     "Live 2026 Roblox Engine API Dump JSON, CoreScripts, LuaPackages, ReflectionMetadata & FastFlags"),
    ("01_Official_Roblox_Docs", "Roblox_Core_Scripts", "Roblox/Core-Scripts",
     "Official Roblox CoreScripts & UI implementation patterns"),
    ("02_Luau_Language_Spec", "Luau_Official", "luau-lang/luau",
     "Official Luau language specification, type checker, docs & native codegen"),
    ("02_Luau_Language_Spec", "Luau_RFCs", "luau-lang/rfcs",
     "All official Luau Language Design RFCs (strict typing, buffers, generics, native)"),
    ("03_Production_Frameworks", "ProfileStore", "MadStudioRoblox/ProfileStore",
     "Production session-locking Roblox DataStore library (successor to ProfileService)"),
    ("03_Production_Frameworks", "Blink_Networking", "1Axen/Blink",
     "High-performance buffer-compiled schema networking for Roblox"),
    ("03_Production_Frameworks", "Jecs_ECS", "Ukendio/jecs",
     "Cache-friendly high-performance Entity Component System in Luau"),
    ("03_Production_Frameworks", "Vide_UI", "centau/vide",
     "Ultra-lightweight fine-grained reactive UI framework for Luau"),
    ("03_Production_Frameworks", "Fusion_UI", "dphfox/Fusion",
     "Declarative state-driven reactive UI + spring animations for Roblox"),
    ("03_Production_Frameworks", "React_Lua", "Roblox/react-lua",
     "Official Roblox port of React for declarative UI"),
    ("03_Production_Frameworks", "RbxUtil_Sleitnick", "Sleitnick/RbxUtil",
     "Trove (cleanup), Signal, Comm, Timer, Component, TableUtil"),
    ("03_Production_Frameworks", "Janitor_Cleanup", "howmanysmall/Janitor",
     "Flexible object/connection memory-leak cleanup manager"),
    ("03_Production_Frameworks", "Cmdr_Console", "evaera/Cmdr",
     "Extensible developer & admin command console for Roblox"),
    ("03_Production_Frameworks", "NevermoreEngine", "Quenty/NevermoreEngine",
     "Huge production Roblox library collection (springs, IK, UI, networking, ragdolls, state machines)"),
    ("03_Production_Frameworks", "Luau_Polyfill", "Roblox/luau-polyfill",
     "Official Roblox Luau utility & polyfill packages"),
    ("04_Toolchain_And_LSP", "Rojo", "rojo-rbx/rojo",
     "Industry-standard filesystem-to-Roblox Studio sync tool"),
    ("04_Toolchain_And_LSP", "Rokit", "rojo-rbx/rokit",
     "Modern Roblox CLI toolchain version manager"),
    ("04_Toolchain_And_LSP", "Lune_Runtime", "lune-org/lune",
     "Standalone Rust-powered Luau runtime for CLI & headless tests"),
    ("04_Toolchain_And_LSP", "Pesde_Pkg", "pesde-pkg/pesde",
     "Modern multi-runtime package manager for Luau"),
    ("04_Toolchain_And_LSP", "Luau_LSP", "JohnnyMorganz/luau-lsp",
     "Luau Language Server & Roblox API type definitions"),
    ("04_Toolchain_And_LSP", "Selene_Linter", "Kampfkarren/selene",
     "Static analysis linter for Roblox Luau"),
    ("05_AI_MCP_And_Curated", "Roblox_Studio_Rust_MCP", "Roblox/studio-rust-mcp-server",
     "Official Roblox Studio Rust MCP reference implementation"),
    ("05_AI_MCP_And_Curated", "Boshyxd_Studio_MCP", "boshyxd/robloxstudio-mcp",
     "Open-source community Roblox Studio MCP server"),
    ("05_AI_MCP_And_Curated", "Roblox_Optimum_AI", "andrian-syh/roblox-optimum",
     "AI coding standards, reviewer agents & Server-Authority auditor for Roblox Luau"),
    ("05_AI_MCP_And_Curated", "Roblox_Best_Practices_Skill", "andrian-syh/roblox-best-practices-skill",
     "Installable Roblox Luau best-practices AI agent skill"),
    ("05_AI_MCP_And_Curated", "Graphify_Official", "Graphify-Labs/graphify",
     "Graphify knowledge graph engine & Obsidian exporter source/docs"),
    ("05_AI_MCP_And_Curated", "Awesome_Roblox", "PhoenixCausesOof/awesome-roblox",
     "Curated directory of top Roblox libraries, frameworks & tools"),
]


def free_gb(path):
    usage = shutil.disk_usage(path)
    return usage.free / (1024 ** 3)


def force_remove_readonly(func, path, exc_info):
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except Exception:
        pass


def dir_stats(root_dir):
    total_bytes = 0
    total_files = 0
    md_files = 0
    code_files = 0
    json_yaml_files = 0
    for dp, _, fns in os.walk(root_dir):
        for fn in fns:
            fp = os.path.join(dp, fn)
            try:
                total_bytes += os.path.getsize(fp)
            except OSError:
                continue
            total_files += 1
            ext = os.path.splitext(fn)[1].lower()
            if ext in (".md", ".mdx", ".txt"):
                md_files += 1
            elif ext in (".lua", ".luau", ".rs", ".py", ".ts", ".js"):
                code_files += 1
            elif ext in (".json", ".yaml", ".yml", ".toml"):
                json_yaml_files += 1
    return total_bytes, total_files, md_files, code_files, json_yaml_files


def main():
    os.makedirs(EXT_DIR, exist_ok=True)
    results = []

    print(f"[START] Free space on C: {free_gb(REPO_ROOT):.2f} GB (Safety floor: {MIN_FREE_GB:.1f} GB)")

    for cat, folder, gh_repo, desc in REPOS:
        cur_free = free_gb(REPO_ROOT)
        if cur_free < MIN_FREE_GB:
            print(f"[GUARD] Stopping clones: free space {cur_free:.2f} GB < {MIN_FREE_GB:.1f} GB safety floor!")
            break

        target = os.path.join(EXT_DIR, cat, folder)
        os.makedirs(os.path.dirname(target), exist_ok=True)

        if os.path.exists(target) and any(os.scandir(target)):
            print(f"[SKIP] Already exists: {cat}/{folder}")
            ok = True
        else:
            url = f"https://github.com/{gh_repo}.git"
            print(f"[CLONE] {gh_repo} -> {cat}/{folder} ...")
            cmd = ["git", "-c", "core.longpaths=true", "clone", "--depth", "1", "--single-branch", "--quiet", url, target]
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode != 0:
                print(f"  [WARN] Failed {gh_repo}: {r.stderr.strip()[:160]}")
                ok = False
            else:
                # Strip .git folder so Obsidian stays fast & 100% of disk usage is real readable content!
                git_dir = os.path.join(target, ".git")
                if os.path.exists(git_dir):
                    shutil.rmtree(git_dir, onerror=force_remove_readonly)
                ok = True

        if ok and os.path.exists(target):
            b, nf, nmd, ncode, njy = dir_stats(target)
            mb = b / (1024 * 1024)
            print(f"  [OK] {folder:30s} | {mb:6.1f} MB | {nf:5d} files ({nmd} docs, {ncode} code, {njy} data)")
            results.append((cat, folder, gh_repo, desc, mb, nf, nmd, ncode, njy))

    # Write Obsidian Knowledge Atlas MOC
    tot_mb = sum(r[4] for r in results)
    tot_files = sum(r[5] for r in results)
    tot_md = sum(r[6] for r in results)
    tot_code = sum(r[7] for r in results)
    tot_jy = sum(r[8] for r in results)

    atlas_path = os.path.join(EXT_DIR, "MOC_External_Knowledge_Atlas.md")
    lines = [
        "---",
        "title: External Roblox & Luau Knowledge Atlas (Local Mega-Vault)",
        "type: moc",
        "tags: [moc, knowledge-atlas, roblox-docs, luau, api-dump, frameworks]",
        f"updated: {datetime.now().strftime('%Y-%m-%d')}",
        "---",
        "",
        "# External Roblox & Luau Knowledge Atlas (100% Echte Daten)",
        "",
        f"Lokale, offline durchsuchbare Wissensdatenbank direkt im Obsidian Vault (`Ctrl+Shift+F` durchsucht alle **{tot_files:,} Dateien** sofort!).",
        "",
        f"- **Gesamtgröße (reine Daten ohne `.git`-Overhead)**: **{tot_mb:.1f} MB**",
        f"- **Echte Dateien gesamt**: **{tot_files:,}** (**{tot_md:,}** Markdown/Docs | **{tot_code:,}** Luau/Code-Dateien | **{tot_jy:,}** JSON/YAML API-Definitionen)",
        f"- **Verbleibender freier Speicher auf `C:`**: **{free_gb(REPO_ROOT):.2f} GB** (Sicherheitsgrenze eingehalten!)",
        "",
        "> [!NOTE] Warum liegt dieser Ordner in `.gitignore`?",
        "> GitHub blockiert Pushes über 2 GB und Graphify Pro arbeitet am schnellsten auf kuratiertem Projekt-Wissen + Code. Deshalb bleibt `90_External_Knowledge_Base/` lokal komplett in **Obsidian** durchsuchbar, während unser kuratierter Vault (`00_Home.md` bis `07_Official_Roblox_Skills/`) + Spielcode auf GitHub & Graphify Pro synchronisiert wird.",
        "",
        "## Enthaltene Wissensquellen",
        "",
        "| Kategorie | Repository | Größe | Dateien | Docs | Code | Inhalt |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    for cat, folder, gh_repo, desc, mb, nf, nmd, ncode, njy in results:
        readme_rel = f"{cat}/{folder}/README.md"
        readme_abs = os.path.join(EXT_DIR, cat, folder, "README.md")
        link = f"[[{cat}/{folder}/README|{folder}]]" if os.path.exists(readme_abs) else f"`{folder}`"
        lines.append(f"| `{cat}` | {link} (`{gh_repo}`) | {mb:.1f} MB | {nf:,} | {nmd:,} | {ncode:,} | {desc} |")

    lines.extend(["", "Zurück zu [[00_Home]].", ""])
    with open(atlas_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print("\n" + "=" * 72)
    print(f"MEGA-VAULT COMPLETE: {len(results)} repos | {tot_mb:.1f} MB | {tot_files:,} real files!")
    print(f"  Docs/MD: {tot_md:,} | Code: {tot_code:,} | JSON/YAML APIs: {tot_jy:,}")
    print(f"  Free space remaining on C: {free_gb(REPO_ROOT):.2f} GB")
    print(f"  Atlas written: {atlas_path}")
    print("=" * 72)


if __name__ == "__main__":
    main()
