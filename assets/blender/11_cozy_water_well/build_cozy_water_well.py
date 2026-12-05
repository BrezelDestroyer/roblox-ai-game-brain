"""
DUO DINO SANCTUARY — Asset #11: Cozy_Water_Well (v1 — Storybook Cobblestone Farm Well!)
Map-Overhaul #7 / 10 — Replaces ALL 6 "white plastic cylinder" wells on the Duo Farm Islands!

3 Clean Watertight MeshParts (Budget <= 7,000 Tris | 0 Non-Manifold | MIN Z = 0.0000):
  1. Well_CobbleAndWater   — Stepped sandstone base plinth, 3 courses of staggered chunky beveled
                             fieldstones around a HOLLOW basin, beveled stone rim, luminous turquoise
                             well water inside & cozy moss/pebble accents (1024^2 SS x2)!
  2. Well_TimberAndRoof    — Twin stout walnut posts + knee braces, pitched wooden roof with layered
                             coral-terracotta shingle rows, walnut ridge beam & roof moss (1024^2 SS x2)!
  3. Well_WindlassAndBucket — Wooden windlass roller with coiled hemp rope, antique-bronze hand crank,
                             hanging rope & brass-hooped wooden water bucket (512^2 SS x2)!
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
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1.0


def srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip('#')
    return (srgb_to_linear(int(h[0:2], 16) / 255.0), srgb_to_linear(int(h[2:4], 16) / 255.0), srgb_to_linear(int(h[4:6], 16) / 255.0), alpha)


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
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0006)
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
        mod.weight = 80; mod.keep_sharp = True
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


def add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=0, close_loop=False):
    n_rings, segs = len(rings), len(rings[0])
    v_rings = [[bm.verts.new(p) for p in ring] for ring in rings]
    n_p = n_rings if close_loop else (n_rings - 1)
    for r in range(n_p):
        r2 = (r + 1) % n_rings
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new((v_rings[r][s], v_rings[r][s2], v_rings[r2][s2], v_rings[r2][s]))
            f.material_index = mat_index; f.smooth = True
    if cap_start and not close_loop:
        vc = bm.verts.new(sum(rings[0], Vector()) / float(segs))
        for s in range(segs):
            f = bm.faces.new((v_rings[0][(s+1)%segs], v_rings[0][s], vc))
            f.material_index = mat_index; f.smooth = True
    if cap_end and not close_loop:
        vc = bm.verts.new(sum(rings[-1], Vector()) / float(segs))
        for s in range(segs):
            f = bm.faces.new((v_rings[-1][s], v_rings[-1][(s+1)%segs], vc))
            f.material_index = mat_index; f.smooth = True


def add_watertight_tube(bm, pts, radii, segs=6, domed_ends=True, mat_index=0):
    n = len(pts)
    frames, prev_up = [], None
    for i in range(n):
        t = (pts[1]-pts[0]).normalized() if i==0 else ((pts[-1]-pts[-2]).normalized() if i==n-1 else (pts[i+1]-pts[i-1]).normalized())
        if prev_up is None:
            ref = Vector((0,0,1)) if abs(t.z) < 0.92 else Vector((1,0,0))
            side = t.cross(ref).normalized(); up = side.cross(t).normalized()
        else:
            up = (prev_up - t * prev_up.dot(t)).normalized(); side = t.cross(up).normalized()
        prev_up = up; frames.append((pts[i], t, side, up))
    rings = []
    if domed_ends:
        p0, t0, s0, u0 = frames[0]; r0 = radii[0]
        rings.append([p0 - t0*(r0*0.65) + s0*(math.cos(2*math.pi*s/segs)*r0*0.48) + u0*(math.sin(2*math.pi*s/segs)*r0*0.48) for s in range(segs)])
    for i, (p, t, side, up) in enumerate(frames):
        r = radii[i]
        rings.append([p + side*(math.cos(2*math.pi*s/segs)*r) + up*(math.sin(2*math.pi*s/segs)*r) for s in range(segs)])
    if domed_ends:
        pe, te, se, ue = frames[-1]; re = radii[-1]
        rings.append([pe + te*(re*0.65) + se*(math.cos(2*math.pi*s/segs)*re*0.48) + ue*(math.sin(2*math.pi*s/segs)*re*0.48) for s in range(segs)])
    add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=mat_index)


def add_beveled_box(bm, center, size, rot_euler=(0, 0, 0), bevel=0.06, segs=1, mat_index=0):
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    bmesh.ops.scale(tmp, vec=Vector(size), verts=tmp.verts)
    if bevel > 0.0:
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bevel, segments=segs, affect='EDGES', clamp_overlap=True)
    m = Matrix.Translation(center) @ Euler(rot_euler, 'XYZ').to_matrix().to_4x4()
    bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
    for f in tmp.faces:
        f.material_index = mat_index; f.smooth = True
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    append_bm(bm, tmp)


def add_beveled_prism(bm, center, r_bot, r_top, height, sides=12, rot_euler=(0,0,0), bevel=0.05, mat_index=0):
    tmp = bmesh.new()
    bmesh.ops.create_cone(tmp, cap_ends=True, cap_tris=False, segments=sides, radius1=r_bot, radius2=r_top, depth=height)
    if bevel > 0.0:
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bevel, segments=1, affect='EDGES', clamp_overlap=True)
    m = Matrix.Translation(center) @ Euler(rot_euler, 'XYZ').to_matrix().to_4x4()
    bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
    for f in tmp.faces:
        f.material_index = mat_index; f.smooth = True
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    append_bm(bm, tmp)


def add_ellipsoid(bm, center, radii, u_segs=7, v_segs=5, mat_index=0, clamp_z_min=None):
    tmp = bmesh.new()
    bmesh.ops.create_uvsphere(tmp, u_segments=u_segs, v_segments=v_segs, radius=1.0)
    m = Matrix.Translation(center) @ Matrix.Diagonal((radii[0], radii[1], radii[2], 1.0))
    bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
    if clamp_z_min is not None:
        for v in tmp.verts:
            if v.co.z < clamp_z_min:
                v.co.z = clamp_z_min
    for f in tmp.faces:
        f.material_index = mat_index
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    append_bm(bm, tmp)


def make_ao_mat(name, col_hex, ao_hex, rough=0.56, coat=0.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree; ns, ls = nt.nodes, nt.links
    bsdf = ns.get("Principled BSDF"); bsdf.inputs["Roughness"].default_value = rough
    if "Coat Weight" in bsdf.inputs and coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
    ao = ns.new("ShaderNodeAmbientOcclusion"); ao.samples = 12; ao.inputs["Distance"].default_value = 0.85
    ar = ns.new("ShaderNodeValToRGB")
    ar.color_ramp.elements[0].position = 0.14; ar.color_ramp.elements[0].color = hex_rgba(ao_hex)
    ar.color_ramp.elements[1].position = 0.86; ar.color_ramp.elements[1].color = (1, 1, 1, 1)
    ls.new(ao.outputs["AO"], ar.inputs["Fac"])
    mx = ns.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.inputs["Factor"].default_value = 0.40; mx.inputs["A"].default_value = hex_rgba(col_hex)
    ls.new(ar.outputs["Color"], mx.inputs["B"]); ls.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    return m


def bake_procedural_to_png(obj, tex_name, res=1024, samples=16, roughness=0.58, coat=0.0, supersample=2):
    set_active(obj)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.012)
    bpy.ops.object.mode_set(mode='OBJECT')
    bake_res = res * supersample
    tex_path = os.path.join(TEX_DIR, f"{tex_name}.png")
    img = bpy.data.images.new(tex_name, width=bake_res, height=bake_res, alpha=False)
    img.filepath_raw = tex_path; img.file_format = 'PNG'
    for mat in obj.data.materials:
        nt = mat.node_tree; bn = nt.nodes.new("ShaderNodeTexImage"); bn.image = img; nt.nodes.active = bn
    scene = bpy.context.scene; scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = samples
    scene.render.bake.use_pass_direct = False; scene.render.bake.use_pass_indirect = False; scene.render.bake.use_pass_color = True
    scene.render.bake.margin = 10 * supersample
    set_active(obj); bpy.ops.object.bake(type='DIFFUSE')
    if supersample > 1:
        img.scale(res, res)
    img.save()
    mat_baked = bpy.data.materials.new(f"Mat_{tex_name}")
    bnt = mat_baked.node_tree; bbsdf = bnt.nodes.get("Principled BSDF")
    bbsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bbsdf.inputs and coat > 0.0:
        bbsdf.inputs["Coat Weight"].default_value = coat
    tn = bnt.nodes.new("ShaderNodeTexImage"); tn.image = img
    bnt.links.new(tn.outputs["Color"], bbsdf.inputs["Base Color"])
    obj.data.materials.clear(); obj.data.materials.append(mat_baked)


# ---------------------------------------------------------------------------
# 1. Hollow Cobblestone Masonry Wall + Turquoise Water + Moss (Well_CobbleAndWater)
# ---------------------------------------------------------------------------

def build_cobble_and_water(col):
    bm = bmesh.new()
    # 0 = Warm Sandstone Base/Mortar (#DFC59B)
    # 1 = Cozy Fieldstone A (#C4A478)
    # 2 = Cozy Fieldstone B (#A98760)
    # 3 = Luminous Sanctuary Crystal Water (#32C4E0)
    # 4 = Lush Moss Cushion (#5DC458)

    # Stepped circular base plinth (MIN Z = 0.0000!)
    add_beveled_prism(bm, Vector((0, 0, 0.24)), 2.72, 2.60, 0.48, sides=16, bevel=0.06, mat_index=0)

    # Hollow inner stone cylinder liner (built as a clean torus-wall ring from Z=0.42..2.52!)
    segs = 16
    wall_prof = [
        (2.12, 0.44), (2.12, 2.52), (2.36, 2.58), (2.42, 2.74),
        (2.26, 2.82), (1.72, 2.82), (1.58, 2.70), (1.58, 0.44),
    ]
    w_rings = [[Vector((math.cos(2*math.pi*s/segs)*r, math.sin(2*math.pi*s/segs)*r, z)) for (r, z) in wall_prof] for s in range(segs)]
    add_loft(bm, w_rings, cap_start=False, cap_end=False, mat_index=0, close_loop=True)

    # 3 staggered courses of chunky beveled cobblestone masonry blocks wrapping the outer well wall!
    for row, (rz, rh, n_st, phase) in enumerate(((0.78, 0.66, 10, 0.0), (1.46, 0.66, 10, 0.31), (2.14, 0.62, 10, 0.15))):
        for k in range(n_st):
            a = 2.0 * math.pi * k / n_st + phase
            r = 2.16 + 0.05 * math.sin(k * 2.3 + row)
            sx, sy = math.cos(a) * r, math.sin(a) * r
            add_beveled_box(
                bm, Vector((sx, sy, rz)), (1.18, 0.48, rh),
                rot_euler=(0, 0, a + math.pi/2), bevel=0.07, mat_index=1 if ((k + row) % 2 == 0) else 2,
            )

    # Luminous turquoise crystal water disc resting INSIDE the hollow well basin (Z = 2.05)!
    add_beveled_prism(bm, Vector((0, 0, 1.98)), 1.62, 1.62, 0.16, sides=16, bevel=0.02, mat_index=3)

    # Cozy moss pillows & base pebbles
    add_ellipsoid(bm, Vector((-1.65, -1.72, 2.82)), (0.58, 0.46, 0.24), u_segs=7, v_segs=5, mat_index=4)
    add_ellipsoid(bm, Vector((-2.15, -1.25, 2.76)), (0.38, 0.34, 0.20), u_segs=7, v_segs=4, mat_index=4)
    add_ellipsoid(bm, Vector(( 2.05,  1.55, 0.48)), (0.55, 0.45, 0.28), u_segs=7, v_segs=5, mat_index=4)
    add_ellipsoid(bm, Vector(( 2.35, -1.55, 0.18)), (0.42, 0.36, 0.22), u_segs=7, v_segs=4, mat_index=1, clamp_z_min=0.0)

    for v in bm.verts:
        if v.co.z < 0.0:
            v.co.z = 0.0

    obj = make_obj_from_bm("Well_CobbleAndWater", bm, col, smooth=True, weighted_normal=True)
    obj.data.materials.append(make_ao_mat("Mat_WellStone",  "#E0C69A", "#826546", rough=0.72))
    obj.data.materials.append(make_ao_mat("Mat_WellCobA",   "#C9A97C", "#6E5236", rough=0.74))
    obj.data.materials.append(make_ao_mat("Mat_WellCobB",   "#AD8A62", "#593E26", rough=0.76))
    obj.data.materials.append(make_ao_mat("Mat_WellWater",  "#34CBE6", "#167690", rough=0.14, coat=0.70))
    obj.data.materials.append(make_ao_mat("Mat_WellMoss",   "#62C85A", "#2B6B35", rough=0.58))
    bake_procedural_to_png(obj, "Well_CobbleAndWater_Albedo", res=1024, samples=16, roughness=0.64, coat=0.12, supersample=2)
    return obj


# ---------------------------------------------------------------------------
# 2. Stout Timber A-Frame & Layered Shingle Pitched Roof (Well_TimberAndRoof)
# ---------------------------------------------------------------------------

def build_timber_and_roof(col):
    bm = bmesh.new()
    # 0 = Deep Walnut Posts & Ridge (#724423)
    # 1 = Honey-Oak Roof Framing (#DF9F5B)
    # 2 = Coral-Terracotta Shingles A (#DF6246)
    # 3 = Warm Terracotta Shingles B (#C64E36)
    # 4 = Roof Moss Cushion (#62C85A)

    # 2 stout timber support posts anchored solidly INTO the stone well rim (X = ±2.02, Z = 2.45 .. 6.20)!
    for sx in (-2.02, 2.02):
        add_beveled_box(bm, Vector((sx, 0, 4.35)), (0.52, 0.56, 3.85), bevel=0.06, mat_index=0)
        # Front/back angled knee braces bracing UP & OUTWARD into the gable crossbeam!
        for sy in (-1.0, 1.0):
            add_beveled_box(bm, Vector((sx, sy * 0.65, 5.65)), (0.34, 1.35, 0.34), rot_euler=(sy * math.radians(42), 0, 0), bevel=0.04, mat_index=1)
        # Gable cross-beam & kingpost
        add_beveled_box(bm, Vector((sx, 0, 6.22)), (0.44, 4.35, 0.42), bevel=0.05, mat_index=1)
        add_beveled_box(bm, Vector((sx, 0, 6.95)), (0.36, 0.42, 1.45), bevel=0.05, mat_index=1)

    # Pitched Wooden Roof Deck (proper ^ A-frame pitch: -sy * slope_ang!) + 3 Overlapping Terracotta Shingle Tiers!
    slope_ang = math.radians(33.0)
    ridge_z = 7.78
    for sy in (-1.0, 1.0):
        # Solid wooden roof underlayment sloping DOWNWARD from ridge_z outward to ±Y!
        add_beveled_box(bm, Vector((0, sy * 1.42, ridge_z - 1.42 * math.tan(slope_ang) - 0.14)), (5.45, 3.45, 0.24), rot_euler=(-sy * slope_ang, 0, 0), bevel=0.04, mat_index=0)
        # 3 staggered overlapping shingle courses descending cleanly from ridge to eave!
        for row in range(3):
            dist_from_ridge = 0.58 + row * 0.94
            dy = sy * dist_from_ridge
            dz = ridge_z - dist_from_ridge * math.tan(slope_ang) + 0.08 + (2 - row) * 0.03
            add_beveled_box(
                bm, Vector((0, dy, dz)), (5.68 - row * 0.04, 1.15, 0.18),
                rot_euler=(-sy * (slope_ang - math.radians(3.0)), 0, 0), bevel=0.05,
                mat_index=2 if (row % 2 == 0) else 3,
            )

    # Chunky Walnut Ridge Cap Beam unifying both roof slopes cleanly at peak!
    add_beveled_box(bm, Vector((0, 0, ridge_z + 0.12)), (5.88, 0.58, 0.48), bevel=0.07, mat_index=0)
    # Cozy moss pillow resting neatly on the front-left shingle roof slope!
    add_ellipsoid(bm, Vector((-1.55, -1.25, ridge_z - 1.25 * math.tan(slope_ang) + 0.22)), (0.68, 0.48, 0.22), u_segs=7, v_segs=5, mat_index=4)

    obj = make_obj_from_bm("Well_TimberAndRoof", bm, col, smooth=True, weighted_normal=True)
    obj.data.materials.append(make_ao_mat("Mat_WellWalnut",  "#724423", "#361C0B", rough=0.56))
    obj.data.materials.append(make_ao_mat("Mat_WellOak",     "#E2A560", "#875422", rough=0.54))
    obj.data.materials.append(make_ao_mat("Mat_WellShingA",  "#E36447", "#8A2E1B", rough=0.58))
    obj.data.materials.append(make_ao_mat("Mat_WellShingB",  "#C95038", "#742212", rough=0.60))
    obj.data.materials.append(make_ao_mat("Mat_WellRoofMos", "#64CA5C", "#2B6B35", rough=0.56))
    bake_procedural_to_png(obj, "Well_TimberAndRoof_Albedo", res=1024, samples=16, roughness=0.58, supersample=2)
    return obj


# ---------------------------------------------------------------------------
# 3. Windlass Roller, Rope, Crank & Hanging Bucket (Well_WindlassAndBucket)
# ---------------------------------------------------------------------------

def build_windlass_and_bucket(col):
    bm = bmesh.new()
    # 0 = Windlass / Bucket Wood (#B8773D)
    # 1 = Braided Hemp Rope (#E2C58E)
    # 2 = Antique Bronze Crank & Bucket Hoops (#8F582C)
    # 3 = Polished Brass Handle & Rivets (#F4C147)

    # Horizontal windlass axle spanning between both posts at Z = 4.95!
    add_beveled_prism(bm, Vector((0, 0, 4.95)), 0.28, 0.28, 4.35, sides=10, rot_euler=(0, math.pi/2, 0), bevel=0.04, mat_index=0)
    # Coiled rope wrap around center of windlass
    for i in range(-4, 5):
        add_beveled_prism(bm, Vector((i * 0.16, 0, 4.95)), 0.36, 0.36, 0.13, sides=10, rot_euler=(0, math.pi/2, 0), bevel=0.03, mat_index=1)
    # Curved bronze hand crank on the right post (+X)
    add_watertight_tube(bm, [Vector((2.28, 0, 4.95)), Vector((2.68, 0, 4.95)), Vector((2.68, -0.58, 4.95)), Vector((3.12, -0.58, 4.95))], [0.09]*4, segs=6, domed_ends=True, mat_index=2)
    add_beveled_prism(bm, Vector((3.02, -0.58, 4.95)), 0.14, 0.14, 0.42, sides=8, rot_euler=(0, math.pi/2, 0), bevel=0.03, mat_index=3)

    # Vertical hanging rope descending from windlass into hanging bucket handle!
    add_watertight_tube(bm, [Vector((0, 0, 4.75)), Vector((0, 0, 3.62))], [0.065, 0.065], segs=6, domed_ends=False, mat_index=1)
    # Curved arched bucket bail handle
    b_arc = [Vector((math.cos(a) * 0.50, 0, 3.12 + math.sin(a) * 0.52)) for a in (0.0, 0.52, 1.05, 1.57, 2.09, 2.62, 3.14)]
    add_watertight_tube(bm, b_arc, [0.048] * len(b_arc), segs=5, domed_ends=True, mat_index=2)

    # Chunky brass-hooped wooden water bucket hanging at Z = 2.28 .. 3.16!
    add_beveled_prism(bm, Vector((0, 0, 2.72)), 0.44, 0.54, 0.88, sides=12, bevel=0.04, mat_index=0)
    add_beveled_prism(bm, Vector((0, 0, 2.48)), 0.48, 0.50, 0.10, sides=12, bevel=0.02, mat_index=2)
    add_beveled_prism(bm, Vector((0, 0, 2.98)), 0.53, 0.55, 0.10, sides=12, bevel=0.02, mat_index=2)

    obj = make_obj_from_bm("Well_WindlassAndBucket", bm, col, smooth=True)
    obj.data.materials.append(make_ao_mat("Mat_BuckWood",   "#BD7C40", "#643818", rough=0.56))
    obj.data.materials.append(make_ao_mat("Mat_WellRope",   "#E4C790", "#917142", rough=0.76))
    obj.data.materials.append(make_ao_mat("Mat_WellBronze", "#8E572C", "#42230E", rough=0.38))
    obj.data.materials.append(make_ao_mat("Mat_WellBrass",  "#F4C147", "#9C6916", rough=0.28, coat=0.30))
    bake_procedural_to_png(obj, "Well_WindlassAndBucket_Albedo", res=512, samples=16, roughness=0.54, coat=0.12, supersample=2)
    return obj


def main():
    clear_scene()
    col = get_or_create_collection("Cozy_Water_Well")
    root = bpy.data.objects.new("Cozy_Water_Well", None); root.empty_display_type = 'PLAIN_AXES'
    link_only(root, col)
    parts = [build_cobble_and_water(col), build_timber_and_roof(col), build_windlass_and_bucket(col)]
    for p in parts:
        p.parent = root; p.matrix_parent_inverse = root.matrix_world.inverted()

    bpy.context.view_layer.update()
    tot_t, tot_nm, tot_za, min_z = 0, 0, 0, 1e9
    for obj in parts:
        bm = bmesh.new(); bm.from_mesh(obj.data); bmesh.ops.triangulate(bm, faces=bm.faces)
        t = len(bm.faces); nm = sum(1 for e in bm.edges if not e.is_manifold); za = sum(1 for f in bm.faces if f.calc_area() < 1e-8)
        bm.free()
        for v in obj.data.vertices: min_z = min(min_z, (obj.matrix_world @ v.co).z)
        tot_t += t; tot_nm += nm; tot_za += za
        print(f"  - {obj.name:24s} | Tris: {t:5d} | NM: {nm} | ZA: {za}")
    print(f"[AUDIT] Cozy_Water_Well | TOTAL TRIS: {tot_t} | NM: {tot_nm} | ZA: {tot_za} | MIN Z: {min_z:.4f}")
    assert tot_nm == 0 and tot_za == 0 and abs(min_z) < 0.01

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "Cozy_Water_Well.blend"))
    bpy.ops.object.select_all(action='DESELECT'); root.select_set(True)
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT_DIR, "Cozy_Water_Well.glb"), export_format='GLB', use_selection=True, export_apply=True, export_yup=True)
    fbx_p = os.path.join(OUT_DIR, "Cozy_Water_Well.fbx")
    bpy.ops.export_scene.fbx(filepath=fbx_p, use_selection=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y', bake_anim=False, add_leaf_bones=False, path_mode='COPY', embed_textures=True)

    # QC Renders with Baby T-Rex filling his watering can!
    studio_col = get_or_create_collection("QC_Studio")
    scene = bpy.context.scene; scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 44
    scene.cycles.use_denoising = True; scene.render.resolution_x = 960; scene.render.resolution_y = 880
    scene.render.image_settings.file_format = 'PNG'; scene.view_settings.view_transform = 'AgX'
    try: scene.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    world = bpy.data.worlds.new("QC_World"); scene.world = world
    bg = world.node_tree.nodes.get("Background"); bg.inputs["Color"].default_value = hex_rgba("#DCF0FA"); bg.inputs["Strength"].default_value = 0.92
    bm_f = bmesh.new(); bmesh.ops.create_grid(bm_f, x_segments=1, y_segments=1, size=50.0)
    bmesh.ops.translate(bm_f, verts=bm_f.verts, vec=Vector((0, 0, -0.002)))
    mf = bpy.data.materials.new("QC_Floor"); mf.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = hex_rgba("#EFE7D6")
    obj_f = make_obj_from_bm("QC_Floor", bm_f, studio_col, smooth=False); obj_f.data.materials.append(mf)

    def add_l(n, loc, tgt, e, s, h):
        ld = bpy.data.lights.new(n, type='AREA'); ld.energy = e; ld.size = s; ld.color = hex_rgba(h)[:3]
        lo = bpy.data.objects.new(n, ld); lo.location = Vector(loc)
        lo.rotation_euler = (Vector(tgt) - lo.location).to_track_quat('-Z', 'Y').to_euler(); link_only(lo, studio_col)
    add_l("Key", (-10, -12, 13), (0,0,3.8), 2600, 8.0, "#FFF6E3")
    add_l("Fill", (12, -8, 8), (0,0,3.8), 1100, 10.0, "#DCF0FF")
    add_l("Rim", (5, 12, 11), (0,0,3.8), 1600, 7.0, "#FFE9C8")

    if os.path.exists(TREX_BLEND):
        with bpy.data.libraries.load(TREX_BLEND, link=False) as (df, dt):
            if "Baby_TRex_Gardener" in df.collections: dt.collections = ["Baby_TRex_Gardener"]
        for ca in dt.collections:
            if ca:
                scene.collection.children.link(ca)
                for o in ca.objects:
                    if o.parent is None:
                        o.location = Vector((3.45, -1.85, 0.0)); o.rotation_euler = Euler((0, 0, math.radians(-30)), 'XYZ')

    cam_d = bpy.data.cameras.new("QC_Cam"); cam_obj = bpy.data.objects.new("QC_Cam", cam_d)
    link_only(cam_obj, studio_col); scene.camera = cam_obj
    cam_obj.data.lens = 40; cam_obj.location = Vector((-8.5, -12.5, 6.2))
    cam_obj.rotation_euler = (Vector((0.6, 0.0, 3.6)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(QC_DIR, "01_well_trex_hero_v1.png")
    bpy.ops.render.render(write_still=True)

    cam_obj.location = Vector((9.5, 10.5, 6.6))
    cam_obj.rotation_euler = (Vector((0.0, 0.0, 3.6)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(QC_DIR, "02_well_back34_v1.png")
    bpy.ops.render.render(write_still=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fbx_p)
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    tex_ok = sum(1 for m in meshes if any(n.type == 'TEX_IMAGE' and n.image is not None for mat in m.data.materials if mat and mat.node_tree for n in mat.node_tree.nodes))
    mz = min((m.matrix_world @ v.co).z for m in meshes for v in m.data.vertices)
    print(f"[FBX VERIFY] Cozy_Water_Well.fbx | Meshes with Texture: {tex_ok}/{len(meshes)} | MIN Z: {mz:.4f}")
    assert tex_ok == len(meshes) and len(meshes) == 3 and abs(mz) < 0.01
    print("[DONE] Asset #11 Cozy_Water_Well v1 COMPLETE!")


if __name__ == "__main__":
    main()
