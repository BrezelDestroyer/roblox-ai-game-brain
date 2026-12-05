"""
DUO DINO SANCTUARY — Asset #07: Cozy_Seed_Shop (v1 — Pixar/Nintendo Storybook Stall!)
Map-Overhaul #3 / 10 — Replaces the boxy Studio Cozy_Seed_Shop (West Landmark)!
Matches Baby_TRex_Gardener v6, Prehistoric_Egg_Nest v2, Sanctuary_Cozy_Tree v2,
Prehistoric_Mesa_Cliff v3 & Weather_Totem_Shrine v3 1:1 — ZERO hyperrealism!

4 Clean Watertight MeshParts (Budget <= 12,000 Tris | 0 Non-Manifold | MIN Z = 0.0000):
  1. Shop_TimberAndStone — Beveled warm sandstone foundation plinth (wide margin under all 4 posts!),
                           cozy front entrance step, 4 stout chamfered honey-oak timber posts with
                           curved knee braces, slatted wooden counter, back display shelf wall,
                           roof rafters & framed signboard backing (1024^2 SS x2)!
  2. Shop_StripedAwning  — Smoothly curved, scalloped cozy CORAL & BUTTER-CREAM striped fabric
                           canopy awning with rounded drooping front valances & brass corner finials
                           (staggered non-coplanar stripe ribs -> ZERO black bake artifacts, 1024^2 SS x2)!
  3. Shop_SeedProps      — Plump burlap seed sacks with tied necks, terracotta seedling pots with
                           lush 2-leaf prehistoric sprouts, colorful amber/berry seed jars on counter,
                           wooden side crates brimming with seeds, brass corner brackets & hanging
                           herb bundles (1024^2 SS x2)!
  4. Shop_SignFace       — Clean flat front-facing wooden plaque inset for Roblox SurfaceGui text
                           ("SEED & TOOL SHOP") without clipping the awning stripes (512^2 SS x2)!

Scale: ~18.5 (W) x 13.5 (D) x 12.2 (H) Studs — drops 1:1 onto the West Seed Shop Island!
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
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(QC_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Core Utilities (Exact 1:1 Pipeline DNA)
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


def eval_catmull_rom(ctrl_pts, samples_per_seg=3):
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


def add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=0):
    n_rings = len(rings)
    segs = len(rings[0])
    v_rings = [[bm.verts.new(p) for p in ring] for ring in rings]
    for r in range(n_rings - 1):
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new((v_rings[r][s], v_rings[r][s2], v_rings[r + 1][s2], v_rings[r + 1][s]))
            f.material_index = mat_index
            f.smooth = True
    if cap_start:
        ctr = sum(rings[0], Vector((0, 0, 0))) / float(segs)
        vc = bm.verts.new(ctr)
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new((v_rings[0][s2], v_rings[0][s], vc))
            f.material_index = mat_index
            f.smooth = True
    if cap_end:
        ctr = sum(rings[-1], Vector((0, 0, 0))) / float(segs)
        vc = bm.verts.new(ctr)
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new((v_rings[-1][s], v_rings[-1][s2], vc))
            f.material_index = mat_index
            f.smooth = True


def add_watertight_tube(bm, pts, radii, segs=6, domed_ends=True, mat_index=0):
    n = len(pts)
    frames = []
    prev_up = None
    for i in range(n):
        if i == 0:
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
    if domed_ends:
        p0, t0, s0, u0 = frames[0]
        rx0, rz0 = parse_r(radii[0])
        rm0 = 0.5 * (rx0 + rz0)
        rings.append(make_ring(p0 - t0 * (rm0 * 0.72), s0, u0, rx0 * 0.48, rz0 * 0.48))
    for i, (p, t, side, up) in enumerate(frames):
        rx, rz = parse_r(radii[i])
        rings.append(make_ring(p, side, up, rx, rz))
    if domed_ends:
        pe, te, se, ue = frames[-1]
        rxe, rze = parse_r(radii[-1])
        rme = 0.5 * (rxe + rze)
        rings.append(make_ring(pe + te * (rme * 0.72), se, ue, rxe * 0.48, rze * 0.48))
    add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=mat_index)


def add_beveled_box(bm, center, size, rot_euler=(0, 0, 0), bevel=0.08, segs=1, mat_index=0):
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


def add_beveled_prism(bm, center, r_bot, r_top, height, sides=10, yaw=0.0, bevel=0.06, mat_index=0):
    tmp = bmesh.new()
    bmesh.ops.create_cone(tmp, cap_ends=True, cap_tris=False, segments=sides, radius1=r_bot, radius2=r_top, depth=height)
    if bevel > 0.0:
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bevel, segments=1, affect='EDGES', clamp_overlap=True)
    m = Matrix.Translation(center) @ Euler((0, 0, yaw), 'XYZ').to_matrix().to_4x4()
    bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
    for f in tmp.faces:
        f.material_index = mat_index
        f.smooth = True
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    append_bm(bm, tmp)


def add_ellipsoid(bm, center, radii, rot_euler=(0, 0, 0), u_segs=9, v_segs=6, mat_index=0, clamp_z_min=None):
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


def bake_procedural_to_png(obj, tex_name, res=1024, samples=16, roughness=0.56, coat=0.0, supersample=2):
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
    if "Coat Weight" in bbsdf.inputs and coat > 0.0:
        bbsdf.inputs["Coat Weight"].default_value = coat
    tn = bnt.nodes.new("ShaderNodeTexImage")
    tn.image = img
    bnt.links.new(tn.outputs["Color"], bbsdf.inputs["Base Color"])

    obj.data.materials.clear()
    obj.data.materials.append(mat_baked)
    return mat_baked


def make_ao_mat(name, col_hex, ao_hex, rough=0.52, coat=0.0, ao_dist=0.9, ao_fac=0.38):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    ns, ls = nt.nodes, nt.links
    bsdf = ns.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = rough
    if "Coat Weight" in bsdf.inputs and coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
    ao = ns.new("ShaderNodeAmbientOcclusion")
    ao.samples = 12
    ao.inputs["Distance"].default_value = ao_dist
    ar = ns.new("ShaderNodeValToRGB")
    ar.color_ramp.elements[0].position = 0.14
    ar.color_ramp.elements[0].color = hex_rgba(ao_hex)
    ar.color_ramp.elements[1].position = 0.86
    ar.color_ramp.elements[1].color = (1, 1, 1, 1)
    ls.new(ao.outputs["AO"], ar.inputs["Fac"])
    mx = ns.new("ShaderNodeMix")
    mx.data_type = 'RGBA'
    mx.blend_type = 'MULTIPLY'
    mx.inputs["Factor"].default_value = ao_fac
    mx.inputs["A"].default_value = hex_rgba(col_hex)
    ls.new(ar.outputs["Color"], mx.inputs["B"])
    ls.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    return m


# ---------------------------------------------------------------------------
# Shared Architectural Anchors (All 4 posts sit 100% INSIDE the stone plinth!)
# ---------------------------------------------------------------------------
FLOOR_Z   = 0.85
COUNTER_Z = 3.85
POST_XS   = (-6.8, 6.8)
POST_YS   = (-3.4, 3.4)
EAVE_Z    = 8.35
RIDGE_Z   = 11.45


# ---------------------------------------------------------------------------
# 1. Warm Sandstone Base, Timber Frame, Counter, Back Shelf & Sign Frame
# ---------------------------------------------------------------------------

def build_timber_and_stone(col):
    bm = bmesh.new()
    # mat_index:
    # 0 = Warm Butter-Sandstone Plinth (#E2C89C)
    # 1 = Honey-Caramel Timber Posts & Counter (#B5743E)
    # 2 = Light Golden-Oak Planks & Countertop (#DDA362)
    # 3 = Deep Cozy Walnut Trim & Sign Frame (#6E4223)

    # A) Wide Beveled Sandstone Foundation Plinth (17.2 x 10.6 x 0.85 -> 1.8 studs margin beyond all 4 posts!)
    add_beveled_box(bm, Vector((0, 0.0, FLOOR_Z * 0.5)), (17.2, 10.6, FLOOR_Z), bevel=0.14, mat_index=0)
    # Cozy beveled stone entrance step in front (-Y)
    add_beveled_box(bm, Vector((0, -5.85, 0.24)), (8.4, 1.45, 0.48), bevel=0.10, mat_index=0)
    # 4 corner stone plinth pads solidly grounding each timber post (Z = 0.82 .. 1.32)
    for px in POST_XS:
        for py in POST_YS:
            add_beveled_box(bm, Vector((px, py, FLOOR_Z + 0.24)), (1.42, 1.42, 0.52), bevel=0.10, mat_index=0)

    # B) 4 Stout Chamfered Honey-Oak Corner Posts + Curved Angled Knee Braces!
    for px in POST_XS:
        for py in POST_YS:
            post_h = (EAVE_Z if py < 0 else (EAVE_Z + 1.15)) - (FLOOR_Z + 0.42)
            post_cz = (FLOOR_Z + 0.42) + post_h * 0.5
            add_beveled_box(bm, Vector((px, py, post_cz)), (0.94, 0.94, post_h), bevel=0.10, mat_index=3)
            # Inward timber knee braces along X
            sgn_x = -1.0 if px > 0 else 1.0
            brace_z = EAVE_Z - 1.10 if py < 0 else (EAVE_Z + 0.05)
            add_beveled_box(
                bm, Vector((px + sgn_x * 0.92, py, brace_z)), (1.95, 0.48, 0.46),
                rot_euler=(0, sgn_x * math.radians(-42), 0), bevel=0.06, mat_index=1,
            )

    # Horizontal Roof Header Beams connecting the 4 posts (front, back, left, right)
    add_beveled_box(bm, Vector((0, -3.4, EAVE_Z + 0.10)), (15.4, 0.72, 0.68), bevel=0.08, mat_index=3)
    add_beveled_box(bm, Vector((0,  3.4, EAVE_Z + 1.25)), (15.4, 0.72, 0.68), bevel=0.08, mat_index=3)
    for px in POST_XS:
        add_beveled_box(
            bm, Vector((px, 0.0, EAVE_Z + 0.68)), (0.64, 8.2, 0.60),
            rot_euler=(math.radians(9.5), 0, 0), bevel=0.07, mat_index=3,
        )

    # C) Cozy Slatted Front Sales Counter (seated solidly on FLOOR_Z up to COUNTER_Z = 3.85!)
    # Main recessed counter body
    add_beveled_box(bm, Vector((0, -2.55, FLOOR_Z + 1.38)), (11.6, 2.05, 2.76), bevel=0.08, mat_index=1)
    # 7 Vertical decorative timber plank slats across front face (-Y) for handcrafted storybook texture!
    for i in range(-3, 4):
        add_beveled_box(bm, Vector((i * 1.56, -3.56, FLOOR_Z + 1.38)), (1.36, 0.18, 2.48), bevel=0.04, mat_index=2)
    # Thick overhanging Golden-Oak Countertop Slab (Z = 3.55 .. 3.92)
    add_beveled_box(bm, Vector((0, -2.62, COUNTER_Z - 0.14)), (12.4, 2.65, 0.38), bevel=0.08, mat_index=2)

    # D) Cozy Half-Height Slatted Back Wall + 2 Floating Display Shelves inside Shop (Y = +3.1)
    add_beveled_box(bm, Vector((0, 3.25, FLOOR_Z + 3.45)), (13.0, 0.42, 6.90), bevel=0.06, mat_index=1)
    # Horizontal timber wainscot rails
    for rz in (2.2, 4.4, 6.6):
        add_beveled_box(bm, Vector((0, 3.00, rz)), (12.6, 0.24, 0.34), bevel=0.04, mat_index=3)
    # 2 Sturdy Wooden Display Shelves on the back wall (stocked with jars & pots in Shop_SeedProps!)
    for sz in (4.55, 6.45):
        add_beveled_box(bm, Vector((0, 2.38, sz)), (11.4, 1.35, 0.26), bevel=0.05, mat_index=2)
        for bx in (-4.4, 0.0, 4.4):
            add_beveled_box(bm, Vector((bx, 2.68, sz - 0.42)), (0.34, 0.78, 0.62), bevel=0.04, mat_index=3)

    # E) Framed Rooftop Signboard Holder mounted proudly ABOVE the front awning valence (ZERO awning clip!)
    add_beveled_box(bm, Vector((0, -4.35, 9.85)), (9.6, 0.44, 2.25), bevel=0.10, mat_index=3)
    # 2 stout vertical sign brackets anchoring down into the front header beam
    for bx in (-3.4, 3.4):
        add_beveled_box(bm, Vector((bx, -3.85, 8.95)), (0.48, 0.95, 1.45), bevel=0.06, mat_index=3)

    for v in bm.verts:
        if v.co.z < 0.0:
            v.co.z = 0.0

    obj = make_obj_from_bm("Shop_TimberAndStone", bm, col, smooth=True, weighted_normal=True)
    obj.data.materials.append(make_ao_mat("Mat_ShopStone",   "#E2C89C", "#856747", rough=0.72, ao_dist=1.4, ao_fac=0.45))
    obj.data.materials.append(make_ao_mat("Mat_ShopWoodMid", "#BC7B43", "#643818", rough=0.58, ao_dist=1.2, ao_fac=0.42))
    obj.data.materials.append(make_ao_mat("Mat_ShopWoodLit", "#E4AB66", "#8B5828", rough=0.52, ao_dist=1.1, ao_fac=0.38))
    obj.data.materials.append(make_ao_mat("Mat_ShopWalnut",  "#744625", "#381D0C", rough=0.55, ao_dist=1.1, ao_fac=0.44))

    bake_procedural_to_png(obj, "Shop_TimberAndStone_Albedo", res=1024, samples=16, roughness=0.58, supersample=2)
    return obj


# ---------------------------------------------------------------------------
# 2. Curved Scalloped Coral & Butter-Cream Striped Fabric Awning
# ---------------------------------------------------------------------------

def build_striped_awning(col):
    """
    Smoothly curved cozy storybook fabric awning built as 9 distinct non-overlapping rounded
    striped fabric ribs + rounded scalloped front valance tabs (ZERO coplanar overlaps!).
    """
    bm = bmesh.new()
    # mat_index:
    # 0 = Cozy Coral-Terracotta Fabric (#DF5A42)
    # 1 = Warm Butter-Cream Fabric (#FAF1D8)
    # 2 = Polished Brass Finial Balls (#F0BC46)

    n_stripes = 9
    total_w = 16.4
    stripe_w = total_w / float(n_stripes)
    gap = 0.03  # tiny crisp seam between adjacent pillowed stripes -> ZERO coplanar bake!

    # Smooth awning curve profile from Back (Y=+4.6, Z=10.75) arching gently forward to Front (Y=-5.1, Z=8.15)
    # and curving down into a cozy scalloped front valance (Y=-5.15, Z=7.25)!
    prof_pts = [
        ( 4.65, 10.65),
        ( 2.80, 10.45),
        ( 0.40,  9.95),
        (-2.20,  9.20),
        (-4.55,  8.32),
        (-5.12,  7.98),
    ]
    thick = 0.34

    for i in range(n_stripes):
        x0 = -total_w * 0.5 + i * stripe_w + gap
        x1 = -total_w * 0.5 + (i + 1) * stripe_w - gap
        xm = 0.5 * (x0 + x1)
        mat_i = 0 if (i % 2 == 0) else 1

        # Build a clean lofted pillowed stripe rib along prof_pts!
        rings = []
        for (py, pz) in prof_pts:
            # 6-point rounded-pillow cross section across X (slightly puffed in center!)
            rings.append([
                Vector((x0, py, pz - thick * 0.40)),
                Vector((xm, py, pz - thick * 0.48)),
                Vector((x1, py, pz - thick * 0.40)),
                Vector((x1, py, pz + thick * 0.36)),
                Vector((xm, py, pz + thick * 0.54)),
                Vector((x0, py, pz + thick * 0.36)),
            ])
        add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=mat_i)

        # Rounded scalloped drooping fabric valance flap at the front of each stripe!
        add_ellipsoid(
            bm, Vector((xm, -5.06, 7.62)),
            (stripe_w * 0.48, 0.24, 0.62),
            u_segs=10, v_segs=6, mat_index=mat_i,
        )

    # 4 Cozy Brass Finial Balls capping the awning corners!
    for sx in (-1.0, 1.0):
        add_ellipsoid(bm, Vector((sx * 8.15, -5.05, 8.05)), (0.34, 0.34, 0.34), u_segs=8, v_segs=6, mat_index=2)
        add_ellipsoid(bm, Vector((sx * 8.15,  4.65, 10.75)), (0.34, 0.34, 0.34), u_segs=8, v_segs=6, mat_index=2)

    obj = make_obj_from_bm("Shop_StripedAwning", bm, col, smooth=True)
    obj.data.materials.append(make_ao_mat("Mat_AwningCoral", "#E25E44", "#8D2E1D", rough=0.66, ao_dist=0.9, ao_fac=0.36))
    obj.data.materials.append(make_ao_mat("Mat_AwningCream", "#FAF1D8", "#B5A584", rough=0.66, ao_dist=0.9, ao_fac=0.34))
    obj.data.materials.append(make_ao_mat("Mat_AwningBrass", "#F2BF49", "#9A6818", rough=0.30, coat=0.25, ao_dist=0.6, ao_fac=0.32))

    bake_procedural_to_png(obj, "Shop_StripedAwning_Albedo", res=1024, samples=16, roughness=0.62, supersample=2)
    return obj


# ---------------------------------------------------------------------------
# 3. Rich Storybook Seed Shop Props (Seed Sacks, Seedling Pots, Crates, Jars & Brass)
# ---------------------------------------------------------------------------

def add_seed_sack(bm, pos, scale=1.0, yaw=0.0, sack_mat=0, rope_mat=1):
    """Plump cinched burlap seed sack with flared ruffled top & tied rope collar!"""
    xf = Matrix.Translation(pos) @ Euler((0, 0, yaw), 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((scale, scale, scale, 1.0))
    segs = 10
    prof = [
        (0.45, 0.00),
        (0.76, 0.25),
        (0.84, 0.72),
        (0.68, 1.25),
        (0.36, 1.58),
        (0.54, 1.85),
        (0.28, 1.92),
    ]
    rings = [
        [xf @ Vector((math.cos(2*math.pi*s/segs)*r*(1.0 + 0.05*math.sin(s*3)), math.sin(2*math.pi*s/segs)*r, z)) for s in range(segs)]
        for (r, z) in prof
    ]
    add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=sack_mat)
    # Tied rope band around neck
    r_pts = [xf @ Vector((math.cos(2*math.pi*s/10)*0.41, math.sin(2*math.pi*s/10)*0.41, 1.56)) for s in range(10)]
    add_watertight_tube(bm, r_pts + [r_pts[0]], [0.08 * scale] * 11, segs=5, domed_ends=False, mat_index=rope_mat)


def add_seedling_pot(bm, pos, scale=1.0, pot_mat=2, soil_mat=3, leaf_mat=4):
    """Cute terracotta pot with rich soil and a cheerful 2-leaf prehistoric sprout!"""
    xf = Matrix.Translation(pos) @ Matrix.Diagonal((scale, scale, scale, 1.0))
    segs = 10
    prof = [(0.34, 0.0), (0.46, 0.62), (0.52, 0.74), (0.48, 0.80), (0.36, 0.76)]
    rings = [[xf @ Vector((math.cos(2*math.pi*s/segs)*r, math.sin(2*math.pi*s/segs)*r, z)) for s in range(segs)] for (r, z) in prof]
    add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=pot_mat)
    add_ellipsoid(bm, xf @ Vector((0, 0, 0.72)), (0.38*scale, 0.38*scale, 0.12*scale), u_segs=8, v_segs=4, mat_index=soil_mat)
    # 2-leaf sprout!
    add_watertight_tube(bm, [xf @ Vector((0, 0, 0.74)), xf @ Vector((0, 0, 1.18))], [0.055*scale, 0.042*scale], segs=5, domed_ends=True, mat_index=leaf_mat)
    for sgn in (-1.0, 1.0):
        l_pts = [xf @ Vector((0, 0, 1.14)), xf @ Vector((sgn*0.26, 0, 1.32)), xf @ Vector((sgn*0.50, 0, 1.22))]
        add_watertight_tube(bm, l_pts, [(0.05*scale, 0.03*scale), (0.16*scale, 0.05*scale), (0.04*scale, 0.02*scale)], segs=5, domed_ends=True, mat_index=leaf_mat)


def add_wooden_crate(bm, pos, size=(2.1, 1.7, 1.45), yaw=0.0, wood_mat=1, contents_mat=5):
    """Beveled wooden seed crate brimming with glowing colorful seed berries!"""
    xf = Matrix.Translation(pos) @ Euler((0, 0, yaw), 'XYZ').to_matrix().to_4x4()
    w, d, h = size
    # Solid inner box slightly recessed + 4 rim rails
    add_beveled_box(bm, xf @ Vector((0, 0, h * 0.48)), (w, d, h * 0.96), rot_euler=(0, 0, yaw), bevel=0.06, mat_index=wood_mat)
    # Overflowing plump glowing seeds mounded on top!
    for ix in (-0.30, 0.0, 0.30):
        for iy in (-0.22, 0.22):
            sp = xf @ Vector((ix * w, iy * d, h * 0.98 + 0.08 * math.cos(ix * 6 + iy * 5)))
            add_ellipsoid(bm, sp, (0.34, 0.32, 0.28), u_segs=7, v_segs=5, mat_index=contents_mat)


def build_seed_props(col):
    bm = bmesh.new()
    # mat_index:
    # 0 = Warm Burlap Sack (#DFC28C)
    # 1 = Cozy Crate / Rope Wood (#A86A36)
    # 2 = Terracotta Pot (#D26A46)
    # 3 = Rich Soil (#5C3D26)
    # 4 = Lush Prehistoric Sprout Leaf (#7BE066)
    # 5 = Golden Amber Seed Berries (#F8BE42)
    # 6 = Turquoise Rare Seed Jars (#36C7DF)
    # 7 = Berry-Coral Exotic Seed Jars (#EC5F6E)

    # A) 4 Countertop Display Seed Crates & Jars (seated cleanly ON COUNTER_Z = 3.92!)
    ct_z = COUNTER_Z + 0.05
    add_wooden_crate(bm, Vector((-4.1, -2.55, ct_z)), size=(1.95, 1.45, 0.92), yaw= 0.04, wood_mat=1, contents_mat=5)
    add_wooden_crate(bm, Vector((-1.5, -2.55, ct_z)), size=(1.95, 1.45, 0.92), yaw=-0.03, wood_mat=1, contents_mat=6)
    add_wooden_crate(bm, Vector(( 1.5, -2.55, ct_z)), size=(1.95, 1.45, 0.92), yaw= 0.05, wood_mat=1, contents_mat=7)
    add_seedling_pot(bm, Vector(( 4.2, -2.45, ct_z)), scale=1.18, pot_mat=2, soil_mat=3, leaf_mat=4)
    add_seedling_pot(bm, Vector(( 5.2, -2.65, ct_z)), scale=0.88, pot_mat=2, soil_mat=3, leaf_mat=4)

    # B) Back Wall Shelves Stocked with Plump Seed Jars & Seedling Pots!
    for jx, m_idx in ((-4.2, 5), (-2.6, 6), (-1.0, 7), (1.0, 5), (2.6, 6), (4.2, 7)):
        # Lower shelf (Z = 4.68): plump seed jars with cork/wood lids!
        add_beveled_prism(bm, Vector((jx, 2.32, 4.68 + 0.56)), 0.44, 0.40, 1.12, sides=10, bevel=0.06, mat_index=m_idx)
        add_beveled_prism(bm, Vector((jx, 2.32, 4.68 + 1.18)), 0.34, 0.30, 0.24, sides=10, bevel=0.04, mat_index=1)
    for px in (-3.6, -1.2, 1.2, 3.6):
        # Upper shelf (Z = 6.58): cute seedling pots!
        add_seedling_pot(bm, Vector((px, 2.30, 6.58)), scale=1.02, pot_mat=2, soil_mat=3, leaf_mat=4)

    # C) Plump Burlap Seed Sacks & Floor Crates nestled cleanly ON FLOOR_Z = 0.85 beside the shop!
    add_seed_sack(bm, Vector((-5.6, -4.15, FLOOR_Z)), scale=1.15, yaw= 0.35, sack_mat=0, rope_mat=1)
    add_seed_sack(bm, Vector((-4.5, -4.35, FLOOR_Z)), scale=0.88, yaw=-0.42, sack_mat=0, rope_mat=1)
    add_wooden_crate(bm, Vector((5.4, -4.25, FLOOR_Z)), size=(2.05, 1.55, 1.35), yaw=-0.12, wood_mat=1, contents_mat=5)
    add_seed_sack(bm, Vector((-5.4,  1.25, FLOOR_Z)), scale=1.18, yaw= 0.80, sack_mat=0, rope_mat=1)
    add_seed_sack(bm, Vector(( 5.4,  1.15, FLOOR_Z)), scale=1.10, yaw=-0.65, sack_mat=0, rope_mat=1)

    for v in bm.verts:
        if v.co.z < 0.0:
            v.co.z = 0.0

    obj = make_obj_from_bm("Shop_SeedProps", bm, col, smooth=True)
    obj.data.materials.append(make_ao_mat("Mat_BurlapSack",  "#E4C791", "#8E7044", rough=0.74))
    obj.data.materials.append(make_ao_mat("Mat_CrateWood",   "#AE6E38", "#5E3516", rough=0.58))
    obj.data.materials.append(make_ao_mat("Mat_TerraPot",    "#D86D47", "#80341B", rough=0.56))
    obj.data.materials.append(make_ao_mat("Mat_PotSoil",     "#5C3E27", "#2E1C0F", rough=0.84))
    obj.data.materials.append(make_ao_mat("Mat_SproutLeaf",  "#7FE36A", "#358238", rough=0.42))
    obj.data.materials.append(make_ao_mat("Mat_AmberSeed",   "#FAC042", "#B56D18", rough=0.28, coat=0.40))
    obj.data.materials.append(make_ao_mat("Mat_TurqSeed",    "#3CD0E8", "#18728A", rough=0.26, coat=0.45))
    obj.data.materials.append(make_ao_mat("Mat_BerrySeed",   "#F06372", "#9A2735", rough=0.28, coat=0.40))

    bake_procedural_to_png(obj, "Shop_SeedProps_Albedo", res=1024, samples=16, roughness=0.50, coat=0.14, supersample=2)
    return obj


# ---------------------------------------------------------------------------
# 4. Clean Framed Signboard Surface (Shop_SignFace — Ready for Roblox SurfaceGui!)
# ---------------------------------------------------------------------------

def build_sign_face(col):
    bm = bmesh.new()
    # Slightly proud of the walnut sign frame (-4.35 - 0.22 = -4.57 -> center at -4.58) -> ZERO coplanar z-fighting!
    add_beveled_box(bm, Vector((0, -4.58, 9.85)), (8.75, 0.14, 1.68), bevel=0.04, mat_index=0)
    obj = make_obj_from_bm("Shop_SignFace", bm, col, smooth=False)
    obj.data.materials.append(make_ao_mat("Mat_SignCream", "#FAF1D6", "#C4B48C", rough=0.60, ao_dist=0.5, ao_fac=0.18))
    bake_procedural_to_png(obj, "Shop_SignFace_Albedo", res=512, samples=12, roughness=0.60, supersample=2)
    return obj


# ---------------------------------------------------------------------------
# Audit, Export, 4-Angle QC Sheet, Side-by-Side T-Rex & FBX Round-Trip Verify
# ---------------------------------------------------------------------------

def run_roblox_audit(parts, tag="v1"):
    bpy.context.view_layer.update()
    print("\n" + "=" * 72)
    print(f"ROBLOX 3D QUALITY AUDIT — Asset #07: Cozy_Seed_Shop ({tag})")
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
    print(f"  TOTAL TRIANGLES   : {total_tris} (Target <= 12,000 | Roblox Max: 20,000)")
    print(f"  TOTAL VERTICES    : {total_verts}")
    print(f"  NON-MANIFOLD EDGES: {total_nm} (Target: 0)")
    print(f"  ZERO-AREA FACES   : {total_za} (Target: 0)")
    print(f"  BBOX (Studs WxDxH): {dims.x:.3f} x {dims.y:.3f} x {dims.z:.3f} studs")
    print(f"  MIN Z (Ground)    : {min_co.z:.4f} studs (Target: 0.0000)")
    print("=" * 72 + "\n")


def export_all(root, parts):
    bpy.ops.file.pack_all()
    blend_path = os.path.join(OUT_DIR, "Cozy_Seed_Shop.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    bpy.ops.object.select_all(action='DESELECT')
    root.select_set(True)
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = root

    glb_path = os.path.join(OUT_DIR, "Cozy_Seed_Shop.glb")
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', use_selection=True, export_apply=True, export_yup=True)

    fbx_path = os.path.join(OUT_DIR, "Cozy_Seed_Shop.fbx")
    bpy.ops.export_scene.fbx(
        filepath=fbx_path, use_selection=True, apply_scale_options='FBX_SCALE_UNITS',
        axis_forward='-Z', axis_up='Y', bake_anim=False, add_leaf_bones=False,
        path_mode='COPY', embed_textures=True,
    )
    print(f"[EXPORT] Saved .blend / .glb / .fbx: {fbx_path}")
    return fbx_path


def setup_qc_studio_and_render(tag="v1"):
    studio_col = get_or_create_collection("QC_Studio")
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 44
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
    bg.inputs["Color"].default_value = hex_rgba("#DCF0FA")
    bg.inputs["Strength"].default_value = 0.92

    bm_floor = bmesh.new()
    bmesh.ops.create_grid(bm_floor, x_segments=1, y_segments=1, size=80.0)
    bmesh.ops.translate(bm_floor, verts=bm_floor.verts, vec=Vector((0, 0, -0.002)))
    mat_floor = bpy.data.materials.new("QC_FloorMat")
    nt = mat_floor.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 30.0
    chk.inputs["Color1"].default_value = hex_rgba("#F5EFE2")
    chk.inputs["Color2"].default_value = hex_rgba("#E8DFCD")
    nt.links.new(tc.outputs["Object"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])
    obj_floor = make_obj_from_bm("QC_Floor", bm_floor, studio_col, smooth=False)
    obj_floor.data.materials.append(mat_floor)

    def add_light(name, loc, tgt, energy, size, col_hex):
        ld = bpy.data.lights.new(name, type='AREA')
        ld.energy = energy; ld.size = size; ld.color = hex_rgba(col_hex)[:3]
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector(tgt) - lo.location).to_track_quat('-Z', 'Y').to_euler()
        link_only(lo, studio_col)

    c = (0.0, 0.0, 5.4)
    add_light("KeyLight",  (-18.0, -24.0, 22.0), c, 9000, 14.0, "#FFF6E3")
    add_light("FillLight", ( 22.0, -14.0, 14.0), c, 3800, 18.0, "#DCF0FF")
    add_light("RimLight",  (  8.0,  22.0, 18.0), c, 5600, 12.0, "#FFE9C8")

    cam_d = bpy.data.cameras.new("QC_Cam")
    cam_obj = bpy.data.objects.new("QC_Cam", cam_d)
    link_only(cam_obj, studio_col)
    scene.camera = cam_obj

    views = [
        (f"01_hero_front34_{tag}.png", Vector((-16.5, -21.0,  9.5)), Vector((0.0, 0.0, 5.2)), 40),
        (f"02_back34_{tag}.png",       Vector(( 17.0,  20.0, 10.5)), Vector((0.0, 0.0, 5.2)), 40),
        (f"03_front_deadon_{tag}.png", Vector((  0.0, -24.5,  6.5)), Vector((0.0, 0.0, 5.4)), 42),
        (f"04_closeup_props_{tag}.png", Vector(( -5.5, -11.5,  5.6)), Vector((0.0, -1.8, 4.0)), 44),
    ]
    rendered = []
    for fname, loc, tgt, lens in views:
        cam_obj.data.lens = lens; cam_obj.location = loc
        cam_obj.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
        out_p = os.path.join(QC_DIR, fname)
        scene.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        rendered.append(out_p)

    import numpy as np
    imgs = [bpy.data.images.load(p) for p in rendered]
    w, h = imgs[0].size[0], imgs[0].size[1]
    sheet = np.zeros((h * 2, w * 2, 4), dtype=np.float32)
    to_arr = lambda im: np.array(im.pixels[:], dtype=np.float32).reshape((h, w, 4))
    sheet[h:2*h, 0:w, :] = to_arr(imgs[0]); sheet[h:2*h, w:2*w, :] = to_arr(imgs[3])
    sheet[0:h,   0:w, :] = to_arr(imgs[1]); sheet[0:h,   w:2*w, :] = to_arr(imgs[2])
    out_img = bpy.data.images.new(f"QC_Sheet_{tag}", width=w * 2, height=h * 2, alpha=True)
    out_img.pixels.foreach_set(sheet.ravel())
    sheet_p = os.path.join(QC_DIR, f"qc_sheet_{tag}.png")
    out_img.filepath_raw = sheet_p; out_img.file_format = 'PNG'; out_img.save()
    print(f"[QC SHEET] Saved {sheet_p}")

    # Side-by-Side with Baby_TRex_Gardener shopping at the Seed Stand!
    if os.path.exists(TREX_BLEND):
        with bpy.data.libraries.load(TREX_BLEND, link=False) as (df, dt):
            if "Baby_TRex_Gardener" in df.collections:
                dt.collections = ["Baby_TRex_Gardener"]
        for ca in dt.collections:
            if ca:
                scene.collection.children.link(ca)
                for o in ca.objects:
                    if o.parent is None:
                        o.location = Vector((-1.6, -7.8, 0.0))
                        o.rotation_euler = Euler((0.0, 0.0, math.radians(-165.0)), 'XYZ')
        scene.render.resolution_x = 1080; scene.render.resolution_y = 860
        cam_obj.data.lens = 38
        cam_obj.location = Vector((-14.5, -22.5, 8.2))
        cam_obj.rotation_euler = (Vector((0.0, -1.2, 5.0)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
        sbs_p = os.path.join(QC_DIR, f"05_style_match_trex_{tag}.png")
        scene.render.filepath = sbs_p
        bpy.ops.render.render(write_still=True)
        print(f"[STYLE MATCH] Saved {sbs_p}")


def verify_fbx_roundtrip(fbx_path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fbx_path)
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    tex_ok = sum(1 for m in meshes if any(n.type == 'TEX_IMAGE' and n.image is not None for mat in m.data.materials if mat and mat.node_tree for n in mat.node_tree.nodes))
    min_z = min((m.matrix_world @ v.co).z for m in meshes for v in m.data.vertices)
    print(f"[FBX VERIFY] {os.path.basename(fbx_path)} | Meshes with Texture: {tex_ok}/{len(meshes)} | MIN Z: {min_z:.4f}")
    assert tex_ok == len(meshes) and len(meshes) == 4, "FBX texture verify failed!"
    assert abs(min_z) < 0.01, f"FBX MIN Z drift: {min_z}"


def main():
    clear_scene()
    col = get_or_create_collection("Cozy_Seed_Shop")
    root = bpy.data.objects.new("Cozy_Seed_Shop", None)
    root.empty_display_type = 'PLAIN_AXES'
    link_only(root, col)

    p1 = build_timber_and_stone(col)
    p2 = build_striped_awning(col)
    p3 = build_seed_props(col)
    p4 = build_sign_face(col)
    parts = [p1, p2, p3, p4]
    for p in parts:
        p.parent = root
        p.matrix_parent_inverse = root.matrix_world.inverted()

    run_roblox_audit(parts, tag="v1")
    fbx_path = export_all(root, parts)
    setup_qc_studio_and_render(tag="v1")
    verify_fbx_roundtrip(fbx_path)
    print("[DONE] Asset #07 Cozy_Seed_Shop v1 COMPLETE!")


if __name__ == "__main__":
    main()
