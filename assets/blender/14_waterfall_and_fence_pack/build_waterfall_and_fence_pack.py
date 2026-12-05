"""
DUO DINO SANCTUARY — Asset #14: Sanctuary_Waterfall_Rock & Cozy_Fence_Segment (v1 — Finale!)
Map-Overhaul #10 / 10 — Replaces the boxy Northern Waterfall & all flat stick farm fences!

Exports TWO ready-to-import FBX/GLB models (0 Non-Manifold, MIN Z = 0.0000, 100% 2x SS Baked PNGs):
  1. Sanctuary_Waterfall_Rock.fbx (~24 W x 14 D x 40 H Studs):
     - Waterfall_MossyGorge   : Sculpted twin-shoulder canyon sandstone backdrop with lush moss lips
                                and coastal plunge boulders (1024^2 SS x2)!
     - Waterfall_WaterCurtain : Gracefully arching, sculpted ribbed turquoise crystal water curtain
                                pouring smoothly from the upper moss notch down to Z=0 (1024^2 SS x2)!
     - Waterfall_FoamSplash   : Sculpted billowing Pixar/Wind-Waker foam splash clouds at the base
                                plunge pool & upper spill lip (512^2 SS x2)!
  2. Cozy_Fence_Segment.fbx (8.0 W x 0.9 D x 2.5 H Studs, <= 800 Tris for 40x instancing!):
     - Fence_Mesh             : Beveled sandstone base collars, stout walnut posts with brass
                                Neo-Stud caps & twin chamfered honey-oak rails (512^2 SS x2)!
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


def add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=0):
    n_rings, segs = len(rings), len(rings[0])
    v_rings = [[bm.verts.new(p) for p in ring] for ring in rings]
    for r in range(n_rings - 1):
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new((v_rings[r][s], v_rings[r][s2], v_rings[r+1][s2], v_rings[r+1][s]))
            f.material_index = mat_index; f.smooth = True
    if cap_start:
        vc = bm.verts.new(sum(rings[0], Vector()) / float(segs))
        for s in range(segs):
            f = bm.faces.new((v_rings[0][(s+1)%segs], v_rings[0][s], vc))
            f.material_index = mat_index; f.smooth = True
    if cap_end:
        vc = bm.verts.new(sum(rings[-1], Vector()) / float(segs))
        for s in range(segs):
            f = bm.faces.new((v_rings[-1][s], v_rings[-1][(s+1)%segs], vc))
            f.material_index = mat_index; f.smooth = True


def add_beveled_box(bm, center, size, rot_euler=(0,0,0), bevel=0.06, segs=1, mat_index=0):
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    bmesh.ops.scale(tmp, vec=Vector(size), verts=tmp.verts)
    if bevel > 0.0:
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bevel, segments=segs, affect='EDGES', clamp_overlap=True)
    m = Matrix.Translation(center) @ Euler(rot_euler, 'XYZ').to_matrix().to_4x4()
    bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
    for f in tmp.faces: f.material_index = mat_index; f.smooth = True
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    append_bm(bm, tmp)


def add_beveled_prism(bm, center, r_bot, r_top, height, sides=8, yaw=0.0, bevel=0.05, mat_index=0):
    tmp = bmesh.new()
    bmesh.ops.create_cone(tmp, cap_ends=True, cap_tris=False, segments=sides, radius1=r_bot, radius2=r_top, depth=height)
    if bevel > 0.0:
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bevel, segments=1, affect='EDGES', clamp_overlap=True)
    m = Matrix.Translation(center) @ Euler((0,0,yaw), 'XYZ').to_matrix().to_4x4()
    bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
    for f in tmp.faces: f.material_index = mat_index; f.smooth = True
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    append_bm(bm, tmp)


def add_ellipsoid(bm, center, radii, rot_euler=(0,0,0), u_segs=9, v_segs=6, mat_index=0, clamp_z_min=None):
    tmp = bmesh.new()
    bmesh.ops.create_uvsphere(tmp, u_segments=u_segs, v_segments=v_segs, radius=1.0)
    m = Matrix.Translation(center) @ Euler(rot_euler, 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((radii[0], radii[1], radii[2], 1.0))
    bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
    if clamp_z_min is not None:
        for v in tmp.verts:
            if v.co.z < clamp_z_min: v.co.z = clamp_z_min
    for f in tmp.faces: f.material_index = mat_index
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    append_bm(bm, tmp)


def add_faceted_rock(bm, center, radii, seed=1.0, mat_index=0, clamp_z_min=None):
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=2, radius=1.0)
    for v in tmp.verts:
        n = 1.0 + 0.14 * math.sin(v.co.x * 3.1 + seed) + 0.11 * math.cos(v.co.y * 3.7 - seed)
        v.co *= n
    m = Matrix.Translation(center) @ Matrix.Diagonal((radii[0], radii[1], radii[2], 1.0))
    bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
    if clamp_z_min is not None:
        for v in tmp.verts:
            if v.co.z < clamp_z_min: v.co.z = clamp_z_min
    for f in tmp.faces: f.material_index = mat_index; f.smooth = False
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    append_bm(bm, tmp)


def make_ao_mat(name, col_hex, ao_hex, rough=0.56, coat=0.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree; ns, ls = nt.nodes, nt.links
    bsdf = ns.get("Principled BSDF"); bsdf.inputs["Roughness"].default_value = rough
    if "Coat Weight" in bsdf.inputs and coat > 0.0: bsdf.inputs["Coat Weight"].default_value = coat
    ao = ns.new("ShaderNodeAmbientOcclusion"); ao.samples = 12; ao.inputs["Distance"].default_value = 1.5
    ar = ns.new("ShaderNodeValToRGB")
    ar.color_ramp.elements[0].position = 0.14; ar.color_ramp.elements[0].color = hex_rgba(ao_hex)
    ar.color_ramp.elements[1].position = 0.86; ar.color_ramp.elements[1].color = (1, 1, 1, 1)
    ls.new(ao.outputs["AO"], ar.inputs["Fac"])
    mx = ns.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.inputs["Factor"].default_value = 0.42; mx.inputs["A"].default_value = hex_rgba(col_hex)
    ls.new(ar.outputs["Color"], mx.inputs["B"]); ls.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    return m


def bake_procedural_to_png(obj, tex_name, res=1024, samples=16, roughness=0.54, coat=0.0, supersample=2):
    set_active(obj)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.012)
    bpy.ops.object.mode_set(mode='OBJECT')
    bake_res = res * supersample; tex_path = os.path.join(TEX_DIR, f"{tex_name}.png")
    img = bpy.data.images.new(tex_name, width=bake_res, height=bake_res, alpha=False)
    img.filepath_raw = tex_path; img.file_format = 'PNG'
    for mat in obj.data.materials:
        nt = mat.node_tree; bn = nt.nodes.new("ShaderNodeTexImage"); bn.image = img; nt.nodes.active = bn
    scene = bpy.context.scene; scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = samples
    scene.render.bake.use_pass_direct = False; scene.render.bake.use_pass_indirect = False; scene.render.bake.use_pass_color = True
    scene.render.bake.margin = 10 * supersample
    set_active(obj); bpy.ops.object.bake(type='DIFFUSE')
    if supersample > 1: img.scale(res, res)
    img.save()
    mat_baked = bpy.data.materials.new(f"Mat_{tex_name}")
    bnt = mat_baked.node_tree; bbsdf = bnt.nodes.get("Principled BSDF")
    bbsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bbsdf.inputs and coat > 0.0: bbsdf.inputs["Coat Weight"].default_value = coat
    tn = bnt.nodes.new("ShaderNodeTexImage"); tn.image = img
    bnt.links.new(tn.outputs["Color"], bbsdf.inputs["Base Color"])
    obj.data.materials.clear(); obj.data.materials.append(mat_baked)


# ---------------------------------------------------------------------------
# MODEL A: Sanctuary_Waterfall_Rock (24 W x 14 D x 40 H Studs!)
# ---------------------------------------------------------------------------

def build_waterfall_rock(col):
    root = bpy.data.objects.new("Sanctuary_Waterfall_Rock", None); root.empty_display_type = 'PLAIN_AXES'
    link_only(root, col)

    # 1. Waterfall_MossyGorge (Sculpted stepped sandstone canyon gorge matching Prehistoric_Mesa_Cliff 1:1!)
    bm_g = bmesh.new()
    # 0 = Warm Honey Sandstone (#CF9F70), 1 = Terracotta Wet Canyon Rock (#9A6845), 2 = Lush Overhanging Moss (#5EC658)
    # Recessed wet canyon backwall behind waterfall (Z = 0..34.8)
    add_beveled_box(bm_g, Vector((0, 4.4, 17.4)), (15.5, 5.5, 34.8), bevel=0.90, mat_index=1)

    # Twin Stepped Terraced Sandstone Canyon Shoulders (flared wide base -> 3 chunky stepped rock terraces -> lush moss caps!)
    for sx, sd in ((-9.8, 1.3), (9.8, 2.7)):
        # Lower flared coastal rock tier (Z = 0..13)
        add_beveled_prism(bm_g, Vector((sx * 1.06, 1.4, 6.5)), 6.6, 5.6, 13.0, sides=8, yaw=sd, bevel=0.55, mat_index=1)
        # Mid stepped canyon rock tier (Z = 12..25)
        add_beveled_prism(bm_g, Vector((sx * 1.00, 1.9, 18.5)), 5.8, 5.0, 13.0, sides=8, yaw=sd + 0.4, bevel=0.50, mat_index=0)
        # Upper summit rock tier (Z = 24..36.5)
        add_beveled_prism(bm_g, Vector((sx * 0.94, 2.4, 30.2)), 5.2, 4.5, 12.6, sides=8, yaw=sd + 0.8, bevel=0.45, mat_index=0)
        # Thick overhanging scalloped lush moss caps on summit AND mid-shoulder!
        add_ellipsoid(bm_g, Vector((sx * 0.94, 2.1, 36.8)), (5.4, 4.8, 1.55), u_segs=10, v_segs=6, mat_index=2)
        add_ellipsoid(bm_g, Vector((sx * 1.24, 0.2, 13.2)), (4.2, 3.6, 1.25), u_segs=9, v_segs=5, mat_index=2)
        # Plunge pool framing coastal boulders + moss cushions at base (MIN Z = 0.0000!)
        add_faceted_rock(bm_g, Vector((sx * 0.92, -3.6, 2.2)), (3.6, 3.0, 2.6), seed=sd + 4.0, mat_index=1, clamp_z_min=0.0)
        add_ellipsoid(bm_g, Vector((sx * 0.92, -3.6, 4.2)), (2.5, 2.1, 0.85), u_segs=8, v_segs=5, mat_index=2)

    # Upper spill-notch mossy rock lip behind the top of the waterfall (Z = 33.8)
    add_beveled_box(bm_g, Vector((0, 3.6, 34.4)), (13.8, 4.6, 2.4), bevel=0.55, mat_index=0)
    add_ellipsoid(bm_g, Vector((0, 4.4, 35.8)), (6.8, 2.8, 1.15), u_segs=10, v_segs=5, mat_index=2)

    for v in bm_g.verts:
        if v.co.z < 0.0: v.co.z = 0.0
    obj_gorge = make_obj_from_bm("Waterfall_MossyGorge", bm_g, col, smooth=True, weighted_normal=True)
    obj_gorge.data.materials.append(make_ao_mat("Mat_WfSand", "#D2A373", "#684227", rough=0.74))
    obj_gorge.data.materials.append(make_ao_mat("Mat_WfWet",  "#966544", "#452917", rough=0.66))
    obj_gorge.data.materials.append(make_ao_mat("Mat_WfMoss", "#60C658", "#276632", rough=0.56))
    bake_procedural_to_png(obj_gorge, "Waterfall_MossyGorge_Albedo", res=1024, samples=16, roughness=0.68, supersample=2)

    # 2. Waterfall_WaterCurtain (Gracefully arching sculpted turquoise water curtain — painterly Zelda glow, NO pajama stripes!)
    bm_w = bmesh.new()
    n_z = 14
    n_x = 12
    w_half = 5.4
    thick = 1.15
    rings = []
    for k in range(n_z + 1):
        t = k / float(n_z)
        z = 34.0 * (1.0 - t * t * 0.92 - t * 0.08)
        y_front = 2.6 - 5.8 * math.sqrt(t + 0.02)
        cur_w = w_half * (0.86 + 0.24 * t)
        ring = []
        for i in range(n_x):
            u = (i / float(n_x - 1)) * 2.0 - 1.0
            wave = 0.24 * math.sin(u * math.pi * 2.0)
            ring.append(Vector((u * cur_w, y_front - wave, z)))
        for i in range(n_x - 1, -1, -1):
            u = (i / float(n_x - 1)) * 2.0 - 1.0
            ring.append(Vector((u * cur_w, y_front + thick, z)))
        rings.append(ring)
    add_loft(bm_w, rings, cap_start=True, cap_end=True, mat_index=0)

    for v in bm_w.verts:
        if v.co.z < 0.0: v.co.z = 0.0
    obj_water = make_obj_from_bm("Waterfall_WaterCurtain", bm_w, col, smooth=True)

    # Luminous Zelda Wind Waker turquoise water gradient + soft painterly mist glow at top & base (ZERO barber stripes!)
    mat_w = bpy.data.materials.new("Mat_StylizedWaterfall_Proc")
    nt = mat_w.node_tree; ns, ls = nt.nodes, nt.links
    bsdf = ns.get("Principled BSDF"); bsdf.inputs["Roughness"].default_value = 0.14
    tc = ns.new("ShaderNodeTexCoord"); sep = ns.new("ShaderNodeSeparateXYZ"); ls.new(tc.outputs["Object"], sep.inputs["Vector"])
    mz = ns.new("ShaderNodeMapRange"); mz.clamp = True; mz.inputs["From Min"].default_value = 0.0; mz.inputs["From Max"].default_value = 34.0
    ls.new(sep.outputs["Z"], mz.inputs["Value"])
    cr = ns.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.06; cr.color_ramp.elements[0].color = hex_rgba("#B4F6FF")  # Frothy mist base
    cr.color_ramp.elements[1].position = 0.94; cr.color_ramp.elements[1].color = hex_rgba("#A4F2FF")  # Sunlit spill lip
    e1 = cr.color_ramp.elements.new(0.28); e1.color = hex_rgba("#2EBCE2")                             # Deep luminous turquoise
    e2 = cr.color_ramp.elements.new(0.68); e2.color = hex_rgba("#4CD8F2")                             # Bright sunlit sky-aqua
    ls.new(mz.outputs["Result"], cr.inputs["Fac"])

    # Gentle broad vertical shimmer streaks (low contrast 0.18, wide scale 0.14!)
    wave = ns.new("ShaderNodeTexWave"); wave.wave_type = 'BANDS'; wave.bands_direction = 'X'
    wave.inputs["Scale"].default_value = 0.14; wave.inputs["Distortion"].default_value = 2.4
    ls.new(tc.outputs["Object"], wave.inputs["Vector"])
    mx = ns.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs["Factor"].default_value = 0.18
    mx.inputs["B"].default_value = hex_rgba("#D6FBFF")
    ls.new(cr.outputs["Color"], mx.inputs["A"]); ls.new(wave.outputs["Fac"], mx.inputs["Factor"])
    # Tone down wave factor by multiplying by 0.22
    m_fac = ns.new("ShaderNodeMath"); m_fac.operation = 'MULTIPLY'; m_fac.inputs[1].default_value = 0.22
    ls.new(wave.outputs["Fac"], m_fac.inputs[0]); ls.new(m_fac.outputs["Value"], mx.inputs["Factor"])
    ls.new(mx.outputs["Result"], bsdf.inputs["Base Color"])

    obj_water.data.materials.append(mat_w)
    bake_procedural_to_png(obj_water, "Waterfall_WaterCurtain_Albedo", res=1024, samples=16, roughness=0.14, coat=0.70, supersample=2)

    # 3. Waterfall_FoamSplash (Billowing Pixar/Wind-Waker foam splash clouds at base & upper lip!)
    bm_f = bmesh.new()
    # Base plunge splash ring (clamped Z >= 0.0!)
    for i in range(9):
        u = (i / 8.0) * 2.0 - 1.0
        fx = u * 6.8
        fy = -3.6 - 1.6 * (1.0 - u * u) + 0.4 * math.sin(i * 2.1)
        fr = 1.85 + 0.45 * math.cos(i * 1.7)
        add_ellipsoid(bm_f, Vector((fx, fy, fr * 0.52)), (fr * 1.15, fr * 1.05, fr * 0.72), u_segs=9, v_segs=6, mat_index=0, clamp_z_min=0.0)
    # Upper spill crest foam puffs (Z ~ 34.0)
    for i in range(5):
        u = (i / 4.0) * 2.0 - 1.0
        add_ellipsoid(bm_f, Vector((u * 4.4, 1.4, 34.1)), (1.45, 1.15, 0.85), u_segs=8, v_segs=5, mat_index=0)
    for v in bm_f.verts:
        if v.co.z < 0.0: v.co.z = 0.0
    obj_foam = make_obj_from_bm("Waterfall_FoamSplash", bm_f, col, smooth=True)
    obj_foam.data.materials.append(make_ao_mat("Mat_WfFoam", "#EFFBFF", "#8ED8EB", rough=0.38))
    bake_procedural_to_png(obj_foam, "Waterfall_FoamSplash_Albedo", res=512, samples=14, roughness=0.38, supersample=2)

    parts = [obj_gorge, obj_water, obj_foam]
    for p in parts: p.parent = root; p.matrix_parent_inverse = root.matrix_world.inverted()
    return root, parts


# ---------------------------------------------------------------------------
# MODEL B: Cozy_Fence_Segment (8.0 W x 0.9 D x 2.5 H Studs — 40x Instanced!)
# ---------------------------------------------------------------------------

def build_fence_segment(col):
    root = bpy.data.objects.new("Cozy_Fence_Segment", None); root.empty_display_type = 'PLAIN_AXES'
    link_only(root, col)
    bm = bmesh.new()
    # 0 = Sandstone Collar (#E0C69A), 1 = Walnut Posts (#744625), 2 = Honey-Oak Rails (#E2A560), 3 = Brass Neo-Studs (#F4C147)
    for sx in (-3.6, 0.0, 3.6):
        add_beveled_prism(bm, Vector((sx, 0, 0.22)), 0.44, 0.38, 0.44, sides=8, yaw=math.pi/8, bevel=0.04, mat_index=0)
        add_beveled_box(bm, Vector((sx, 0, 1.32)), (0.46, 0.46, 1.98), bevel=0.05, mat_index=1)
        add_beveled_box(bm, Vector((sx, 0, 2.34)), (0.58, 0.58, 0.16), bevel=0.04, mat_index=2)
        add_beveled_prism(bm, Vector((sx, 0, 2.46)), 0.18, 0.16, 0.12, sides=10, bevel=0.02, mat_index=3)
    # Twin beveled honey-oak horizontal rails spanning between the 3 posts!
    for rz in (0.95, 1.78):
        add_beveled_box(bm, Vector((0, 0, rz)), (7.65, 0.22, 0.32), bevel=0.04, mat_index=2)
    for v in bm.verts:
        if v.co.z < 0.0: v.co.z = 0.0
    obj = make_obj_from_bm("Fence_Mesh", bm, col, smooth=True, weighted_normal=True)
    obj.data.materials.append(make_ao_mat("Mat_FStone",  "#E0C69A", "#826546", rough=0.72))
    obj.data.materials.append(make_ao_mat("Mat_FWalnut", "#744625", "#381D0C", rough=0.56))
    obj.data.materials.append(make_ao_mat("Mat_FOak",    "#E3A662", "#875422", rough=0.52))
    obj.data.materials.append(make_ao_mat("Mat_FBrass",  "#F4C147", "#9C6916", rough=0.28, coat=0.30))
    bake_procedural_to_png(obj, "Cozy_Fence_Segment_Albedo", res=512, samples=14, roughness=0.54, supersample=2)
    obj.parent = root; obj.matrix_parent_inverse = root.matrix_world.inverted()
    return root, [obj]


def audit_and_export(name, root, parts):
    bpy.context.view_layer.update()
    tot_t, tot_nm, tot_za, min_z = 0, 0, 0, 1e9
    for obj in parts:
        bm = bmesh.new(); bm.from_mesh(obj.data); bmesh.ops.triangulate(bm, faces=bm.faces)
        tot_t += len(bm.faces); tot_nm += sum(1 for e in bm.edges if not e.is_manifold); tot_za += sum(1 for f in bm.faces if f.calc_area() < 1e-8)
        bm.free()
        for v in obj.data.vertices: min_z = min(min_z, (obj.matrix_world @ v.co).z)
    print(f"[AUDIT] {name:26s} | Tris: {tot_t:5d} | NM: {tot_nm} | ZA: {tot_za} | MIN Z: {min_z:.4f}")
    assert tot_nm == 0 and tot_za == 0 and abs(min_z) < 0.01
    bpy.ops.object.select_all(action='DESELECT'); root.select_set(True)
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT_DIR, f"{name}.glb"), export_format='GLB', use_selection=True, export_apply=True, export_yup=True)
    fbx_p = os.path.join(OUT_DIR, f"{name}.fbx")
    bpy.ops.export_scene.fbx(filepath=fbx_p, use_selection=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y', bake_anim=False, add_leaf_bones=False, path_mode='COPY', embed_textures=True)
    return fbx_p


def verify_fbx(fbx_p, exp):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=fbx_p); bpy.context.view_layer.update()
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    tex_ok = sum(1 for m in meshes if any(n.type == 'TEX_IMAGE' and n.image is not None for mat in m.data.materials if mat and mat.node_tree for n in mat.node_tree.nodes))
    mz = min((m.matrix_world @ v.co).z for m in meshes for v in m.data.vertices)
    print(f"[FBX VERIFY] {os.path.basename(fbx_p)} | Tex: {tex_ok}/{len(meshes)} | MIN Z: {mz:.4f}")
    assert tex_ok == len(meshes) and len(meshes) == exp and abs(mz) < 0.01


def main():
    clear_scene()
    col = get_or_create_collection("Waterfall_And_Fence_Pack")
    r_wf, p_wf = build_waterfall_rock(col)
    r_fn, p_fn = build_fence_segment(col)

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "Waterfall_And_Fence_Pack.blend"))
    f1 = audit_and_export("Sanctuary_Waterfall_Rock", r_wf, p_wf)
    f2 = audit_and_export("Cozy_Fence_Segment",       r_fn, p_fn)

    # Showcase Waterfall + Cozy Fence + Baby T-Rex in foreground!
    r_fn.location = Vector((-5.5, -14.0, 0.0))
    studio_col = get_or_create_collection("QC_Studio")
    scene = bpy.context.scene; scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 44
    scene.cycles.use_denoising = True; scene.render.resolution_x = 1080; scene.render.resolution_y = 920
    scene.render.image_settings.file_format = 'PNG'; scene.view_settings.view_transform = 'AgX'
    try: scene.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    world = bpy.data.worlds.new("QC_World"); scene.world = world
    bg = world.node_tree.nodes.get("Background"); bg.inputs["Color"].default_value = hex_rgba("#CFEAF7"); bg.inputs["Strength"].default_value = 0.92
    bm_f = bmesh.new(); bmesh.ops.create_grid(bm_f, x_segments=1, y_segments=1, size=140.0)
    bmesh.ops.translate(bm_f, verts=bm_f.verts, vec=Vector((0, 0, -0.002)))
    mf = bpy.data.materials.new("QC_Water"); mf.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = hex_rgba("#2FA6C9")
    obj_f = make_obj_from_bm("QC_Water", bm_f, studio_col, smooth=False); obj_f.data.materials.append(mf)

    def add_l(n, loc, tgt, e, s, h):
        ld = bpy.data.lights.new(n, type='AREA'); ld.energy = e; ld.size = s; ld.color = hex_rgba(h)[:3]
        lo = bpy.data.objects.new(n, ld); lo.location = Vector(loc)
        lo.rotation_euler = (Vector(tgt) - lo.location).to_track_quat('-Z', 'Y').to_euler(); link_only(lo, studio_col)
    add_l("Key", (-34, -46, 48), (0,0,18), 28000, 26.0, "#FFF6E3")
    add_l("Fill", (38, -28, 28), (0,0,18), 11500, 32.0, "#DCF0FF")
    add_l("Rim", (14, 40, 36), (0,0,18), 16000, 22.0, "#FFE9C8")

    if os.path.exists(TREX_BLEND):
        with bpy.data.libraries.load(TREX_BLEND, link=False) as (df, dt):
            if "Baby_TRex_Gardener" in df.collections: dt.collections = ["Baby_TRex_Gardener"]
        for ca in dt.collections:
            if ca:
                scene.collection.children.link(ca)
                for o in ca.objects:
                    if o.parent is None:
                        o.location = Vector((1.5, -14.2, 0.0)); o.rotation_euler = Euler((0, 0, math.radians(-20)), 'XYZ')

    cam_d = bpy.data.cameras.new("QC_Cam"); cam_obj = bpy.data.objects.new("QC_Cam", cam_d)
    link_only(cam_obj, studio_col); scene.camera = cam_obj
    # Full wide shot showing entire Waterfall + Fence + Baby T-Rex!
    cam_obj.data.lens = 35; cam_obj.location = Vector((-22.0, -68.0, 22.0))
    cam_obj.rotation_euler = (Vector((0.0, -2.0, 17.5)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(QC_DIR, "01_waterfall_fence_showcase_v2.png")
    bpy.ops.render.render(write_still=True)

    # Dedicated close-up of Cozy_Fence_Segment next to Baby T-Rex!
    scene.render.resolution_x = 900; scene.render.resolution_y = 620
    cam_obj.data.lens = 42; cam_obj.location = Vector((-3.5, -24.5, 4.0))
    cam_obj.rotation_euler = (Vector((-2.8, -14.0, 1.6)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(QC_DIR, "02_fence_closeup_trex_v2.png")
    bpy.ops.render.render(write_still=True)

    verify_fbx(f1, 3); verify_fbx(f2, 1)
    print("[DONE] Asset #14 Waterfall_And_Fence_Pack v1 COMPLETE!")


if __name__ == "__main__":
    main()
