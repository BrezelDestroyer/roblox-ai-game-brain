"""
DUO DINO SANCTUARY — Asset #13: Prehistoric_Foliage_And_Rocks (v1 — 4-Model Nature Pack!)
Map-Overhaul #9 / 10 — Replaces ALL 12 sunk ferns, 10 sphere bushes, 6 blocky rocks & 6 neon crystal bricks!

Exports FOUR ready-to-import FBX/GLB models (0 Non-Manifold, MIN Z = 0.0000, 100% 2x SS Baked PNGs):
  1. Prehistoric_Fern.fbx      — Arching 7-frond sculpted prehistoric fern rosette + central fiddlehead!
  2. Cozy_Flower_Bush.fbx      — Lush scalloped organic berry/blossom bush with coral & buttercup blooms!
  3. Cozy_Mossy_Boulder.fbx    — Trio of chiseled warm sandstone boulders crowned with scalloped moss!
  4. Amber_Crystal_Cluster.fbx — 5-shard faceted glowing golden-amber crystal outcrop on mossy rock base!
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


def make_obj_from_bm(name, bm, col, smooth=True):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = smooth
    obj = bpy.data.objects.new(name, mesh)
    link_only(obj, col)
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
    pts = [ctrl_pts[0]] + list(ctrl_pts) + [ctrl_pts[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        steps = samples_per_seg if i < len(pts) - 3 else samples_per_seg + 1
        for k in range(steps):
            t = k / float(samples_per_seg); t2 = t * t; t3 = t2 * t
            out.append(0.5 * ((2*p1) + (-p0+p2)*t + (2*p0-5*p1+4*p2-p3)*t2 + (-p0+3*p1-3*p2+p3)*t3))
    return out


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


def add_ellipsoid(bm, center, radii, rot_euler=(0,0,0), u_segs=8, v_segs=5, mat_index=0, clamp_z_min=None):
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


def add_faceted_rock(bm, center, radii, rot_euler=(0,0,0), seed=1.0, mat_index=0, clamp_z_min=0.0):
    tmp = bmesh.new()
    bmesh.ops.create_icosphere(tmp, subdivisions=2, radius=1.0)
    for v in tmp.verts:
        # Chiseled stylized low-poly rock facets!
        n = 1.0 + 0.14 * math.sin(v.co.x * 3.1 + seed) + 0.11 * math.cos(v.co.y * 3.7 - seed) + 0.09 * math.sin(v.co.z * 2.9 + seed)
        v.co *= n
        if v.co.z < -0.35: v.co.z = -0.35  # Flat-ish seated underside
    m = Matrix.Translation(center) @ Euler(rot_euler, 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((radii[0], radii[1], radii[2], 1.0))
    bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
    if clamp_z_min is not None:
        for v in tmp.verts:
            if v.co.z < clamp_z_min: v.co.z = clamp_z_min
    for f in tmp.faces:
        f.material_index = mat_index; f.smooth = False
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    append_bm(bm, tmp)


def add_crystal_shard(bm, base_pos, axis_dir, length, radius, mat_index=0):
    d = axis_dir.normalized()
    ref = Vector((0,0,1)) if abs(d.z) < 0.9 else Vector((1,0,0))
    s1 = d.cross(ref).normalized(); s2 = d.cross(s1).normalized()
    segs = 6
    prof = [(0.0, 0.85), (0.18, 1.0), (0.74, 0.86), (0.93, 0.36), (1.0, 0.05)]
    rings = [[base_pos + d*(t*length) + s1*(math.cos(2*math.pi*i/segs)*radius*rf) + s2*(math.sin(2*math.pi*i/segs)*radius*rf) for i in range(segs)] for (t, rf) in prof]
    add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=mat_index)


def make_ao_mat(name, col_hex, ao_hex, rough=0.54, coat=0.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree; ns, ls = nt.nodes, nt.links
    bsdf = ns.get("Principled BSDF"); bsdf.inputs["Roughness"].default_value = rough
    if "Coat Weight" in bsdf.inputs and coat > 0.0: bsdf.inputs["Coat Weight"].default_value = coat
    ao = ns.new("ShaderNodeAmbientOcclusion"); ao.samples = 12; ao.inputs["Distance"].default_value = 0.7
    ar = ns.new("ShaderNodeValToRGB")
    ar.color_ramp.elements[0].position = 0.14; ar.color_ramp.elements[0].color = hex_rgba(ao_hex)
    ar.color_ramp.elements[1].position = 0.86; ar.color_ramp.elements[1].color = (1, 1, 1, 1)
    ls.new(ao.outputs["AO"], ar.inputs["Fac"])
    mx = ns.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.inputs["Factor"].default_value = 0.38; mx.inputs["A"].default_value = hex_rgba(col_hex)
    ls.new(ar.outputs["Color"], mx.inputs["B"]); ls.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    return m


def bake_procedural_to_png(obj, tex_name, res=512, samples=16, roughness=0.54, coat=0.0, supersample=2):
    set_active(obj)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.015)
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


# 1. Prehistoric_Fern
def build_fern(col):
    root = bpy.data.objects.new("Prehistoric_Fern", None); root.empty_display_type = 'PLAIN_AXES'; link_only(root, col)
    bm = bmesh.new()
    # 0 = Deep Emerald Base (#378C44), 1 = Bright Prehistoric Frond (#6EDB64), 2 = Sunlit Fiddlehead (#B4F27B)
    add_ellipsoid(bm, Vector((0, 0, 0.22)), (0.58, 0.58, 0.28), u_segs=8, v_segs=5, mat_index=0, clamp_z_min=0.0)
    for i in range(7):
        a = 2.0 * math.pi * i / 7.0
        ca, sa = math.cos(a), math.sin(a)
        h_mult = 1.0 + 0.16 * math.sin(i * 2.1)
        pts = eval_catmull_rom([
            Vector((ca * 0.15, sa * 0.15, 0.18)),
            Vector((ca * 0.65, sa * 0.65, 1.05 * h_mult)),
            Vector((ca * 1.35, sa * 1.35, 1.32 * h_mult)),
            Vector((ca * 2.05, sa * 2.05, 0.92 * h_mult)),
        ], samples_per_seg=2)
        n = len(pts)
        rads = [(0.14 + 0.34 * math.sin((k / float(n-1)) * math.pi), 0.08 + 0.06 * math.sin((k / float(n-1)) * math.pi)) for k in range(n)]
        add_watertight_tube(bm, pts, rads, segs=6, domed_ends=True, mat_index=1 if i%2==0 else 0)
    # Cute central curled fiddlehead bud!
    add_ellipsoid(bm, Vector((0, 0, 0.68)), (0.24, 0.24, 0.34), u_segs=7, v_segs=5, mat_index=2)
    for v in bm.verts:
        if v.co.z < 0.0: v.co.z = 0.0
    obj = make_obj_from_bm("Fern_Mesh", bm, col, smooth=True)
    obj.data.materials.append(make_ao_mat("Mat_FernDeep", "#3A9446", "#1C5226", rough=0.52))
    obj.data.materials.append(make_ao_mat("Mat_FernLit",  "#74DF67", "#327D36", rough=0.46))
    obj.data.materials.append(make_ao_mat("Mat_FernBud",  "#B6F27E", "#5A9E3C", rough=0.42))
    bake_procedural_to_png(obj, "Prehistoric_Fern_Albedo", res=512, samples=16, roughness=0.48, supersample=2)
    obj.parent = root; obj.matrix_parent_inverse = root.matrix_world.inverted()
    return root, [obj]


# 2. Cozy_Flower_Bush
def build_flower_bush(col):
    root = bpy.data.objects.new("Cozy_Flower_Bush", None); root.empty_display_type = 'PLAIN_AXES'; link_only(root, col)
    bm = bmesh.new()
    # 0 = Deep Bush Green (#3E9B49), 1 = Sunlit Bush Leaf (#7CE068), 2 = Coral Blossom (#F06652), 3 = Sunlit Buttercup (#FFD652)
    add_ellipsoid(bm, Vector((0, 0, 0.72)), (1.18, 1.08, 0.85), u_segs=10, v_segs=6, mat_index=0, clamp_z_min=0.0)
    for i in range(6):
        a = 2.0 * math.pi * i / 6.0 + 0.3
        add_ellipsoid(bm, Vector((math.cos(a)*0.78, math.sin(a)*0.72, 0.56 + 0.14*math.sin(i*2))), (0.64, 0.58, 0.52), u_segs=8, v_segs=5, mat_index=1 if i%2==0 else 0, clamp_z_min=0.0)
    add_ellipsoid(bm, Vector((0.08, -0.06, 1.24)), (0.72, 0.66, 0.50), u_segs=8, v_segs=5, mat_index=1)
    # 7 Cheerful Stylized Blossoms perched cleanly ON the outer bush lobes!
    flowers = [
        (Vector((-0.85, -0.78, 0.82)), 2), (Vector(( 0.88, -0.68, 0.76)), 3),
        (Vector((-0.25, -1.02, 1.08)), 3), (Vector(( 0.38, -0.25, 1.62)), 2),
        (Vector((-0.52,  0.75, 0.95)), 2), (Vector(( 0.75,  0.65, 0.88)), 3),
        (Vector((-0.32,  0.18, 1.56)), 3),
    ]
    for (fp, fmat) in flowers:
        add_ellipsoid(bm, fp, (0.20, 0.20, 0.16), u_segs=7, v_segs=5, mat_index=fmat)
    for v in bm.verts:
        if v.co.z < 0.0: v.co.z = 0.0
    obj = make_obj_from_bm("Bush_Mesh", bm, col, smooth=True)
    obj.data.materials.append(make_ao_mat("Mat_BushDark",  "#3E9D4A", "#1E5929", rough=0.56))
    obj.data.materials.append(make_ao_mat("Mat_BushLit",   "#7CE268", "#358038", rough=0.50))
    obj.data.materials.append(make_ao_mat("Mat_FlowCoral", "#F26952", "#9A3022", rough=0.38, coat=0.20))
    obj.data.materials.append(make_ao_mat("Mat_FlowYel",   "#FFD752", "#B57E18", rough=0.38, coat=0.20))
    bake_procedural_to_png(obj, "Cozy_Flower_Bush_Albedo", res=512, samples=16, roughness=0.52, supersample=2)
    obj.parent = root; obj.matrix_parent_inverse = root.matrix_world.inverted()
    return root, [obj]


# 3. Cozy_Mossy_Boulder
def build_mossy_boulder(col):
    root = bpy.data.objects.new("Cozy_Mossy_Boulder", None); root.empty_display_type = 'PLAIN_AXES'; link_only(root, col)
    bm = bmesh.new()
    # 0 = Warm Sandstone Boulder A (#D2AB7E), 1 = Terracotta Boulder B (#B58459), 2 = Lush Moss Cap (#62C85A)
    add_faceted_rock(bm, Vector(( 0.00,  0.00, 0.85)), (1.55, 1.32, 1.18), rot_euler=(0.05, -0.06, 0.4), seed=1.3, mat_index=0, clamp_z_min=0.0)
    add_faceted_rock(bm, Vector((-1.25, -0.55, 0.52)), (0.95, 0.85, 0.72), rot_euler=(-0.06, 0.08, 1.2), seed=2.9, mat_index=1, clamp_z_min=0.0)
    add_faceted_rock(bm, Vector(( 1.15,  0.58, 0.44)), (0.82, 0.72, 0.62), rot_euler=(0.04, 0.05, -0.7), seed=4.5, mat_index=1, clamp_z_min=0.0)
    # Lush sculpted moss cushions draped over the main boulder peak!
    add_ellipsoid(bm, Vector(( 0.05, -0.05, 1.82)), (0.98, 0.82, 0.34), u_segs=8, v_segs=5, mat_index=2)
    add_ellipsoid(bm, Vector((-0.55, -0.45, 1.66)), (0.55, 0.48, 0.26), u_segs=7, v_segs=4, mat_index=2)
    mz = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= mz
    obj = make_obj_from_bm("Boulder_Mesh", bm, col, smooth=True)
    obj.data.materials.append(make_ao_mat("Mat_BouldA", "#D4AE80", "#765134", rough=0.74))
    obj.data.materials.append(make_ao_mat("Mat_BouldB", "#B8875C", "#5E3B22", rough=0.76))
    obj.data.materials.append(make_ao_mat("Mat_BouldM", "#64CC5C", "#2A6B35", rough=0.56))
    bake_procedural_to_png(obj, "Cozy_Mossy_Boulder_Albedo", res=512, samples=16, roughness=0.70, supersample=2)
    obj.parent = root; obj.matrix_parent_inverse = root.matrix_world.inverted()
    return root, [obj]


# 4. Amber_Crystal_Cluster
def build_amber_crystal(col):
    root = bpy.data.objects.new("Amber_Crystal_Cluster", None); root.empty_display_type = 'PLAIN_AXES'; link_only(root, col)
    bm = bmesh.new()
    # 0 = Mossy Rock Base (#B98B60), 1 = Glowing Golden Amber Crystal (#FBC33E), 2 = Warm Honey-Orange Crystal (#F2992A)
    add_faceted_rock(bm, Vector((0, 0, 0.35)), (1.55, 1.42, 0.58), seed=5.2, mat_index=0, clamp_z_min=0.0)
    shards = [
        (Vector(( 0.00,  0.00, 0.22)), Vector(( 0.04, -0.05, 1.00)), 3.65, 0.68, 1),
        (Vector((-0.68, -0.32, 0.18)), Vector((-0.34, -0.18, 0.92)), 2.55, 0.50, 2),
        (Vector(( 0.72, -0.22, 0.18)), Vector(( 0.36, -0.12, 0.92)), 2.35, 0.46, 1),
        (Vector((-0.25,  0.65, 0.16)), Vector((-0.15,  0.38, 0.90)), 2.10, 0.42, 2),
        (Vector(( 0.42,  0.55, 0.16)), Vector(( 0.28,  0.32, 0.90)), 1.75, 0.38, 1),
    ]
    for (bp, ax, ln, rd, mi) in shards:
        add_crystal_shard(bm, bp, ax, ln, rd, mat_index=mi)
    mz = min(v.co.z for v in bm.verts)
    for v in bm.verts:
        v.co.z -= mz
    obj = make_obj_from_bm("AmberCrystal_Mesh", bm, col, smooth=False)
    obj.data.materials.append(make_ao_mat("Mat_CrystRock", "#BA8C60", "#5E3B22", rough=0.74))
    obj.data.materials.append(make_ao_mat("Mat_CrystGold", "#FFCA42", "#C47214", rough=0.18, coat=0.65))
    obj.data.materials.append(make_ao_mat("Mat_CrystOrng", "#F59C2C", "#A84E0E", rough=0.20, coat=0.60))
    bake_procedural_to_png(obj, "Amber_Crystal_Cluster_Albedo", res=512, samples=16, roughness=0.26, coat=0.50, supersample=2)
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
    print(f"[AUDIT] {name:24s} | Tris: {tot_t:5d} | NM: {tot_nm} | ZA: {tot_za} | MIN Z: {min_z:.4f}")
    assert tot_nm == 0 and tot_za == 0 and abs(min_z) < 0.01
    bpy.ops.object.select_all(action='DESELECT'); root.select_set(True)
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT_DIR, f"{name}.glb"), export_format='GLB', use_selection=True, export_apply=True, export_yup=True)
    fbx_p = os.path.join(OUT_DIR, f"{name}.fbx")
    bpy.ops.export_scene.fbx(filepath=fbx_p, use_selection=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y', bake_anim=False, add_leaf_bones=False, path_mode='COPY', embed_textures=True)
    return fbx_p


def verify_fbx(fbx_p):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=fbx_p); bpy.context.view_layer.update()
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    tex_ok = sum(1 for m in meshes if any(n.type == 'TEX_IMAGE' and n.image is not None for mat in m.data.materials if mat and mat.node_tree for n in mat.node_tree.nodes))
    mz = min((m.matrix_world @ v.co).z for m in meshes for v in m.data.vertices)
    print(f"[FBX VERIFY] {os.path.basename(fbx_p)} | Tex: {tex_ok}/{len(meshes)} | MIN Z: {mz:.4f}")
    assert tex_ok == len(meshes) and len(meshes) == 1 and abs(mz) < 0.01


def main():
    clear_scene()
    col = get_or_create_collection("Prehistoric_Foliage_And_Rocks")
    r1, p1 = build_fern(col)
    r2, p2 = build_flower_bush(col)
    r3, p3 = build_mossy_boulder(col)
    r4, p4 = build_amber_crystal(col)

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "Prehistoric_Foliage_And_Rocks.blend"))
    f1 = audit_and_export("Prehistoric_Fern",      r1, p1)
    f2 = audit_and_export("Cozy_Flower_Bush",      r2, p2)
    f3 = audit_and_export("Cozy_Mossy_Boulder",    r3, p3)
    f4 = audit_and_export("Amber_Crystal_Cluster", r4, p4)

    # Side-by-side Nature Pack Showcase with Baby T-Rex!
    r1.location = Vector((-5.5, 0.0, 0.0))
    r2.location = Vector((-1.8, 0.4, 0.0))
    r3.location = Vector(( 2.2, 0.2, 0.0))
    r4.location = Vector(( 5.8, 0.0, 0.0))

    studio_col = get_or_create_collection("QC_Studio")
    scene = bpy.context.scene; scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 44
    scene.cycles.use_denoising = True; scene.render.resolution_x = 1120; scene.render.resolution_y = 720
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
    add_l("Key", (-12, -16, 15), (0,0,1.5), 4200, 10.0, "#FFF6E3")
    add_l("Fill", (14, -10, 10), (0,0,1.5), 1800, 12.0, "#DCF0FF")
    add_l("Rim", (2, 14, 12), (0,0,1.5), 2600, 8.0, "#FFE9C8")

    if os.path.exists(TREX_BLEND):
        with bpy.data.libraries.load(TREX_BLEND, link=False) as (df, dt):
            if "Baby_TRex_Gardener" in df.collections: dt.collections = ["Baby_TRex_Gardener"]
        for ca in dt.collections:
            if ca:
                scene.collection.children.link(ca)
                for o in ca.objects:
                    if o.parent is None:
                        o.location = Vector((0.2, -3.2, 0.0)); o.rotation_euler = Euler((0, 0, math.radians(-16)), 'XYZ')

    cam_d = bpy.data.cameras.new("QC_Cam"); cam_obj = bpy.data.objects.new("QC_Cam", cam_d)
    link_only(cam_obj, studio_col); scene.camera = cam_obj
    cam_obj.data.lens = 40; cam_obj.location = Vector((0.0, -17.5, 5.8))
    cam_obj.rotation_euler = (Vector((0.2, 0.0, 1.6)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(QC_DIR, "01_foliage_rocks_showcase_v1.png")
    bpy.ops.render.render(write_still=True)

    for fp in (f1, f2, f3, f4): verify_fbx(fp)
    print("[DONE] Asset #13 Prehistoric_Foliage_And_Rocks v1 COMPLETE!")


if __name__ == "__main__":
    main()
