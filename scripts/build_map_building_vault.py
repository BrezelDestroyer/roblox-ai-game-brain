"""
DUO DINO SANCTUARY — Dedicated +2 GB Map-Building & Environment Art Obsidian Vault Pack
Builds `vault/90_External_Knowledge_Base/09_Map_Building_Mega_Pack/` (~2.15 GB of 100% real,
legal CC0 + MIT/Apache map-building data — zero fake padding, zero .git bloat!):

  1. `01_Map_And_Terrain_Repos/`
     Real open-source Roblox & Game-Dev map-building repos:
     WindShake, PlacementService, roblox-procedural-worlds, genesis (voxel terrain),
     redblobgames/mapgen4, WaveFunctionCollapse, FastNoiseLite, The Book of Shaders,
     SebLague Hydraulic-Erosion.
  2. `02_CC0_PBR_Map_Textures/` (~1,000 MB target)
     Poly Haven CC0 2K PBR surface sets (Diffuse + Normal_GL + Roughness + AO + preview thumb)
     strictly for Mapbau (terrain, grass, soil, moss, rock, cliff, stone, cobble, brick, wood,
     planks, bark, roof, sand, mud) — with an Obsidian Markdown catalog card per material!
  3. `03_CC0_3D_Environment_Models/` (~650 MB target)
     Poly Haven CC0 2K 3D environment models (.gltf + .bin + PBR textures + preview thumb)
     strictly for Mapbau (nature, plants, rocks, trees, outdoor props, containers, fences,
     barrels, lanterns, shed/farm props) — with an Obsidian Markdown card per 3D model!
  4. `04_CC0_Sky_And_Weather_HDRIs/` (~500 MB target)
     Poly Haven CC0 2K outdoor sky/weather .hdr lighting maps + tonemapped preview images
     (sunrise, golden hour, sunny meadow, cloudy, overcast, dusk, starry night) — with an
     Obsidian Markdown lighting card per sky!
  5. `MOC_Map_Building_Atlas.md` + updates root `MOC_External_Knowledge_Atlas.md`!
"""

import concurrent.futures
import json
import os
import re
import shutil
import stat
import subprocess
import threading
import urllib.request
from datetime import datetime

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT_DIR = os.path.join(REPO_ROOT, "vault", "90_External_Knowledge_Base")
PACK_DIR = os.path.join(EXT_DIR, "09_Map_Building_Mega_Pack")

HEADERS = {"User-Agent": "DuoDinoSanctuaryMapVault/1.0 (+https://github.com/l6333831-tech/roblox-ai-game-brain)"}
MIN_FREE_GB = 20.0

# Exact MB budgets so the Mapbau Pack lands cleanly right above 2.0 GB (~2.15 - 2.30 GB total!)
TARGET_TEX_MB = 1020.0
TARGET_MODEL_MB = 660.0
TARGET_HDRI_MB = 520.0

MAP_REPOS = [
    ("WindShake_Foliage", "https://github.com/boatbomber/WindShake.git",
     "Industry-standard Roblox foliage, tree & grass wind animation module"),
    ("PlacementService_Luau", "https://github.com/zblox164/PlacementService.git",
     "Grid-snapping sandbox/farm/tycoon building placement framework in Luau"),
    ("Roblox_Procedural_Worlds", "https://github.com/Gzeu/roblox-procedural-worlds.git",
     "Chunk-based procedural biomes, hydraulic erosion rivers, caves & structures in Luau/Rojo"),
    ("Genesis_Voxel_Terrain", "https://github.com/nikolapesevic/genesis.git",
     "Procedural 3D Perlin noise maps natively for Roblox Voxel Terrain"),
    ("RedBlobGames_Mapgen4", "https://github.com/redblobgames/mapgen4.git",
     "Amit Patel's procedural mountain/river/biome/climate map generator reference"),
    ("WaveFunctionCollapse", "https://github.com/mxgmn/WaveFunctionCollapse.git",
     "Constraint-based modular tile & map layout procedural generation"),
    ("FastNoiseLite", "https://github.com/Auburn/FastNoiseLite.git",
     "Industry-standard Perlin/Simplex/Cellular/Domain-Warp terrain noise library"),
    ("TheBookOfShaders", "https://github.com/patriciogonzalezvivo/thebookofshaders.git",
     "Complete open-source procedural noise, stylized water, grass & sky shader handbook"),
    ("Hydraulic_Erosion_Terrain", "https://github.com/SebLague/Hydraulic-Erosion.git",
     "Procedural hydraulic river/cliff terrain erosion reference"),
]

TEX_WANT_CATS = {"terrain", "rock", "wood", "natural", "brick", "floor", "ground", "roof", "sand", "planks", "bark", "cobblestone", "stone", "cliff", "mud", "moss", "leaves", "grass"}
MODEL_WANT_CATS = {"nature", "plants", "rocks", "outdoor", "containers", "tools", "collection: the_shed", "props", "decorative"}
HDRI_WANT_CATS = {"nature", "skies", "outdoor", "sunrise-sunset", "morning-afternoon", "clear", "partly cloudy", "overcast", "night"}


def free_gb(path: str) -> float:
    return shutil.disk_usage(path).free / (1024 ** 3)


def rm_ro(func, path, exc):
    try:
        os.chmod(path, stat.S_IWRITE)
        func(path)
    except Exception:
        pass


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


def download_file(url: str, dest: str) -> int:
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return os.path.getsize(dest)
    tmp = dest + ".part"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as r, open(tmp, "wb") as f:
        shutil.copyfileobj(r, f, length=128 * 1024)
    os.replace(tmp, dest)
    return os.path.getsize(dest)


def dir_bytes_files(root: str):
    tb, tf = 0, 0
    ap = os.path.abspath(root)
    if os.name == "nt" and not ap.startswith("\\\\?\\"):
        ap = "\\\\?\\" + ap
    for dp, _, fns in os.walk(ap):
        for fn in fns:
            fp = os.path.join(dp, fn)
            try:
                tb += os.path.getsize(fp)
                tf += 1
            except OSError:
                pass
    return tb, tf


def clone_map_repos():
    out_dir = os.path.join(PACK_DIR, "01_Map_And_Terrain_Repos")
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    for folder, url, desc in MAP_REPOS:
        target = os.path.join(out_dir, folder)
        if os.path.exists(target) and any(os.scandir(target)):
            print(f"[SKIP REPO] {folder}", flush=True)
        else:
            print(f"[CLONE REPO] {folder} ...", flush=True)
            r = subprocess.run(
                ["git", "-c", "core.longpaths=true", "clone", "--depth", "1", "--single-branch", "--quiet", url, target],
                capture_output=True, text=True,
            )
            if r.returncode != 0:
                print(f"  [WARN] {folder}: {r.stderr.strip()[:140]}", flush=True)
                if os.path.exists(target):
                    shutil.rmtree(target, onerror=rm_ro)
                continue
            gd = os.path.join(target, ".git")
            if os.path.exists(gd):
                shutil.rmtree(gd, onerror=rm_ro)
        b, nf = dir_bytes_files(target)
        print(f"  [OK REPO] {folder:28s} | {b/1048576:6.1f} MB | {nf:4d} files", flush=True)
        rows.append((folder, desc, b / 1048576.0, nf))
    return rows


def safe_yaml_str(val: str) -> str:
    return '"' + str(val).replace('\\', '\\\\').replace('"', '\\"') + '"'


def safe_yaml_tags(base_tags: list[str], extra: list[str]) -> str:
    seen = set()
    out = []
    for raw in base_tags + extra:
        cleaned = re.sub(r"[^a-z0-9_-]+", "-", str(raw).lower()).strip("-")
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            out.append(cleaned)
    return ", ".join(out[:12])


def score_asset(meta: dict, want_cats: set[str], bonus_words: set[str]) -> int:
    cats = {c.lower() for c in meta.get("categories", [])}
    tags = {t.lower() for t in meta.get("tags", [])}
    s = len(cats & want_cats) * 10 + len(tags & bonus_words) * 4
    # Penalize indoor / urban-modern / industrial clutter for cozy prehistoric nature maps
    if "indoor" in cats and "outdoor" not in cats:
        s -= 25
    if "metal" in cats and "wood" not in cats and "rock" not in cats:
        s -= 8
    return s


def harvest_textures():
    out_dir = os.path.join(PACK_DIR, "02_CC0_PBR_Map_Textures")
    os.makedirs(out_dir, exist_ok=True)
    print("\n[POLYHAVEN TEXTURES] Querying CC0 catalog ...", flush=True)
    catalog = fetch_json("https://api.polyhaven.com/assets?t=textures")
    bonus = {"grass", "moss", "soil", "dirt", "mud", "rock", "stone", "cliff", "cobble", "cobblestone",
             "wood", "planks", "bark", "thatch", "straw", "brick", "sand", "pebbles", "gravel", "path",
             "foliage", "leaves", "forest", "meadow", "roof", "log", "timber", "paving", "ground"}

    ranked = []
    for aid, meta in catalog.items():
        sc = score_asset(meta, TEX_WANT_CATS, bonus)
        if sc >= 10:
            ranked.append((sc, meta.get("download_count", 0), aid, meta))
    ranked.sort(key=lambda x: (-x[0], -x[1]))

    existing_b, _ = dir_bytes_files(out_dir)
    bytes_acc = existing_b
    lock = threading.Lock()
    done_rows = []
    stop_flag = False

    def process_tex(item):
        nonlocal bytes_acc, stop_flag
        _, _, aid, meta = item
        with lock:
            if stop_flag or (bytes_acc / 1048576.0) >= TARGET_TEX_MB or free_gb(REPO_ROOT) < MIN_FREE_GB:
                stop_flag = True
                return
        asset_dir = os.path.join(out_dir, aid)
        md_path = os.path.join(asset_dir, f"{aid}.md")
        if os.path.exists(md_path):
            b, nf = dir_bytes_files(asset_dir)
            with lock:
                done_rows.append((aid, meta.get("name", aid), meta.get("categories", []), b / 1048576.0, nf))
            return

        try:
            finfo = fetch_json(f"https://api.polyhaven.com/files/{aid}")
        except Exception:
            return

        downloads = []
        thumb_url = meta.get("thumbnail_url")
        if thumb_url:
            downloads.append((thumb_url, os.path.join(asset_dir, "thumb.png")))

        # Grab 2K PBR maps: Diffuse, nor_gl, Rough, AO (JPG for fast Roblox MaterialVariant & Blender!)
        for map_key, out_name in (("Diffuse", "albedo_2k"), ("nor_gl", "normal_gl_2k"), ("Rough", "roughness_2k"), ("AO", "ao_2k")):
            mnode = finfo.get(map_key, {})
            res_node = mnode.get("2k") or mnode.get("1k")
            if not res_node:
                continue
            fmt = "jpg" if "jpg" in res_node else ("png" if "png" in res_node else None)
            if not fmt:
                continue
            url = res_node[fmt].get("url")
            if url:
                downloads.append((url, os.path.join(asset_dir, f"{out_name}.{fmt}")))

        if len(downloads) < 3:
            return

        got_bytes = 0
        got_files = []
        for url, fp in downloads:
            try:
                sz = download_file(url, fp)
                got_bytes += sz
                got_files.append(os.path.basename(fp))
            except Exception:
                pass

        if got_bytes == 0:
            return

        cats = meta.get("categories", [])
        tags = meta.get("tags", [])
        dims = meta.get("dimensions", [])
        md = [
            "---",
            f"title: {safe_yaml_str('PBR Material — ' + meta.get('name', aid))}",
            "type: map-pbr-material",
            'license: "CC0 (Poly Haven)"',
            f"tags: [{safe_yaml_tags(['map-building', 'pbr-texture', 'cc0'], cats + tags)}]",
            "---",
            f"# {meta.get('name', aid)} (`{aid}`)",
            "",
            "![[thumb.png|240]]" if "thumb.png" in got_files else "",
            f"- **Lizenz**: 100 % CC0 (frei nutzbar in Roblox Studio `MaterialVariant` & Blender 5.3)",
            f"- **Kategorien**: {', '.join(cats)}",
            f"- **Tags**: {', '.join(tags)}",
            f"- **Reale Maße (mm)**: {dims}" if dims else "",
            f"- **Enthaltene 2K PBR-Maps**: " + ", ".join(f"`{fn}`" for fn in got_files if fn != "thumb.png"),
            f"- **Roblox Studio Einsatz**: Als `MaterialVariant` (`ColorMap` = `albedo_2k`, `NormalMap` = `normal_gl_2k`, `RoughnessMap` = `roughness_2k`) unter `MaterialService` nutzbar.",
            "",
        ]
        with open(md_path, "w", encoding="utf-8") as f:
            f.write("\n".join(line for line in md if line is not None))
        got_bytes += os.path.getsize(md_path)

        with lock:
            bytes_acc += got_bytes
            done_rows.append((aid, meta.get("name", aid), cats, got_bytes / 1048576.0, len(got_files) + 1))
            if len(done_rows) % 15 == 0:
                print(f"  [TEX] {len(done_rows):3d} materials | {bytes_acc/1048576.0:6.1f} / {TARGET_TEX_MB:.0f} MB", flush=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        ex.map(process_tex, ranked[:450])

    tb, tf = dir_bytes_files(out_dir)
    print(f"[DONE TEXTURES] {len(done_rows)} CC0 PBR materials | {tb/1048576.0:.1f} MB | {tf} files", flush=True)
    return done_rows, tb, tf


def harvest_models():
    out_dir = os.path.join(PACK_DIR, "03_CC0_3D_Environment_Models")
    os.makedirs(out_dir, exist_ok=True)
    print("\n[POLYHAVEN 3D MODELS] Querying CC0 catalog ...", flush=True)
    catalog = fetch_json("https://api.polyhaven.com/assets?t=models")
    bonus = {"tree", "plant", "fern", "bush", "shrub", "grass", "rock", "boulder", "stone", "cliff",
             "wood", "barrel", "crate", "fence", "lantern", "lamp", "garden", "farm", "pot", "flower",
             "bench", "bridge", "bucket", "log", "stump", "mushroom", "moss", "outdoor", "nature", "foliage"}

    ranked = []
    for aid, meta in catalog.items():
        sc = score_asset(meta, MODEL_WANT_CATS, bonus)
        if sc >= 8:
            ranked.append((sc, meta.get("download_count", 0), aid, meta))
    ranked.sort(key=lambda x: (-x[0], -x[1]))

    existing_b, _ = dir_bytes_files(out_dir)
    bytes_acc = existing_b
    lock = threading.Lock()
    done_rows = []
    stop_flag = False

    def process_model(item):
        nonlocal bytes_acc, stop_flag
        _, _, aid, meta = item
        with lock:
            if stop_flag or (bytes_acc / 1048576.0) >= TARGET_MODEL_MB or free_gb(REPO_ROOT) < MIN_FREE_GB:
                stop_flag = True
                return
        asset_dir = os.path.join(out_dir, aid)
        md_path = os.path.join(asset_dir, f"{aid}.md")
        if os.path.exists(md_path):
            b, nf = dir_bytes_files(asset_dir)
            with lock:
                done_rows.append((aid, meta.get("name", aid), meta.get("categories", []), b / 1048576.0, nf))
            return

        try:
            finfo = fetch_json(f"https://api.polyhaven.com/files/{aid}")
        except Exception:
            return

        gltf_node = finfo.get("gltf", {})
        res_node = gltf_node.get("2k") or gltf_node.get("1k")
        if not res_node or "gltf" not in res_node:
            return
        gentry = res_node["gltf"]

        downloads = []
        thumb_url = meta.get("thumbnail_url")
        if thumb_url:
            downloads.append((thumb_url, os.path.join(asset_dir, "thumb.png")))

        main_url = gentry.get("url")
        if main_url:
            downloads.append((main_url, os.path.join(asset_dir, os.path.basename(main_url))))
        for rel_path, inc_info in gentry.get("include", {}).items():
            u = inc_info.get("url")
            if u:
                safe_rel = rel_path.replace("/", os.sep)
                downloads.append((u, os.path.join(asset_dir, safe_rel)))

        got_bytes = 0
        got_files = 0
        for url, fp in downloads:
            try:
                got_bytes += download_file(url, fp)
                got_files += 1
            except Exception:
                pass

        if got_bytes == 0:
            return

        cats = meta.get("categories", [])
        tags = meta.get("tags", [])
        md = [
            "---",
            f"title: {safe_yaml_str('3D Map Prop — ' + meta.get('name', aid))}",
            "type: map-3d-prop",
            'license: "CC0 (Poly Haven)"',
            f"tags: [{safe_yaml_tags(['map-building', '3d-model', 'gltf', 'cc0'], cats + tags)}]",
            "---",
            f"# {meta.get('name', aid)} (`{aid}`)",
            "",
            "![[thumb.png|240]]",
            f"- **Lizenz**: 100 % CC0 (direkt als 3D-Referenz/Kitbash in Blender 5.3 & Roblox Studio nutzbar)",
            f"- **Format**: Self-contained `.gltf` + `.bin` + 2K PBR-Texturen (`{got_bytes/1048576.0:.1f} MB`)",
            f"- **Kategorien**: {', '.join(cats)}",
            f"- **Tags**: {', '.join(tags)}",
            "",
        ]
        with open(md_path, "w", encoding="utf-8") as f:
            f.write("\n".join(md))
        got_bytes += os.path.getsize(md_path)

        with lock:
            bytes_acc += got_bytes
            done_rows.append((aid, meta.get("name", aid), cats, got_bytes / 1048576.0, got_files + 1))
            if len(done_rows) % 10 == 0:
                print(f"  [3D]  {len(done_rows):3d} models    | {bytes_acc/1048576.0:6.1f} / {TARGET_MODEL_MB:.0f} MB", flush=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        ex.map(process_model, ranked[:300])

    tb, tf = dir_bytes_files(out_dir)
    print(f"[DONE 3D MODELS] {len(done_rows)} CC0 3D environment models | {tb/1048576.0:.1f} MB | {tf} files", flush=True)
    return done_rows, tb, tf


def harvest_hdris():
    out_dir = os.path.join(PACK_DIR, "04_CC0_Sky_And_Weather_HDRIs")
    os.makedirs(out_dir, exist_ok=True)
    print("\n[POLYHAVEN HDRIs] Querying CC0 outdoor skies & weather catalog ...", flush=True)
    catalog = fetch_json("https://api.polyhaven.com/assets?t=hdris")
    bonus = {"sky", "skies", "meadow", "forest", "park", "grass", "sunrise", "sunset", "golden",
             "morning", "afternoon", "cloudy", "overcast", "night", "stars", "nature", "hill",
             "mountain", "lake", "river", "field", "garden", "tropical", "sun"}

    ranked = []
    for aid, meta in catalog.items():
        cats = {c.lower() for c in meta.get("categories", [])}
        if "indoor" in cats or "studio" in cats:
            continue
        sc = score_asset(meta, HDRI_WANT_CATS, bonus)
        if sc >= 15:
            ranked.append((sc, meta.get("download_count", 0), aid, meta))
    ranked.sort(key=lambda x: (-x[0], -x[1]))

    existing_b, _ = dir_bytes_files(out_dir)
    bytes_acc = existing_b
    lock = threading.Lock()
    done_rows = []
    stop_flag = False

    def process_hdri(item):
        nonlocal bytes_acc, stop_flag
        _, _, aid, meta = item
        with lock:
            if stop_flag or (bytes_acc / 1048576.0) >= TARGET_HDRI_MB or free_gb(REPO_ROOT) < MIN_FREE_GB:
                stop_flag = True
                return
        asset_dir = os.path.join(out_dir, aid)
        md_path = os.path.join(asset_dir, f"{aid}.md")
        if os.path.exists(md_path):
            b, nf = dir_bytes_files(asset_dir)
            with lock:
                done_rows.append((aid, meta.get("name", aid), meta.get("categories", []), b / 1048576.0, nf))
            return

        try:
            finfo = fetch_json(f"https://api.polyhaven.com/files/{aid}")
        except Exception:
            return

        hdri_2k = finfo.get("hdri", {}).get("2k", {})
        hdr_entry = hdri_2k.get("hdr") or hdri_2k.get("exr")
        if not hdr_entry or not hdr_entry.get("url"):
            return

        downloads = []
        thumb_url = meta.get("thumbnail_url")
        if thumb_url:
            downloads.append((thumb_url, os.path.join(asset_dir, "thumb.png")))
        tm_url = finfo.get("tonemapped", {}).get("url")
        if tm_url:
            downloads.append((tm_url, os.path.join(asset_dir, "sky_preview.jpg")))
        hdr_ext = "hdr" if "hdr" in hdri_2k else "exr"
        downloads.append((hdr_entry["url"], os.path.join(asset_dir, f"{aid}_2k.{hdr_ext}")))

        got_bytes = 0
        got_files = 0
        for url, fp in downloads:
            try:
                got_bytes += download_file(url, fp)
                got_files += 1
            except Exception:
                pass

        if got_bytes == 0:
            return

        cats = meta.get("categories", [])
        tags = meta.get("tags", [])
        md = [
            "---",
            f"title: {safe_yaml_str('Sky & Lighting HDRI — ' + meta.get('name', aid))}",
            "type: map-lighting-hdri",
            'license: "CC0 (Poly Haven)"',
            f"tags: [{safe_yaml_tags(['map-building', 'lighting', 'sky', 'hdri', 'cc0'], cats + tags)}]",
            "---",
            f"# {meta.get('name', aid)} (`{aid}`)",
            "",
            "![[sky_preview.jpg|420]]" if tm_url else "![[thumb.png|240]]",
            f"- **Lizenz**: 100 % CC0 (direkt als World-HDRI in Blender 5.3 & Beleuchtungs-/Skybox-Referenz für Roblox `Lighting` + `Atmosphere`!)",
            f"- **Datei**: `{aid}_2k.{hdr_ext}` (`{got_bytes/1048576.0:.1f} MB`)",
            f"- **Kategorien**: {', '.join(cats)}",
            f"- **Tags**: {', '.join(tags)}",
            "",
        ]
        with open(md_path, "w", encoding="utf-8") as f:
            f.write("\n".join(md))
        got_bytes += os.path.getsize(md_path)

        with lock:
            bytes_acc += got_bytes
            done_rows.append((aid, meta.get("name", aid), cats, got_bytes / 1048576.0, got_files + 1))
            if len(done_rows) % 15 == 0:
                print(f"  [SKY] {len(done_rows):3d} HDRIs     | {bytes_acc/1048576.0:6.1f} / {TARGET_HDRI_MB:.0f} MB", flush=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        ex.map(process_hdri, ranked[:260])

    tb, tf = dir_bytes_files(out_dir)
    print(f"[DONE HDRIs] {len(done_rows)} CC0 outdoor Sky/Weather HDRIs | {tb/1048576.0:.1f} MB | {tf} files", flush=True)
    return done_rows, tb, tf


def write_map_atlas(repo_rows, tex_rows, model_rows, hdri_rows):
    tb, tf = dir_bytes_files(PACK_DIR)
    atlas_path = os.path.join(PACK_DIR, "MOC_Map_Building_Atlas.md")
    lines = [
        "---",
        "title: Mapbau & Environment Art Mega-Pack (2+ GB CC0 & Open-Source)",
        "type: moc",
        "tags: [moc, map-building, level-design, pbr, terrain, lighting, cc0, roblox, blender-5-3]",
        f"updated: {datetime.now().strftime('%Y-%m-%d')}",
        "---",
        "",
        "# Mapbau & Environment Art Mega-Pack (100 % Echte Daten)",
        "",
        f"Dedizierte **Mapbau-Erweiterung** für deinen Obsidian Vault — komplett offline durchsuchbar (`Ctrl+Shift+F`) und visuell mit Vorschaubildern in Obsidian browsebar!",
        "",
        f"- **Gesamtgröße dieses Mapbau-Packs**: **{tb/(1024**3):.2f} GB** (**{tb/1048576.0:,.1f} MB**)",
        f"- **Echte Dateien gesamt**: **{tf:,}**",
        f"  - 🧭 **{len(repo_rows)}** Open-Source Mapbau-, Terrain-, Wind-, Placement- & Shader-Repos",
        f"  - 🧱 **{len(tex_rows)}** CC0 2K PBR-Umgebungsmaterialien (Gras, Erde, Moos, Fels, Holz, Stein, Dach — direkt für Roblox `MaterialVariant` & Blender!)",
        f"  - 🌲 **{len(model_rows)}** CC0 3D-Umgebungs-Props & Natur-Modelle (`.gltf` + 2K Texturen)",
        f"  - ☀️ **{len(hdri_rows)}** CC0 Outdoor Sky- & Wetter-Lighting-HDRIs (`.hdr` + Preview)",
        f"- **Verbleibender freier Speicher auf `C:`**: **{free_gb(REPO_ROOT):.2f} GB**",
        "",
        "Verwandte kuratierte Guides: [[08_Map_Building/MOC_Map_Building|Mapbau Master-Hub]], [[08_Map_Building/Roblox_Map_Building_Architecture_2026]], [[08_Map_Building/Duo_Dino_Sanctuary_World_Blueprint]], [[simulator-map-design]]",
        "",
        "## 1. Open-Source Mapbau-, Terrain- & Placement-Repositories",
        "",
        "| Repository | Größe (MB) | Dateien | Inhalt |",
        "|---|---:|---:|---|",
    ]
    for folder, desc, mb, nf in repo_rows:
        readme_p = os.path.join(PACK_DIR, "01_Map_And_Terrain_Repos", folder, "README.md")
        link = f"[[01_Map_And_Terrain_Repos/{folder}/README|{folder}]]" if os.path.exists(readme_p) else f"`{folder}`"
        lines.append(f"| {link} | {mb:,.1f} | {nf:,} | {desc} |")

    lines.extend([
        "",
        f"## 2. CC0 2K PBR Map-Texturen ({len(tex_rows)} Materialien — Powered by Poly Haven CC0)",
        "",
    ])
    for aid, name, cats, mb, _ in sorted(tex_rows, key=lambda x: x[0]):
        lines.append(f"- [[02_CC0_PBR_Map_Textures/{aid}/{aid}|{name}]] (`{', '.join(cats[:3])}` · {mb:.1f} MB)")

    lines.extend([
        "",
        f"## 3. CC0 3D-Umgebungs-Modelle ({len(model_rows)} Assets — `.gltf` + 2K Texturen)",
        "",
    ])
    for aid, name, cats, mb, _ in sorted(model_rows, key=lambda x: x[0]):
        lines.append(f"- [[03_CC0_3D_Environment_Models/{aid}/{aid}|{name}]] (`{', '.join(cats[:3])}` · {mb:.1f} MB)")

    lines.extend([
        "",
        f"## 4. CC0 Sky- & Wetter-Lighting-HDRIs ({len(hdri_rows)} Stimmungen)",
        "",
    ])
    for aid, name, cats, mb, _ in sorted(hdri_rows, key=lambda x: x[0]):
        lines.append(f"- [[04_CC0_Sky_And_Weather_HDRIs/{aid}/{aid}|{name}]] (`{', '.join(cats[:3])}` · {mb:.1f} MB)")

    lines.extend(["", "Zurück zu [[MOC_External_Knowledge_Atlas]] | [[00_Home]].", ""])
    with open(atlas_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print("\n" + "=" * 78, flush=True)
    print(f"MAPBAU MEGA-PACK COMPLETE: {tb/(1024**3):.2f} GB ({tb/1048576.0:,.1f} MB) | {tf:,} real files!", flush=True)
    print(f"  Repos={len(repo_rows)} | PBR Materials={len(tex_rows)} | 3D Props={len(model_rows)} | Sky HDRIs={len(hdri_rows)}", flush=True)
    print(f"  Free space remaining on C: {free_gb(REPO_ROOT):.2f} GB", flush=True)
    print(f"  Atlas: {atlas_path}", flush=True)
    print("=" * 78, flush=True)


def main():
    os.makedirs(PACK_DIR, exist_ok=True)
    print(f"[MAPBAU START] Free space on C: {free_gb(REPO_ROOT):.2f} GB", flush=True)
    repo_rows = clone_map_repos()
    tex_rows, _, _ = harvest_textures()
    model_rows, _, _ = harvest_models()
    hdri_rows, _, _ = harvest_hdris()
    write_map_atlas(repo_rows, tex_rows, model_rows, hdri_rows)


if __name__ == "__main__":
    main()
