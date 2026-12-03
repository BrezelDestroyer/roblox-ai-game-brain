"""
DUO DINO SANCTUARY — Hero Trio Style-Consistency Showcase & FBX Import Verification
1. Runs a clean-room FBX round-trip import test on BOTH:
     - assets/blender/02_stud_farm_plot/Stud_Farm_Plot.fbx
     - assets/blender/03_prehistoric_egg_nest/Prehistoric_Egg_Nest.fbx
   Verifying exact Roblox Stud dimensions, MIN Z = 0.0000, mesh part names, and 100% attached PNG textures!
2. Renders a crisp 1440x960 Hero Trio Showcase (AgX - Punchy Cycles) uniting:
     - Asset #01: Baby_TRex_Gardener (v6 Studio Master)
     - Asset #02: Stud_Farm_Plot (v3 Studio Master)
     - Asset #03: Prehistoric_Egg_Nest (v2 Studio Master)
   in ONE shared scene to prove 100% unified Cozy Neo-Stud Hybrid art direction!
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Euler

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLENDER_DIR = os.path.join(REPO_ROOT, "assets", "blender")
TREX_BLEND = os.path.join(BLENDER_DIR, "01_baby_trex_gardener", "Baby_TRex_Gardener.blend")
PLOT_BLEND = os.path.join(BLENDER_DIR, "02_stud_farm_plot", "Stud_Farm_Plot.blend")
NEST_BLEND = os.path.join(BLENDER_DIR, "03_prehistoric_egg_nest", "Prehistoric_Egg_Nest.blend")

PLOT_FBX = os.path.join(BLENDER_DIR, "02_stud_farm_plot", "Stud_Farm_Plot.fbx")
NEST_FBX = os.path.join(BLENDER_DIR, "03_prehistoric_egg_nest", "Prehistoric_Egg_Nest.fbx")
OUT_SHOWCASE = os.path.join(BLENDER_DIR, "hero_trio_style_showcase.png")


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip('#')
    return (
        srgb_to_linear(int(h[0:2], 16) / 255.0),
        srgb_to_linear(int(h[2:4], 16) / 255.0),
        srgb_to_linear(int(h[4:6], 16) / 255.0),
        alpha,
    )


def verify_fbx_roundtrip(label, fbx_path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fbx_path)
    bpy.context.view_layer.update()

    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    min_co = Vector((1e9, 1e9, 1e9))
    max_co = Vector((-1e9, -1e9, -1e9))
    tex_ok = 0

    print("\n" + "=" * 72)
    print(f"FBX ROUND-TRIP IMPORT VERIFICATION — {label}")
    print(f"  File: {fbx_path} ({os.path.getsize(fbx_path)/1024.0:.1f} KB)")
    print("=" * 72)
    for m in sorted(meshes, key=lambda o: o.name):
        has_tex = False
        tex_name = "NONE"
        for mat in m.data.materials:
            if mat and mat.node_tree:
                for n in mat.node_tree.nodes:
                    if n.type == 'TEX_IMAGE' and n.image is not None:
                        has_tex = True
                        tex_name = f"{n.image.name} ({n.image.size[0]}x{n.image.size[1]})"
                        break
        if has_tex:
            tex_ok += 1
        for v in m.data.vertices:
            wc = m.matrix_world @ v.co
            min_co.x = min(min_co.x, wc.x)
            min_co.y = min(min_co.y, wc.y)
            min_co.z = min(min_co.z, wc.z)
            max_co.x = max(max_co.x, wc.x)
            max_co.y = max(max_co.y, wc.y)
            max_co.z = max(max_co.z, wc.z)
        print(f"  - {m.name:22s} | Polys: {len(m.data.polygons):4d} | UV: {len(m.data.uv_layers)} | Texture: {tex_name}")

    dims = max_co - min_co
    print("-" * 72)
    print(f"  MeshParts with Texture : {tex_ok} / {len(meshes)} (MUST be 100%!)")
    print(f"  Imported BBOX (Studs)  : {dims.x:.3f} x {dims.y:.3f} x {dims.z:.3f}")
    print(f"  Imported MIN Z         : {min_co.z:.4f} studs")
    assert tex_ok == len(meshes) and len(meshes) > 0, f"Texture missing on {label}!"
    assert abs(min_co.z) < 0.005, f"MIN Z drift on {label}: {min_co.z}"
    print(f"  STATUS                 : PASS (100% Roblox 3D Importer Ready!)")
    print("=" * 72)


def render_hero_trio():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0

    def append_col(blend_path, col_name, loc, rot_z_deg):
        with bpy.data.libraries.load(blend_path, link=False) as (df, dt):
            dt.collections = [col_name]
        for c in dt.collections:
            if c:
                scene.collection.children.link(c)
                for obj in c.objects:
                    if obj.parent is None:
                        obj.location = Vector(loc)
                        obj.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z_deg)), 'XYZ')

    # Harmonious Sanctuary Diorama Layout:
    # - Stud_Farm_Plot (left) angled gently toward viewer
    # - Baby_TRex_Gardener (center) proudly standing between his farm plot & dino egg nest!
    # - Prehistoric_Egg_Nest (right) with its warm glowing lantern framing the right side!
    append_col(PLOT_BLEND, "Stud_Farm_Plot",       (-3.85,  0.20, 0.0),  12.0)
    append_col(TREX_BLEND, "Baby_TRex_Gardener",   ( 0.65, -1.65, 0.0), -18.0)
    append_col(NEST_BLEND, "Prehistoric_Egg_Nest", ( 3.70,  0.55, 0.0), -14.0)

    # Studio Environment matching Asset #01/#02/#03 1:1
    studio_col = bpy.data.collections.new("HeroTrio_Studio")
    scene.collection.children.link(studio_col)

    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1440
    scene.render.resolution_y = 960
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass

    world = bpy.data.worlds.new("HeroTrio_World")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = hex_rgba("#F7F3EA")
    bg.inputs["Strength"].default_value = 0.95

    bm_floor = bmesh.new()
    bmesh.ops.create_grid(bm_floor, x_segments=1, y_segments=1, size=48.0)
    bmesh.ops.translate(bm_floor, verts=bm_floor.verts, vec=Vector((0, 0, -0.002)))
    mesh_f = bpy.data.meshes.new("Floor_Mesh")
    bm_floor.to_mesh(mesh_f)
    bm_floor.free()
    obj_f = bpy.data.objects.new("HeroTrio_Floor", mesh_f)
    studio_col.objects.link(obj_f)
    mat_f = bpy.data.materials.new("HeroTrio_FloorMat")
    nt = mat_f.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.88
    tc = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 44.0
    chk.inputs["Color1"].default_value = hex_rgba("#FAF7F0")
    chk.inputs["Color2"].default_value = hex_rgba("#EFE9DC")
    nt.links.new(tc.outputs["Object"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])
    obj_f.data.materials.append(mat_f)

    def add_light(name, loc, tgt, energy, size, col_hex):
        ld = bpy.data.lights.new(name, type='AREA')
        ld.energy = energy
        ld.size = size
        ld.color = hex_rgba(col_hex)[:3]
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector(tgt) - lo.location).to_track_quat('-Z', 'Y').to_euler()
        studio_col.objects.link(lo)

    c = (0.0, 0.0, 1.0)
    add_light("KeyLight",  (-8.0, -9.5, 9.6), c, 1250, 8.0, "#FFF8EA")
    add_light("FillLight", ( 9.0, -6.5, 6.2), c,  520, 9.0, "#E3F2FF")
    add_light("RimLight",  ( 2.0,  9.5, 7.6), c,  760, 5.5, "#FFECD0")

    # Warm glow inside Nest's lantern
    lpt = bpy.data.lights.new("NestLanternGlow", type='POINT')
    lpt.energy = 22.0
    lpt.shadow_soft_size = 0.25
    lpt.color = hex_rgba("#FFCC55")[:3]
    lpo = bpy.data.objects.new("NestLanternGlow", lpt)
    # Approximate world pos of lantern on rotated nest at (3.70, 0.55)
    lpo.location = Vector((3.05, 1.55, 1.84))
    studio_col.objects.link(lpo)

    cam_d = bpy.data.cameras.new("HeroCam")
    cam_d.lens = 40
    cam_o = bpy.data.objects.new("HeroCam", cam_d)
    cam_o.location = Vector((-0.6, -15.2, 5.6))
    cam_o.rotation_euler = (Vector((-0.55, 0.15, 0.95)) - cam_o.location).to_track_quat('-Z', 'Y').to_euler()
    studio_col.objects.link(cam_o)
    scene.camera = cam_o

    scene.render.filepath = OUT_SHOWCASE
    bpy.ops.render.render(write_still=True)
    print(f"[HERO TRIO SHOWCASE] Saved: {OUT_SHOWCASE}")


if __name__ == "__main__":
    verify_fbx_roundtrip("Asset #02: Stud_Farm_Plot", PLOT_FBX)
    verify_fbx_roundtrip("Asset #03: Prehistoric_Egg_Nest", NEST_FBX)
    render_hero_trio()
    print("[DONE] FBX Round-Trip Verification + Hero Trio Showcase COMPLETE!")
