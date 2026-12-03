"""
Dump Blender 5.3's live Python API (`bpy.ops`, `bpy.types`, `bmesh`, `mathutils`)
into clean, Obsidian-searchable Markdown notes inside:
`vault/90_External_Knowledge_Base/06_Blender_5_3_Live_API/`

Run with:
  blender --background --python scripts/dump_blender_53_api.py
"""

import inspect
import os
import bpy
import bmesh
import mathutils

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(
    REPO_ROOT, "vault", "90_External_Knowledge_Base", "06_Blender_5_3_Live_API"
)


def write_md(rel_path: str, text: str) -> None:
    full = os.path.join(OUT_DIR, rel_path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def dump_operators() -> int:
    count = 0
    ops_index = [
        "---",
        f"title: Blender {bpy.app.version_string} — Live bpy.ops Reference",
        "tags: [blender, blender-5-3, bpy-ops, api-reference]",
        "---",
        f"# Blender {bpy.app.version_string} — Live `bpy.ops` Operator Reference",
        "",
    ]
    for mod_name in sorted(dir(bpy.ops)):
        if mod_name.startswith("_"):
            continue
        mod = getattr(bpy.ops, mod_name, None)
        if mod is None:
            continue
        op_names = sorted([n for n in dir(mod) if not n.startswith("_")])
        if not op_names:
            continue
        ops_index.append(f"- [[ops/bpy_ops_{mod_name}|`bpy.ops.{mod_name}`]] ({len(op_names)} operators)")
        lines = [
            "---",
            f"title: bpy.ops.{mod_name} (Blender {bpy.app.version_string})",
            f"tags: [blender-5-3, bpy-ops, {mod_name}]",
            "---",
            f"# `bpy.ops.{mod_name}`",
            "",
        ]
        for op_name in op_names:
            try:
                op = getattr(mod, op_name)
                rna = op.get_rna_type()
                desc = (rna.description or "").strip()
                lines.append(f"## `bpy.ops.{mod_name}.{op_name}()`")
                if desc:
                    lines.append(f"{desc}")
                props = [p for p in rna.properties if p.identifier != "rna_type"]
                if props:
                    lines.append("")
                    lines.append("| Parameter | Type | Default | Description |")
                    lines.append("|---|---|---|---|")
                    for p in props:
                        pdesc = (p.description or "").replace("|", "/").replace("\n", " ")
                        default = ""
                        try:
                            default = repr(getattr(p, "default", ""))
                        except Exception:
                            default = ""
                        if len(default) > 40:
                            default = default[:37] + "..."
                        lines.append(f"| `{p.identifier}` | `{p.type}` | `{default}` | {pdesc} |")
                lines.append("")
                count += 1
            except Exception:
                continue
        write_md(f"ops/bpy_ops_{mod_name}.md", "\n".join(lines))
    write_md("MOC_bpy_ops.md", "\n".join(ops_index))
    return count


def dump_types() -> int:
    # Group bpy.types by category/prefix so Obsidian gets ~40 crisp searchable pages
    groups: dict[str, list[str]] = {
        "ShaderNodes": [],
        "GeometryNodes": [],
        "CompositorNodes": [],
        "Modifiers": [],
        "Constraints": [],
        "Animation_And_Rigging": [],
        "Mesh_And_Geometry": [],
        "Render_And_Cycles_EEVEE": [],
        "Materials_And_Textures": [],
        "Scene_And_Objects": [],
        "Core_Types": [],
    }

    for name in sorted(dir(bpy.types)):
        if name.startswith("_"):
            continue
        cls = getattr(bpy.types, name, None)
        if not hasattr(cls, "bl_rna"):
            continue
        if name.startswith("ShaderNode"):
            groups["ShaderNodes"].append(name)
        elif name.startswith("GeometryNode") or name.startswith("FunctionNode"):
            groups["GeometryNodes"].append(name)
        elif name.startswith("CompositorNode"):
            groups["CompositorNodes"].append(name)
        elif name.endswith("Modifier"):
            groups["Modifiers"].append(name)
        elif name.endswith("Constraint"):
            groups["Constraints"].append(name)
        elif any(k in name for k in ("Action", "Armature", "Bone", "Pose", "FCurve", "Keyframe", "Nla", "Anim", "Slot")):
            groups["Animation_And_Rigging"].append(name)
        elif any(k in name for k in ("Mesh", "Curve", "GreasePencil", "PointCloud", "Sculpt", "UV", "Vertex")):
            groups["Mesh_And_Geometry"].append(name)
        elif any(k in name for k in ("Render", "Cycles", "EEVEE", "Bake", "FFmpeg", "ImageFormat", "ColorManaged")):
            groups["Render_And_Cycles_EEVEE"].append(name)
        elif any(k in name for k in ("Material", "Texture", "Image", "World", "Light")):
            groups["Materials_And_Textures"].append(name)
        elif any(k in name for k in ("Scene", "Object", "Collection", "Camera", "ViewLayer")):
            groups["Scene_And_Objects"].append(name)
        else:
            groups["Core_Types"].append(name)

    total = 0
    idx = [
        "---",
        f"title: Blender {bpy.app.version_string} — Live bpy.types Reference",
        "tags: [blender, blender-5-3, bpy-types, api-reference]",
        "---",
        f"# Blender {bpy.app.version_string} — Live `bpy.types` RNA Reference",
        "",
    ]
    for grp, names in groups.items():
        idx.append(f"- [[types/bpy_types_{grp}|`{grp}`]] ({len(names)} classes)")
        lines = [
            "---",
            f"title: bpy.types — {grp} (Blender {bpy.app.version_string})",
            f"tags: [blender-5-3, bpy-types, {grp.lower()}]",
            "---",
            f"# `bpy.types` — {grp} ({len(names)} RNA classes)",
            "",
        ]
        for name in names:
            cls = getattr(bpy.types, name)
            rna = cls.bl_rna
            base = rna.base.identifier if rna.base else "None"
            desc = (rna.description or "").strip()
            lines.append(f"## `{name}` (base: `{base}`)")
            if desc:
                lines.append(desc)
            props = [p for p in rna.properties if p.identifier != "rna_type"]
            if props:
                lines.append("")
                lines.append("**Properties**: " + ", ".join(f"`{p.identifier}: {p.type}`" for p in props[:60]))
                if len(props) > 60:
                    lines.append(f"*(+{len(props)-60} more properties)*")
            funcs = list(rna.functions)
            if funcs:
                f_sigs = []
                for fn in funcs[:30]:
                    args = ", ".join(p.identifier for p in fn.parameters if not p.is_output)
                    f_sigs.append(f"`{fn.identifier}({args})`")
                lines.append("")
                lines.append("**Methods**: " + ", ".join(f_sigs))
            lines.append("")
            total += 1
        write_md(f"types/bpy_types_{grp}.md", "\n".join(lines))
    write_md("MOC_bpy_types.md", "\n".join(idx))
    return total


def dump_module_docs(mod, title: str, rel_path: str) -> None:
    lines = [
        "---",
        f"title: {title} (Blender {bpy.app.version_string})",
        "tags: [blender-5-3, python-api]",
        "---",
        f"# {title} — Blender `{bpy.app.version_string}`",
        "",
    ]
    for name in sorted(dir(mod)):
        if name.startswith("_"):
            continue
        obj = getattr(mod, name, None)
        doc = (inspect.getdoc(obj) or "").strip()
        lines.append(f"## `{mod.__name__}.{name}`")
        if doc:
            lines.append("```text")
            lines.append(doc[:2000])
            lines.append("```")
        lines.append("")
    write_md(rel_path, "\n".join(lines))


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    n_ops = dump_operators()
    n_types = dump_types()
    dump_module_docs(bmesh, "bmesh API", "bmesh_api.md")
    dump_module_docs(bmesh.ops, "bmesh.ops API", "bmesh_ops_api.md")
    dump_module_docs(mathutils, "mathutils API", "mathutils_api.md")

    moc = [
        "---",
        f"title: Blender {bpy.app.version_string} Live Python API Reference",
        "type: moc",
        "tags: [moc, blender-5-3, bpy, bmesh, api-reference]",
        "---",
        f"# Blender {bpy.app.version_string} — Live Python API Reference",
        "",
        f"Direkt aus deiner lokal installierten **Blender {bpy.app.version_string}**-Engine extrahiert — 100% exakt für deine installierte Version (inkl. Blender-5.3 Slotted Actions, `media_type='VIDEO'`, ShaderNodes, GeometryNodes, Modifiers & `bmesh`)!",
        "",
        f"- [[MOC_bpy_ops|`bpy.ops` Operators]] (**{n_ops:,}** Operatoren)",
        f"- [[MOC_bpy_types|`bpy.types` RNA Classes]] (**{n_types:,}** Klassen, gruppiert nach ShaderNodes, GeometryNodes, Modifiers, Animation & Rigging, Render/Cycles/EEVEE usw.)",
        "- [[bmesh_api|`bmesh` Module]] & [[bmesh_ops_api|`bmesh.ops`]]",
        "- [[mathutils_api|`mathutils`]] (`Vector`, `Matrix`, `Quaternion`, `Euler`, `BVHTree`, `kdtree`, `noise`)",
        "",
    ]
    write_md("MOC_Blender_5_3_API.md", "\n".join(moc))
    print(f"[BLENDER_API_DUMP_OK] version={bpy.app.version_string} ops={n_ops} types={n_types} out={OUT_DIR}")


if __name__ == "__main__":
    main()
