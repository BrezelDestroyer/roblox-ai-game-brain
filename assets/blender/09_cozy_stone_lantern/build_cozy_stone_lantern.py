"""
DUO DINO SANCTUARY — Asset #09: Cozy_Stone_Lantern (v1 — 40x Instanced Garden Lamp!)
Map-Overhaul #5 / 10 — Replaces ALL 40 boxy Studio CozyLantern posts across Plaza, Bridges & Islands!
Matches Baby_TRex_Gardener, Sanctuary_Cozy_Tree, Weather_Totem_Shrine & Shops 1:1!

2 Clean Watertight MeshParts (Mobile 40x Instancing Budget <= 2,400 Tris | 0 Non-Manifold | MIN Z = 0.0000):
  1. Lantern_PostAndCage — Beveled octagonal sandstone base pedestal with tiny moss tuft & pebbles,
                           gently S-curved warm timber post with brass collar band, curved bronze
                           hanger crook & hanging hexagonal antique-bronze lantern cage (512^2 SS x2)!
  2. Lantern_GlowCore    — SEPARATE MeshPart for live SanctuaryLanternLight Twilight/Night glow:
                           warm golden-amber faceted lantern glass inside the bronze cage (512^2 SS x2)!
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


def eval_catmull_rom(ctrl_pts, samples_per_seg=4):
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


def add_watertight_tube(bm, pts, radii, segs=8, domed_ends=True, mat_index=0):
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


def make_ao_mat(name, col_hex, ao_hex, rough=0.50, coat=0.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree; ns, ls = nt.nodes, nt.links
    bsdf = ns.get("Principled BSDF"); bsdf.inputs["Roughness"].default_value = rough
    if "Coat Weight" in bsdf.inputs and coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
    ao = ns.new("ShaderNodeAmbientOcclusion"); ao.samples = 12; ao.inputs["Distance"].default_value = 0.7
    ar = ns.new("ShaderNodeValToRGB")
    ar.color_ramp.elements[0].position = 0.14; ar.color_ramp.elements[0].color = hex_rgba(ao_hex)
    ar.color_ramp.elements[1].position = 0.86; ar.color_ramp.elements[1].color = (1, 1, 1, 1)
    ls.new(ao.outputs["AO"], ar.inputs["Fac"])
    mx = ns.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.inputs["Factor"].default_value = 0.36; mx.inputs["A"].default_value = hex_rgba(col_hex)
    ls.new(ar.outputs["Color"], mx.inputs["B"]); ls.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    return m


def bake_procedural_to_png(obj, tex_name, res=512, samples=16, roughness=0.52, coat=0.0, supersample=2):
    set_active(obj)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.015)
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


LANTERN_CENTER = Vector((0.0, -1.28, 5.25))


def build_post_and_cage(col):
    bm = bmesh.new()
    # 0 = Warm Sandstone Pedestal (#DEC498)
    # 1 = Cozy Walnut Timber Post (#7A4B28)
    # 2 = Antique Bronze Crook & Cage (#8F592E)
    # 3 = Polished Brass Collar & Finial (#F2BE46)
    # 4 = Lush Base Moss Tuft (#5DC257)

    # A) Stepped Octagonal Sandstone Base Pedestal (100% grounded at Z = 0.0000!)
    add_beveled_prism(bm, Vector((0, 0, 0.32)), 0.72, 0.64, 0.64, sides=8, yaw=math.pi/8, bevel=0.06, mat_index=0)
    add_beveled_prism(bm, Vector((0, 0, 0.78)), 0.56, 0.46, 0.36, sides=8, yaw=math.pi/8, bevel=0.05, mat_index=0)
    # Lush cozy moss cushion nestled naturally on the stone pedestal shoulder (no stray gumdrop!)
    add_ellipsoid(bm, Vector((0.36, -0.34, 0.62)), (0.34, 0.28, 0.16), u_segs=7, v_segs=5, mat_index=4)
    add_ellipsoid(bm, Vector((0.52, -0.14, 0.56)), (0.22, 0.22, 0.14), u_segs=7, v_segs=4, mat_index=4)
    add_ellipsoid(bm, Vector((-0.58, -0.36, 0.14)), (0.26, 0.22, 0.15), u_segs=7, v_segs=4, mat_index=0, clamp_z_min=0.0)

    # B) Gently Curved Storybook Timber Post (Z = 0.85 .. 6.25)
    post_pts = eval_catmull_rom([
        Vector((0.0,  0.00, 0.82)),
        Vector((0.0,  0.08, 2.55)),
        Vector((0.0,  0.02, 4.55)),
        Vector((0.0, -0.14, 6.22)),
    ], samples_per_seg=3)
    post_rads = [0.27 - 0.06 * (i / float(len(post_pts) - 1)) for i in range(len(post_pts))]
    add_watertight_tube(bm, post_pts, post_rads, segs=8, domed_ends=True, mat_index=1)
    # Decorative brass collar rings & finial cap
    add_beveled_prism(bm, Vector((0, 0.06, 1.55)), 0.32, 0.32, 0.20, sides=8, bevel=0.03, mat_index=3)
    add_beveled_prism(bm, Vector((0, -0.11, 5.95)), 0.28, 0.30, 0.22, sides=8, bevel=0.03, mat_index=3)
    add_ellipsoid(bm, Vector((0, -0.16, 6.48)), (0.24, 0.24, 0.24), u_segs=8, v_segs=6, mat_index=3)

    # C) Graceful Curved Antique-Bronze Hanger Crook extending forward to LANTERN_CENTER!
    crook_pts = eval_catmull_rom([
        Vector((0.0, -0.10, 5.95)),
        Vector((0.0, -0.58, 6.52)),
        Vector((0.0, -1.08, 6.56)),
        Vector((0.0, -1.28, 6.22)),
        Vector((0.0, -1.28, 5.92)),
    ], samples_per_seg=3)
    add_watertight_tube(bm, crook_pts, [0.095] * len(crook_pts), segs=6, domed_ends=True, mat_index=2)
    # Small curly scroll support brace anchored SOLIDLY from post right into the crook apex!
    scroll_pts = eval_catmull_rom([Vector((0, -0.04, 5.18)), Vector((0, -0.46, 5.82)), Vector((0, -0.78, 6.52))], samples_per_seg=2)
    add_watertight_tube(bm, scroll_pts, [0.072] * len(scroll_pts), segs=5, domed_ends=False, mat_index=2)

    # D) Hanging Hexagonal Antique-Bronze Lantern Cage (Z = 4.55 .. 5.95 around LANTERN_CENTER!)
    lc = LANTERN_CENTER
    # Pitched hexagonal bronze roof cap + finial
    add_beveled_prism(bm, lc + Vector((0, 0, 0.56)), 0.58, 0.16, 0.34, sides=6, bevel=0.03, mat_index=2)
    add_ellipsoid(bm, lc + Vector((0, 0, 0.78)), (0.14, 0.14, 0.16), u_segs=6, v_segs=4, mat_index=3)
    # Lower hexagonal bronze dish + bottom finial drop
    add_beveled_prism(bm, lc + Vector((0, 0, -0.56)), 0.34, 0.48, 0.22, sides=6, bevel=0.03, mat_index=2)
    add_ellipsoid(bm, lc + Vector((0, 0, -0.74)), (0.12, 0.12, 0.14), u_segs=6, v_segs=4, mat_index=3)
    # 6 slender corner cage ribs connecting roof cap solidly to bottom dish!
    for k in range(6):
        a = k * math.pi / 3.0
        p_top = lc + Vector((math.cos(a) * 0.44, math.sin(a) * 0.44,  0.42))
        p_bot = lc + Vector((math.cos(a) * 0.38, math.sin(a) * 0.38, -0.46))
        add_watertight_tube(bm, [p_top, p_bot], [0.042, 0.038], segs=4, domed_ends=False, mat_index=2)

    for v in bm.verts:
        if v.co.z < 0.0:
            v.co.z = 0.0

    obj = make_obj_from_bm("Lantern_PostAndCage", bm, col, smooth=True)
    obj.data.materials.append(make_ao_mat("Mat_LantStone",  "#E0C69A", "#846848", rough=0.72))
    obj.data.materials.append(make_ao_mat("Mat_LantWood",   "#7D4D29", "#3B1F0D", rough=0.56))
    obj.data.materials.append(make_ao_mat("Mat_LantBronze", "#8E572C", "#42230E", rough=0.38))
    obj.data.materials.append(make_ao_mat("Mat_LantBrass",  "#F4C147", "#9C6916", rough=0.28, coat=0.30))
    obj.data.materials.append(make_ao_mat("Mat_LantMoss",   "#62C65A", "#2C6E36", rough=0.58))
    bake_procedural_to_png(obj, "Lantern_PostAndCage_Albedo", res=512, samples=16, roughness=0.50, coat=0.14, supersample=2)
    return obj


def build_glow_core(col):
    bm = bmesh.new()
    add_beveled_prism(bm, LANTERN_CENTER, 0.33, 0.38, 0.84, sides=6, bevel=0.03, mat_index=0)
    obj = make_obj_from_bm("Lantern_GlowCore", bm, col, smooth=False)
    obj.data.materials.append(make_ao_mat("Mat_LantAmberGlass", "#FFD966", "#D98A1C", rough=0.18, coat=0.55))
    bake_procedural_to_png(obj, "Lantern_GlowCore_Albedo", res=512, samples=14, roughness=0.18, coat=0.55, supersample=2)
    return obj


def run_roblox_audit(parts, tag="v1"):
    bpy.context.view_layer.update()
    print("\n" + "=" * 72)
    print(f"ROBLOX 3D QUALITY AUDIT — Asset #09: Cozy_Stone_Lantern ({tag})")
    print("=" * 72)
    tot_t, tot_nm, tot_za = 0, 0, 0
    min_co, max_co = Vector((1e9, 1e9, 1e9)), Vector((-1e9, -1e9, -1e9))
    for obj in parts:
        bm = bmesh.new(); bm.from_mesh(obj.data); bmesh.ops.triangulate(bm, faces=bm.faces)
        t = len(bm.faces); nm = sum(1 for e in bm.edges if not e.is_manifold); za = sum(1 for f in bm.faces if f.calc_area() < 1e-8)
        bm.free()
        for vt in obj.data.vertices:
            wc = obj.matrix_world @ vt.co
            min_co.x = min(min_co.x, wc.x); min_co.y = min(min_co.y, wc.y); min_co.z = min(min_co.z, wc.z)
            max_co.x = max(max_co.x, wc.x); max_co.y = max(max_co.y, wc.y); max_co.z = max(max_co.z, wc.z)
        tot_t += t; tot_nm += nm; tot_za += za
        print(f"  - {obj.name:22s} | Tris: {t:5d} | NonManifold: {nm:3d} | ZeroArea: {za:2d}")
    d = max_co - min_co
    print(f"  TOTAL TRIANGLES: {tot_t} (40x Instanced Target <= 2,400) | NON-MANIFOLD: {tot_nm} | ZERO-AREA: {tot_za}")
    print(f"  BBOX: {d.x:.3f} x {d.y:.3f} x {d.z:.3f} studs | MIN Z: {min_co.z:.4f}")
    print("=" * 72 + "\n")


def export_all(root, parts):
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "Cozy_Stone_Lantern.blend"))
    bpy.ops.object.select_all(action='DESELECT')
    root.select_set(True)
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT_DIR, "Cozy_Stone_Lantern.glb"), export_format='GLB', use_selection=True, export_apply=True, export_yup=True)
    fbx_path = os.path.join(OUT_DIR, "Cozy_Stone_Lantern.fbx")
    bpy.ops.export_scene.fbx(
        filepath=fbx_path, use_selection=True, apply_scale_options='FBX_SCALE_UNITS',
        axis_forward='-Z', axis_up='Y', bake_anim=False, add_leaf_bones=False,
        path_mode='COPY', embed_textures=True,
    )
    return fbx_path


def setup_qc_studio_and_render(tag="v1"):
    studio_col = get_or_create_collection("QC_Studio")
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 44
    scene.cycles.use_denoising = True; scene.render.resolution_x = 640; scene.render.resolution_y = 640
    scene.render.image_settings.file_format = 'PNG'; scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
    world = bpy.data.worlds.new("QC_World"); scene.world = world
    bg = world.node_tree.nodes.get("Background"); bg.inputs["Color"].default_value = hex_rgba("#DCF0FA"); bg.inputs["Strength"].default_value = 0.92
    bm_floor = bmesh.new(); bmesh.ops.create_grid(bm_floor, x_segments=1, y_segments=1, size=40.0)
    bmesh.ops.translate(bm_floor, verts=bm_floor.verts, vec=Vector((0, 0, -0.002)))
    mat_floor = bpy.data.materials.new("QC_FloorMat"); nt = mat_floor.node_tree
    bsdf = nt.nodes.get("Principled BSDF"); bsdf.inputs["Roughness"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord"); chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 24.0; chk.inputs["Color1"].default_value = hex_rgba("#F5EFE2"); chk.inputs["Color2"].default_value = hex_rgba("#E8DFCD")
    nt.links.new(tc.outputs["Object"], chk.inputs["Vector"]); nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])
    obj_floor = make_obj_from_bm("QC_Floor", bm_floor, studio_col, smooth=False); obj_floor.data.materials.append(mat_floor)

    def add_light(name, loc, tgt, energy, size, col_hex):
        ld = bpy.data.lights.new(name, type='AREA'); ld.energy = energy; ld.size = size; ld.color = hex_rgba(col_hex)[:3]
        lo = bpy.data.objects.new(name, ld); lo.location = Vector(loc)
        lo.rotation_euler = (Vector(tgt) - lo.location).to_track_quat('-Z', 'Y').to_euler()
        link_only(lo, studio_col)

    c = (0.0, -0.5, 3.4)
    add_light("KeyLight",  (-8.0, -10.0, 11.0), c, 1800, 6.0, "#FFF6E3")
    add_light("FillLight", ( 9.0,  -6.0,  7.0), c,  750, 8.0, "#DCF0FF")
    add_light("RimLight",  ( 4.0,  10.0,  9.0), c, 1100, 5.0, "#FFE9C8")

    cam_d = bpy.data.cameras.new("QC_Cam"); cam_obj = bpy.data.objects.new("QC_Cam", cam_d)
    link_only(cam_obj, studio_col); scene.camera = cam_obj

    views = [
        (f"01_hero_34_{tag}.png",      Vector((-6.5, -8.5, 4.6)), Vector((0.0, -0.5, 3.4)), 44),
        (f"02_side_prof_{tag}.png",    Vector(( 8.8, -0.6, 3.8)), Vector((0.0, -0.5, 3.4)), 44),
        (f"03_closeup_cage_{tag}.png", Vector((-3.2, -4.4, 5.4)), Vector((0.0, -1.0, 5.4)), 48),
        (f"04_closeup_base_{tag}.png", Vector((-3.2, -4.0, 1.8)), Vector((0.0,  0.0, 0.8)), 48),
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
    sheet[h:2*h, 0:w, :] = to_arr(imgs[0]); sheet[h:2*h, w:2*w, :] = to_arr(imgs[2])
    sheet[0:h,   0:w, :] = to_arr(imgs[1]); sheet[0:h,   w:2*w, :] = to_arr(imgs[3])
    out_img = bpy.data.images.new(f"QC_Sheet_{tag}", width=w * 2, height=h * 2, alpha=True)
    out_img.pixels.foreach_set(sheet.ravel())
    out_img.filepath_raw = os.path.join(QC_DIR, f"qc_sheet_{tag}.png"); out_img.file_format = 'PNG'; out_img.save()

    if os.path.exists(TREX_BLEND):
        with bpy.data.libraries.load(TREX_BLEND, link=False) as (df, dt):
            if "Baby_TRex_Gardener" in df.collections:
                dt.collections = ["Baby_TRex_Gardener"]
        for ca in dt.collections:
            if ca:
                scene.collection.children.link(ca)
                for o in ca.objects:
                    if o.parent is None:
                        o.location = Vector((1.75, -0.95, 0.0))
                        o.rotation_euler = Euler((0.0, 0.0, math.radians(-24.0)), 'XYZ')
        scene.render.resolution_x = 900; scene.render.resolution_y = 840
        cam_obj.data.lens = 42; cam_obj.location = Vector((-5.5, -10.5, 4.2))
        cam_obj.rotation_euler = (Vector((0.6, -0.5, 3.2)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(QC_DIR, f"05_style_match_trex_{tag}.png")
        bpy.ops.render.render(write_still=True)


def verify_fbx_roundtrip(fbx_path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fbx_path)
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    tex_ok = sum(1 for m in meshes if any(n.type == 'TEX_IMAGE' and n.image is not None for mat in m.data.materials if mat and mat.node_tree for n in mat.node_tree.nodes))
    min_z = min((m.matrix_world @ v.co).z for m in meshes for v in m.data.vertices)
    print(f"[FBX VERIFY] {os.path.basename(fbx_path)} | Meshes with Texture: {tex_ok}/{len(meshes)} | MIN Z: {min_z:.4f}")
    assert tex_ok == len(meshes) and len(meshes) == 2, "FBX texture verify failed!"
    assert abs(min_z) < 0.01, f"FBX MIN Z drift: {min_z}"


def main():
    clear_scene()
    col = get_or_create_collection("Cozy_Stone_Lantern")
    root = bpy.data.objects.new("Cozy_Stone_Lantern", None)
    root.empty_display_type = 'PLAIN_AXES'
    link_only(root, col)
    parts = [build_post_and_cage(col), build_glow_core(col)]
    for p in parts:
        p.parent = root; p.matrix_parent_inverse = root.matrix_world.inverted()
    run_roblox_audit(parts, tag="v2")
    fbx_path = export_all(root, parts)
    setup_qc_studio_and_render(tag="v2")
    verify_fbx_roundtrip(fbx_path)
    print("[DONE] Asset #09 Cozy_Stone_Lantern v2 COMPLETE!")


if __name__ == "__main__":
    main()
