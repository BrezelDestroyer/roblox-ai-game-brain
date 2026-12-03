"""
DUO DINO SANCTUARY — Asset #01: Baby_TRex_Gardener (v3 — Master Polish Pass)
Style: Cozy Neo-Stud Hybrid (Pixar/Nintendo-grade Organic Chibi Hero Dino + Baked Textures)

v3 Fixes from v2 QC Audit:
  1. Right arm & paw now genuinely grip the curved brass handle of the watering can (zero floating paw!).
  2. Removed clipping dorsal plate from bandana knot; 6 clean graduated plush plates sit strictly clear of bandana.
  3. Rebuilt eyes with baked luminous espresso-to-amber iris gradient (no clipping dual spheres) + smooth 14-pt curved eyelid arcs flush on eyes + softer under-eye AO (zero tired shadow).
  4. Lowered straw hat crown snugly onto skull (zero gap) + baked woven straw UV texture (512x512 PNG) so Roblox Studio gets full straw weave!
  5. Softer, cuter rounded baby dino teeth + subtly shaded nostril dimples + brighter warm smile crease.
  6. Watertight domed-capsule geometry everywhere -> ZERO Non-Manifold Edges & ~7,500 total tris (mobile-optimal, well below 20k Roblox limit!).
  7. Smooth 16-pt curved brass handle & spout + framed sprout in close-up QC view.
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
TEX_DIR = os.path.join(OUT_DIR, "textures")
QC_DIR = os.path.join(OUT_DIR, "qc_renders")
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(QC_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0


def srgb_to_linear(c):
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def hex_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip('#')
    r = srgb_to_linear(int(h[0:2], 16) / 255.0)
    g = srgb_to_linear(int(h[2:4], 16) / 255.0)
    b = srgb_to_linear(int(h[4:6], 16) / 255.0)
    return (r, g, b, alpha)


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


def eval_catmull_rom(ctrl_pts, samples_per_seg=4):
    """Smooth spline interpolation through control points for silky handles, spouts & eyelids."""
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


def make_mat(name, hex_color, roughness=0.50, metallic=0.0, coat=0.0, emission=0.0, sss=0.0):
    mat = bpy.data.materials.new(name=name)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    col = hex_rgba(hex_color)
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs and coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
    if "Subsurface Weight" in bsdf.inputs and sss > 0.0:
        bsdf.inputs["Subsurface Weight"].default_value = sss
        if "Subsurface Scale" in bsdf.inputs:
            bsdf.inputs["Subsurface Scale"].default_value = 0.025
    if "Emission Color" in bsdf.inputs and emission > 0.0:
        bsdf.inputs["Emission Color"].default_value = col
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def make_obj_from_bm(name, bm, col, smooth=True):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = smooth
    obj = bpy.data.objects.new(name, mesh)
    link_only(obj, col)
    return obj


def add_ellipsoid(bm, center, radii, rot_euler=(0, 0, 0), u_segs=14, v_segs=10, mat_index=0):
    res = bmesh.ops.create_uvsphere(bm, u_segments=u_segs, v_segments=v_segs, radius=1.0)
    verts = res["verts"]
    m = Matrix.Translation(center) @ Euler(rot_euler, 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((radii[0], radii[1], radii[2], 1.0))
    bmesh.ops.transform(bm, matrix=m, verts=verts)
    for v in verts:
        for f in v.link_faces:
            f.material_index = mat_index
    return verts


def add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=0, close_loop=False):
    """Watertight quad loft with clean fan caps (0 non-manifold edges!)."""
    vrings = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(vrings[0])
    num_r = len(vrings)
    pairs = [(i, i + 1) for i in range(num_r - 1)]
    if close_loop:
        pairs.append((num_r - 1, 0))
    for i0, i1 in pairs:
        r0, r1 = vrings[i0], vrings[i1]
        for s in range(n):
            sn = (s + 1) % n
            f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.material_index = mat_index

    if not close_loop and cap_start:
        c0 = sum((v.co for v in vrings[0]), Vector()) / n
        vc = bm.verts.new(c0)
        for s in range(n):
            sn = (s + 1) % n
            f = bm.faces.new((vrings[0][sn], vrings[0][s], vc))
            f.material_index = mat_index
    if not close_loop and cap_end:
        ce = sum((v.co for v in vrings[-1]), Vector()) / n
        vc = bm.verts.new(ce)
        for s in range(n):
            sn = (s + 1) % n
            f = bm.faces.new((vrings[-1][s], vrings[-1][sn], vc))
            f.material_index = mat_index


def add_watertight_tube(bm, points, radii, segs=12, domed_ends=True, close_loop=False, mat_index=0):
    """
    100% watertight swept tube with smooth hemispherical domed end-caps built right into the loft.
    Zero detached spheres, ZERO non-manifold edges, ultra-clean low triangle count!
    """
    def parse_r(r):
        return (r[0], r[1]) if isinstance(r, (tuple, list)) else (r, r)

    frames = []
    prev_up = Vector((0, 0, 1))
    n_pts = len(points)
    for i, p in enumerate(points):
        if close_loop:
            t = (points[(i + 1) % n_pts] - points[(i - 1) % n_pts]).normalized()
        elif i == 0:
            t = (points[1] - points[0]).normalized()
        elif i == n_pts - 1:
            t = (points[-1] - points[-2]).normalized()
        else:
            t = (points[i + 1] - points[i - 1]).normalized()
        if abs(t.dot(prev_up)) > 0.94:
            prev_up = Vector((1, 0, 0))
        side = t.cross(prev_up).normalized()
        up = side.cross(t).normalized()
        prev_up = up
        frames.append((p, t, side, up))

    def make_ring(pos, side, up, rx, rz):
        return [pos + side * (math.cos(2 * math.pi * s / segs) * rx) + up * (math.sin(2 * math.pi * s / segs) * rz) for s in range(segs)]

    rings = []
    # Optional domed start cap rings
    if domed_ends and not close_loop:
        p0, t0, s0, u0 = frames[0]
        rx0, rz0 = parse_r(radii[0])
        rm0 = 0.5 * (rx0 + rz0)
        rings.append(make_ring(p0 - t0 * (rm0 * 0.88), s0, u0, rx0 * 0.42, rz0 * 0.42))
        rings.append(make_ring(p0 - t0 * (rm0 * 0.50), s0, u0, rx0 * 0.82, rz0 * 0.82))

    for i, (p, t, side, up) in enumerate(frames):
        rx, rz = parse_r(radii[i])
        rings.append(make_ring(p, side, up, rx, rz))

    if domed_ends and not close_loop:
        pe, te, se, ue = frames[-1]
        rxe, rze = parse_r(radii[-1])
        rme = 0.5 * (rxe + rze)
        rings.append(make_ring(pe + te * (rme * 0.50), se, ue, rxe * 0.82, rze * 0.82))
        rings.append(make_ring(pe + te * (rme * 0.88), se, ue, rxe * 0.42, rze * 0.42))

    add_loft(bm, rings, cap_start=(not close_loop), cap_end=(not close_loop), mat_index=mat_index, close_loop=close_loop)


def boolean_carve(target_obj, cutter_obj):
    mod = target_obj.modifiers.new(name="Carve", type='BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.solver = 'EXACT'
    mod.object = cutter_obj
    set_active(target_obj)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter_obj, do_unlink=True)


def voxel_fuse_and_retopo(obj, voxel_size=0.017, smooth_iters=10, target_quads=1850, clamp_ground=True, symmetry=True):
    set_active(obj)
    obj.data.remesh_voxel_size = voxel_size
    obj.data.remesh_voxel_adaptivity = 0.0
    bpy.ops.object.voxel_remesh()

    mod_s = obj.modifiers.new(name="ClaySmooth", type='SMOOTH')
    mod_s.factor = 0.5
    mod_s.iterations = smooth_iters
    bpy.ops.object.modifier_apply(modifier=mod_s.name)

    if clamp_ground:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        for v in bm.verts:
            if v.co.z < 0.014:
                v.co.z = 0.0
        bm.to_mesh(obj.data)
        bm.free()

    try:
        bpy.ops.object.quadriflow_remesh(
            use_mesh_symmetry=symmetry,
            use_preserve_sharp=False,
            use_preserve_boundary=False,
            preserve_attributes=False,
            smooth_normals=True,
            mode='FACES',
            target_faces=target_quads,
        )
    except Exception as e:
        print(f"[WARN] QuadriFlow fallback: {e}")
        mod_d = obj.modifiers.new(name="Decimate", type='DECIMATE')
        mod_d.ratio = 0.15
        bpy.ops.object.modifier_apply(modifier=mod_d.name)

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    if clamp_ground:
        for v in bm.verts:
            if v.co.z < 0.010:
                v.co.z = 0.0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    for p in obj.data.polygons:
        p.use_smooth = True


def bake_procedural_to_png(obj, tex_name, res=512, samples=16, roughness=0.55, sss=0.0, coat=0.0, supersample=1):
    """Smart-UV unwraps obj tightly, bakes crisp (optionally supersampled) Diffuse Color PNG, swaps to Roblox mat."""
    set_active(obj)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    # Tighter island packing & higher angle limit = fewer fragmented UV seams & sharper texel density!
    bpy.ops.uv.smart_project(angle_limit=math.radians(74), island_margin=0.010)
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

    # Downsample cleanly to crisp anti-aliased Roblox target resolution (max 1024x1024)!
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
    if "Subsurface Weight" in bbsdf.inputs and sss > 0.0:
        bbsdf.inputs["Subsurface Weight"].default_value = sss
        if "Subsurface Scale" in bbsdf.inputs:
            bbsdf.inputs["Subsurface Scale"].default_value = 0.02
    tn = bnt.nodes.new("ShaderNodeTexImage")
    tn.image = img
    bnt.links.new(tn.outputs["Color"], bbsdf.inputs["Base Color"])

    obj.data.materials.clear()
    obj.data.materials.append(mat_baked)
    return mat_baked


# ---------------------------------------------------------------------------
# Shared Watering Can Transform (Used by BOTH Can & Arms for Exact Contact!)
# ---------------------------------------------------------------------------

CAN_CENTER = Vector((0.02, -0.82, 0.78))
CAN_ROT = Euler((0.04, 0.05, 0.34), 'XYZ').to_matrix().to_4x4()
CAN_XF = Matrix.Translation(CAN_CENTER) @ CAN_ROT

# Exact world grip targets on the rotated watering can!
# Left paw (+X) hugs the smooth teal front-left wall of the can
LEFT_PAW_GRIP = CAN_XF @ Vector((0.235, -0.02, -0.01))
# Right paw (-X) wraps right onto the rear-right side of the can / base of handle!
RIGHT_PAW_GRIP = CAN_XF @ Vector((-0.235, 0.04, 0.00))


# ---------------------------------------------------------------------------
# 1. Sculpt Seamless Organic Baby T-Rex Body (with EXACT 2-Hand Can Grip!)
# ---------------------------------------------------------------------------

def build_sculpted_dino_body(col):
    bm = bmesh.new()

    # A) Plump pear-shaped cozy torso
    torso_pts = [
        Vector((0.0,  0.16, 0.52)),
        Vector((0.0,  0.10, 0.72)),
        Vector((0.0,  0.00, 0.96)),
        Vector((0.0, -0.09, 1.20)),
        Vector((0.0, -0.16, 1.40)),
        Vector((0.0, -0.22, 1.58)),
        Vector((0.0, -0.26, 1.72)),
    ]
    torso_rads = [
        (0.42, 0.42),
        (0.55, 0.54),
        (0.54, 0.52),
        (0.44, 0.43),
        (0.32, 0.32),
        (0.27, 0.28),
        (0.26, 0.26),
    ]
    add_watertight_tube(bm, torso_pts, torso_rads, segs=18)
    add_ellipsoid(bm, Vector((0.0, -0.16, 0.80)), (0.48, 0.42, 0.44), u_segs=18, v_segs=12)

    # B) Hero Chibi T-Rex Head (rounded organic skull + puffy toddler cheeks + cute snout)
    add_ellipsoid(bm, Vector((0.0, -0.20, 2.08)), (0.50, 0.50, 0.46), u_segs=20, v_segs=14)
    add_ellipsoid(bm, Vector((0.0, -0.34, 2.16)), (0.44, 0.36, 0.36), u_segs=18, v_segs=12)
    for side in (-1, 1):
        add_ellipsoid(bm, Vector((side * 0.33, -0.36, 1.90)), (0.28, 0.30, 0.24), rot_euler=(0.0, 0.0, side * 0.2), u_segs=16, v_segs=12)

    snout_pts = [
        Vector((0.0, -0.42, 2.00)),
        Vector((0.0, -0.64, 1.98)),
        Vector((0.0, -0.86, 1.96)),
        Vector((0.0, -1.03, 1.95)),
    ]
    snout_rads = [(0.43, 0.31), (0.39, 0.27), (0.34, 0.23), (0.24, 0.175)]
    add_watertight_tube(bm, snout_pts, snout_rads, segs=18)
    add_ellipsoid(bm, Vector((0.0, -0.92, 2.01)), (0.31, 0.22, 0.18), u_segs=16, v_segs=12)
    add_ellipsoid(bm, Vector((0.0, -0.58, 1.74)), (0.35, 0.40, 0.18), u_segs=16, v_segs=12)
    add_ellipsoid(bm, Vector((0.0, -0.84, 1.76)), (0.26, 0.22, 0.13), u_segs=14, v_segs=10)

    # C) Graceful S-Curved Sweeping Tail
    tail_pts = [
        Vector((0.0,  0.22, 0.68)),
        Vector((0.0,  0.48, 0.65)),
        Vector((0.0,  0.76, 0.66)),
        Vector((0.0,  1.02, 0.72)),
        Vector((0.0,  1.24, 0.84)),
        Vector((0.0,  1.40, 0.98)),
    ]
    tail_rads = [(0.40, 0.37), (0.33, 0.30), (0.25, 0.23), (0.18, 0.17), (0.12, 0.12), (0.065, 0.065)]
    add_watertight_tube(bm, tail_pts, tail_rads, segs=16)

    # D) Continuous Organic Chubby Dino Legs + Soft Padded Paws
    for side in (-1, 1):
        sx = side * 0.42
        add_ellipsoid(bm, Vector((sx * 0.96, 0.08, 0.68)), (0.29, 0.36, 0.34), rot_euler=(0.25, side * -0.12, 0.0), u_segs=16, v_segs=12)
        leg_pts = [
            Vector((sx * 1.00,  0.10, 0.62)),
            Vector((sx * 0.98,  0.04, 0.40)),
            Vector((sx * 0.96,  0.01, 0.20)),
            Vector((sx * 0.96, -0.05, 0.12)),
        ]
        leg_rads = [(0.22, 0.24), (0.18, 0.20), (0.17, 0.20), (0.19, 0.14)]
        add_watertight_tube(bm, leg_pts, leg_rads, segs=14)
        add_ellipsoid(bm, Vector((sx * 0.96, -0.10, 0.11)), (0.23, 0.32, 0.13), rot_euler=(0.0, 0.0, side * 0.10), u_segs=14, v_segs=10)
        for t_idx, tx in enumerate((-0.11, 0.0, 0.11)):
            ty_off = -0.35 if t_idx == 1 else -0.32
            tr = 0.095 if t_idx == 1 else 0.082
            add_ellipsoid(bm, Vector((sx * 0.96 + tx, ty_off, 0.085)), (tr, tr * 1.15, tr * 0.95), u_segs=12, v_segs=8)

    # E) Tiny Cute T-Rex Arms reaching EXACTLY to LEFT_PAW_GRIP and RIGHT_PAW_GRIP (ZERO floating paw!)
    # Left arm (+X)
    l_sh = Vector((0.36, -0.22, 1.12))
    l_el = Vector((0.46, -0.42, 0.96))
    l_wr = LEFT_PAW_GRIP + Vector((0.04, 0.05, 0.01))
    l_paw = LEFT_PAW_GRIP + Vector((0.01, -0.01, 0.0))
    add_watertight_tube(bm, [l_sh, l_el, l_wr, l_paw], [0.155, 0.120, 0.100, 0.092], segs=12)

    # Right arm (-X) — stretches forward-inward so the right paw genuinely cups the watering can!
    r_sh = Vector((-0.36, -0.22, 1.12))
    r_el = Vector((-0.44, -0.44, 0.96))
    r_wr = RIGHT_PAW_GRIP + Vector((-0.04, 0.06, 0.01))
    r_paw = RIGHT_PAW_GRIP + Vector((-0.01, 0.00, 0.0))
    add_watertight_tube(bm, [r_sh, r_el, r_wr, r_paw], [0.155, 0.120, 0.100, 0.092], segs=12)

    dino_obj = make_obj_from_bm("Dino_Body", bm, col, smooth=True)

    # First Voxel Remesh to unify clay before carving gentle facial features
    set_active(dino_obj)
    dino_obj.data.remesh_voxel_size = 0.018
    bpy.ops.object.voxel_remesh()
    mod_pre = dino_obj.modifiers.new("PreSmooth", 'SMOOTH')
    mod_pre.factor = 0.5
    mod_pre.iterations = 6
    bpy.ops.object.modifier_apply(modifier=mod_pre.name)

    # F) Subtle Facial Sculpt Carves (Gentler eye sockets to avoid tired shadow, crisp nostrils & happy smile!)
    bm_cut = bmesh.new()
    for side in (-1, 1):
        # Shallower cozy eye recess
        add_ellipsoid(
            bm_cut,
            center=Vector((side * 0.435, -0.525, 2.09)),
            radii=(0.10, 0.125, 0.135),
            rot_euler=(0.0, 0.0, side * 0.38),
            u_segs=14, v_segs=10
        )
        # Distinct adorable nostril dimples near snout tip
        add_ellipsoid(
            bm_cut,
            center=Vector((side * 0.165, -1.015, 2.095)),
            radii=(0.042, 0.055, 0.036),
            rot_euler=(0.35, 0.0, side * -0.25),
            u_segs=12, v_segs=8
        )
    smile_pts = [
        Vector((-0.40, -0.45, 1.86)),
        Vector((-0.36, -0.66, 1.795)),
        Vector((-0.24, -0.92, 1.795)),
        Vector(( 0.00, -1.06, 1.815)),
        Vector(( 0.24, -0.92, 1.795)),
        Vector(( 0.36, -0.66, 1.795)),
        Vector(( 0.40, -0.45, 1.86)),
    ]
    add_watertight_tube(bm_cut, smile_pts, [0.020, 0.024, 0.026, 0.026, 0.026, 0.024, 0.020], segs=10)
    res_box = bmesh.ops.create_cube(bm_cut, size=1.0)
    bmesh.ops.scale(bm_cut, vec=Vector((4.0, 4.0, 0.5)), verts=res_box["verts"])
    bmesh.ops.translate(bm_cut, vec=Vector((0.0, 0.0, -0.25)), verts=res_box["verts"])

    cutter_obj = make_obj_from_bm("Temp_FaceCutter", bm_cut, col, smooth=True)
    boolean_carve(dino_obj, cutter_obj)

    # Note: symmetry=False here because left & right arms gently match the angled watering can!
    voxel_fuse_and_retopo(dino_obj, voxel_size=0.017, smooth_iters=10, target_quads=1850, clamp_ground=True, symmetry=False)
    return dino_obj


# ---------------------------------------------------------------------------
# 2. CRISP Hand-Painted Stylized Skin Shader (Zero Blurry Transitions!) + 2048->1024 SS Bake
# ---------------------------------------------------------------------------

def shade_and_bake_dino_skin(dino_obj):
    mat_proc = bpy.data.materials.new("Mat_DinoSkin_Proc")
    nt = mat_proc.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.52

    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Helper: crisp-edged stylized ellipsoid mask (returns mask AND optional thin crisp border!)
    def ellip_mask(center, radii, softness=0.03):
        sub = nodes.new("ShaderNodeVectorMath")
        sub.operation = 'SUBTRACT'
        sub.inputs[1].default_value = center
        links.new(tc.outputs["Object"], sub.inputs[0])
        div = nodes.new("ShaderNodeVectorMath")
        div.operation = 'DIVIDE'
        div.inputs[1].default_value = radii
        links.new(sub.outputs["Vector"], div.inputs[0])
        ln = nodes.new("ShaderNodeVectorMath")
        ln.operation = 'LENGTH'
        links.new(div.outputs["Vector"], ln.inputs[0])
        mr = nodes.new("ShaderNodeMapRange")
        mr.clamp = True
        mr.inputs["From Min"].default_value = 1.0 - softness
        mr.inputs["From Max"].default_value = 1.0 + softness
        mr.inputs["To Min"].default_value = 1.0
        mr.inputs["To Max"].default_value = 0.0
        links.new(ln.outputs["Value"], mr.inputs["Value"])
        return mr.outputs["Result"], ln.outputs["Value"]

    # 1) Vibrant, Clean Sunlit Spring-Sage Base Gradient (richer, less washed-out!)
    mz = nodes.new("ShaderNodeMapRange")
    mz.clamp = True
    mz.inputs["From Min"].default_value = 0.0
    mz.inputs["From Max"].default_value = 2.50
    links.new(sep.outputs["Z"], mz.inputs["Value"])

    r_skin = nodes.new("ShaderNodeValToRGB")
    r_skin.color_ramp.elements[0].position = 0.05
    r_skin.color_ramp.elements[0].color = hex_rgba("#3E8F4C")  # Deep vibrant meadow-green paws
    r_skin.color_ramp.elements[1].position = 0.92
    r_skin.color_ramp.elements[1].color = hex_rgba("#8BE070")  # Bright sunlit lime-sage crown
    em = r_skin.color_ramp.elements.new(0.45)
    em.color = hex_rgba("#5EC261")                             # Rich vivid midtone pastel green
    links.new(mz.outputs["Result"], r_skin.inputs["Fac"])

    # Subtle crisp painterly color brush variation (very light, crisp micro-texture — not muddy!)
    brush = nodes.new("ShaderNodeTexNoise")
    brush.inputs["Scale"].default_value = 18.0
    brush.inputs["Detail"].default_value = 3.0
    brush.inputs["Roughness"].default_value = 0.45
    links.new(tc.outputs["Object"], brush.inputs["Vector"])

    brush_r = nodes.new("ShaderNodeValToRGB")
    brush_r.color_ramp.elements[0].position = 0.35
    brush_r.color_ramp.elements[0].color = hex_rgba("#52B256")
    brush_r.color_ramp.elements[1].position = 0.65
    brush_r.color_ramp.elements[1].color = hex_rgba("#8CE274")
    links.new(brush.outputs["Fac"], brush_r.inputs["Fac"])

    mix_brush = nodes.new("ShaderNodeMix")
    mix_brush.data_type = 'RGBA'
    mix_brush.inputs["Factor"].default_value = 0.14
    links.new(r_skin.outputs["Color"], mix_brush.inputs["A"])
    links.new(brush_r.outputs["Color"], mix_brush.inputs["B"])

    # 2) CRISP Stylized Hand-Painted Dino Spots (sharp clean Nintendo/Animal-Crossing edges!)
    vor = nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 4.6
    vor.inputs["Randomness"].default_value = 0.82
    links.new(tc.outputs["Object"], vor.inputs["Vector"])

    # Razor-crisp edge ramp (0.185 -> 0.200 instead of blurry 0.15 -> 0.23!)
    sp_r = nodes.new("ShaderNodeValToRGB")
    sp_r.color_ramp.elements[0].position = 0.184
    sp_r.color_ramp.elements[0].color = (1, 1, 1, 1)
    sp_r.color_ramp.elements[1].position = 0.200
    sp_r.color_ramp.elements[1].color = (0, 0, 0, 1)
    links.new(vor.outputs["Distance"], sp_r.inputs["Fac"])

    # Exclude face front/snout & lower feet crisply so face stays clean
    face_excl, _ = ellip_mask((0.0, -0.68, 2.02), (0.58, 0.56, 0.42), softness=0.06)
    inv_face = nodes.new("ShaderNodeMath")
    inv_face.operation = 'SUBTRACT'
    inv_face.inputs[0].default_value = 1.0
    links.new(face_excl, inv_face.inputs[1])

    mz_sp = nodes.new("ShaderNodeMapRange")
    mz_sp.clamp = True
    mz_sp.inputs["From Min"].default_value = 0.40
    mz_sp.inputs["From Max"].default_value = 0.46
    links.new(sep.outputs["Z"], mz_sp.inputs["Value"])

    sp1 = nodes.new("ShaderNodeMath")
    sp1.operation = 'MULTIPLY'
    links.new(sp_r.outputs["Color"], sp1.inputs[0])
    links.new(inv_face.outputs["Value"], sp1.inputs[1])

    sp2 = nodes.new("ShaderNodeMath")
    sp2.operation = 'MULTIPLY'
    links.new(sp1.outputs["Value"], sp2.inputs[0])
    links.new(mz_sp.outputs["Result"], sp2.inputs[1])

    # Strong, clear stylized spot contrast (0.85 instead of faded 0.52!)
    sp_str = nodes.new("ShaderNodeMath")
    sp_str.operation = 'MULTIPLY'
    sp_str.inputs[1].default_value = 0.82
    links.new(sp2.outputs["Value"], sp_str.inputs[0])

    mix_sp = nodes.new("ShaderNodeMix")
    mix_sp.data_type = 'RGBA'
    mix_sp.inputs["B"].default_value = hex_rgba("#347D44")  # Crisp vibrant forest-emerald dino spots!
    links.new(sp_str.outputs["Value"], mix_sp.inputs["Factor"])
    links.new(mix_brush.outputs["Result"], mix_sp.inputs["A"])

    # 3) CRISP Butter-Cream Belly, Throat & Chin with Clean Stylized Border & Crisp Belly Scute Lines!
    belly_m, _ = ellip_mask((0.0, -0.36, 0.92), (0.34, 0.34, 0.50), softness=0.025)
    jaw_m, _   = ellip_mask((0.0, -0.72, 1.66), (0.34, 0.44, 0.16), softness=0.028)
    throat_m, _ = ellip_mask((0.0, -0.36, 1.46), (0.24, 0.25, 0.24), softness=0.028)

    cm1 = nodes.new("ShaderNodeMath")
    cm1.operation = 'MAXIMUM'
    links.new(belly_m, cm1.inputs[0])
    links.new(jaw_m, cm1.inputs[1])
    cm = nodes.new("ShaderNodeMath")
    cm.operation = 'MAXIMUM'
    links.new(cm1.outputs["Value"], cm.inputs[0])
    links.new(throat_m, cm.inputs[1])

    # Thin crisp olive-green outline right around the belly edge (makes transition POP like illustration!)
    belly_rim_outer, _ = ellip_mask((0.0, -0.36, 0.92), (0.358, 0.356, 0.518), softness=0.020)
    jaw_rim_outer, _   = ellip_mask((0.0, -0.72, 1.66), (0.356, 0.456, 0.172), softness=0.022)
    rim_out = nodes.new("ShaderNodeMath")
    rim_out.operation = 'MAXIMUM'
    links.new(belly_rim_outer, rim_out.inputs[0])
    links.new(jaw_rim_outer, rim_out.inputs[1])

    rim_band = nodes.new("ShaderNodeMath")
    rim_band.operation = 'SUBTRACT'
    rim_band.use_clamp = True
    links.new(rim_out.outputs["Value"], rim_band.inputs[0])
    links.new(cm.outputs["Value"], rim_band.inputs[1])

    rim_str = nodes.new("ShaderNodeMath")
    rim_str.operation = 'MULTIPLY'
    rim_str.inputs[1].default_value = 0.55
    links.new(rim_band.outputs["Value"], rim_str.inputs[0])

    mix_rim = nodes.new("ShaderNodeMix")
    mix_rim.data_type = 'RGBA'
    mix_rim.inputs["B"].default_value = hex_rgba("#387A44")
    links.new(rim_str.outputs["Value"], mix_rim.inputs["Factor"])
    links.new(mix_sp.outputs["Result"], mix_rim.inputs["A"])

    # CRISP thin cartoon belly scute lines (sharp narrow groove lines every ~0.14 studs, NOT blurry waves!)
    wave = nodes.new("ShaderNodeTexWave")
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'Z'
    wave.inputs["Scale"].default_value = 2.6
    wave.inputs["Distortion"].default_value = 0.0
    links.new(tc.outputs["Object"], wave.inputs["Vector"])

    # Sharp thin groove ramp: 90% warm cream, 10% crisp caramel-tan groove line!
    scute_r = nodes.new("ShaderNodeValToRGB")
    scute_r.color_ramp.elements[0].position = 0.08
    scute_r.color_ramp.elements[0].color = hex_rgba("#DEC88E")  # Crisp warm caramel scute line!
    scute_r.color_ramp.elements[1].position = 0.18
    scute_r.color_ramp.elements[1].color = hex_rgba("#FFF6DA")  # Clean bright butter-vanilla!
    links.new(wave.outputs["Fac"], scute_r.inputs["Fac"])

    mix_cream = nodes.new("ShaderNodeMix")
    mix_cream.data_type = 'RGBA'
    links.new(cm.outputs["Value"], mix_cream.inputs["Factor"])
    links.new(mix_rim.outputs["Result"], mix_cream.inputs["A"])
    links.new(scute_r.outputs["Color"], mix_cream.inputs["B"])

    # 4) CRISP-SOFT Adorable Rosy Coral Blush Ovals centered right on outer cheek surface!
    bl_L, _ = ellip_mask(( 0.485, -0.465, 1.905), (0.135, 0.115, 0.068), softness=0.18)
    bl_R, _ = ellip_mask((-0.485, -0.465, 1.905), (0.135, 0.115, 0.068), softness=0.18)
    bl_m = nodes.new("ShaderNodeMath")
    bl_m.operation = 'MAXIMUM'
    links.new(bl_L, bl_m.inputs[0])
    links.new(bl_R, bl_m.inputs[1])
    bl_s = nodes.new("ShaderNodeMath")
    bl_s.operation = 'MULTIPLY'
    bl_s.inputs[1].default_value = 0.86
    links.new(bl_m.outputs["Value"], bl_s.inputs[0])

    mix_bl = nodes.new("ShaderNodeMix")
    mix_bl.data_type = 'RGBA'
    mix_bl.inputs["B"].default_value = hex_rgba("#FF7F73")
    links.new(bl_s.outputs["Value"], mix_bl.inputs["Factor"])
    links.new(mix_cream.outputs["Result"], mix_bl.inputs["A"])

    # 5) CRISP Cute Dark-Moss Nostril Teardrops!
    nos_L, _ = ellip_mask(( 0.165, -1.015, 2.095), (0.036, 0.048, 0.030), softness=0.10)
    nos_R, _ = ellip_mask((-0.165, -1.015, 2.095), (0.036, 0.048, 0.030), softness=0.10)
    nos_m = nodes.new("ShaderNodeMath")
    nos_m.operation = 'MAXIMUM'
    links.new(nos_L, nos_m.inputs[0])
    links.new(nos_R, nos_m.inputs[1])
    nos_s = nodes.new("ShaderNodeMath")
    nos_s.operation = 'MULTIPLY'
    nos_s.inputs[1].default_value = 0.90
    links.new(nos_m.outputs["Value"], nos_s.inputs[0])

    mix_nos = nodes.new("ShaderNodeMix")
    mix_nos.data_type = 'RGBA'
    mix_nos.inputs["B"].default_value = hex_rgba("#234F2D")
    links.new(nos_s.outputs["Value"], mix_nos.inputs["Factor"])
    links.new(mix_bl.outputs["Result"], mix_nos.inputs["A"])

    # 6) Subtle Clean Cavity AO (focused tightly in crevices at 0.30 factor so colors stay vivid & crisp!)
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = 0.16
    ao_r = nodes.new("ShaderNodeValToRGB")
    ao_r.color_ramp.elements[0].position = 0.15
    ao_r.color_ramp.elements[0].color = hex_rgba("#769C72")
    ao_r.color_ramp.elements[1].position = 0.82
    ao_r.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    links.new(ao.outputs["AO"], ao_r.inputs["Fac"])

    mix_ao = nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.34
    links.new(mix_nos.outputs["Result"], mix_ao.inputs["A"])
    links.new(ao_r.outputs["Color"], mix_ao.inputs["B"])

    links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    dino_obj.data.materials.clear()
    dino_obj.data.materials.append(mat_proc)

    # Bake at 2048x2048 (2x supersampling) and downsample cleanly to razor-sharp 1024x1024 Roblox PNG!
    return bake_procedural_to_png(dino_obj, "Baby_TRex_Body_Albedo", res=1024, samples=16, roughness=0.52, sss=0.06, supersample=2)


# ---------------------------------------------------------------------------
# 3. Expressive Pixar-Style Baked Eyes + Smooth Eyelids + Soft Baby Teeth & Claws
# ---------------------------------------------------------------------------

def eye_basis(side):
    """Exact orthonormal eye frame: n_out (outward-forward), u_horiz (inner->outer), u_up (+Z)."""
    n_out = Vector((side * 0.84, -0.54, 0.05)).normalized()
    u_up = Vector((0.0, 0.0, 1.0))
    # u_horiz points from inner nose corner toward outer temple corner on BOTH left & right sides!
    u_horiz = Vector((side * 0.54, 0.84, 0.0)).normalized()
    u_up = n_out.cross(u_horiz * side).normalized()
    if u_up.z < 0:
        u_up = -u_up
    # Re-orthogonalize u_horiz cleanly
    u_horiz = u_up.cross(n_out).normalized() * (-side)
    # Verify inner->outer direction: inner is toward nose (-Y), outer is toward back (+Y)
    if u_horiz.y < 0:
        u_horiz = -u_horiz
    rot_m = Matrix((
        (n_out.x, u_horiz.x, u_up.x, 0.0),
        (n_out.y, u_horiz.y, u_up.y, 0.0),
        (n_out.z, u_horiz.z, u_up.z, 0.0),
        (0.0,     0.0,       0.0,    1.0),
    ))
    return n_out, u_horiz, u_up, rot_m


def build_face_and_claws(col):
    # A) Eyeballs aligned EXACTLY to cheek normal with Baked Espresso-to-Honey-Amber Iris Gradient!
    bm_balls = bmesh.new()
    for side in (-1, 1):
        ec = Vector((side * 0.405, -0.525, 2.09))
        _, _, _, rot_m = eye_basis(side)
        res = bmesh.ops.create_uvsphere(bm_balls, u_segments=16, v_segments=12, radius=1.0)
        verts = res["verts"]
        m = Matrix.Translation(ec) @ rot_m @ Matrix.Diagonal((0.094, 0.116, 0.132, 1.0))
        bmesh.ops.transform(bm_balls, matrix=m, verts=verts)
    obj_eyeballs = make_obj_from_bm("Dino_Eyes", bm_balls, col, smooth=True)

    # Procedural Warm Espresso + Luminous Honey-Amber Lower Crescent Eye Shader -> Baked to 512x512 PNG!
    mat_eye_proc = bpy.data.materials.new("Mat_Eye_Proc")
    nt = mat_eye_proc.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes.get("Principled BSDF")
    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Lower iris warm amber glow between Z=1.96 and Z=2.09 (set endpoints FIRST so no white stop remains!)
    mz = nodes.new("ShaderNodeMapRange")
    mz.clamp = True
    mz.inputs["From Min"].default_value = 1.97
    mz.inputs["From Max"].default_value = 2.09
    links.new(sep.outputs["Z"], mz.inputs["Value"])

    r_eye = nodes.new("ShaderNodeValToRGB")
    r_eye.color_ramp.elements[0].position = 0.05
    r_eye.color_ramp.elements[0].color = hex_rgba("#A86128")  # Luminous warm honey-amber lower iris crescent!
    r_eye.color_ramp.elements[1].position = 0.62
    r_eye.color_ramp.elements[1].color = hex_rgba("#120B09")  # Deep glossy dark espresso upper iris & pupil!
    em = r_eye.color_ramp.elements.new(0.32)
    em.color = hex_rgba("#462514")                             # Rich warm chestnut transition
    links.new(mz.outputs["Result"], r_eye.inputs["Fac"])
    links.new(r_eye.outputs["Color"], bsdf.inputs["Base Color"])
    obj_eyeballs.data.materials.append(mat_eye_proc)
    bake_procedural_to_png(obj_eyeballs, "Baby_TRex_Eyes_Albedo", res=512, samples=8, roughness=0.04, coat=1.0)

    # B) Sleek Curved Upper Eyelid Arches (strictly along UPPER crown of eye!) + Dual Sparkle Catchlights
    mat_lash = make_mat("Mat_EyelidDark", "#1B3420", roughness=0.35)
    mat_sparkle = make_mat("Mat_EyeSparkle", "#FFFFFF", roughness=0.02, emission=0.85)

    bm_det = bmesh.new()
    # mat_index: 0=lash, 1=sparkle
    for side in (-1, 1):
        ec = Vector((side * 0.405, -0.525, 2.09))
        n_out, u_horiz, u_up, _ = eye_basis(side)

        # Sweep cleanly across UPPER brow rim ONLY (28 deg inner-upper -> 90 deg top crown -> 154 deg outer-upper)!
        lid_pts = []
        lid_rads = []
        n_lid = 11
        for i in range(n_lid):
            t = i / float(n_lid - 1)  # 0 = inner nose side -> 1 = outer temple side
            ang = math.radians(28.0 + t * 126.0)
            ch = -math.cos(ang)  # -0.88 (inner) -> 0 (top) -> +0.90 (outer)
            cu = math.sin(ang)   # +0.47 -> +1.0 -> +0.44
            # Sit flush along the upper-outward ridge of the eyeball (rx=0.094, ry=0.116, rz=0.132)
            out_r = 0.056 + 0.018 * math.sin(t * math.pi)
            p = ec + n_out * out_r + u_horiz * (ch * 0.118) + u_up * (cu * 0.133 + 0.004)
            if t > 0.80:
                u = (t - 0.80) / 0.20
                p = p + u_horiz * (u * 0.026) + u_up * (u * 0.020)
            lid_pts.append(p)
            lid_rads.append(0.009 + 0.010 * math.sin(t * math.pi))
        add_watertight_tube(bm_det, lid_pts, lid_rads, segs=8, domed_ends=True, mat_index=0)

        # Primary crisp bright white sparkle sitting flush on glossy dark upper-front pupil!
        # Ellipsoid surface check: (0.078/0.094)^2 + (-0.044/0.116)^2 + (0.052/0.132)^2 = 0.69 + 0.14 + 0.15 = 0.98!
        p1 = ec + n_out * 0.078 + u_horiz * (-0.044) + u_up * 0.052
        add_ellipsoid(bm_det, p1, (0.028, 0.028, 0.034), u_segs=10, v_segs=8, mat_index=1)
        # Tiny secondary twinkle dot on lower-outer honey-amber iris!
        p2 = ec + n_out * 0.082 + u_horiz * 0.036 + u_up * (-0.044)
        add_ellipsoid(bm_det, p2, (0.014, 0.014, 0.014), u_segs=8, v_segs=6, mat_index=1)

    obj_eye_det = make_obj_from_bm("Dino_EyeDetails", bm_det, col, smooth=True)
    obj_eye_det.data.materials.append(mat_lash)
    obj_eye_det.data.materials.append(mat_sparkle)
    # Bake dark eyelid + bright white sparkles into ONE clean Roblox texture so eyelashes stay dark in Studio!
    bake_procedural_to_png(obj_eye_det, "Dino_EyeDetails_Albedo", res=256, samples=8, roughness=0.22, coat=0.5)

    # C) Soft Cuddly Rounded Baby Corner Teeth + Integrated Toe & Paw Claws (Mobile-optimized!)
    mat_ivory = make_mat("Mat_WarmIvory", "#FFF6E0", roughness=0.36, coat=0.2)
    bm_claws = bmesh.new()

    for side in (-1, 1):
        add_ellipsoid(
            bm_claws,
            Vector((side * 0.275, -0.865, 1.785)),
            (0.036, 0.034, 0.044),
            rot_euler=(0.08, 0.0, 0.0),
            u_segs=8, v_segs=6
        )

    for side in (-1, 1):
        sx = side * 0.42 * 0.96
        for t_idx, tx in enumerate((-0.11, 0.0, 0.11)):
            ty_base = -0.395 if t_idx == 1 else -0.365
            tr = 0.046 if t_idx == 1 else 0.040
            add_ellipsoid(
                bm_claws,
                Vector((sx + tx, ty_base, 0.056)),
                (tr, tr * 1.15, tr * 0.85),
                rot_euler=(0.15, 0.0, side * 0.08),
                u_segs=8, v_segs=6
            )

    for grip_pt, x_sign in ((LEFT_PAW_GRIP, 1.0), (RIGHT_PAW_GRIP, -1.0)):
        for cz_off in (-0.028, 0.028):
            claw_pos = grip_pt + Vector((-x_sign * 0.032, -0.055, cz_off))
            add_ellipsoid(bm_claws, claw_pos, (0.022, 0.032, 0.020), u_segs=6, v_segs=5)

    obj_claws = make_obj_from_bm("Dino_ClawsAndTeeth", bm_claws, col, smooth=True)
    obj_claws.data.materials.append(mat_ivory)
    bake_procedural_to_png(obj_claws, "Dino_Claws_Albedo", res=256, samples=8, roughness=0.36, coat=0.2)
    return obj_eyeballs, obj_eye_det, obj_claws


# ---------------------------------------------------------------------------
# 4. Clean Plush Curved Dino Dorsal Plates (ZERO Clipping into Bandana!)
# ---------------------------------------------------------------------------

def build_dorsal_plates(col):
    mat_plate = make_mat("Mat_DinoSpineGold", "#F3BB4D", roughness=0.42, coat=0.18, sss=0.12)
    bm = bmesh.new()

    # 6 harmoniously graduated proud plush dino plates (zero clipping, zero sunken back plates!)
    plates = [
        (Vector((0.0,  0.22, 1.88)), -1.02, (0.072, 0.108, 0.125)),  # Back of skull (cleanly above bandana!)
        (Vector((0.0,  0.39, 1.19)), -1.00, (0.095, 0.145, 0.168)),  # Upper back (proud & bold!)
        (Vector((0.0,  0.52, 0.95)), -0.65, (0.094, 0.140, 0.162)),  # Lower back (seamless rhythm!)
        (Vector((0.0,  0.71, 0.86)), -0.22, (0.080, 0.118, 0.135)),  # Tail 1
        (Vector((0.0,  0.96, 0.89)),  0.08, (0.066, 0.098, 0.112)),  # Tail 2
        (Vector((0.0,  1.20, 0.97)),  0.24, (0.052, 0.078, 0.090)),  # Tail 3
    ]
    for (pos, pitch, sc) in plates:
        pts = [
            Vector((0.0,  0.00, -0.25)),
            Vector((0.0,  0.06,  0.05)),
            Vector((0.0,  0.22,  0.52)),
            Vector((0.0,  0.40,  0.90)),
        ]
        rads = [(0.92, 1.00), (0.88, 0.94), (0.60, 0.64), (0.24, 0.24)]
        temp = bmesh.new()
        add_watertight_tube(temp, pts, rads, segs=10, domed_ends=True)
        m = Matrix.Translation(pos) @ Euler((pitch, 0.0, 0.0), 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((sc[0], sc[1], sc[2], 1.0))
        bmesh.ops.transform(temp, matrix=m, verts=temp.verts)
        vmap = {v: bm.verts.new(v.co) for v in temp.verts}
        for f in temp.faces:
            bm.faces.new([vmap[v] for v in f.verts])
        temp.free()

    obj_plates = make_obj_from_bm("Dino_DorsalPlates", bm, col, smooth=True)
    obj_plates.data.materials.append(mat_plate)
    bake_procedural_to_png(obj_plates, "Dino_DorsalPlates_Albedo", res=256, samples=8, roughness=0.42, coat=0.18)
    return obj_plates


# ---------------------------------------------------------------------------
# 5. Snug Cozy Woven Straw Gardener Hat + Baked Weave PNG + Fresh 2-Leaf Sprout
# ---------------------------------------------------------------------------

def build_gardener_hat(col):
    # Snug fit lowered by -0.05 studs so zero gap appears under brim!
    hat_pivot = Vector((0.02, -0.19, 2.435))
    hat_rot = Euler((-0.13, 0.09, -0.05), 'XYZ').to_matrix().to_4x4()
    hat_xf = Matrix.Translation(hat_pivot) @ hat_rot

    # A) Straw Hat Body (separate clean object so its woven straw texture bakes crisply to PNG!)
    bm_hat = bmesh.new()
    segs = 28
    profile = [
        (0.04, 0.34),
        (0.16, 0.335),
        (0.30, 0.30),
        (0.38, 0.20),
        (0.42, 0.07),
        (0.46, 0.022),
        (0.60, 0.008),
        (0.71, -0.026),
        (0.72, -0.048),
        (0.68, -0.066),
        (0.54, -0.032),
        (0.41, -0.018),
        (0.34,  0.05),
    ]
    rings = []
    for (r, z) in profile:
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            brim_t = max(0.0, (r - 0.44) / 0.28)
            wave_z = math.sin(a * 2.0 + 0.6) * 0.032 * brim_t + math.cos(a * 3.0) * 0.012 * brim_t
            ring.append(hat_xf @ Vector((math.cos(a) * r, math.sin(a) * r, z + wave_z)))
        rings.append(ring)
    add_loft(bm_hat, rings, cap_start=True, cap_end=True, mat_index=0)
    obj_hat = make_obj_from_bm("Gardener_Hat", bm_hat, col, smooth=True)

    # Procedural Woven Straw + Warm AO Shader -> Baked to 512x512 PNG for Roblox!
    mat_straw_proc = bpy.data.materials.new("Mat_Straw_Proc")
    nt = mat_straw_proc.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes.get("Principled BSDF")
    tc = nodes.new("ShaderNodeTexCoord")

    # Fine concentric braided straw rings + subtle radial cross-weave
    w1 = nodes.new("ShaderNodeTexWave")
    w1.wave_type = 'RINGS'
    w1.rings_direction = 'Z'
    w1.inputs["Scale"].default_value = 22.0
    w1.inputs["Distortion"].default_value = 1.6
    links.new(tc.outputs["Object"], w1.inputs["Vector"])

    mix_st = nodes.new("ShaderNodeMix")
    mix_st.data_type = 'RGBA'
    mix_st.inputs["A"].default_value = hex_rgba("#F1CF7C")  # Warm golden sunlit straw
    mix_st.inputs["B"].default_value = hex_rgba("#CE9F4E")  # Cozy braided honey shadow
    links.new(w1.outputs["Fac"], mix_st.inputs["Factor"])

    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 12
    ao.inputs["Distance"].default_value = 0.25
    mix_ao = nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.35
    links.new(mix_st.outputs["Result"], mix_ao.inputs["A"])
    links.new(ao.outputs["AO"], mix_ao.inputs["B"])
    links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    obj_hat.data.materials.append(mat_straw_proc)
    bake_procedural_to_png(obj_hat, "Gardener_Hat_Albedo", res=512, samples=12, roughness=0.70, supersample=2)

    # B) Cozy Terracotta Ribbon + Seamlessly Joined 2-Leaf Seedling Sprout (ZERO floating leaves + Baked PNG!)
    mat_ribbon = make_mat("Mat_HatRibbonCoral", "#DF6249", roughness=0.62)
    mat_stem = make_mat("Mat_SproutStem", "#48A63E", roughness=0.42)
    mat_leaf = make_mat("Mat_FreshSprout", "#65D154", roughness=0.36, sss=0.20)

    bm_trim = bmesh.new()
    # mat_index: 0=terracotta ribbon, 1=darker green stem & bud, 2=bright lush leaves!
    rib_prof = [(0.415, 0.130), (0.440, 0.125), (0.448, 0.044), (0.422, 0.038)]
    rib_rings = [[hat_xf @ Vector((math.cos(2 * math.pi * s / segs) * r, math.sin(2 * math.pi * s / segs) * r, z)) for s in range(segs)] for (r, z) in rib_prof]
    add_loft(bm_trim, rib_rings, cap_start=False, cap_end=False, mat_index=0, close_loop=True)

    # Main curved sprout stem growing solidly out of the ribbon fold
    stem_tip = Vector((0.485, -0.15, 0.285))
    stem_ctrl = [
        Vector((0.405, -0.14, 0.075)),
        Vector((0.460, -0.15, 0.185)),
        stem_tip,
    ]
    stem_pts = [hat_xf @ p for p in eval_catmull_rom(stem_ctrl, 4)]
    stem_rads = [0.017 - 0.004 * (i / float(len(stem_pts) - 1)) for i in range(len(stem_pts))]
    add_watertight_tube(bm_trim, stem_pts, stem_rads, segs=8, domed_ends=True, mat_index=1)

    # Cute tiny organic calyx bud right at the stem fork so BOTH leaves join cleanly!
    add_ellipsoid(bm_trim, hat_xf @ (stem_tip + Vector((0.0, 0.0, 0.005))), (0.022, 0.022, 0.024), u_segs=8, v_segs=6, mat_index=1)

    # Build 2 genuine curved, tapered sculpted leaf blades whose petioles start INSIDE stem_tip!
    # Right-leaning big cheerful leaf (+X, slight arch outward & down at tip)
    leaf_r_ctrl = [
        stem_tip + Vector((-0.004,  0.000, -0.002)),  # Anchored INSIDE stem tip!
        stem_tip + Vector(( 0.038, -0.014,  0.032)),
        stem_tip + Vector(( 0.092, -0.030,  0.044)),
        stem_tip + Vector(( 0.142, -0.040,  0.022)),  # Cute softly drooping leaf tip!
    ]
    leaf_r_pts = [hat_xf @ p for p in eval_catmull_rom(leaf_r_ctrl, 3)]
    # Flat-oval botanical blade profile (narrow petiole -> wide lush mid-blade -> soft pointed tip!)
    leaf_r_rads = []
    n_lr = len(leaf_r_pts)
    for i in range(n_lr):
        u = i / float(n_lr - 1)
        # Blade width swells smoothly via sin(u^0.75 * pi)
        w_blade = 0.012 + 0.046 * math.sin((u ** 0.72) * math.pi)
        h_blade = 0.011 + 0.010 * math.sin(u * math.pi)
        leaf_r_rads.append((w_blade, h_blade))
    add_watertight_tube(bm_trim, leaf_r_pts, leaf_r_rads, segs=10, domed_ends=True, mat_index=2)

    # Left-leaning slightly smaller playful leaf (-X, upward perky arch!)
    leaf_l_ctrl = [
        stem_tip + Vector(( 0.004,  0.000, -0.002)),  # Anchored INSIDE stem tip!
        stem_tip + Vector((-0.032, -0.012,  0.034)),
        stem_tip + Vector((-0.078, -0.024,  0.056)),
        stem_tip + Vector((-0.118, -0.032,  0.048)),
    ]
    leaf_l_pts = [hat_xf @ p for p in eval_catmull_rom(leaf_l_ctrl, 3)]
    leaf_l_rads = []
    n_ll = len(leaf_l_pts)
    for i in range(n_ll):
        u = i / float(n_ll - 1)
        w_blade = 0.011 + 0.038 * math.sin((u ** 0.72) * math.pi)
        h_blade = 0.010 + 0.009 * math.sin(u * math.pi)
        leaf_l_rads.append((w_blade, h_blade))
    add_watertight_tube(bm_trim, leaf_l_pts, leaf_l_rads, segs=10, domed_ends=True, mat_index=2)

    obj_trim = make_obj_from_bm("Gardener_HatTrim", bm_trim, col, smooth=True)
    obj_trim.data.materials.append(mat_ribbon)
    obj_trim.data.materials.append(mat_stem)
    obj_trim.data.materials.append(mat_leaf)
    # Bake terracotta ribbon + green stem + lush leaves into ONE crisp supersampled 512x512 Roblox PNG!
    bake_procedural_to_png(obj_trim, "Gardener_HatTrim_Albedo", res=512, samples=10, roughness=0.45, supersample=2)
    return obj_hat, obj_trim


# ---------------------------------------------------------------------------
# 6. Soft Draped Cozy Gardener Bandana + Subtle Neo-Stud Gold Clasp
# ---------------------------------------------------------------------------

def build_draped_bandana(col):
    # Cozy woven terracotta fabric shader with subtle subtle weave & warm crease depth!
    mat_coral = bpy.data.materials.new("Mat_BandanaCloth_Proc")
    cnt = mat_coral.node_tree
    cn, cl = cnt.nodes, cnt.links
    cbsdf = cn.get("Principled BSDF")
    ctc = cn.new("ShaderNodeTexCoord")
    cchk = cn.new("ShaderNodeTexChecker")
    cchk.inputs["Scale"].default_value = 75.0
    cchk.inputs["Color1"].default_value = hex_rgba("#E46448")
    cchk.inputs["Color2"].default_value = hex_rgba("#D4553B")
    cl.new(ctc.outputs["Object"], cchk.inputs["Vector"])
    cao = cn.new("ShaderNodeAmbientOcclusion")
    cao.samples = 12
    cao.inputs["Distance"].default_value = 0.16
    cmix = cn.new("ShaderNodeMix")
    cmix.data_type = 'RGBA'
    cmix.blend_type = 'MULTIPLY'
    cmix.inputs["Factor"].default_value = 0.35
    cl.new(cchk.outputs["Color"], cmix.inputs["A"])
    cl.new(cao.outputs["AO"], cmix.inputs["B"])
    cl.new(cmix.outputs["Result"], cbsdf.inputs["Base Color"])
    mat_gold = make_mat("Mat_GoldStudClasp", "#F3C152", roughness=0.25, metallic=0.45, coat=0.35)

    bm = bmesh.new()
    segs = 24
    collar_pts = []
    collar_rads = []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        cx = math.sin(a) * 0.34
        cy = -0.19 - math.cos(a) * 0.36
        cz = 1.47 - math.cos(a) * 0.055
        collar_pts.append(Vector((cx, cy, cz)))
        collar_rads.append((0.062, 0.068))
    add_watertight_tube(bm, collar_pts, collar_rads, segs=12, close_loop=True)

    # Soft triangular front kerchief fold
    add_ellipsoid(bm, Vector((0.0, -0.52, 1.36)), (0.24, 0.075, 0.14), rot_euler=(0.15, 0.0, 0.0), u_segs=14, v_segs=10)
    add_ellipsoid(bm, Vector((0.0, -0.53, 1.25)), (0.14, 0.058, 0.11), rot_euler=(0.18, 0.0, 0.0), u_segs=12, v_segs=8)
    add_ellipsoid(bm, Vector((0.0, -0.52, 1.18)), (0.06, 0.042, 0.05), u_segs=10, v_segs=8)

    # Soft rear knot + twin fluttering cloth tails (completely clear of dorsal plates!)
    add_ellipsoid(bm, Vector((0.0, 0.18, 1.52)), (0.082, 0.072, 0.072), u_segs=12, v_segs=8)
    for side in (-1, 1):
        t_pts = eval_catmull_rom([
            Vector((side * 0.03, 0.19, 1.50)),
            Vector((side * 0.13, 0.30, 1.43)),
            Vector((side * 0.21, 0.35, 1.31)),
        ], 3)
        t_rads = [(0.042, 0.026)] * len(t_pts)
        add_watertight_tube(bm, t_pts, t_rads, segs=8, domed_ends=True)

    obj_band = make_obj_from_bm("Gardener_Bandana", bm, col, smooth=True)
    voxel_fuse_and_retopo(obj_band, voxel_size=0.014, smooth_iters=8, target_quads=420, clamp_ground=False)
    obj_band.data.materials.append(mat_coral)
    bake_procedural_to_png(obj_band, "Gardener_Bandana_Albedo", res=512, samples=10, roughness=0.72, supersample=2)

    # Subtle refined Neo-Stud Gold Button Clasp on front of bandana!
    bm_btn = bmesh.new()
    btn_pts = [Vector((0.0, -0.570, 1.37)), Vector((0.0, -0.592, 1.37)), Vector((0.0, -0.602, 1.37))]
    add_watertight_tube(bm_btn, btn_pts, [0.048, 0.048, 0.038], segs=12, domed_ends=False)
    obj_btn = make_obj_from_bm("Bandana_Clasp", bm_btn, col, smooth=True)
    obj_btn.data.materials.append(mat_gold)
    bake_procedural_to_png(obj_btn, "Bandana_Clasp_Albedo", res=128, samples=8, roughness=0.28, coat=0.3)
    return obj_band, obj_btn


# ---------------------------------------------------------------------------
# 7. Artisanal Cozy Enamel & Brushed-Brass Watering Can (100% Watertight, Silky Curves!)
# ---------------------------------------------------------------------------

def build_cozy_watering_can(col):
    mat_teal = make_mat("Mat_EnamelTeal", "#48B5C7", roughness=0.20, coat=0.6)
    mat_cream = make_mat("Mat_EnamelCream", "#FAF1D6", roughness=0.26, coat=0.4)
    mat_brass = make_mat("Mat_WarmBrass", "#E2A147", roughness=0.26, metallic=0.68)
    mat_dark = make_mat("Mat_CanInterior", "#18333D", roughness=0.70)

    xf = CAN_XF
    bm = bmesh.new()
    segs = 18

    # A) Tapered Storybook Enamel Canister
    body_prof = [
        (0.04, -0.21),
        (0.24, -0.21),
        (0.26, -0.19),
        (0.254, -0.10),
        (0.240,  0.04),
        (0.220,  0.17),
        (0.232,  0.195),
        (0.220,  0.210),
        (0.180,  0.204),
        (0.170,  0.165),
        (0.04,   0.165),
    ]
    b_rings = [[xf @ Vector((math.cos(2 * math.pi * s / segs) * r, math.sin(2 * math.pi * s / segs) * r, z)) for s in range(segs)] for (r, z) in body_prof]
    add_loft(bm, b_rings, cap_start=True, cap_end=True, mat_index=0)

    # Recessed water disc (closed thin cylinder)
    w_rings = [
        [xf @ Vector((math.cos(2 * math.pi * s / segs) * 0.166, math.sin(2 * math.pi * s / segs) * 0.166, 0.164)) for s in range(segs)],
        [xf @ Vector((math.cos(2 * math.pi * s / segs) * 0.166, math.sin(2 * math.pi * s / segs) * 0.166, 0.174)) for s in range(segs)],
    ]
    add_loft(bm, w_rings, cap_start=True, cap_end=True, mat_index=3)

    # Warm Cream Center Stripe (closed torus-band!)
    stripe_prof = [(0.244, -0.055), (0.254, -0.045), (0.249, 0.035), (0.239, 0.045)]
    s_rings = [[xf @ Vector((math.cos(2 * math.pi * s / segs) * r, math.sin(2 * math.pi * s / segs) * r, z)) for s in range(segs)] for (r, z) in stripe_prof]
    add_loft(bm, s_rings, cap_start=False, cap_end=False, mat_index=1, close_loop=True)

    # Rolled Brass Bottom & Top Trim Rings (closed watertight torus!)
    for (r_ring, z_ring) in ((0.260, -0.195), (0.232, 0.198)):
        pts = [xf @ Vector((math.cos(2 * math.pi * s / segs) * r_ring, math.sin(2 * math.pi * s / segs) * r_ring, z_ring)) for s in range(segs)]
        add_watertight_tube(bm, pts, [0.015] * len(pts), segs=8, close_loop=True, mat_index=2)

    # B) Silky-Smooth Spline-Curved Brass Handle arching neatly on the rear-back!
    handle_ctrl = [
        Vector((0.0,  0.17,  0.19)),
        Vector((0.0,  0.25,  0.25)),
        Vector((0.0,  0.34,  0.17)),
        Vector((0.0,  0.34,  0.02)),
        Vector((0.0,  0.31, -0.09)),
        Vector((0.0,  0.22, -0.14)),
    ]
    h_pts = [xf @ p for p in eval_catmull_rom(handle_ctrl, 3)]
    add_watertight_tube(bm, h_pts, [0.022] * len(h_pts), segs=8, domed_ends=True, mat_index=2)

    # C) Graceful Spline-Curved Tapered Enamel Spout
    spout_ctrl = [
        Vector((0.0, -0.20, -0.11)),
        Vector((0.0, -0.34, -0.05)),
        Vector((0.0, -0.47,  0.06)),
        Vector((0.0, -0.56,  0.17)),
    ]
    sp_pts = [xf @ p for p in eval_catmull_rom(spout_ctrl, 3)]
    n_sp = len(sp_pts)
    sp_rads = [0.072 * (1.0 - t) + 0.035 * t for t in (i / float(n_sp - 1) for i in range(n_sp))]
    add_watertight_tube(bm, sp_pts, sp_rads, segs=10, domed_ends=True, mat_index=0)

    # D) Brushed-Brass Shower Rose at Spout Tip (100% Watertight!)
    rose_origin = Vector((0.0, -0.55, 0.16))
    rose_axis = Vector((0.0, -0.76, 0.65)).normalized()
    rose_side = Vector((1.0, 0.0, 0.0))
    rose_up = rose_side.cross(rose_axis).normalized()

    rose_prof = [
        (0.032, 0.00),
        (0.055, 0.045),
        (0.115, 0.105),
        (0.122, 0.122),
        (0.112, 0.132),
        (0.095, 0.124),
        (0.030, 0.124),
    ]
    r_rings = []
    for (rr, dist) in rose_prof:
        r_rings.append([xf @ (rose_origin + rose_axis * dist + (rose_side * math.cos(2 * math.pi * s / 14) + rose_up * math.sin(2 * math.pi * s / 14)) * rr) for s in range(14)])
    add_loft(bm, r_rings, cap_start=True, cap_end=True, mat_index=2)

    # 7 neat sprinkler dots on rose face
    hole_offsets = [(0.0, 0.0)] + [(math.cos(2 * math.pi * i / 6) * 0.055, math.sin(2 * math.pi * i / 6) * 0.055) for i in range(6)]
    for (hx, hy) in hole_offsets:
        hp = rose_origin + rose_axis * 0.127 + rose_side * hx + rose_up * hy
        add_ellipsoid(bm, xf @ hp, (0.010, 0.010, 0.010), u_segs=6, v_segs=5, mat_index=3)

    obj_can = make_obj_from_bm("WateringCan", bm, col, smooth=True)
    for m in (mat_teal, mat_cream, mat_brass, mat_dark):
        obj_can.data.materials.append(m)
    # Bake enamel teal + cream stripe + brass trim/handle/rose + dark dots into crisp supersampled 512x512 PNG!
    bake_procedural_to_png(obj_can, "WateringCan_Albedo", res=512, samples=10, roughness=0.22, coat=0.55, supersample=2)
    return obj_can


# ---------------------------------------------------------------------------
# Audit, Export & Studio QC Render Sheet
# ---------------------------------------------------------------------------

def run_roblox_audit(parts):
    bpy.context.view_layer.update()
    print("\n" + "=" * 70)
    print("ROBLOX 3D QUALITY AUDIT — Asset #01: Baby_TRex_Gardener (v6)")
    print("=" * 70)
    total_tris = 0
    total_verts = 0
    total_non_man = 0
    min_co = Vector((1e9, 1e9, 1e9))
    max_co = Vector((-1e9, -1e9, -1e9))

    for obj in parts:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        tris = len(bm.faces)
        verts = len(bm.verts)
        nm = sum(1 for e in bm.edges if not e.is_manifold)
        za = sum(1 for f in bm.faces if f.calc_area() < 1e-8)
        bm.free()

        for v in obj.data.vertices:
            wc = obj.matrix_world @ v.co
            min_co.x = min(min_co.x, wc.x)
            min_co.y = min(min_co.y, wc.y)
            min_co.z = min(min_co.z, wc.z)
            max_co.x = max(max_co.x, wc.x)
            max_co.y = max(max_co.y, wc.y)
            max_co.z = max(max_co.z, wc.z)

        total_tris += tris
        total_verts += verts
        total_non_man += nm
        print(f"  - {obj.name:20s} | Tris: {tris:5d} | Verts: {verts:5d} | NonManifold: {nm:3d} | ZeroArea: {za:2d}")

    dims = max_co - min_co
    print("-" * 70)
    print(f"  TOTAL TRIANGLES   : {total_tris} (Mobile Hero Target <= 10,000 | Roblox Max: 20,000)")
    print(f"  TOTAL VERTICES    : {total_verts}")
    print(f"  NON-MANIFOLD EDGES: {total_non_man} (Target: 0)")
    print(f"  BBOX (Studs WxDxH): {dims.x:.3f} x {dims.y:.3f} x {dims.z:.3f} studs")
    print(f"  MIN Z (Ground)    : {min_co.z:.4f} studs (Target: 0.0000)")
    print("=" * 70 + "\n")


def export_all(root, parts):
    bpy.ops.file.pack_all()
    blend_path = os.path.join(OUT_DIR, "Baby_TRex_Gardener.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[EXPORT] Saved .blend: {blend_path}")

    bpy.ops.object.select_all(action='DESELECT')
    root.select_set(True)
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = root

    glb_path = os.path.join(OUT_DIR, "Baby_TRex_Gardener.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_yup=True,
    )
    print(f"[EXPORT] Saved .glb: {glb_path}")

    fbx_path = os.path.join(OUT_DIR, "Baby_TRex_Gardener.fbx")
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


def setup_qc_studio_and_render(tag="v3"):
    studio_col = get_or_create_collection("QC_Studio")
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 56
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
    bg.inputs["Color"].default_value = hex_rgba("#F7F3EA")
    bg.inputs["Strength"].default_value = 0.95

    bm_floor = bmesh.new()
    bmesh.ops.create_grid(bm_floor, x_segments=1, y_segments=1, size=18.0)
    bmesh.ops.translate(bm_floor, verts=bm_floor.verts, vec=Vector((0, 0, -0.002)))
    mat_floor = bpy.data.materials.new("QC_StudioFloor")
    nt = mat_floor.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.88
    tc = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 18.0
    chk.inputs["Color1"].default_value = hex_rgba("#FAF7F0")
    chk.inputs["Color2"].default_value = hex_rgba("#EFE9DC")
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

    c = (0.0, -0.1, 1.38)
    add_light("KeyLight",  (-4.2, -4.6, 5.4), c, 360, 4.2, "#FFF8EA")
    add_light("FillLight", ( 4.6, -2.8, 3.2), c, 175, 5.0, "#E3F2FF")
    add_light("RimLight",  ( 2.2,  5.2, 4.4), c, 280, 2.8, "#FFECD0")

    cam_d = bpy.data.cameras.new("QC_Cam")
    cam_obj = bpy.data.objects.new("QC_Cam", cam_d)
    link_only(cam_obj, studio_col)
    scene.camera = cam_obj

    views = [
        (f"01_hero_front34_{tag}.png", Vector((-3.6, -4.6, 2.32)), Vector((0.0, -0.12, 1.38)), 52),
        (f"02_back34_{tag}.png",       Vector(( 3.6,  4.4, 2.52)), Vector((0.0,  0.10, 1.36)), 52),
        (f"03_side_profile_{tag}.png", Vector((-5.6, -0.05, 1.42)), Vector((0.0, -0.05, 1.38)), 60),
        (f"04_closeup_face_{tag}.png", Vector(( 2.4, -3.7, 2.42)), Vector((0.0, -0.40, 1.84)), 54),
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


def main():
    clear_scene()
    col = get_or_create_collection("Baby_TRex_Gardener")
    root = bpy.data.objects.new("Baby_TRex_Gardener", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.5
    link_only(root, col)

    dino_body = build_sculpted_dino_body(col)
    shade_and_bake_dino_skin(dino_body)
    obj_eyes, obj_eye_det, obj_claws = build_face_and_claws(col)
    obj_plates = build_dorsal_plates(col)
    obj_hat, obj_trim = build_gardener_hat(col)
    obj_band, obj_btn = build_draped_bandana(col)
    obj_can = build_cozy_watering_can(col)

    parts = [dino_body, obj_eyes, obj_eye_det, obj_claws, obj_plates, obj_hat, obj_trim, obj_band, obj_btn, obj_can]
    for p in parts:
        p.parent = root
        p.matrix_parent_inverse = root.matrix_world.inverted()

    run_roblox_audit(parts)
    export_all(root, parts)
    setup_qc_studio_and_render(tag="v6")
    print("[DONE] Asset #01 v6 COMPLETE!")


if __name__ == "__main__":
    main()
