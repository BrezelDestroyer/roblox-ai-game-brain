"""
DUO DINO SANCTUARY — Asset #12: Cozy_Plaza_Furniture_Pack (v1 — Bench, Planter & Signpost!)
Map-Overhaul #8 / 10 — Replaces all 4 Plaza Benches, 4 Plaza Planters & the Plaza Signpost!

Exports THREE ready-to-import FBX/GLB models (0 Non-Manifold, MIN Z = 0.0000, 100% 2x SS Baked PNGs):
  1. Cozy_Park_Bench.fbx    (5.6 W x 2.3 D x 2.8 H Studs) — Carved sandstone side legs, contoured
                            honey-oak seat & backrest slats, bronze straps & brass Neo-Stud bolts!
  2. Cozy_Plaza_Planter.fbx (8.3 W x 8.3 D x 1.55 H Studs) — Octagonal carved sandstone masonry
                            ring with Neo-Stud rim accents, overhanging moss & sculpted loam soil!
  3. Sanctuary_Signpost.fbx (5.5 W x 1.5 D x 7.5 H Studs) — Octagonal stone collar base, chamfered
                            walnut post with 2-leaf sprout finial & 3 cleanly offset arrow signboards
                            (ZERO post slicing through text! Separate Sign_Faces for SurfaceGui)!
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
    parse_r = lambda r: r if isinstance(r, (tuple, list)) else (r, r)
    rings = []
    if domed_ends:
        p0, t0, s0, u0 = frames[0]; rx0, rz0 = parse_r(radii[0])
        rings.append([p0 - t0*(0.35*(rx0+rz0)) + s0*(math.cos(2*math.pi*s/segs)*rx0*0.48) + u0*(math.sin(2*math.pi*s/segs)*rz0*0.48) for s in range(segs)])
    for i, (p, t, side, up) in enumerate(frames):
        rx, rz = parse_r(radii[i])
        rings.append([p + side*(math.cos(2*math.pi*s/segs)*rx) + up*(math.sin(2*math.pi*s/segs)*rz) for s in range(segs)])
    if domed_ends:
        pe, te, se, ue = frames[-1]; rxe, rze = parse_r(radii[-1])
        rings.append([pe + te*(0.35*(rxe+rze)) + se*(math.cos(2*math.pi*s/segs)*rxe*0.48) + ue*(math.sin(2*math.pi*s/segs)*rze*0.48) for s in range(segs)])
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


def add_beveled_prism(bm, center, r_bot, r_top, height, sides=8, yaw=0.0, bevel=0.05, mat_index=0):
    tmp = bmesh.new()
    bmesh.ops.create_cone(tmp, cap_ends=True, cap_tris=False, segments=sides, radius1=r_bot, radius2=r_top, depth=height)
    if bevel > 0.0:
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bevel, segments=1, affect='EDGES', clamp_overlap=True)
    m = Matrix.Translation(center) @ Euler((0, 0, yaw), 'XYZ').to_matrix().to_4x4()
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
    ao = ns.new("ShaderNodeAmbientOcclusion"); ao.samples = 12; ao.inputs["Distance"].default_value = 0.75
    ar = ns.new("ShaderNodeValToRGB")
    ar.color_ramp.elements[0].position = 0.14; ar.color_ramp.elements[0].color = hex_rgba(ao_hex)
    ar.color_ramp.elements[1].position = 0.86; ar.color_ramp.elements[1].color = (1, 1, 1, 1)
    ls.new(ao.outputs["AO"], ar.inputs["Fac"])
    mx = ns.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.inputs["Factor"].default_value = 0.38; mx.inputs["A"].default_value = hex_rgba(col_hex)
    ls.new(ar.outputs["Color"], mx.inputs["B"]); ls.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    return m


def bake_procedural_to_png(obj, tex_name, res=512, samples=16, roughness=0.56, coat=0.0, supersample=2):
    set_active(obj)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.014)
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
# 1. Cozy_Park_Bench (5.6 W x 2.3 D x 2.8 H Studs!)
# ---------------------------------------------------------------------------

def build_park_bench(col):
    root = bpy.data.objects.new("Cozy_Park_Bench", None); root.empty_display_type = 'PLAIN_AXES'
    link_only(root, col)
    bm = bmesh.new()
    # 0 = Sandstone Legs (#DFC59B), 1 = Honey-Oak Slats (#E2A560), 2 = Walnut Supports (#724423), 3 = Brass Stud Bolts (#F4C147)
    for sx in (-2.05, 2.05):
        # Stepped carved sandstone bench leg grounded flush at MIN Z = 0.0000!
        add_beveled_box(bm, Vector((sx, 0.0, 0.22)), (0.72, 1.92, 0.44), bevel=0.06, mat_index=0)
        add_beveled_box(bm, Vector((sx, 0.0, 0.72)), (0.54, 1.56, 0.68), bevel=0.06, mat_index=0)
        # Curved wooden armrest & backrest support upright
        add_beveled_box(bm, Vector((sx,  0.64, 1.72)), (0.30, 0.32, 1.78), rot_euler=(math.radians(-12), 0, 0), bevel=0.05, mat_index=2)
        add_beveled_box(bm, Vector((sx, -0.18, 1.56)), (0.34, 1.58, 0.22), bevel=0.05, mat_index=2)
        add_beveled_box(bm, Vector((sx, -0.78, 1.26)), (0.28, 0.28, 0.62), bevel=0.04, mat_index=2)

    # 3 Gently Contoured Honey-Oak Seat Slats + 3 Backrest Slats with Brass Neo-Stud Bolts!
    for sy, sz in ((-0.54, 1.18), (0.00, 1.15), (0.54, 1.18)):
        add_beveled_box(bm, Vector((0, sy, sz)), (5.45, 0.44, 0.20), bevel=0.05, mat_index=1)
        for sx in (-2.05, 2.05):
            add_ellipsoid(bm, Vector((sx, sy, sz + 0.11)), (0.09, 0.09, 0.05), u_segs=6, v_segs=4, mat_index=3)

    for (by, bz) in ((0.70, 1.66), (0.81, 2.12), (0.92, 2.58)):
        add_beveled_box(bm, Vector((0, by, bz)), (5.45, 0.18, 0.38), rot_euler=(math.radians(-12), 0, 0), bevel=0.05, mat_index=1)
        for sx in (-2.05, 2.05):
            add_ellipsoid(bm, Vector((sx, by - 0.10, bz)), (0.09, 0.06, 0.09), u_segs=6, v_segs=4, mat_index=3)

    for v in bm.verts:
        if v.co.z < 0.0: v.co.z = 0.0
    obj = make_obj_from_bm("Bench_Mesh", bm, col, smooth=True, weighted_normal=True)
    obj.data.materials.append(make_ao_mat("Mat_BStone",  "#E0C69A", "#826546", rough=0.72))
    obj.data.materials.append(make_ao_mat("Mat_BOak",    "#E3A662", "#875422", rough=0.52))
    obj.data.materials.append(make_ao_mat("Mat_BWalnut", "#724423", "#361C0B", rough=0.56))
    obj.data.materials.append(make_ao_mat("Mat_BBrass",  "#F4C147", "#9C6916", rough=0.28, coat=0.30))
    bake_procedural_to_png(obj, "Cozy_Park_Bench_Albedo", res=512, samples=16, roughness=0.54, supersample=2)
    obj.parent = root; obj.matrix_parent_inverse = root.matrix_world.inverted()
    return root, [obj]


# ---------------------------------------------------------------------------
# 2. Cozy_Plaza_Planter (Ø 8.3 x H 1.50 Studs — Matches Plaza Tree Height!)
# ---------------------------------------------------------------------------

def build_plaza_planter(col):
    root = bpy.data.objects.new("Cozy_Plaza_Planter", None); root.empty_display_type = 'PLAIN_AXES'
    link_only(root, col)
    bm = bmesh.new()
    # 0 = Sandstone Rim A (#E0C69A), 1 = Sandstone Block B (#C8A87A), 2 = Rich Dark Soil (#5A3B23), 3 = Lush Moss (#62C85A), 4 = Brass Neo-Stud (#F4C147)
    # Base plinth ring (MIN Z = 0.0000!)
    add_beveled_prism(bm, Vector((0, 0, 0.24)), 4.18, 4.05, 0.48, sides=8, yaw=math.pi/8, bevel=0.08, mat_index=1)
    # 8 Chunky Beveled Octagonal Masonry Rim Stones forming a cozy raised planter border!
    for i in range(8):
        a = 2.0 * math.pi * i / 8.0
        add_beveled_box(bm, Vector((math.cos(a)*3.42, math.sin(a)*3.42, 0.88)), (2.75, 0.92, 1.05), rot_euler=(0, 0, a + math.pi/2), bevel=0.10, mat_index=0 if i%2==0 else 1)
        # Golden Neo-Stud accent on every second corner
        if i % 2 == 0:
            ca = a + math.pi / 8.0
            add_beveled_prism(bm, Vector((math.cos(ca)*3.56, math.sin(ca)*3.56, 1.46)), 0.22, 0.20, 0.14, sides=10, bevel=0.03, mat_index=4)

    # Rich Tilled Loam Soil Bed filling the planter up to Z = 1.40 (EXACT match for Plaza Sanctuary_Cozy_Tree!)
    add_beveled_prism(bm, Vector((0, 0, 0.72)), 3.28, 3.22, 1.36, sides=16, bevel=0.06, mat_index=2)
    # Cozy moss cushions draping over two rim corners!
    add_ellipsoid(bm, Vector((-2.65, -2.55, 1.42)), (0.68, 0.55, 0.26), u_segs=7, v_segs=5, mat_index=3)
    add_ellipsoid(bm, Vector(( 2.75,  2.45, 1.42)), (0.62, 0.50, 0.24), u_segs=7, v_segs=5, mat_index=3)

    for v in bm.verts:
        if v.co.z < 0.0: v.co.z = 0.0
    obj = make_obj_from_bm("Planter_Mesh", bm, col, smooth=True, weighted_normal=True)
    obj.data.materials.append(make_ao_mat("Mat_PStoneA", "#E2C89C", "#826546", rough=0.72))
    obj.data.materials.append(make_ao_mat("Mat_PStoneB", "#C8A779", "#6E5236", rough=0.74))
    obj.data.materials.append(make_ao_mat("Mat_PSoil",   "#5E3E26", "#2E1C0E", rough=0.88))
    obj.data.materials.append(make_ao_mat("Mat_PMoss",   "#62C85A", "#2B6B35", rough=0.58))
    obj.data.materials.append(make_ao_mat("Mat_PBrass",  "#F4C147", "#9C6916", rough=0.28, coat=0.30))
    bake_procedural_to_png(obj, "Cozy_Plaza_Planter_Albedo", res=1024, samples=16, roughness=0.68, supersample=2)
    obj.parent = root; obj.matrix_parent_inverse = root.matrix_world.inverted()
    return root, [obj]


# ---------------------------------------------------------------------------
# 3. Sanctuary_Signpost (Cleanly Offset Arrow Boards — ZERO Post Clipping!)
# ---------------------------------------------------------------------------

def build_signpost(col):
    root = bpy.data.objects.new("Sanctuary_Signpost", None); root.empty_display_type = 'PLAIN_AXES'
    link_only(root, col)
    bm = bmesh.new()
    # 0 = Sandstone Base (#E0C69A), 1 = Walnut Post (#724423), 2 = Honey-Oak Boards (#E2A560), 3 = Brass Collar (#F4C147), 4 = Lush Sprout (#7AE066)
    add_beveled_prism(bm, Vector((0, 0, 0.42)), 0.85, 0.72, 0.84, sides=8, yaw=math.pi/8, bevel=0.06, mat_index=0)
    add_beveled_box(bm, Vector((0, 0, 3.85)), (0.62, 0.62, 6.45), bevel=0.07, mat_index=1)
    add_beveled_box(bm, Vector((0, 0, 1.35)), (0.72, 0.72, 0.24), bevel=0.04, mat_index=3)
    add_beveled_box(bm, Vector((0, 0, 7.12)), (0.86, 0.86, 0.26), bevel=0.06, mat_index=2)
    # Adorable 2-leaf prehistoric sprout on top of signpost cap!
    add_watertight_tube(bm, [Vector((0,0,7.20)), Vector((0.04,0,7.62))], [0.055, 0.042], segs=5, domed_ends=True, mat_index=4)
    for sgn in (-1.0, 1.0):
        add_watertight_tube(bm, [Vector((0.04,0,7.58)), Vector((0.04+sgn*0.26,0,7.78)), Vector((0.04+sgn*0.50,0,7.68))], [(0.05,0.03),(0.16,0.05),(0.04,0.02)], segs=5, domed_ends=True, mat_index=4)

    # 3 Cleanly Offset Wooden Signboard Frames mounted on FRONT (-Y = -0.45) of post -> ZERO post slicing text!
    board_specs = [(5.95, 0.0), (4.60, -14.0), (3.25, 14.0)]
    for (bz, yaw_d) in board_specs:
        add_beveled_box(bm, Vector((0, -0.46, bz)), (5.25, 0.26, 1.08), rot_euler=(0, 0, math.radians(yaw_d)), bevel=0.05, mat_index=1)

    for v in bm.verts:
        if v.co.z < 0.0: v.co.z = 0.0
    obj_post = make_obj_from_bm("Signpost_Body", bm, col, smooth=True, weighted_normal=True)
    obj_post.data.materials.append(make_ao_mat("Mat_SStone",  "#E0C69A", "#826546", rough=0.72))
    obj_post.data.materials.append(make_ao_mat("Mat_SWalnut", "#724423", "#361C0B", rough=0.56))
    obj_post.data.materials.append(make_ao_mat("Mat_SOak",    "#E3A662", "#875422", rough=0.52))
    obj_post.data.materials.append(make_ao_mat("Mat_SBrass",  "#F4C147", "#9C6916", rough=0.28, coat=0.30))
    obj_post.data.materials.append(make_ao_mat("Mat_SSprout", "#7BE266", "#358038", rough=0.42))
    bake_procedural_to_png(obj_post, "Signpost_Body_Albedo", res=512, samples=16, roughness=0.56, supersample=2)

    # Separate clean cream plaques proud on front of the 3 signboards (ready for crisp SurfaceGui!)
    bm_f = bmesh.new()
    for (bz, yaw_d) in board_specs:
        add_beveled_box(bm_f, Vector((0, -0.58, bz)), (4.82, 0.10, 0.84), rot_euler=(0, 0, math.radians(yaw_d)), bevel=0.03, mat_index=0)
    obj_faces = make_obj_from_bm("Signpost_Faces", bm_f, col, smooth=False)
    obj_faces.data.materials.append(make_ao_mat("Mat_SPlaque", "#FAF1D6", "#C4B48C", rough=0.60))
    bake_procedural_to_png(obj_faces, "Signpost_Faces_Albedo", res=512, samples=12, roughness=0.60, supersample=2)

    parts = [obj_post, obj_faces]
    for p in parts: p.parent = root; p.matrix_parent_inverse = root.matrix_world.inverted()
    return root, parts


def audit_and_export(name, root, parts):
    bpy.context.view_layer.update()
    tot_t, tot_nm, tot_za, min_z = 0, 0, 0, 1e9
    for obj in parts:
        bm = bmesh.new(); bm.from_mesh(obj.data); bmesh.ops.triangulate(bm, faces=bm.faces)
        tot_t += len(bm.faces); tot_nm += sum(1 for e in bm.edges if not e.is_manifold); tot_za += sum(1 for f in bm.faces if f.calc_area() < 1e-8)
        bm.free()
        for v in obj.data.vertices: min_z = min(min_z, (obj.matrix_world @ v.co).z)
    print(f"[AUDIT] {name:22s} | Tris: {tot_t:5d} | NM: {tot_nm} | ZA: {tot_za} | MIN Z: {min_z:.4f}")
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
    col = get_or_create_collection("Cozy_Plaza_Furniture_Pack")
    r_bench, p_bench = build_park_bench(col)
    r_plant, p_plant = build_plaza_planter(col)
    r_sign,  p_sign  = build_signpost(col)

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "Cozy_Plaza_Furniture_Pack.blend"))
    f1 = audit_and_export("Cozy_Park_Bench",    r_bench, p_bench)
    f2 = audit_and_export("Cozy_Plaza_Planter", r_plant, p_plant)
    f3 = audit_and_export("Sanctuary_Signpost", r_sign,  p_sign)

    # Arrange all 3 cleanly side-by-side with Baby T-Rex for unified Plaza Furniture QC render!
    r_bench.location = Vector((-6.5, -1.5, 0.0))
    r_plant.location = Vector(( 1.5,  1.2, 0.0))
    r_sign.location  = Vector(( 8.2, -1.5, 0.0))

    studio_col = get_or_create_collection("QC_Studio")
    scene = bpy.context.scene; scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 44
    scene.cycles.use_denoising = True; scene.render.resolution_x = 1120; scene.render.resolution_y = 760
    scene.render.image_settings.file_format = 'PNG'; scene.view_settings.view_transform = 'AgX'
    try: scene.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    world = bpy.data.worlds.new("QC_World"); scene.world = world
    bg = world.node_tree.nodes.get("Background"); bg.inputs["Color"].default_value = hex_rgba("#DCF0FA"); bg.inputs["Strength"].default_value = 0.92
    bm_f = bmesh.new(); bmesh.ops.create_grid(bm_f, x_segments=1, y_segments=1, size=60.0)
    bmesh.ops.translate(bm_f, verts=bm_f.verts, vec=Vector((0, 0, -0.002)))
    mf = bpy.data.materials.new("QC_Floor"); mf.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = hex_rgba("#EFE7D6")
    obj_f = make_obj_from_bm("QC_Floor", bm_f, studio_col, smooth=False); obj_f.data.materials.append(mf)

    def add_l(n, loc, tgt, e, s, h):
        ld = bpy.data.lights.new(n, type='AREA'); ld.energy = e; ld.size = s; ld.color = hex_rgba(h)[:3]
        lo = bpy.data.objects.new(n, ld); lo.location = Vector(loc)
        lo.rotation_euler = (Vector(tgt) - lo.location).to_track_quat('-Z', 'Y').to_euler(); link_only(lo, studio_col)
    add_l("Key", (-16, -20, 18), (1,0,3), 6500, 12.0, "#FFF6E3")
    add_l("Fill", (20, -14, 12), (1,0,3), 2800, 16.0, "#DCF0FF")
    add_l("Rim", (4, 20, 15), (1,0,3), 4200, 10.0, "#FFE9C8")

    if os.path.exists(TREX_BLEND):
        with bpy.data.libraries.load(TREX_BLEND, link=False) as (df, dt):
            if "Baby_TRex_Gardener" in df.collections: dt.collections = ["Baby_TRex_Gardener"]
        for ca in dt.collections:
            if ca:
                scene.collection.children.link(ca)
                for o in ca.objects:
                    if o.parent is None:
                        o.location = Vector((-1.6, -4.4, 0.0)); o.rotation_euler = Euler((0, 0, math.radians(-18)), 'XYZ')

    cam_d = bpy.data.cameras.new("QC_Cam"); cam_obj = bpy.data.objects.new("QC_Cam", cam_d)
    link_only(cam_obj, studio_col); scene.camera = cam_obj
    cam_obj.data.lens = 38; cam_obj.location = Vector((-3.5, -22.5, 8.2))
    cam_obj.rotation_euler = (Vector((1.0, 0.0, 2.8)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(QC_DIR, "01_plaza_furniture_showcase_v1.png")
    bpy.ops.render.render(write_still=True)

    verify_fbx(f1, 1); verify_fbx(f2, 1); verify_fbx(f3, 2)
    print("[DONE] Asset #12 Cozy_Plaza_Furniture_Pack v1 COMPLETE!")


if __name__ == "__main__":
    main()
