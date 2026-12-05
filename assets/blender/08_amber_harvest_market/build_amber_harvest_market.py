"""
DUO DINO SANCTUARY — Asset #08: Amber_Harvest_Market (v1 — Pixar/Nintendo Harvest Market!)
Map-Overhaul #4 / 10 — Replaces the boxy Studio Amber_Harvest_Market (East Landmark)!
Matches Cozy_Seed_Shop, Baby_TRex_Gardener, Sanctuary_Cozy_Tree & Weather_Totem_Shrine 1:1!

5 Clean Watertight MeshParts (Budget <= 12,000 Tris | 0 Non-Manifold | MIN Z = 0.0000):
  1. Market_TimberAndStone — Beveled sandstone plinth (100% solid under all 4 posts!), front step,
                             4 chamfered walnut corner posts + knee braces, slatted oak counter,
                             back display shelves & framed rooftop signboard holder (1024^2 SS x2)!
  2. Market_TealGoldAwning — Curved scalloped SANCTUARY TEAL & SUNLIT GOLD striped fabric awning
                             with drooping rounded valances & brass corner finials (1024^2 SS x2)!
  3. Market_HarvestProps   — Vintage brass balance scale with twin weighing pans on the counter,
                             wooden harvest hand-wagon with chunky wheels brimming with glowing
                             golden amber berries, woven harvest baskets & stacked berry crates (1024^2 SS x2)!
  4. Market_SellPad        — SEPARATE MeshPart (for Roblox SellPad trigger!): ornate beveled brass-rimmed
                             golden sun-medallion pad sitting flush at MIN Z = 0.0000 in front of step (512^2 SS x2)!
  5. Market_SignFace       — Clean flat signboard plaque ready for SurfaceGui ("HARVEST SELL & TRADE", 512^2 SS x2)!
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
        t = (pts[1] - pts[0]).normalized() if i == 0 else ((pts[-1] - pts[-2]).normalized() if i == n - 1 else (pts[i + 1] - pts[i - 1]).normalized())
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

    parse_r = lambda r: r if isinstance(r, (tuple, list)) else (r, r)
    make_ring = lambda pos, side, up, rx, rz: [pos + side * (math.cos(2*math.pi*s/segs)*rx) + up * (math.sin(2*math.pi*s/segs)*rz) for s in range(segs)]
    rings = []
    if domed_ends:
        p0, t0, s0, u0 = frames[0]
        rx0, rz0 = parse_r(radii[0])
        rings.append(make_ring(p0 - t0 * (0.36 * (rx0 + rz0)), s0, u0, rx0 * 0.48, rz0 * 0.48))
    for i, (p, t, side, up) in enumerate(frames):
        rx, rz = parse_r(radii[i])
        rings.append(make_ring(p, side, up, rx, rz))
    if domed_ends:
        pe, te, se, ue = frames[-1]
        rxe, rze = parse_r(radii[-1])
        rings.append(make_ring(pe + te * (0.36 * (rxe + rze)), se, ue, rxe * 0.48, rze * 0.48))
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


def add_beveled_prism(bm, center, r_bot, r_top, height, sides=12, yaw=0.0, rot_euler=None, bevel=0.06, mat_index=0):
    tmp = bmesh.new()
    bmesh.ops.create_cone(tmp, cap_ends=True, cap_tris=False, segments=sides, radius1=r_bot, radius2=r_top, depth=height)
    if bevel > 0.0:
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bevel, segments=1, affect='EDGES', clamp_overlap=True)
    rot = Euler(rot_euler, 'XYZ') if rot_euler is not None else Euler((0, 0, yaw), 'XYZ')
    m = Matrix.Translation(center) @ rot.to_matrix().to_4x4()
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


FLOOR_Z   = 0.85
COUNTER_Z = 3.85
POST_XS   = (-6.8, 6.8)
POST_YS   = (-3.4, 3.4)
EAVE_Z    = 8.35


# ---------------------------------------------------------------------------
# 1. Sandstone Base, Timber Frame, Counter & Shelves (Market_TimberAndStone)
# ---------------------------------------------------------------------------

def build_timber_and_stone(col):
    bm = bmesh.new()
    # Wide beveled sandstone foundation plinth (100% solid under all 4 posts!)
    add_beveled_box(bm, Vector((0, 0.0, FLOOR_Z * 0.5)), (17.2, 10.6, FLOOR_Z), bevel=0.14, mat_index=0)
    add_beveled_box(bm, Vector((0, -5.85, 0.24)), (8.4, 1.45, 0.48), bevel=0.10, mat_index=0)
    for px in POST_XS:
        for py in POST_YS:
            add_beveled_box(bm, Vector((px, py, FLOOR_Z + 0.24)), (1.42, 1.42, 0.52), bevel=0.10, mat_index=0)
            post_h = (EAVE_Z if py < 0 else (EAVE_Z + 1.15)) - (FLOOR_Z + 0.42)
            add_beveled_box(bm, Vector((px, py, (FLOOR_Z + 0.42) + post_h * 0.5)), (0.94, 0.94, post_h), bevel=0.10, mat_index=3)
            sgn_x = -1.0 if px > 0 else 1.0
            brace_z = EAVE_Z - 1.10 if py < 0 else (EAVE_Z + 0.05)
            add_beveled_box(bm, Vector((px + sgn_x * 0.92, py, brace_z)), (1.95, 0.48, 0.46), rot_euler=(0, sgn_x * math.radians(-42), 0), bevel=0.06, mat_index=1)

    add_beveled_box(bm, Vector((0, -3.4, EAVE_Z + 0.10)), (15.4, 0.72, 0.68), bevel=0.08, mat_index=3)
    add_beveled_box(bm, Vector((0,  3.4, EAVE_Z + 1.25)), (15.4, 0.72, 0.68), bevel=0.08, mat_index=3)
    for px in POST_XS:
        add_beveled_box(bm, Vector((px, 0.0, EAVE_Z + 0.68)), (0.64, 8.2, 0.60), rot_euler=(math.radians(9.5), 0, 0), bevel=0.07, mat_index=3)

    # Slatted market counter
    add_beveled_box(bm, Vector((0, -2.55, FLOOR_Z + 1.38)), (11.6, 2.05, 2.76), bevel=0.08, mat_index=1)
    for i in range(-3, 4):
        add_beveled_box(bm, Vector((i * 1.56, -3.56, FLOOR_Z + 1.38)), (1.36, 0.18, 2.48), bevel=0.04, mat_index=2)
    add_beveled_box(bm, Vector((0, -2.62, COUNTER_Z - 0.14)), (12.4, 2.65, 0.38), bevel=0.08, mat_index=2)

    # Back wall & shelves
    add_beveled_box(bm, Vector((0, 3.25, FLOOR_Z + 3.45)), (13.0, 0.42, 6.90), bevel=0.06, mat_index=1)
    for rz in (2.2, 4.4, 6.6):
        add_beveled_box(bm, Vector((0, 3.00, rz)), (12.6, 0.24, 0.34), bevel=0.04, mat_index=3)
    for sz in (4.55, 6.45):
        add_beveled_box(bm, Vector((0, 2.38, sz)), (11.4, 1.35, 0.26), bevel=0.05, mat_index=2)
        for bx in (-4.4, 0.0, 4.4):
            add_beveled_box(bm, Vector((bx, 2.68, sz - 0.42)), (0.34, 0.78, 0.62), bevel=0.04, mat_index=3)

    # Framed signboard holder above awning
    add_beveled_box(bm, Vector((0, -4.35, 9.85)), (10.2, 0.44, 2.25), bevel=0.10, mat_index=3)
    for bx in (-3.6, 3.6):
        add_beveled_box(bm, Vector((bx, -3.85, 8.95)), (0.48, 0.95, 1.45), bevel=0.06, mat_index=3)

    for v in bm.verts:
        if v.co.z < 0.0:
            v.co.z = 0.0

    obj = make_obj_from_bm("Market_TimberAndStone", bm, col, smooth=True, weighted_normal=True)
    obj.data.materials.append(make_ao_mat("Mat_MktStone",   "#E2C89C", "#856747", rough=0.72, ao_dist=1.4, ao_fac=0.45))
    obj.data.materials.append(make_ao_mat("Mat_MktWoodMid", "#BC7B43", "#643818", rough=0.58, ao_dist=1.2, ao_fac=0.42))
    obj.data.materials.append(make_ao_mat("Mat_MktWoodLit", "#E4AB66", "#8B5828", rough=0.52, ao_dist=1.1, ao_fac=0.38))
    obj.data.materials.append(make_ao_mat("Mat_MktWalnut",  "#744625", "#381D0C", rough=0.55, ao_dist=1.1, ao_fac=0.44))
    bake_procedural_to_png(obj, "Market_TimberAndStone_Albedo", res=1024, samples=16, roughness=0.58, supersample=2)
    return obj


# ---------------------------------------------------------------------------
# 2. Curved Scalloped Sanctuary-Teal & Sunlit-Gold Striped Awning
# ---------------------------------------------------------------------------

def build_teal_gold_awning(col):
    bm = bmesh.new()
    n_stripes = 9
    total_w = 16.4
    stripe_w = total_w / float(n_stripes)
    gap = 0.03
    prof_pts = [(4.65, 10.65), (2.80, 10.45), (0.40, 9.95), (-2.20, 9.20), (-4.55, 8.32), (-5.12, 7.98)]
    thick = 0.34
    for i in range(n_stripes):
        x0 = -total_w * 0.5 + i * stripe_w + gap
        x1 = -total_w * 0.5 + (i + 1) * stripe_w - gap
        xm = 0.5 * (x0 + x1)
        mat_i = 0 if (i % 2 == 0) else 1
        rings = [[
            Vector((x0, py, pz - thick * 0.40)), Vector((xm, py, pz - thick * 0.48)), Vector((x1, py, pz - thick * 0.40)),
            Vector((x1, py, pz + thick * 0.36)), Vector((xm, py, pz + thick * 0.54)), Vector((x0, py, pz + thick * 0.36)),
        ] for (py, pz) in prof_pts]
        add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=mat_i)
        add_ellipsoid(bm, Vector((xm, -5.06, 7.62)), (stripe_w * 0.48, 0.24, 0.62), u_segs=10, v_segs=6, mat_index=mat_i)

    for sx in (-1.0, 1.0):
        add_ellipsoid(bm, Vector((sx * 8.15, -5.05, 8.05)), (0.34, 0.34, 0.34), u_segs=8, v_segs=6, mat_index=2)
        add_ellipsoid(bm, Vector((sx * 8.15,  4.65, 10.75)), (0.34, 0.34, 0.34), u_segs=8, v_segs=6, mat_index=2)

    obj = make_obj_from_bm("Market_TealGoldAwning", bm, col, smooth=True)
    obj.data.materials.append(make_ao_mat("Mat_MktTeal",  "#2CA9BC", "#155D6B", rough=0.62, ao_dist=0.9, ao_fac=0.36))
    obj.data.materials.append(make_ao_mat("Mat_MktGold",  "#F5C34A", "#9E6E19", rough=0.58, ao_dist=0.9, ao_fac=0.34))
    obj.data.materials.append(make_ao_mat("Mat_MktBrass", "#F2BF49", "#9A6818", rough=0.30, coat=0.25, ao_dist=0.6, ao_fac=0.32))
    bake_procedural_to_png(obj, "Market_TealGoldAwning_Albedo", res=1024, samples=16, roughness=0.58, supersample=2)
    return obj


# ---------------------------------------------------------------------------
# 3. Harvest Props: Vintage Brass Balance Scale, Berry Wagon & Woven Baskets!
# ---------------------------------------------------------------------------

def add_brass_scale(bm, pos, brass_mat=0, gold_mat=1, berry_mat=4):
    """Iconic vintage brass market balance scale with twin hanging pans & golden amber berry!"""
    # Base pedestal + vertical pillar
    add_beveled_prism(bm, pos + Vector((0, 0, 0.14)), 0.56, 0.44, 0.28, sides=10, bevel=0.04, mat_index=brass_mat)
    add_beveled_prism(bm, pos + Vector((0, 0, 0.96)), 0.12, 0.09, 1.48, sides=8, bevel=0.02, mat_index=brass_mat)
    add_ellipsoid(bm, pos + Vector((0, 0, 1.76)), (0.18, 0.18, 0.20), u_segs=8, v_segs=6, mat_index=gold_mat)
    # Slightly tilted balance beam
    add_beveled_box(bm, pos + Vector((0, 0, 1.62)), (2.05, 0.14, 0.14), rot_euler=(0, math.radians(-5), 0), bevel=0.03, mat_index=gold_mat)
    # 2 hanging scale pans (left slightly lower holding glowing amber berry!)
    for (sgn, dz, has_berry) in ((-1.0, -0.08, True), (1.0, 0.08, False)):
        top_p = pos + Vector((sgn * 0.92, 0, 1.60 + dz))
        pan_p = pos + Vector((sgn * 0.92, 0, 0.78 + dz))
        for a in (0.0, 2.1, 4.2):
            add_watertight_tube(bm, [top_p, pan_p + Vector((math.cos(a)*0.36, math.sin(a)*0.36, 0.08))], [0.028, 0.024], segs=4, domed_ends=False, mat_index=brass_mat)
        add_beveled_prism(bm, pan_p, 0.34, 0.46, 0.16, sides=10, bevel=0.03, mat_index=gold_mat)
        if has_berry:
            add_ellipsoid(bm, pan_p + Vector((0, 0, 0.22)), (0.26, 0.26, 0.28), u_segs=8, v_segs=6, mat_index=berry_mat)


def add_harvest_wagon(bm, pos, yaw=0.0, wood_mat=2, dark_mat=3, berry_mat=4, aurora_mat=5):
    """Chunky storybook wooden harvest hand-wagon brimming with glowing golden amber berries!"""
    xf = Matrix.Translation(pos) @ Euler((0, 0, yaw), 'XYZ').to_matrix().to_4x4()
    wheel_r = 0.62
    # 2 chunky wooden wheels resting flush at local Z = 0.0!
    for sx in (-1.0, 1.0):
        wpos = xf @ Vector((sx * 1.12, 0.15, wheel_r))
        add_beveled_prism(bm, wpos, wheel_r, wheel_r, 0.24, sides=12, rot_euler=(0, math.pi/2, yaw), bevel=0.04, mat_index=dark_mat)
        add_beveled_prism(bm, wpos, 0.22, 0.22, 0.30, sides=8, rot_euler=(0, math.pi/2, yaw), bevel=0.03, mat_index=0)
    # Support front stand foot grounded at Z = 0.0
    add_beveled_box(bm, xf @ Vector((0, -1.05, 0.34)), (1.15, 0.26, 0.68), rot_euler=(0, 0, yaw), bevel=0.04, mat_index=dark_mat)
    # Chunky sloped wagon bed (Z = 0.68 .. 1.68)
    add_beveled_box(bm, xf @ Vector((0, 0.0, 1.15)), (2.05, 2.75, 0.96), rot_euler=(0, 0, yaw), bevel=0.07, mat_index=wood_mat)
    # Front wooden pull handles
    for sx in (-0.65, 0.65):
        add_watertight_tube(bm, [xf @ Vector((sx, -1.25, 1.05)), xf @ Vector((sx * 0.92, -2.25, 1.25))], [0.09, 0.08], segs=6, domed_ends=True, mat_index=dark_mat)
    # Heaping mound of glowing golden amber & aurora berries!
    berries = [
        (-0.55, -0.65, 1.72, 0.42, berry_mat), ( 0.00, -0.70, 1.78, 0.45, berry_mat), ( 0.55, -0.62, 1.70, 0.40, aurora_mat),
        (-0.52,  0.05, 1.82, 0.46, berry_mat), ( 0.04,  0.00, 1.98, 0.50, berry_mat), ( 0.56,  0.08, 1.80, 0.44, berry_mat),
        (-0.48,  0.72, 1.72, 0.42, aurora_mat), ( 0.05,  0.75, 1.76, 0.44, berry_mat), ( 0.52,  0.70, 1.70, 0.40, berry_mat),
    ]
    for (bx, by, bz, br, bm_i) in berries:
        add_ellipsoid(bm, xf @ Vector((bx, by, bz)), (br, br, br * 0.88), u_segs=8, v_segs=6, mat_index=bm_i)


def add_woven_basket(bm, pos, scale=1.0, basket_mat=6, berry_mat=4):
    xf = Matrix.Translation(pos) @ Matrix.Diagonal((scale, scale, scale, 1.0))
    segs = 10
    prof = [(0.50, 0.0), (0.68, 0.35), (0.78, 0.85), (0.84, 1.02), (0.70, 0.98)]
    rings = [[xf @ Vector((math.cos(2*math.pi*s/segs)*r, math.sin(2*math.pi*s/segs)*r, z)) for s in range(segs)] for (r, z) in prof]
    add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=basket_mat)
    for (ox, oy, oz) in ((-0.26, -0.18, 0.96), (0.28, -0.14, 0.94), (0.0, 0.24, 0.96), (0.02, -0.02, 1.12)):
        add_ellipsoid(bm, xf @ Vector((ox, oy, oz)), (0.30*scale, 0.30*scale, 0.26*scale), u_segs=7, v_segs=5, mat_index=berry_mat)


def build_harvest_props(col):
    bm = bmesh.new()
    # mat_index:
    # 0 = Antique Bronze (#9E6434)
    # 1 = Polished Gold-Brass (#F2BE46)
    # 2 = Warm Wagon Wood (#B5723A)
    # 3 = Dark Walnut Trim (#6B3F20)
    # 4 = Glowing Golden Amber Berries (#FBC23E)
    # 5 = Glowing Aurora-Turquoise Berries (#3CE2DA)
    # 6 = Woven Golden Straw Basket (#E5C47C)
    # 7 = Meteor-Violet Rare Berries (#9E62F5)

    ct_z = COUNTER_Z + 0.05
    # A) Vintage Brass Balance Scale hero centerpiece on the Counter!
    add_brass_scale(bm, Vector((-0.2, -2.55, ct_z)), brass_mat=0, gold_mat=1, berry_mat=4)
    # Woven harvest baskets flanking the scale on the Counter!
    add_woven_basket(bm, Vector((-3.8, -2.55, ct_z)), scale=1.08, basket_mat=6, berry_mat=4)
    add_woven_basket(bm, Vector(( 3.6, -2.55, ct_z)), scale=1.05, basket_mat=6, berry_mat=5)
    add_woven_basket(bm, Vector(( 5.1, -2.65, ct_z)), scale=0.82, basket_mat=6, berry_mat=7)

    # B) Back Shelves brimming with glowing rare fruit baskets & golden coin chests!
    for bx, bmat in ((-4.0, 4), (-1.4, 5), (1.4, 7), (4.0, 4)):
        add_woven_basket(bm, Vector((bx, 2.32, 4.68)), scale=0.92, basket_mat=6, berry_mat=bmat)
    for cx in (-3.2, 0.0, 3.2):
        add_beveled_box(bm, Vector((cx, 2.32, 6.58 + 0.42)), (1.75, 0.95, 0.84), bevel=0.06, mat_index=2)
        add_beveled_box(bm, Vector((cx, 1.84, 6.58 + 0.48)), (0.34, 0.14, 0.28), bevel=0.03, mat_index=1)

    # C) Iconic Harvest Hand-Wagon parked cleanly ON FLOOR_Z = 0.85 on the front-left platform!
    add_harvest_wagon(bm, Vector((-5.1, -3.55, FLOOR_Z)), yaw=math.radians(22), wood_mat=2, dark_mat=3, berry_mat=4, aurora_mat=5)
    # Extra basket beside right post
    add_woven_basket(bm, Vector((5.35, -4.15, FLOOR_Z)), scale=1.22, basket_mat=6, berry_mat=4)

    for v in bm.verts:
        if v.co.z < 0.0:
            v.co.z = 0.0

    obj = make_obj_from_bm("Market_HarvestProps", bm, col, smooth=True)
    obj.data.materials.append(make_ao_mat("Mat_MktBronze",  "#9E6434", "#4D2B12", rough=0.38))
    obj.data.materials.append(make_ao_mat("Mat_MktGoldBr",  "#F4C147", "#9C6916", rough=0.28, coat=0.30))
    obj.data.materials.append(make_ao_mat("Mat_WagonWood",  "#B8763C", "#613918", rough=0.58))
    obj.data.materials.append(make_ao_mat("Mat_WagonDark",  "#6E4222", "#351C0B", rough=0.56))
    obj.data.materials.append(make_ao_mat("Mat_AmberBerry", "#FDC43E", "#BA6E15", rough=0.24, coat=0.50))
    obj.data.materials.append(make_ao_mat("Mat_AurBerry",   "#3EE6DE", "#157C82", rough=0.24, coat=0.50))
    obj.data.materials.append(make_ao_mat("Mat_BasketStr",  "#E6C67E", "#8F6F36", rough=0.72))
    obj.data.materials.append(make_ao_mat("Mat_MetBerry",   "#A468F7", "#52259A", rough=0.24, coat=0.50))
    bake_procedural_to_png(obj, "Market_HarvestProps_Albedo", res=1024, samples=16, roughness=0.44, coat=0.22, supersample=2)
    return obj


# ---------------------------------------------------------------------------
# 4. Separate Glowing Brass-Rimmed SellPad & Clean SignFace!
# ---------------------------------------------------------------------------

def build_sell_pad(col):
    bm = bmesh.new()
    # Ornate octagonal brass-rimmed SellPad resting flush at Z = 0.0000 right in front of the Market entrance step!
    pad_c = Vector((0.0, -7.85, 0.0))
    add_beveled_prism(bm, pad_c + Vector((0, 0, 0.14)), 2.55, 2.42, 0.28, sides=16, bevel=0.06, mat_index=0)
    add_beveled_prism(bm, pad_c + Vector((0, 0, 0.20)), 2.05, 2.00, 0.24, sides=16, bevel=0.04, mat_index=1)
    for v in bm.verts:
        if v.co.z < 0.0:
            v.co.z = 0.0
    obj = make_obj_from_bm("Market_SellPad", bm, col, smooth=True)
    obj.data.materials.append(make_ao_mat("Mat_SellPadRim",  "#C98834", "#6B4112", rough=0.34, coat=0.25))
    obj.data.materials.append(make_ao_mat("Mat_SellPadGold", "#FFD44F", "#C48418", rough=0.24, coat=0.45))
    bake_procedural_to_png(obj, "Market_SellPad_Albedo", res=512, samples=14, roughness=0.30, coat=0.35, supersample=2)
    return obj


def build_sign_face(col):
    bm = bmesh.new()
    add_beveled_box(bm, Vector((0, -4.58, 9.85)), (9.35, 0.14, 1.68), bevel=0.04, mat_index=0)
    obj = make_obj_from_bm("Market_SignFace", bm, col, smooth=False)
    obj.data.materials.append(make_ao_mat("Mat_MktSignCream", "#FAF1D6", "#C4B48C", rough=0.60, ao_dist=0.5, ao_fac=0.18))
    bake_procedural_to_png(obj, "Market_SignFace_Albedo", res=512, samples=12, roughness=0.60, supersample=2)
    return obj


def run_roblox_audit(parts, tag="v1"):
    bpy.context.view_layer.update()
    print("\n" + "=" * 72)
    print(f"ROBLOX 3D QUALITY AUDIT — Asset #08: Amber_Harvest_Market ({tag})")
    print("=" * 72)
    tot_t, tot_v, tot_nm, tot_za = 0, 0, 0, 0
    min_co, max_co = Vector((1e9, 1e9, 1e9)), Vector((-1e9, -1e9, -1e9))
    for obj in parts:
        bm = bmesh.new(); bm.from_mesh(obj.data); bmesh.ops.triangulate(bm, faces=bm.faces)
        t, v = len(bm.faces), len(bm.verts)
        nm = sum(1 for e in bm.edges if not e.is_manifold)
        za = sum(1 for f in bm.faces if f.calc_area() < 1e-8)
        bm.free()
        for vt in obj.data.vertices:
            wc = obj.matrix_world @ vt.co
            min_co.x = min(min_co.x, wc.x); min_co.y = min(min_co.y, wc.y); min_co.z = min(min_co.z, wc.z)
            max_co.x = max(max_co.x, wc.x); max_co.y = max(max_co.y, wc.y); max_co.z = max(max_co.z, wc.z)
        tot_t += t; tot_v += v; tot_nm += nm; tot_za += za
        print(f"  - {obj.name:22s} | Tris: {t:5d} | Verts: {v:5d} | NonManifold: {nm:3d} | ZeroArea: {za:2d}")
    d = max_co - min_co
    print("-" * 72)
    print(f"  TOTAL TRIANGLES: {tot_t} | NON-MANIFOLD: {tot_nm} | ZERO-AREA: {tot_za}")
    print(f"  BBOX: {d.x:.3f} x {d.y:.3f} x {d.z:.3f} studs | MIN Z: {min_co.z:.4f}")
    print("=" * 72 + "\n")


def export_all(root, parts):
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "Amber_Harvest_Market.blend"))
    bpy.ops.object.select_all(action='DESELECT')
    root.select_set(True)
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT_DIR, "Amber_Harvest_Market.glb"), export_format='GLB', use_selection=True, export_apply=True, export_yup=True)
    fbx_path = os.path.join(OUT_DIR, "Amber_Harvest_Market.fbx")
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
    scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 44
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 768; scene.render.resolution_y = 768
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
    world = bpy.data.worlds.new("QC_World"); scene.world = world
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = hex_rgba("#DCF0FA"); bg.inputs["Strength"].default_value = 0.92

    bm_floor = bmesh.new(); bmesh.ops.create_grid(bm_floor, x_segments=1, y_segments=1, size=80.0)
    bmesh.ops.translate(bm_floor, verts=bm_floor.verts, vec=Vector((0, 0, -0.002)))
    mat_floor = bpy.data.materials.new("QC_FloorMat"); nt = mat_floor.node_tree
    bsdf = nt.nodes.get("Principled BSDF"); bsdf.inputs["Roughness"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord"); chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 30.0
    chk.inputs["Color1"].default_value = hex_rgba("#F5EFE2"); chk.inputs["Color2"].default_value = hex_rgba("#E8DFCD")
    nt.links.new(tc.outputs["Object"], chk.inputs["Vector"]); nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])
    obj_floor = make_obj_from_bm("QC_Floor", bm_floor, studio_col, smooth=False); obj_floor.data.materials.append(mat_floor)

    def add_light(name, loc, tgt, energy, size, col_hex):
        ld = bpy.data.lights.new(name, type='AREA'); ld.energy = energy; ld.size = size; ld.color = hex_rgba(col_hex)[:3]
        lo = bpy.data.objects.new(name, ld); lo.location = Vector(loc)
        lo.rotation_euler = (Vector(tgt) - lo.location).to_track_quat('-Z', 'Y').to_euler()
        link_only(lo, studio_col)

    c = (0.0, -1.0, 5.2)
    add_light("KeyLight",  (-18.0, -25.0, 22.0), c, 9000, 14.0, "#FFF6E3")
    add_light("FillLight", ( 22.0, -15.0, 14.0), c, 3800, 18.0, "#DCF0FF")
    add_light("RimLight",  (  8.0,  22.0, 18.0), c, 5600, 12.0, "#FFE9C8")

    cam_d = bpy.data.cameras.new("QC_Cam"); cam_obj = bpy.data.objects.new("QC_Cam", cam_d)
    link_only(cam_obj, studio_col); scene.camera = cam_obj

    views = [
        (f"01_hero_front34_{tag}.png",  Vector((-17.5, -22.5,  9.5)), Vector((0.0, -1.5, 4.8)), 40),
        (f"02_back34_{tag}.png",        Vector(( 17.0,  20.0, 10.5)), Vector((0.0,  0.0, 5.2)), 40),
        (f"03_front_deadon_{tag}.png",  Vector((  0.0, -26.5,  6.8)), Vector((0.0, -1.5, 5.0)), 42),
        (f"04_closeup_scale_{tag}.png", Vector(( -6.5, -11.5,  5.6)), Vector((-1.5, -2.5, 3.6)), 44),
    ]
    rendered = []
    for fname, loc, tgt, lens in views:
        cam_obj.data.lens = lens; cam_obj.location = loc
        cam_obj.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
        out_p = os.path.join(QC_DIR, fname); scene.render.filepath = out_p
        bpy.ops.render.render(write_still=True); rendered.append(out_p)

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

    if os.path.exists(TREX_BLEND):
        with bpy.data.libraries.load(TREX_BLEND, link=False) as (df, dt):
            if "Baby_TRex_Gardener" in df.collections:
                dt.collections = ["Baby_TRex_Gardener"]
        for ca in dt.collections:
            if ca:
                scene.collection.children.link(ca)
                for o in ca.objects:
                    if o.parent is None:
                        o.location = Vector((0.3, -7.85, 0.32))
                        o.rotation_euler = Euler((0.0, 0.0, math.radians(-162.0)), 'XYZ')
        scene.render.resolution_x = 1080; scene.render.resolution_y = 860
        cam_obj.data.lens = 38
        cam_obj.location = Vector((-15.5, -24.5, 8.6))
        cam_obj.rotation_euler = (Vector((-0.5, -2.0, 4.6)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
        sbs_p = os.path.join(QC_DIR, f"05_style_match_trex_{tag}.png")
        scene.render.filepath = sbs_p
        bpy.ops.render.render(write_still=True)


def verify_fbx_roundtrip(fbx_path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fbx_path)
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    tex_ok = sum(1 for m in meshes if any(n.type == 'TEX_IMAGE' and n.image is not None for mat in m.data.materials if mat and mat.node_tree for n in mat.node_tree.nodes))
    min_z = min((m.matrix_world @ v.co).z for m in meshes for v in m.data.vertices)
    print(f"[FBX VERIFY] {os.path.basename(fbx_path)} | Meshes with Texture: {tex_ok}/{len(meshes)} | MIN Z: {min_z:.4f}")
    assert tex_ok == len(meshes) and len(meshes) == 5, "FBX texture verify failed!"
    assert abs(min_z) < 0.01, f"FBX MIN Z drift: {min_z}"


def main():
    clear_scene()
    col = get_or_create_collection("Amber_Harvest_Market")
    root = bpy.data.objects.new("Amber_Harvest_Market", None)
    root.empty_display_type = 'PLAIN_AXES'
    link_only(root, col)

    parts = [
        build_timber_and_stone(col),
        build_teal_gold_awning(col),
        build_harvest_props(col),
        build_sell_pad(col),
        build_sign_face(col),
    ]
    for p in parts:
        p.parent = root
        p.matrix_parent_inverse = root.matrix_world.inverted()

    run_roblox_audit(parts, tag="v1")
    fbx_path = export_all(root, parts)
    setup_qc_studio_and_render(tag="v1")
    verify_fbx_roundtrip(fbx_path)
    print("[DONE] Asset #08 Amber_Harvest_Market v1 COMPLETE!")


if __name__ == "__main__":
    main()
