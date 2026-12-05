"""
DUO DINO SANCTUARY — Asset #06: Weather_Totem_Shrine (v1 — 10/10 Pixar/Nintendo Centerpiece!)
Map-Overhaul #2 / 10 — Replaces the blocky Studio Weather_Totem_Shrine directly in front of Spawn!
Matches Baby_TRex_Gardener v6, Prehistoric_Egg_Nest v2, Sanctuary_Cozy_Tree v2 & Prehistoric_Mesa_Cliff v3 1:1!

4 Clean Watertight MeshParts (Budget <= 9,500 Tris | 0 Non-Manifold | MIN Z = 0.0000):
  1. Totem_CarvedStone    — Stepped octagonal beveled sandstone dais with front steps, 4 tapered carved
                            corner monolith pillars with prehistoric rune collars, sculpted stone arch
                            lintels, central altar pedestal & stylized Prehistoric Sun-Crown crest!
  2. Totem_BronzeAndMoss  — 4 antique-bronze corner brazier bowls, studded brass pillar bands, carved
                            ornate sun-halo ring, lush overhanging moss cushions, climbing prehistoric
                            vines & cozy sandstone base pebbles!
  3. WeatherHeroCore      — SEPARATE MeshPart (bob/spin + live 4-Weather color in Luau!): majestic
                            double-terminated faceted prehistoric Sun-Amber crystal hovering at center!
  4. WeatherAccentCrystal — SEPARATE MeshPart (live 4-Weather glow in Luau!): 4 corner brazier crystal
                            clusters + 2 flanking base crystal clusters (replaces blocky neon bricks!).

Scale: ~18.5 (W) x 17.5 (D) x 21.5 (H) Studs — drops 1:1 onto EggHatcheryAndWeatherTotem!
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
TEX_DIR = os.path.join(OUT_DIR, "textures")
QC_DIR = os.path.join(OUT_DIR, "qc_renders")
TREX_BLEND = os.path.join(os.path.dirname(OUT_DIR), "01_baby_trex_gardener", "Baby_TRex_Gardener.blend")
NEST_BLEND = os.path.join(os.path.dirname(OUT_DIR), "03_prehistoric_egg_nest", "Prehistoric_Egg_Nest.blend")
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(QC_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Core Utilities (1:1 Pipeline DNA from Assets #01-#05)
# ---------------------------------------------------------------------------

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0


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


def get_or_create_collection(name):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_only(obj, col):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)


def set_active(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def make_obj_from_bm(name, bm, col, smooth=True, weighted_normal=False):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0008)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = smooth
    obj = bpy.data.objects.new(name, mesh)
    link_only(obj, col)
    if weighted_normal:
        set_active(obj)
        mod = obj.modifiers.new(name="WeightedNormal", type='WEIGHTED_NORMAL')
        mod.weight = 80
        mod.keep_sharp = True
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def append_bm(dst_bm, src_bm, mat_offset=0):
    vmap = {v: dst_bm.verts.new(v.co) for v in src_bm.verts}
    for f in src_bm.faces:
        try:
            nf = dst_bm.faces.new([vmap[v] for v in f.verts])
            nf.material_index = f.material_index + mat_offset
            nf.smooth = f.smooth
        except ValueError:
            pass
    src_bm.free()


def eval_catmull_rom(ctrl_pts, samples_per_seg=4):
    if len(ctrl_pts) < 2:
        return list(ctrl_pts)
    pts = [ctrl_pts[0]] + list(ctrl_pts) + [ctrl_pts[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        steps = samples_per_seg if i < len(pts) - 3 else samples_per_seg + 1
        for k in range(steps):
            t = k / float(samples_per_seg)
            t2 = t * t
            t3 = t2 * t
            pos = 0.5 * (
                (2.0 * p1)
                + (-p0 + p2) * t
                + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
                + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
            )
            out.append(pos)
    return out


def add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=0, close_loop=False):
    n_rings = len(rings)
    segs = len(rings[0])
    v_rings = [[bm.verts.new(p) for p in ring] for ring in rings]
    n_pairs = n_rings if close_loop else (n_rings - 1)
    for r in range(n_pairs):
        r2 = (r + 1) % n_rings
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new((v_rings[r][s], v_rings[r][s2], v_rings[r2][s2], v_rings[r2][s]))
            f.material_index = mat_index
            f.smooth = True
    if cap_start and not close_loop:
        ctr = sum(rings[0], Vector((0, 0, 0))) / float(segs)
        vc = bm.verts.new(ctr)
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new((v_rings[0][s2], v_rings[0][s], vc))
            f.material_index = mat_index
            f.smooth = True
    if cap_end and not close_loop:
        ctr = sum(rings[-1], Vector((0, 0, 0))) / float(segs)
        vc = bm.verts.new(ctr)
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new((v_rings[-1][s], v_rings[-1][s2], vc))
            f.material_index = mat_index
            f.smooth = True


def add_watertight_tube(bm, pts, radii, segs=8, domed_ends=True, mat_index=0, close_loop=False):
    n = len(pts)
    frames = []
    prev_up = None
    for i in range(n):
        if close_loop:
            t = (pts[(i + 1) % n] - pts[(i - 1) % n]).normalized()
        elif i == 0:
            t = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = (pts[i + 1] - pts[i - 1]).normalized()
        if t.length < 1e-6:
            t = Vector((0, 0, 1))
        if prev_up is None:
            ref = Vector((0, 0, 1)) if abs(t.z) < 0.92 else Vector((1, 0, 0))
            side = t.cross(ref).normalized()
            up = side.cross(t).normalized()
        else:
            up = prev_up - t * prev_up.dot(t)
            if up.length < 1e-6:
                up = Vector((1, 0, 0)).cross(t)
            up.normalize()
            side = t.cross(up).normalized()
        prev_up = up
        frames.append((pts[i], t, side, up))

    def parse_r(r):
        return r if isinstance(r, (tuple, list)) else (r, r)

    def make_ring(pos, side, up, rx, rz):
        return [
            pos + side * (math.cos(2 * math.pi * s / segs) * rx) + up * (math.sin(2 * math.pi * s / segs) * rz)
            for s in range(segs)
        ]

    rings = []
    if domed_ends and not close_loop:
        p0, t0, s0, u0 = frames[0]
        rx0, rz0 = parse_r(radii[0])
        rm0 = 0.5 * (rx0 + rz0)
        rings.append(make_ring(p0 - t0 * (rm0 * 0.72), s0, u0, rx0 * 0.48, rz0 * 0.48))
    for i, (p, t, side, up) in enumerate(frames):
        rx, rz = parse_r(radii[i])
        rings.append(make_ring(p, side, up, rx, rz))
    if domed_ends and not close_loop:
        pe, te, se, ue = frames[-1]
        rxe, rze = parse_r(radii[-1])
        rme = 0.5 * (rxe + rze)
        rings.append(make_ring(pe + te * (rme * 0.72), se, ue, rxe * 0.48, rze * 0.48))
    add_loft(bm, rings, cap_start=(not close_loop), cap_end=(not close_loop), mat_index=mat_index, close_loop=close_loop)


def add_beveled_box(bm, center, size, rot_euler=(0, 0, 0), bevel=0.14, segs=1, mat_index=0):
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    bmesh.ops.scale(tmp, vec=Vector(size), verts=tmp.verts)
    if bevel > 0.0:
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bevel, segments=segs, affect='EDGES', clamp_overlap=True)
    m = Matrix.Translation(center) @ Euler(rot_euler, 'XYZ').to_matrix().to_4x4()
    bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
    for f in tmp.faces:
        f.material_index = mat_index
        f.smooth = True
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    append_bm(bm, tmp)


def add_beveled_prism(bm, center, radius_bot, radius_top, height, sides=8, yaw=0.0, bevel=0.12, mat_index=0):
    """Chunky beveled octagonal/hexagonal stone drum or pedestal block (Pixar Neo-Stud DNA!)."""
    tmp = bmesh.new()
    bmesh.ops.create_cone(
        tmp, cap_ends=True, cap_tris=False, segments=sides,
        radius1=radius_bot, radius2=radius_top, depth=height,
    )
    if bevel > 0.0:
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bevel, segments=1, affect='EDGES', clamp_overlap=True)
    m = Matrix.Translation(center) @ Euler((0, 0, yaw), 'XYZ').to_matrix().to_4x4()
    bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
    for f in tmp.faces:
        f.material_index = mat_index
        f.smooth = True
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    append_bm(bm, tmp)


def add_ellipsoid(bm, center, radii, rot_euler=(0, 0, 0), u_segs=10, v_segs=6, mat_index=0, clamp_z_min=None):
    tmp = bmesh.new()
    bmesh.ops.create_uvsphere(tmp, u_segments=u_segs, v_segments=v_segs, radius=1.0)
    m = Matrix.Translation(center) @ Euler(rot_euler, 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((radii[0], radii[1], radii[2], 1.0))
    bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
    if clamp_z_min is not None:
        for v in tmp.verts:
            if v.co.z < clamp_z_min:
                v.co.z = clamp_z_min
    for f in tmp.faces:
        f.material_index = mat_index
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    append_bm(bm, tmp)


def add_neo_stud(bm, pos, radius=0.28, height=0.14, segs=12, mat_index=0):
    """Crisp beveled Roblox Neo-Stud accent matching Stud_Farm_Plot & Prehistoric_Egg_Nest!"""
    add_beveled_prism(bm, pos + Vector((0, 0, height * 0.5)), radius, radius * 0.94, height, sides=segs, bevel=0.03, mat_index=mat_index)


def bake_procedural_to_png(obj, tex_name, res=1024, samples=16, roughness=0.58, metallic=0.0, coat=0.0, supersample=2):
    set_active(obj)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.012)
    bpy.ops.object.mode_set(mode='OBJECT')

    bake_res = res * supersample
    tex_path = os.path.join(TEX_DIR, f"{tex_name}.png")
    img = bpy.data.images.new(tex_name, width=bake_res, height=bake_res, alpha=False)
    img.filepath_raw = tex_path
    img.file_format = 'PNG'

    for mat in obj.data.materials:
        nt = mat.node_tree
        bn = nt.nodes.new("ShaderNodeTexImage")
        bn.image = img
        nt.nodes.active = bn

    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False
    scene.render.bake.use_pass_color = True
    scene.render.bake.margin = 10 * supersample

    set_active(obj)
    bpy.ops.object.bake(type='DIFFUSE')

    if supersample > 1:
        img.scale(res, res)
    img.save()
    print(f"[BAKE] Saved crisp {res}x{res} (SS x{supersample}) texture: {tex_path}")

    mat_baked = bpy.data.materials.new(f"Mat_{tex_name}")
    bnt = mat_baked.node_tree
    bbsdf = bnt.nodes.get("Principled BSDF")
    bbsdf.inputs["Roughness"].default_value = roughness
    bbsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bbsdf.inputs and coat > 0.0:
        bbsdf.inputs["Coat Weight"].default_value = coat
    tn = bnt.nodes.new("ShaderNodeTexImage")
    tn.image = img
    bnt.links.new(tn.outputs["Color"], bbsdf.inputs["Base Color"])

    obj.data.materials.clear()
    obj.data.materials.append(mat_baked)
    return mat_baked


# ---------------------------------------------------------------------------
# Shared Architectural Anchors (4 Pillars, Brazier Tops & Core Center!)
# ---------------------------------------------------------------------------
PILLAR_XY = [
    (-4.6, -4.6),
    ( 4.6, -4.6),
    (-4.6,  4.6),
    ( 4.6,  4.6),
]
DAIS_TOP_Z = 2.40
PILLAR_TOP_Z = 15.60
BRAZIER_Z = 16.45
CORE_CENTER = Vector((0.0, 0.0, 10.20))


# ---------------------------------------------------------------------------
# 1. Carved Prehistoric Sandstone Shrine Architecture (Totem_CarvedStone)
# ---------------------------------------------------------------------------

def build_carved_stone(col):
    bm = bmesh.new()
    # mat_index:
    # 0 = Warm Butter-Sandstone Main Masonry (#DEC396 -> #B3865B)
    # 1 = Carved Terracotta-Canyon Accent Stone (#C28354 -> #8A5334)
    # 2 = Sunlit Cream Keystone / Rune Trim (#F0DCBA)

    # A) Stepped Octagonal Carved Sanctuary Dais (WIDE enough that all 4 pillar feet at r=6.51+1.90=8.41 sit 100% SOLID!)
    # Tier 1 Base (Z = 0.0 .. 1.25, R = 10.40 -> 10.05)
    add_beveled_prism(bm, Vector((0, 0, 0.625)), 10.40, 10.05, 1.25, sides=8, yaw=math.pi/8, bevel=0.14, mat_index=0)
    # 8 Chunky Hand-Carved Outer Rim Stone Blocks around Tier 1
    for i in range(8):
        ang = (2.0 * math.pi * i / 8.0)
        bx = math.cos(ang) * 9.50
        by = math.sin(ang) * 9.50
        add_beveled_box(bm, Vector((bx, by, 0.72)), (3.9, 1.45, 1.44), rot_euler=(0, 0, ang + math.pi/2), bevel=0.12, mat_index=1 if i % 2 == 0 else 0)

    # Tier 2 Upper Dais (Z = 1.20 .. 2.40, R = 9.20 -> 8.95) — guarantees +0.54 studs solid stone margin under ALL 4 pillar feet!
    add_beveled_prism(bm, Vector((0, 0, 1.80)), 9.20, 8.95, 1.20, sides=8, yaw=math.pi/8, bevel=0.14, mat_index=0)
    # Crisp Neo-Stud stone trim dots around upper dais rim
    for i in range(8):
        ang = (2.0 * math.pi * i / 8.0)
        add_neo_stud(bm, Vector((math.cos(ang) * 7.85, math.sin(ang) * 7.85, DAIS_TOP_Z - 0.02)), radius=0.30, height=0.14, mat_index=2)

    # Front (-Y) Cozy Beveled Stone Entrance Steps leading cleanly up to the wider Dais!
    add_beveled_box(bm, Vector((0, -10.10, 0.42)), (5.8, 1.80, 0.84), bevel=0.12, mat_index=2)
    add_beveled_box(bm, Vector((0, -8.85, 1.12)), (5.0, 1.65, 1.15), bevel=0.12, mat_index=2)

    # B) Central Carved Altar Pedestal beneath the floating WeatherHeroCore (Z = 2.35 .. 5.15)
    add_beveled_prism(bm, Vector((0, 0, 2.95)), 2.85, 2.50, 1.20, sides=8, yaw=math.pi/8, bevel=0.12, mat_index=1)
    add_beveled_prism(bm, Vector((0, 0, 4.10)), 2.15, 1.95, 1.25, sides=8, yaw=math.pi/8, bevel=0.10, mat_index=0)
    add_beveled_prism(bm, Vector((0, 0, 4.92)), 2.55, 2.30, 0.56, sides=8, yaw=math.pi/8, bevel=0.10, mat_index=2)

    # C) 4 Sculpted Tapered Octagonal Corner Monolith Pillars (Z = 2.35 .. 15.60)
    for (px, py) in PILLAR_XY:
        # Chunky Stepped Plinth Base
        add_beveled_prism(bm, Vector((px, py, 3.05)), 1.90, 1.72, 1.40, sides=8, yaw=math.pi/8, bevel=0.12, mat_index=1)
        # 3 Stacked Slightly Tapered Carved Stone Drums (gives authentic ancient temple masonry!)
        add_beveled_prism(bm, Vector((px, py, 5.45)), 1.48, 1.38, 3.55, sides=8, yaw=math.pi/8, bevel=0.10, mat_index=0)
        add_beveled_prism(bm, Vector((px, py, 9.05)), 1.38, 1.28, 3.75, sides=8, yaw=math.pi/8, bevel=0.10, mat_index=0)
        add_beveled_prism(bm, Vector((px, py, 12.60)), 1.28, 1.20, 3.55, sides=8, yaw=math.pi/8, bevel=0.10, mat_index=0)
        # Carved Rune Collar Drum at mid-height
        add_beveled_prism(bm, Vector((px, py, 7.25)), 1.56, 1.56, 0.72, sides=8, yaw=math.pi/8, bevel=0.08, mat_index=1)
        add_beveled_prism(bm, Vector((px, py, 10.90)), 1.46, 1.46, 0.68, sides=8, yaw=math.pi/8, bevel=0.08, mat_index=1)
        # Wide Flared Temple Capital supporting the Arch Lintels & Corner Braziers!
        add_beveled_prism(bm, Vector((px, py, 14.85)), 1.28, 1.92, 1.25, sides=8, yaw=math.pi/8, bevel=0.12, mat_index=1)
        add_beveled_prism(bm, Vector((px, py, 15.60)), 2.02, 1.90, 0.65, sides=8, yaw=math.pi/8, bevel=0.10, mat_index=2)

    # D) 4 Sculpted Curved Stone Archways Connecting All 4 Corner Pillars (Z = 14.6 .. 18.0)!
    #    Each side gets a graceful 5-stone voussoir arch + solid carved lintel beam!
    arch_sides = [
        (Vector((0, -4.6, 0)), Vector((1, 0, 0)), 0.0),           # Front (-Y)
        (Vector((0,  4.6, 0)), Vector((1, 0, 0)), 0.0),           # Back (+Y)
        (Vector((-4.6, 0, 0)), Vector((0, 1, 0)), math.pi / 2.0), # West (-X)
        (Vector(( 4.6, 0, 0)), Vector((0, 1, 0)), math.pi / 2.0), # East (+X)
    ]
    for (mid, axis, yaw) in arch_sides:
        # 5 Chunky Voussoir Arch Stones forming a smooth, regal temple arch between the pillar capitals!
        n_v = 5
        for k in range(n_v):
            u = (k / float(n_v - 1)) * 2.0 - 1.0  # -1 .. +1
            span = u * 3.15
            arch_z = 15.68 + 1.18 * (1.0 - u * u)
            tilt = -u * 0.26
            pos = mid + axis * span + Vector((0, 0, arch_z))
            is_key = (k == 2)
            bw = 1.90 if is_key else 1.82
            bd = 2.02 if is_key else 1.78
            bh = 1.85 if is_key else 1.50
            rot = (0.0, tilt, yaw) if abs(yaw) < 0.1 else (tilt, 0.0, yaw)
            add_beveled_box(bm, pos, (bw, bd, bh), rot_euler=rot, bevel=0.12, mat_index=2 if is_key else 0)

    # E) Majestic Stepped Temple Roof Crown & Prehistoric Sun-Crest Finial (Z = 17.2 .. 21.4)!
    add_beveled_box(bm, Vector((0, 0, 17.55)), (8.2, 8.2, 1.15), bevel=0.16, mat_index=1)
    add_beveled_prism(bm, Vector((0, 0, 18.65)), 4.60, 3.60, 1.25, sides=8, yaw=math.pi/8, bevel=0.14, mat_index=0)
    add_beveled_prism(bm, Vector((0, 0, 19.65)), 3.05, 2.10, 0.95, sides=8, yaw=math.pi/8, bevel=0.12, mat_index=2)
    # Stylized Prehistoric Sun-Disc / Dino-Crest Crown atop the Shrine (staggered Y depth -> ZERO coplanar black bake!)
    add_beveled_prism(bm, Vector((0, 0, 20.52)), 1.50, 0.95, 1.02, sides=8, yaw=math.pi/8, bevel=0.10, mat_index=1)
    for ray_i in range(-2, 3):
        ang = ray_i * 0.38
        rlen = 1.60 if ray_i == 0 else (1.32 if abs(ray_i) == 1 else 1.05)
        rdepth = 0.78 if ray_i == 0 else (0.64 if abs(ray_i) == 1 else 0.50)  # staggered Y prevents coplanar bake!
        rx = math.sin(ang) * 1.32
        rz = 20.55 + math.cos(ang) * 1.18
        add_beveled_box(bm, Vector((rx, 0, rz)), (0.50, rdepth, rlen), rot_euler=(0, ang, 0), bevel=0.07, mat_index=2)

    # Strict Ground Safety Clamp (MIN Z = 0.0000!)
    for v in bm.verts:
        if v.co.z < 0.0:
            v.co.z = 0.0

    obj_stone = make_obj_from_bm("Totem_CarvedStone", bm, col, smooth=True, weighted_normal=True)

    def make_stone_mat(name, col_lo, col_hi, ao_col, rough=0.72):
        m = bpy.data.materials.new(name)
        nt = m.node_tree
        ns, ls = nt.nodes, nt.links
        bsdf = ns.get("Principled BSDF")
        bsdf.inputs["Roughness"].default_value = rough

        tc = ns.new("ShaderNodeTexCoord")
        geom = ns.new("ShaderNodeNewGeometry")
        nsep = ns.new("ShaderNodeSeparateXYZ")
        ls.new(geom.outputs["Normal"], nsep.inputs["Vector"])

        # Painterly large stone block tonal variation
        vor = ns.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 0.45
        vor.inputs["Randomness"].default_value = 0.85
        ls.new(tc.outputs["Object"], vor.inputs["Vector"])

        r_col = ns.new("ShaderNodeValToRGB")
        r_col.color_ramp.elements[0].position = 0.20
        r_col.color_ramp.elements[0].color = hex_rgba(col_lo)
        r_col.color_ramp.elements[1].position = 0.80
        r_col.color_ramp.elements[1].color = hex_rgba(col_hi)
        ls.new(vor.outputs["Color"], r_col.inputs["Fac"])

        # Warm sunlit top bevel catchlight
        m_up = ns.new("ShaderNodeMapRange")
        m_up.clamp = True
        m_up.inputs["From Min"].default_value = 0.55
        m_up.inputs["From Max"].default_value = 0.88
        ls.new(nsep.outputs["Z"], m_up.inputs["Value"])

        mx_up = ns.new("ShaderNodeMix")
        mx_up.data_type = 'RGBA'
        mx_up.inputs["B"].default_value = hex_rgba("#F3E1BE")
        ls.new(m_up.outputs["Result"], mx_up.inputs["Factor"])
        ls.new(r_col.outputs["Color"], mx_up.inputs["A"])

        # Deep carved temple crevice AO!
        ao = ns.new("ShaderNodeAmbientOcclusion")
        ao.samples = 16
        ao.inputs["Distance"].default_value = 2.0
        r_ao = ns.new("ShaderNodeValToRGB")
        r_ao.color_ramp.elements[0].position = 0.14
        r_ao.color_ramp.elements[0].color = hex_rgba(ao_col)
        r_ao.color_ramp.elements[1].position = 0.85
        r_ao.color_ramp.elements[1].color = (1, 1, 1, 1)
        ls.new(ao.outputs["AO"], r_ao.inputs["Fac"])

        mx_ao = ns.new("ShaderNodeMix")
        mx_ao.data_type = 'RGBA'
        mx_ao.blend_type = 'MULTIPLY'
        mx_ao.inputs["Factor"].default_value = 0.56
        ls.new(mx_up.outputs["Result"], mx_ao.inputs["A"])
        ls.new(r_ao.outputs["Color"], mx_ao.inputs["B"])
        ls.new(mx_ao.outputs["Result"], bsdf.inputs["Base Color"])
        return m

    obj_stone.data.materials.append(make_stone_mat("Mat_TotemSandstone",  "#C49769", "#E0C090", "#583924", rough=0.72))
    obj_stone.data.materials.append(make_stone_mat("Mat_TotemTerracotta", "#9E6642", "#C48456", "#4A2B1A", rough=0.70))
    obj_stone.data.materials.append(make_stone_mat("Mat_TotemCreamTrim",  "#DFC69C", "#F4E2BE", "#7A583B", rough=0.66))

    bake_procedural_to_png(obj_stone, "Totem_CarvedStone_Albedo", res=1024, samples=16, roughness=0.70, supersample=2)
    return obj_stone


# ---------------------------------------------------------------------------
# 2. Antique Bronze Braziers, Sun-Halo Ring, Lush Moss & Climbing Vines (Totem_BronzeAndMoss)
# ---------------------------------------------------------------------------

def add_bronze_brazier(bm, pos, bronze_mat=0, gold_mat=1):
    """Ornate hammered antique-bronze chalice bowl atop each corner pillar cradling an accent crystal!"""
    segs = 10
    prof = [
        (0.68, -0.35),
        (0.88, -0.10),
        (0.70,  0.18),
        (1.22,  0.52),
        (1.48,  0.96),
        (1.38,  1.10),
        (1.08,  0.95),
        (0.60,  0.58),
    ]
    rings = [
        [pos + Vector((math.cos(2*math.pi*s/segs)*r, math.sin(2*math.pi*s/segs)*r, z)) for s in range(segs)]
        for (r, z) in prof
    ]
    add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=bronze_mat)
    for k in range(4):
        a = k * math.pi / 2.0 + math.pi / 4.0
        rp = pos + Vector((math.cos(a) * 1.42, math.sin(a) * 1.42, 0.85))
        add_ellipsoid(bm, rp, (0.16, 0.16, 0.16), u_segs=6, v_segs=4, mat_index=gold_mat)


def add_climbing_vine(bm, pts_ctrl, n_leaves=6, stem_mat=2, leaf_mat=3):
    pts = eval_catmull_rom(pts_ctrl, samples_per_seg=2)
    n_p = len(pts)
    rads = [0.16 - 0.06 * (i / float(n_p - 1)) for i in range(n_p)]
    add_watertight_tube(bm, pts, rads, segs=5, domed_ends=True, mat_index=stem_mat)
    for k in range(n_leaves):
        u = 0.14 + 0.78 * (k / float(max(1, n_leaves - 1)))
        idx = min(n_p - 2, int(u * (n_p - 1)))
        base = pts[idx]
        t = (pts[idx + 1] - pts[max(0, idx - 1)]).normalized()
        out_dir = Vector((base.x, base.y, 0.0)).normalized()
        side = t.cross(out_dir).normalized()
        sgn = 1.0 if (k % 2 == 0) else -1.0
        ld = (out_dir * 0.62 + side * sgn * 0.65 + Vector((0, 0, -0.22))).normalized()
        l_pts = [base, base + ld * 0.45, base + ld * 0.92 - Vector((0, 0, 0.10))]
        add_watertight_tube(bm, l_pts, [(0.11, 0.06), (0.32, 0.10), (0.09, 0.05)], segs=5, domed_ends=True, mat_index=leaf_mat)


def build_bronze_and_moss(col):
    bm = bmesh.new()
    # mat_index:
    # 0 = Warm Antique Bronze (#9B6232)
    # 1 = Polished Sanctuary Gold-Brass (#E8B143)
    # 2 = Deep Lush Moss / Vine Stem (#3C9642)
    # 3 = Sunlit Meadow Leaf / Moss Highlight (#7EE068)
    # 4 = Warm Base Pebble (#D8B88A)

    # A) 4 Corner Antique-Bronze Brazier Bowls + Studded Pillar Bronze Straps!
    for (px, py) in PILLAR_XY:
        add_bronze_brazier(bm, Vector((px, py, BRAZIER_Z)), bronze_mat=0, gold_mat=1)
        # Decorative gold-brass collar bands around each pillar (slightly wider than stone drums -> ZERO coplanar bake!)
        for bz in (4.05, 13.85):
            add_beveled_prism(bm, Vector((px, py, bz)), 1.56, 1.56, 0.36, sides=8, yaw=math.pi/8, bevel=0.05, mat_index=0)
            for k in range(4):
                a = k * math.pi / 2.0 + math.pi / 4.0
                add_ellipsoid(bm, Vector((px + math.cos(a)*1.54, py + math.sin(a)*1.54, bz)), (0.14, 0.14, 0.14), u_segs=6, v_segs=4, mat_index=1)

    # B) Ornate Concentric Carved Gold-Brass Astrolabe Weather Ring framing WeatherHeroCore!
    n_ring = 20
    ring_r = 3.15
    rot_m = Euler((math.radians(24), math.radians(-16), 0.0), 'XYZ').to_matrix().to_4x4()
    ring_pts = [
        CORE_CENTER + (rot_m @ Vector((math.cos(2*math.pi*i/n_ring)*ring_r, math.sin(2*math.pi*i/n_ring)*ring_r, 0.0)))
        for i in range(n_ring)
    ]
    add_watertight_tube(bm, ring_pts, [(0.20, 0.14)] * n_ring, segs=6, domed_ends=False, mat_index=1, close_loop=True)
    for k in range(4):
        a = k * math.pi / 2.0
        sp = CORE_CENTER + (rot_m @ Vector((math.cos(a)*ring_r, math.sin(a)*ring_r, 0.0)))
        add_ellipsoid(bm, sp, (0.34, 0.34, 0.34), u_segs=6, v_segs=4, mat_index=1)

    n_h = 16
    halo_pts = [Vector((math.cos(2*math.pi*i/n_h)*2.15, math.sin(2*math.pi*i/n_h)*2.15, 5.22)) for i in range(n_h)]
    add_watertight_tube(bm, halo_pts, [0.16] * n_h, segs=6, domed_ends=False, mat_index=0, close_loop=True)

    # C) Lush Stylized Moss Cushions draping organically over the Shrine Cornice & Dais Corners!
    moss_clusters = [
        (Vector((-3.4, -4.4, 17.95)), (1.55, 1.15, 0.58)),
        (Vector((-2.2, -4.6, 17.75)), (1.10, 0.95, 0.48)),
        (Vector(( 3.3, -4.4, 17.90)), (1.40, 1.05, 0.54)),
        (Vector(( 4.2,  3.8, 17.85)), (1.55, 1.20, 0.56)),
        (Vector((-3.8,  4.2, 17.88)), (1.45, 1.15, 0.55)),
        (Vector((-6.3, -4.4, 2.42)), (1.15, 0.95, 0.42)),
        (Vector(( 6.3, -4.4, 2.42)), (1.05, 0.90, 0.38)),
        (Vector((-6.3,  4.4, 2.42)), (1.10, 0.95, 0.40)),
        (Vector(( 6.3,  4.4, 2.42)), (1.15, 0.95, 0.42)),
    ]
    for (mp, mr) in moss_clusters:
        add_ellipsoid(bm, mp, mr, rot_euler=(0.05, -0.05, mp.x), u_segs=7, v_segs=5, mat_index=2)
        add_ellipsoid(bm, mp + Vector((0.35, -0.25, mr[2]*0.32)), (mr[0]*0.65, mr[1]*0.62, mr[2]*0.68), u_segs=6, v_segs=4, mat_index=3)

    # D) 2 Graceful Climbing Prehistoric Vines spiralling up the front-left & back-right pillars!
    add_climbing_vine(bm, [
        Vector((-5.95, -4.60, 2.45)),
        Vector((-6.05, -3.40, 5.20)),
        Vector((-4.60, -3.10, 8.20)),
        Vector((-3.25, -4.60, 11.40)),
        Vector((-4.60, -5.95, 14.20)),
    ], n_leaves=7, stem_mat=2, leaf_mat=3)
    add_climbing_vine(bm, [
        Vector(( 5.95,  4.60, 2.45)),
        Vector(( 6.05,  3.40, 5.30)),
        Vector(( 4.60,  3.15, 8.40)),
        Vector(( 3.30,  4.60, 11.60)),
        Vector(( 4.60,  5.95, 14.30)),
    ], n_leaves=7, stem_mat=2, leaf_mat=3)

    # E) Cozy Sandstone Base Pebbles tucked around the entrance steps (clamped Z >= 0.0!)
    pebbles = [
        (Vector((-3.75, -10.10, 0.28)), (0.65, 0.55, 0.36)),
        (Vector((-4.50, -9.60,  0.20)), (0.42, 0.38, 0.26)),
        (Vector(( 3.75, -10.05, 0.28)), (0.62, 0.52, 0.34)),
        (Vector(( 4.45, -9.55,  0.19)), (0.40, 0.36, 0.25)),
    ]
    for (pp, pr) in pebbles:
        add_ellipsoid(bm, pp, pr, rot_euler=(0.04, -0.05, pp.x), u_segs=8, v_segs=5, mat_index=4, clamp_z_min=0.0)

    for v in bm.verts:
        if v.co.z < 0.0:
            v.co.z = 0.0

    obj_bm = make_obj_from_bm("Totem_BronzeAndMoss", bm, col, smooth=True)

    def detail_mat(name, col_hex, ao_hex, rough=0.45, metallic=0.0, coat=0.0):
        m = bpy.data.materials.new(name)
        nt = m.node_tree
        ns, ls = nt.nodes, nt.links
        bsdf = ns.get("Principled BSDF")
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metallic
        if "Coat Weight" in bsdf.inputs and coat > 0.0:
            bsdf.inputs["Coat Weight"].default_value = coat
        ao = ns.new("ShaderNodeAmbientOcclusion")
        ao.samples = 12
        ao.inputs["Distance"].default_value = 1.1
        ar = ns.new("ShaderNodeValToRGB")
        ar.color_ramp.elements[0].position = 0.14
        ar.color_ramp.elements[0].color = hex_rgba(ao_hex)
        ar.color_ramp.elements[1].position = 0.86
        ar.color_ramp.elements[1].color = (1, 1, 1, 1)
        ls.new(ao.outputs["AO"], ar.inputs["Fac"])
        mx = ns.new("ShaderNodeMix")
        mx.data_type = 'RGBA'
        mx.blend_type = 'MULTIPLY'
        mx.inputs["Factor"].default_value = 0.38
        mx.inputs["A"].default_value = hex_rgba(col_hex)
        ls.new(ar.outputs["Color"], mx.inputs["B"])
        ls.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
        return m

    obj_bm.data.materials.append(detail_mat("Mat_AntiqueBronze", "#9E6434", "#4D2B12", rough=0.38, metallic=0.25))
    obj_bm.data.materials.append(detail_mat("Mat_GoldBrass",     "#F2BC46", "#9E6716", rough=0.30, metallic=0.30, coat=0.25))
    obj_bm.data.materials.append(detail_mat("Mat_ShrineMoss",    "#3F9D46", "#21592A", rough=0.56))
    obj_bm.data.materials.append(detail_mat("Mat_ShrineLeaf",    "#82E46C", "#39883C", rough=0.44))
    obj_bm.data.materials.append(detail_mat("Mat_StepPebble",    "#DBC096", "#876A49", rough=0.70))

    bake_procedural_to_png(obj_bm, "Totem_BronzeAndMoss_Albedo", res=1024, samples=16, roughness=0.44, coat=0.14, supersample=2)
    return obj_bm


# ---------------------------------------------------------------------------
# 3. Floating Central Hero Crystal (WeatherHeroCore — Separate Luau-Animated MeshPart!)
# ---------------------------------------------------------------------------

def add_crystal_prism(bm, base_pos, axis_dir, length, radius, double_terminated=False, segs=6, mat_index=0):
    d = axis_dir.normalized()
    ref = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    s1 = d.cross(ref).normalized()
    s2 = d.cross(s1).normalized()
    if double_terminated:
        prof = [
            (-0.50, 0.05),
            (-0.34, 0.56),
            (-0.18, 0.96),
            ( 0.00, 1.04),
            ( 0.20, 0.94),
            ( 0.36, 0.54),
            ( 0.50, 0.05),
        ]
    else:
        prof = [
            (0.00, 0.84),
            (0.18, 1.00),
            (0.72, 0.86),
            (0.92, 0.38),
            (1.00, 0.05),
        ]
    rings = []
    for (t, rf) in prof:
        p = base_pos + d * (t * length)
        ring = [
            p + s1 * (math.cos(2 * math.pi * i / segs) * radius * rf)
              + s2 * (math.sin(2 * math.pi * i / segs) * radius * rf)
            for i in range(segs)
        ]
        rings.append(ring)
    add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=mat_index)


def build_weather_hero_core(col):
    bm = bmesh.new()
    # Majestic 8-sided double-terminated prehistoric Sun-Amber core + 4 orbiting mini crystal satellites fused into core!
    add_crystal_prism(bm, CORE_CENTER, Vector((0, 0, 1)), length=6.2, radius=1.75, double_terminated=True, segs=8, mat_index=0)
    for k in range(4):
        a = k * math.pi / 2.0 + math.pi / 4.0
        off = Vector((math.cos(a) * 1.35, math.sin(a) * 1.35, -0.35 if k % 2 == 0 else 0.35))
        tilt = Vector((math.cos(a) * 0.22, math.sin(a) * 0.22, 1.0)).normalized()
        add_crystal_prism(bm, CORE_CENTER + off, tilt, length=2.45, radius=0.52, double_terminated=True, segs=6, mat_index=0)

    obj_core = make_obj_from_bm("WeatherHeroCore", bm, col, smooth=False)  # Crisp faceted crystal planes!

    mat = bpy.data.materials.new("Mat_WeatherCore_Proc")
    nt = mat.node_tree
    ns, ls = nt.nodes, nt.links
    bsdf = ns.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.16
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.65

    tc = ns.new("ShaderNodeTexCoord")
    sep = ns.new("ShaderNodeSeparateXYZ")
    ls.new(tc.outputs["Object"], sep.inputs["Vector"])
    mr = ns.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["From Min"].default_value = 7.2
    mr.inputs["From Max"].default_value = 13.2
    ls.new(sep.outputs["Z"], mr.inputs["Value"])

    cr = ns.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.10
    cr.color_ramp.elements[0].color = hex_rgba("#FF9B24")  # Rich glowing amber base
    cr.color_ramp.elements[1].position = 0.90
    cr.color_ramp.elements[1].color = hex_rgba("#FFF29A")  # Luminous sunlit crystal crown!
    em = cr.color_ramp.elements.new(0.50)
    em.color = hex_rgba("#FFD047")
    ls.new(mr.outputs["Result"], cr.inputs["Fac"])
    ls.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    obj_core.data.materials.append(mat)
    bake_procedural_to_png(obj_core, "WeatherHeroCore_Albedo", res=512, samples=14, roughness=0.18, coat=0.65, supersample=2)
    return obj_core


# ---------------------------------------------------------------------------
# 4. Corner Brazier & Base Flanking Accent Crystals (WeatherAccentCrystal — Separate MeshPart!)
# ---------------------------------------------------------------------------

def build_weather_accent_crystals(col):
    bm = bmesh.new()

    # A) 4 Corner Brazier 3-Shard Crystal Clusters nestled inside the 4 bronze bowls!
    for (px, py) in PILLAR_XY:
        base = Vector((px, py, BRAZIER_Z + 0.55))
        out = Vector((px, py, 0.0)).normalized()
        side = Vector((-out.y, out.x, 0.0))
        add_crystal_prism(bm, base, Vector((0, 0, 1)), length=2.45, radius=0.52, double_terminated=False, segs=6, mat_index=0)
        add_crystal_prism(bm, base + out*0.32 + side*0.26, (out*0.36 + side*0.28 + Vector((0,0,0.9))).normalized(), length=1.65, radius=0.36, double_terminated=False, segs=6, mat_index=0)
        add_crystal_prism(bm, base - side*0.34, (-side*0.38 + out*0.18 + Vector((0,0,0.9))).normalized(), length=1.45, radius=0.32, double_terminated=False, segs=6, mat_index=0)

    # B) 2 Lush Stylized Crystal Clusters flanking the Front Entrance Steps (cleanly outside wider Dais!)
    for sgn in (-1.0, 1.0):
        cb = Vector((sgn * 7.85, -7.85, 0.0))
        out = Vector((sgn * 0.6, -0.8, 0.0)).normalized()
        side = Vector((-out.y, out.x, 0.0))
        add_crystal_prism(bm, cb, (out*0.12 + Vector((0,0,1))).normalized(), length=3.65, radius=0.78, double_terminated=False, segs=6, mat_index=0)
        add_crystal_prism(bm, cb + side*0.65, (side*0.35 + out*0.20 + Vector((0,0,0.92))).normalized(), length=2.55, radius=0.54, double_terminated=False, segs=6, mat_index=0)
        add_crystal_prism(bm, cb - side*0.62 + out*0.25, (-side*0.32 + out*0.35 + Vector((0,0,0.88))).normalized(), length=2.15, radius=0.48, double_terminated=False, segs=6, mat_index=0)

    for v in bm.verts:
        if v.co.z < 0.0:
            v.co.z = 0.0

    obj_ac = make_obj_from_bm("WeatherAccentCrystal", bm, col, smooth=False)

    mat = bpy.data.materials.new("Mat_WeatherAccent_Proc")
    nt = mat.node_tree
    ns, ls = nt.nodes, nt.links
    bsdf = ns.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.20
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.55

    geom = ns.new("ShaderNodeNewGeometry")
    nsep = ns.new("ShaderNodeSeparateXYZ")
    ls.new(geom.outputs["Normal"], nsep.inputs["Vector"])
    mr = ns.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["From Min"].default_value = -0.2
    mr.inputs["From Max"].default_value = 0.9
    ls.new(nsep.outputs["Z"], mr.inputs["Value"])

    cr = ns.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.15
    cr.color_ramp.elements[0].color = hex_rgba("#2EBDE0")  # Crisp Sanctuary crystal-turquoise base
    cr.color_ramp.elements[1].position = 0.85
    cr.color_ramp.elements[1].color = hex_rgba("#A8F7FF")  # Bright sunlit cyan highlight!
    ls.new(mr.outputs["Result"], cr.inputs["Fac"])
    ls.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    obj_ac.data.materials.append(mat)
    bake_procedural_to_png(obj_ac, "WeatherAccentCrystal_Albedo", res=512, samples=14, roughness=0.20, coat=0.55, supersample=2)
    return obj_ac


# ---------------------------------------------------------------------------
# Audit, Export, 4-Angle QC Sheet, Side-by-Side (Baby T-Rex + Egg Nest!) & FBX Verify
# ---------------------------------------------------------------------------

def run_roblox_audit(parts, tag="v1"):
    bpy.context.view_layer.update()
    print("\n" + "=" * 72)
    print(f"ROBLOX 3D QUALITY AUDIT — Asset #06: Weather_Totem_Shrine ({tag})")
    print("=" * 72)
    total_tris, total_verts, total_nm, total_za = 0, 0, 0, 0
    min_co = Vector((1e9, 1e9, 1e9))
    max_co = Vector((-1e9, -1e9, -1e9))
    for obj in parts:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        tris, verts = len(bm.faces), len(bm.verts)
        nm = sum(1 for e in bm.edges if not e.is_manifold)
        za = sum(1 for f in bm.faces if f.calc_area() < 1e-8)
        bm.free()
        for v in obj.data.vertices:
            wc = obj.matrix_world @ v.co
            min_co.x = min(min_co.x, wc.x); min_co.y = min(min_co.y, wc.y); min_co.z = min(min_co.z, wc.z)
            max_co.x = max(max_co.x, wc.x); max_co.y = max(max_co.y, wc.y); max_co.z = max(max_co.z, wc.z)
        total_tris += tris; total_verts += verts; total_nm += nm; total_za += za
        print(f"  - {obj.name:22s} | Tris: {tris:5d} | Verts: {verts:5d} | NonManifold: {nm:3d} | ZeroArea: {za:2d}")
    dims = max_co - min_co
    print("-" * 72)
    print(f"  TOTAL TRIANGLES   : {total_tris} (Hero Landmark Target <= 10,000 | Roblox Max: 20,000)")
    print(f"  TOTAL VERTICES    : {total_verts}")
    print(f"  NON-MANIFOLD EDGES: {total_nm} (Target: 0)")
    print(f"  ZERO-AREA FACES   : {total_za} (Target: 0)")
    print(f"  BBOX (Studs WxDxH): {dims.x:.3f} x {dims.y:.3f} x {dims.z:.3f} studs")
    print(f"  MIN Z (Ground)    : {min_co.z:.4f} studs (Target: 0.0000)")
    print("=" * 72 + "\n")


def export_all(root, parts):
    bpy.ops.file.pack_all()
    blend_path = os.path.join(OUT_DIR, "Weather_Totem_Shrine.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[EXPORT] Saved .blend: {blend_path}")

    bpy.ops.object.select_all(action='DESELECT')
    root.select_set(True)
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = root

    glb_path = os.path.join(OUT_DIR, "Weather_Totem_Shrine.glb")
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', use_selection=True, export_apply=True, export_yup=True)
    print(f"[EXPORT] Saved .glb: {glb_path}")

    fbx_path = os.path.join(OUT_DIR, "Weather_Totem_Shrine.fbx")
    bpy.ops.export_scene.fbx(
        filepath=fbx_path,
        use_selection=True,
        apply_scale_options='FBX_SCALE_UNITS',
        axis_forward='-Z',
        axis_up='Y',
        bake_anim=False,
        add_leaf_bones=False,
        path_mode='COPY',
        embed_textures=True,
    )
    print(f"[EXPORT] Saved .fbx: {fbx_path}")
    return fbx_path


def setup_qc_studio_and_render(tag="v1"):
    studio_col = get_or_create_collection("QC_Studio")
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 768
    scene.render.resolution_y = 768
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass

    world = bpy.data.worlds.new("QC_World")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = hex_rgba("#D6EEFA")
    bg.inputs["Strength"].default_value = 0.92

    bm_floor = bmesh.new()
    bmesh.ops.create_grid(bm_floor, x_segments=1, y_segments=1, size=90.0)
    bmesh.ops.translate(bm_floor, verts=bm_floor.verts, vec=Vector((0, 0, -0.002)))
    mat_floor = bpy.data.materials.new("QC_FloorMat")
    nt = mat_floor.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 32.0
    chk.inputs["Color1"].default_value = hex_rgba("#F5EFE2")
    chk.inputs["Color2"].default_value = hex_rgba("#E8DFCD")
    nt.links.new(tc.outputs["Object"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])
    obj_floor = make_obj_from_bm("QC_Floor", bm_floor, studio_col, smooth=False)
    obj_floor.data.materials.append(mat_floor)

    def add_light(name, loc, tgt, energy, size, col_hex):
        ld = bpy.data.lights.new(name, type='AREA')
        ld.energy = energy
        ld.size = size
        ld.color = hex_rgba(col_hex)[:3]
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector(tgt) - lo.location).to_track_quat('-Z', 'Y').to_euler()
        link_only(lo, studio_col)

    c = (0.0, 0.0, 10.5)
    add_light("KeyLight",  (-24.0, -28.0, 32.0), c, 12500, 18.0, "#FFF6E3")
    add_light("FillLight", ( 28.0, -18.0, 20.0), c,  5200, 22.0, "#DCF0FF")
    add_light("RimLight",  ( 10.0,  30.0, 26.0), c,  7800, 15.0, "#FFE9C8")

    cam_d = bpy.data.cameras.new("QC_Cam")
    cam_obj = bpy.data.objects.new("QC_Cam", cam_d)
    link_only(cam_obj, studio_col)
    scene.camera = cam_obj

    views = [
        (f"01_hero_front34_{tag}.png", Vector((-20.0, -26.0, 14.5)), Vector((0.0, 0.0, 10.2)), 40),
        (f"02_back34_{tag}.png",       Vector(( 21.0,  26.0, 15.0)), Vector((0.0, 0.0, 10.2)), 40),
        (f"03_front_deadon_{tag}.png", Vector((  0.0, -32.0, 12.5)), Vector((0.0, 0.0, 10.5)), 42),
        (f"04_closeup_core_{tag}.png", Vector(( -8.5, -13.5, 11.8)), Vector((0.0, 0.0, 11.0)), 44),
    ]
    rendered = []
    for fname, loc, tgt, lens in views:
        cam_obj.data.lens = lens
        cam_obj.location = loc
        cam_obj.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
        out_p = os.path.join(QC_DIR, fname)
        scene.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        rendered.append(out_p)

    import numpy as np
    imgs = [bpy.data.images.load(p) for p in rendered]
    w, h = imgs[0].size[0], imgs[0].size[1]
    sheet = np.zeros((h * 2, w * 2, 4), dtype=np.float32)

    def to_arr(im):
        return np.array(im.pixels[:], dtype=np.float32).reshape((h, w, 4))

    sheet[h:2*h, 0:w, :] = to_arr(imgs[0])
    sheet[h:2*h, w:2*w, :] = to_arr(imgs[3])
    sheet[0:h,   0:w, :] = to_arr(imgs[1])
    sheet[0:h,   w:2*w, :] = to_arr(imgs[2])

    out_img = bpy.data.images.new(f"QC_Sheet_{tag}", width=w * 2, height=h * 2, alpha=True)
    out_img.pixels.foreach_set(sheet.ravel())
    sheet_p = os.path.join(QC_DIR, f"qc_sheet_{tag}.png")
    out_img.filepath_raw = sheet_p
    out_img.file_format = 'PNG'
    out_img.save()
    print(f"[QC SHEET] Saved {sheet_p}")

    # 5. Live In-World Hatchery Style-Match Showcase: Baby T-Rex + Prehistoric Egg Nest right in front of the Shrine!
    def append_col(blend_path, col_name, loc, scale=1.0, yaw_deg=0.0):
        if not os.path.exists(blend_path):
            return
        with bpy.data.libraries.load(blend_path, link=False) as (df, dt):
            if col_name in df.collections:
                dt.collections = [col_name]
        for ca in dt.collections:
            if ca:
                scene.collection.children.link(ca)
                for o in ca.objects:
                    if o.parent is None:
                        o.location = Vector(loc)
                        o.scale = Vector((scale, scale, scale))
                        o.rotation_euler = Euler((0.0, 0.0, math.radians(yaw_deg)), 'XYZ')

    append_col(TREX_BLEND, "Baby_TRex_Gardener", (3.2, -12.6, 0.0), scale=1.0, yaw_deg=-22.0)
    append_col(NEST_BLEND, "Prehistoric_Egg_Nest", (-3.8, -13.2, 0.0), scale=1.0, yaw_deg=18.0)

    scene.render.resolution_x = 1080
    scene.render.resolution_y = 960
    cam_obj.data.lens = 38
    cam_obj.location = Vector((-14.5, -34.0, 11.6))
    cam_obj.rotation_euler = (Vector((0.0, -2.0, 9.6)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
    sbs_p = os.path.join(QC_DIR, f"05_style_match_hatchery_{tag}.png")
    scene.render.filepath = sbs_p
    bpy.ops.render.render(write_still=True)
    print(f"[STYLE MATCH] Saved Hatchery Style-Match render: {sbs_p}")


def verify_fbx_roundtrip(fbx_path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fbx_path)
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    tex_ok = 0
    min_z = 1e9
    for m in meshes:
        has_t = any(n.type == 'TEX_IMAGE' and n.image is not None for mat in m.data.materials if mat and mat.node_tree for n in mat.node_tree.nodes)
        if has_t:
            tex_ok += 1
        for v in m.data.vertices:
            min_z = min(min_z, (m.matrix_world @ v.co).z)
    print(f"[FBX VERIFY] {os.path.basename(fbx_path)} | Meshes with Texture: {tex_ok}/{len(meshes)} | MIN Z: {min_z:.4f}")
    assert tex_ok == len(meshes) and len(meshes) == 4, "FBX texture verify failed!"
    assert abs(min_z) < 0.01, f"FBX MIN Z drift: {min_z}"


def main():
    clear_scene()
    col = get_or_create_collection("Weather_Totem_Shrine")
    root = bpy.data.objects.new("Weather_Totem_Shrine", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 1.5
    link_only(root, col)

    obj_stone = build_carved_stone(col)
    obj_bm    = build_bronze_and_moss(col)
    obj_core  = build_weather_hero_core(col)
    obj_acc   = build_weather_accent_crystals(col)

    parts = [obj_stone, obj_bm, obj_core, obj_acc]
    for p in parts:
        p.parent = root
        p.matrix_parent_inverse = root.matrix_world.inverted()

    run_roblox_audit(parts, tag="v3")
    fbx_path = export_all(root, parts)
    setup_qc_studio_and_render(tag="v3")
    verify_fbx_roundtrip(fbx_path)
    print("[DONE] Asset #06 Weather_Totem_Shrine v3 COMPLETE!")


if __name__ == "__main__":
    main()
