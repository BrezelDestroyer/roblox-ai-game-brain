"""
DUO DINO SANCTUARY — Asset #04: Sanctuary_Cozy_Tree (v1 — Pixar/Nintendo Stylized Hero Tree!)
Matches Asset #01 (Baby_TRex_Gardener v6 Studio Master) 1:1 in graphic style!

Why this replaces the "cooked" primitive sphere trees completely:
  1. Tree_SculptedTrunk — Seamless organic Voxel-Remeshed + QuadriFlow-Retopo trunk with 5 graceful
     flared roots grounded flush at MIN Z = 0.0000, gentle S-curve lean, 4 spreading upper boughs,
     a cute low side-twig stub & hand-painted warm caramel-bark + mossy root base (2048->1024 SS x2)!
  2. Tree_LushCanopy    — Sculpted scalloped cloud-foliage boughs (NEVER smooth primitive balls!):
     layered overlapping organic leaf-tuft mounds fused & retopo'd with sculpted dimples, rich
     emerald-to-sunlit-lime canopy gradient, crisp illustrated leaf-brush markings & deep bough AO
     (2048->1024 SS x2)!
  3. Tree_CozyAccents   — Glowing honey-amber prehistoric fruits hanging under canopy, lush 2-leaf
     sprout on low trunk branch (exact Baby T-Rex hat-sprout DNA!), warm root pebbles & cute
     coral-capped cozy mushrooms tucked between flared roots (1024->512 SS x2)!

Technical Roblox Guardrails:
  - Height ~12.2 Studs (perfect cozy hero scale next to 5.5-Stud Player & 2.8-Stud Baby T-Rex;
    scales cleanly 0.65x..1.8x via Roblox Instancing!)
  - Mobile Budget <= 7,500 Tris | 0 Non-Manifold Edges | 0 Zero-Area Faces | MIN Z = 0.0000
  - 100% Baked PNG textures embedded in .fbx & .glb + automated FBX Round-Trip Verify!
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
# Core Utilities (Exact 1:1 DNA from build_baby_trex_gardener.py)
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
        except ValueError:
            pass
    src_bm.free()


def add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=0, close_loop=False):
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
    if domed_ends and not close_loop:
        p0, t0, s0, u0 = frames[0]
        rx0, rz0 = parse_r(radii[0])
        rm0 = 0.5 * (rx0 + rz0)
        rings.append(make_ring(p0 - t0 * (rm0 * 0.78), s0, u0, rx0 * 0.48, rz0 * 0.48))

    for i, (p, t, side, up) in enumerate(frames):
        rx, rz = parse_r(radii[i])
        rings.append(make_ring(p, side, up, rx, rz))

    if domed_ends and not close_loop:
        pe, te, se, ue = frames[-1]
        rxe, rze = parse_r(radii[-1])
        rme = 0.5 * (rxe + rze)
        rings.append(make_ring(pe + te * (rme * 0.78), se, ue, rxe * 0.48, rze * 0.48))

    add_loft(bm, rings, cap_start=(not close_loop), cap_end=(not close_loop), mat_index=mat_index, close_loop=close_loop)


def add_ellipsoid(bm, center, radii, rot_euler=(0, 0, 0), u_segs=12, v_segs=8, mat_index=0, clamp_z_min=None):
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


def voxel_fuse_and_retopo(obj, voxel_size=0.075, smooth_iters=8, target_quads=1100, clamp_ground=True):
    set_active(obj)
    obj.data.remesh_voxel_size = voxel_size
    obj.data.remesh_voxel_adaptivity = 0.0
    bpy.ops.object.voxel_remesh()

    mod_s = obj.modifiers.new(name="ClaySmooth", type='SMOOTH')
    mod_s.factor = 0.5
    mod_s.iterations = smooth_iters
    bpy.ops.object.modifier_apply(modifier=mod_s.name)

    if clamp_ground:
        # Flat-cut cleanly at Z = 0.0 so roots sit 100% flush on grass with ZERO sinking!
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        for v in bm.verts:
            if v.co.z < 0.025:
                v.co.z = 0.0
        bm.to_mesh(obj.data)
        bm.free()

    try:
        bpy.ops.object.quadriflow_remesh(
            use_mesh_symmetry=False,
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
        mod_d.ratio = 0.18
        bpy.ops.object.modifier_apply(modifier=mod_d.name)

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    if clamp_ground:
        for v in bm.verts:
            if v.co.z < 0.015:
                v.co.z = 0.0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    for p in obj.data.polygons:
        p.use_smooth = True


def bake_procedural_to_png(obj, tex_name, res=1024, samples=16, roughness=0.58, coat=0.0, sss=0.0, supersample=2):
    set_active(obj)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=0.010)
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
    if "Subsurface Weight" in bbsdf.inputs and sss > 0.0:
        bbsdf.inputs["Subsurface Weight"].default_value = sss
        if "Subsurface Scale" in bbsdf.inputs:
            bbsdf.inputs["Subsurface Scale"].default_value = 0.025
    tn = bnt.nodes.new("ShaderNodeTexImage")
    tn.image = img
    bnt.links.new(tn.outputs["Color"], bbsdf.inputs["Base Color"])

    obj.data.materials.clear()
    obj.data.materials.append(mat_baked)
    return mat_baked


# ---------------------------------------------------------------------------
# 1. Seamless Organic Sculpted Storybook Tree Trunk, Flared Roots & Boughs!
# ---------------------------------------------------------------------------

# Key branch tips shared with Canopy & Accents so everything connects 100% seamlessly!
LOW_STUB_TIP = Vector((1.65, -0.58, 4.18))

def build_sculpted_trunk(col):
    bm = bmesh.new()

    # A) Graceful S-Curved Cozy Tapered Main Trunk (Z = -0.10 .. 7.4)
    trunk_ctrl = [
        Vector(( 0.00,  0.00, -0.10)),
        Vector(( 0.08, -0.06,  1.20)),
        Vector(( 0.34, -0.12,  2.85)),
        Vector(( 0.22,  0.08,  4.75)),
        Vector((-0.05,  0.14,  6.40)),
        Vector((-0.12,  0.06,  7.60)),
    ]
    t_pts = eval_catmull_rom(trunk_ctrl, 4)
    n_t = len(t_pts)
    t_rads = []
    for i in range(n_t):
        u = i / float(n_t - 1)
        # Flared thick storybook base -> shapely slim waist -> slightly swelling crown fork!
        base_flare = 0.62 * ((1.0 - min(1.0, u * 3.0)) ** 2.0)
        taper = 0.94 * (1.0 - 0.36 * u)
        t_rads.append(taper + base_flare)
    add_watertight_tube(bm, t_pts, t_rads, segs=16, domed_ends=True)

    # B) 5 Graceful Cozy Flared Buttress Roots gripping the ground flush!
    root_configs = [
        (math.radians(  18), 2.35, 0.56),
        (math.radians(  92), 2.25, 0.52),
        (math.radians( 162), 2.45, 0.58),
        (math.radians( 236), 2.20, 0.50),
        (math.radians( 304), 2.40, 0.55),
    ]
    for (ang, reach, r0) in root_configs:
        ux, uy = math.cos(ang), math.sin(ang)
        tx, ty = -uy, ux  # subtle organic sideways curl!
        curl = 0.24 if (int(math.degrees(ang)) % 2 == 0) else -0.22
        r_ctrl = [
            Vector((ux * 0.45, uy * 0.45, 1.45)),
            Vector((ux * (reach * 0.45) + tx * curl, uy * (reach * 0.45) + ty * curl, 0.68)),
            Vector((ux * (reach * 0.80) + tx * curl * 0.5, uy * (reach * 0.80) + ty * curl * 0.5, 0.22)),
            Vector((ux * reach, uy * reach, -0.05)),
        ]
        r_pts = eval_catmull_rom(r_ctrl, 3)
        n_r = len(r_pts)
        r_rads = [(r0 * (1.0 - 0.68 * (i / float(n_r - 1))), r0 * 0.88 * (1.0 - 0.68 * (i / float(n_r - 1)))) for i in range(n_r)]
        add_watertight_tube(bm, r_pts, r_rads, segs=12, domed_ends=True)

    # C) 4 Spreading Upper Canopy Boughs reaching deep into the sculpted foliage clusters!
    boughs = [
        # Main Front-Left Bough (-X, -Y)
        ([Vector((0.05, 0.08, 5.55)), Vector((-1.15, -0.82, 6.65)), Vector((-2.45, -1.35, 7.65))], [0.58, 0.42, 0.24]),
        # Main Right Bough (+X, -Y)
        ([Vector((0.12, 0.04, 5.45)), Vector(( 1.45, -0.65, 6.45)), Vector(( 2.75, -0.85, 7.30))], [0.56, 0.40, 0.24]),
        # Tall Rear-Left Crown Bough (-X, +Y)
        ([Vector((-0.05, 0.12, 6.10)), Vector((-1.05, 1.35, 7.45)), Vector((-1.85, 2.15, 8.35))], [0.54, 0.38, 0.22]),
        # Rear-Right High Bough (+X, +Y)
        ([Vector((0.02, 0.14, 5.95)), Vector(( 1.25, 1.25, 7.10)), Vector(( 2.20, 1.85, 7.95))], [0.52, 0.38, 0.22]),
        # Playful Cute Low Side-Branch Stub (+X, -Y at Z=3.8) — fuller tip so ClaySmooth preserves solid sprout seat!
        ([Vector((0.28, -0.08, 3.25)), Vector((1.02, -0.36, 3.72)), LOW_STUB_TIP + Vector((0.10, -0.04, 0.06))], [0.42, 0.30, 0.22]),
    ]
    for (ctrl, rad_ends) in boughs:
        b_pts = eval_catmull_rom(ctrl, 3)
        nb = len(b_pts)
        b_rads = []
        for i in range(nb):
            u = i / float(nb - 1)
            if u < 0.5:
                r = rad_ends[0] * (1.0 - 2*u) + rad_ends[1] * (2*u)
            else:
                r = rad_ends[1] * (2.0 - 2*u) + rad_ends[2] * (2*u - 1.0)
            b_rads.append(r)
        add_watertight_tube(bm, b_pts, b_rads, segs=12, domed_ends=True)

    obj_trunk = make_obj_from_bm("Tree_SculptedTrunk", bm, col, smooth=True)
    # Fuse roots + trunk + boughs into ONE buttery-smooth seamless clay-sculpted mesh (ZERO seams, ZERO non-manifold!)
    voxel_fuse_and_retopo(obj_trunk, voxel_size=0.070, smooth_iters=7, target_quads=1350, clamp_ground=True)

    # Stylized Hand-Painted Warm Honey-Cinnamon Bark + Cozy Root Moss Shader!
    mat_bark = bpy.data.materials.new("Mat_StylizedBark_Proc")
    nt = mat_bark.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.64

    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Warm sunlit height gradient (rich cocoa roots -> warm honey-caramel upper boughs!)
    mz = nodes.new("ShaderNodeMapRange")
    mz.clamp = True
    mz.inputs["From Min"].default_value = 0.0
    mz.inputs["From Max"].default_value = 7.2
    links.new(sep.outputs["Z"], mz.inputs["Value"])

    r_bark = nodes.new("ShaderNodeValToRGB")
    r_bark.color_ramp.elements[0].position = 0.05
    r_bark.color_ramp.elements[0].color = hex_rgba("#6E3E22")  # Rich cozy warm cocoa roots
    r_bark.color_ramp.elements[1].position = 0.90
    r_bark.color_ramp.elements[1].color = hex_rgba("#D6914E")  # Warm sunlit honey-cedar upper bark
    em = r_bark.color_ramp.elements.new(0.42)
    em.color = hex_rgba("#A86636")                             # Warm storybook caramel mid-bark
    links.new(mz.outputs["Result"], r_bark.inputs["Fac"])

    # CRISP stylized vertical flowing storybook bark grooves (like T-Rex belly scutes — NO photoreal noise!)
    map_b = nodes.new("ShaderNodeMapping")
    map_b.inputs["Scale"].default_value = (2.4, 2.4, 0.35)
    links.new(tc.outputs["Object"], map_b.inputs["Vector"])

    wave = nodes.new("ShaderNodeTexWave")
    wave.wave_type = 'BANDS'
    wave.bands_direction = 'X'
    wave.inputs["Scale"].default_value = 2.6
    wave.inputs["Distortion"].default_value = 3.8
    wave.inputs["Detail"].default_value = 1.5
    links.new(map_b.outputs["Vector"], wave.inputs["Vector"])

    r_gr = nodes.new("ShaderNodeValToRGB")
    r_gr.color_ramp.elements[0].position = 0.12
    r_gr.color_ramp.elements[0].color = (1, 1, 1, 1)
    r_gr.color_ramp.elements[1].position = 0.21
    r_gr.color_ramp.elements[1].color = (0, 0, 0, 1)
    links.new(wave.outputs["Fac"], r_gr.inputs["Fac"])

    gr_f = nodes.new("ShaderNodeMath")
    gr_f.operation = 'MULTIPLY'
    gr_f.inputs[1].default_value = 0.42
    links.new(r_gr.outputs["Color"], gr_f.inputs[0])

    mix_gr = nodes.new("ShaderNodeMix")
    mix_gr.data_type = 'RGBA'
    mix_gr.inputs["B"].default_value = hex_rgba("#59301A")
    links.new(gr_f.outputs["Value"], mix_gr.inputs["Factor"])
    links.new(r_bark.outputs["Color"], mix_gr.inputs["A"])

    # Soft Cozy Meadow Moss hugging the upward-facing lower roots (Z < 1.35 & Normal.Z > 0.45)!
    geom = nodes.new("ShaderNodeNewGeometry")
    nsep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(geom.outputs["Normal"], nsep.inputs["Vector"])

    moss_z = nodes.new("ShaderNodeMapRange")
    moss_z.clamp = True
    moss_z.inputs["From Min"].default_value = 0.55
    moss_z.inputs["From Max"].default_value = 1.45
    moss_z.inputs["To Min"].default_value = 1.0
    moss_z.inputs["To Max"].default_value = 0.0
    links.new(sep.outputs["Z"], moss_z.inputs["Value"])

    moss_n = nodes.new("ShaderNodeMapRange")
    moss_n.clamp = True
    moss_n.inputs["From Min"].default_value = 0.35
    moss_n.inputs["From Max"].default_value = 0.65
    links.new(nsep.outputs["Z"], moss_n.inputs["Value"])

    moss_m = nodes.new("ShaderNodeMath")
    moss_m.operation = 'MULTIPLY'
    links.new(moss_z.outputs["Result"], moss_m.inputs[0])
    links.new(moss_n.outputs["Result"], moss_m.inputs[1])

    # Sharp stylized moss edge transition (zero muddy airbrush!)
    moss_crisp = nodes.new("ShaderNodeValToRGB")
    moss_crisp.color_ramp.elements[0].position = 0.28
    moss_crisp.color_ramp.elements[0].color = (0, 0, 0, 1)
    moss_crisp.color_ramp.elements[1].position = 0.38
    moss_crisp.color_ramp.elements[1].color = (1, 1, 1, 1)
    links.new(moss_m.outputs["Value"], moss_crisp.inputs["Fac"])

    mix_moss = nodes.new("ShaderNodeMix")
    mix_moss.data_type = 'RGBA'
    mix_moss.inputs["B"].default_value = hex_rgba("#5AC05E")  # Exact Baby T-Rex meadow moss green!
    links.new(moss_crisp.outputs["Color"], mix_moss.inputs["Factor"])
    links.new(mix_gr.outputs["Result"], mix_moss.inputs["A"])

    # Warm baked cavity AO in root crevices & branch forks
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = 0.85
    ao_r = nodes.new("ShaderNodeValToRGB")
    ao_r.color_ramp.elements[0].position = 0.14
    ao_r.color_ramp.elements[0].color = hex_rgba("#522E1A")
    ao_r.color_ramp.elements[1].position = 0.86
    ao_r.color_ramp.elements[1].color = (1, 1, 1, 1)
    links.new(ao.outputs["AO"], ao_r.inputs["Fac"])

    mix_ao = nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.44
    links.new(mix_moss.outputs["Result"], mix_ao.inputs["A"])
    links.new(ao_r.outputs["Color"], mix_ao.inputs["B"])

    links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    obj_trunk.data.materials.append(mat_bark)
    bake_procedural_to_png(obj_trunk, "Tree_SculptedTrunk_Albedo", res=1024, samples=16, roughness=0.64, supersample=2)
    return obj_trunk


# ---------------------------------------------------------------------------
# 2. Sculpted Scalloped Pixar/Nintendo Foliage Cloud Canopy (NOT Plain Balls!)
# ---------------------------------------------------------------------------

def add_scalloped_bough_cluster(bm, center, radius, seed=0):
    """
    Creates a fluffy, scalloped botanical foliage cloud cluster made of 1 plump core + 6-7
    organic flattened petal-tufts ringing its rim + 2 sunlit crown puffs -> when fused via
    Voxel Remesh + Smooth + QuadriFlow, yields genuine Nintendo/Ghibli stylized leaf billows!
    """
    cx, cy, cz = center
    # Soft flattened heart core
    add_ellipsoid(bm, Vector((cx, cy, cz)), (radius * 0.92, radius * 0.92, radius * 0.68), u_segs=14, v_segs=10)
    # 7 scalloped outer foliage lobes (varied radii & slight droop for lush leaf silhouettes!)
    n_lobes = 7
    for i in range(n_lobes):
        a = (2.0 * math.pi * i / n_lobes) + seed * 0.73
        wave = 0.88 + 0.22 * math.sin(i * 2.3 + seed)
        lr = radius * 0.56 * wave
        dist = radius * 0.62
        lx = cx + math.cos(a) * dist
        ly = cy + math.sin(a) * dist
        lz = cz - radius * 0.14 + 0.14 * radius * math.cos(i * 1.9 + seed)
        add_ellipsoid(bm, Vector((lx, ly, lz)), (lr * 1.08, lr * 1.04, lr * 0.76), rot_euler=(0.15 * math.sin(a), -0.15 * math.cos(a), a), u_segs=12, v_segs=8)
    # 2 cheerful sunlit upper crown puffs
    for j in range(2):
        a2 = seed * 1.4 + j * math.pi * 0.95
        add_ellipsoid(
            bm,
            Vector((cx + math.cos(a2) * radius * 0.30, cy + math.sin(a2) * radius * 0.30, cz + radius * 0.44)),
            (radius * 0.64, radius * 0.60, radius * 0.50),
            u_segs=12, v_segs=8,
        )


def build_lush_canopy(col):
    bm = bmesh.new()

    # 6 Layered Organic Bough Clusters creating a rich asymmetric Ghibli/Animal-Crossing silhouette!
    # Anchored right around the 4 spreading upper trunk boughs (Z = 7.1 .. 12.2 Studs)!
    clusters = [
        (Vector((-0.08,  0.06, 10.25)), 2.55, 1.0),  # Hero Sunlit Crown Peak
        (Vector((-2.65, -1.45,  8.25)), 2.25, 2.3),  # Front-Left Lush Bough
        (Vector(( 2.85, -0.95,  7.95)), 2.20, 3.7),  # Front-Right Lush Bough
        (Vector((-1.95,  2.25,  8.95)), 2.15, 5.1),  # Rear-Left High Bough
        (Vector(( 2.25,  1.95,  8.65)), 2.10, 6.4),  # Rear-Right High Bough
        (Vector(( 0.15, -2.05,  8.55)), 1.95, 7.8),  # Front-Center Cozy Overhang Bough
    ]
    for (ctr, rad, sd) in clusters:
        add_scalloped_bough_cluster(bm, ctr, rad, seed=sd)

    obj_canopy = make_obj_from_bm("Tree_LushCanopy", bm, col, smooth=True)
    # Fuse into ONE sculpted, billowing, scalloped organic foliage canopy (0 Non-Manifold, ~3,000 tris!)
    voxel_fuse_and_retopo(obj_canopy, voxel_size=0.11, smooth_iters=6, target_quads=1450, clamp_ground=False)

    # Stylized Hand-Painted Sunlit Foliage Shader (Exact Baby T-Rex v6 Spring-Sage Palette!)
    mat_leaf = bpy.data.materials.new("Mat_StylizedCanopy_Proc")
    nt = mat_leaf.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.54

    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(tc.outputs["Object"], sep.inputs["Vector"])

    geom = nodes.new("ShaderNodeNewGeometry")
    nsep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(geom.outputs["Normal"], nsep.inputs["Vector"])

    # Combine Canopy Height (Z) + Upward Sunlit Facing (Normal.Z) for painterly top-lit Ghibli foliage!
    mz = nodes.new("ShaderNodeMapRange")
    mz.clamp = True
    mz.inputs["From Min"].default_value = 6.5
    mz.inputs["From Max"].default_value = 12.2
    links.new(sep.outputs["Z"], mz.inputs["Value"])

    mn = nodes.new("ShaderNodeMapRange")
    mn.clamp = True
    mn.inputs["From Min"].default_value = -0.65
    mn.inputs["From Max"].default_value = 0.85
    links.new(nsep.outputs["Z"], mn.inputs["Value"])

    sun_fac = nodes.new("ShaderNodeMix")
    sun_fac.data_type = 'FLOAT'
    sun_fac.inputs["Factor"].default_value = 0.52
    links.new(mz.outputs["Result"], sun_fac.inputs["A"])
    links.new(mn.outputs["Result"], sun_fac.inputs["B"])

    r_leaf = nodes.new("ShaderNodeValToRGB")
    r_leaf.color_ramp.elements[0].position = 0.12
    r_leaf.color_ramp.elements[0].color = hex_rgba("#2B7440")  # Deep cool cozy emerald underside shadow
    r_leaf.color_ramp.elements[1].position = 0.88
    r_leaf.color_ramp.elements[1].color = hex_rgba("#9AE872")  # Luminous sunlit spring-lime crown!
    e1 = r_leaf.color_ramp.elements.new(0.45)
    e1.color = hex_rgba("#52B859")                             # Exact Baby T-Rex mid-sage green!
    e2 = r_leaf.color_ramp.elements.new(0.72)
    e2.color = hex_rgba("#76D668")                             # Vibrant sunlit meadow highlight!
    links.new(sun_fac.outputs["Result"], r_leaf.inputs["Fac"])

    # CRISP Hand-Painted Stylized Leaf-Tuft Brush Flecks (matching Baby T-Rex's crisp spot aesthetic!)
    vor_hi = nodes.new("ShaderNodeTexVoronoi")
    vor_hi.inputs["Scale"].default_value = 2.6
    vor_hi.inputs["Randomness"].default_value = 0.88
    links.new(tc.outputs["Object"], vor_hi.inputs["Vector"])

    r_vhi = nodes.new("ShaderNodeValToRGB")
    r_vhi.color_ramp.elements[0].position = 0.175
    r_vhi.color_ramp.elements[0].color = (1, 1, 1, 1)
    r_vhi.color_ramp.elements[1].position = 0.195
    r_vhi.color_ramp.elements[1].color = (0, 0, 0, 1)
    links.new(vor_hi.outputs["Distance"], r_vhi.inputs["Fac"])

    # Only paint bright leaf-tuft highlights on upper sunlit canopy!
    hi_mask = nodes.new("ShaderNodeMath")
    hi_mask.operation = 'MULTIPLY'
    links.new(r_vhi.outputs["Color"], hi_mask.inputs[0])
    links.new(mn.outputs["Result"], hi_mask.inputs[1])

    hi_str = nodes.new("ShaderNodeMath")
    hi_str.operation = 'MULTIPLY'
    hi_str.inputs[1].default_value = 0.55
    links.new(hi_mask.outputs["Value"], hi_str.inputs[0])

    mix_hi = nodes.new("ShaderNodeMix")
    mix_hi.data_type = 'RGBA'
    mix_hi.inputs["B"].default_value = hex_rgba("#B6F282")
    links.new(hi_str.outputs["Value"], mix_hi.inputs["Factor"])
    links.new(r_leaf.outputs["Color"], mix_hi.inputs["A"])

    # Deep stylized emerald leaf-shadow accents in lower canopy crevices!
    vor_lo = nodes.new("ShaderNodeTexVoronoi")
    vor_lo.inputs["Scale"].default_value = 2.1
    vor_lo.inputs["Randomness"].default_value = 0.90
    links.new(tc.outputs["Object"], vor_lo.inputs["Vector"])

    r_vlo = nodes.new("ShaderNodeValToRGB")
    r_vlo.color_ramp.elements[0].position = 0.18
    r_vlo.color_ramp.elements[0].color = (1, 1, 1, 1)
    r_vlo.color_ramp.elements[1].position = 0.20
    r_vlo.color_ramp.elements[1].color = (0, 0, 0, 1)
    links.new(vor_lo.outputs["Distance"], r_vlo.inputs["Fac"])

    lo_str = nodes.new("ShaderNodeMath")
    lo_str.operation = 'MULTIPLY'
    lo_str.inputs[1].default_value = 0.32
    links.new(r_vlo.outputs["Color"], lo_str.inputs[0])

    mix_lo = nodes.new("ShaderNodeMix")
    mix_lo.data_type = 'RGBA'
    mix_lo.inputs["B"].default_value = hex_rgba("#2B6E3E")
    links.new(lo_str.outputs["Value"], mix_lo.inputs["Factor"])
    links.new(mix_hi.outputs["Result"], mix_lo.inputs["A"])

    # Rich Sculpted Crevice AO so every scalloped foliage billow pops in 3D!
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = 1.45
    ao_r = nodes.new("ShaderNodeValToRGB")
    ao_r.color_ramp.elements[0].position = 0.14
    ao_r.color_ramp.elements[0].color = hex_rgba("#2E6A42")
    ao_r.color_ramp.elements[1].position = 0.86
    ao_r.color_ramp.elements[1].color = (1, 1, 1, 1)
    links.new(ao.outputs["AO"], ao_r.inputs["Fac"])

    mix_ao = nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.48
    links.new(mix_lo.outputs["Result"], mix_ao.inputs["A"])
    links.new(ao_r.outputs["Color"], mix_ao.inputs["B"])

    links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    obj_canopy.data.materials.append(mat_leaf)
    bake_procedural_to_png(obj_canopy, "Tree_LushCanopy_Albedo", res=1024, samples=16, roughness=0.54, sss=0.06, supersample=2)
    return obj_canopy


# ---------------------------------------------------------------------------
# 3. Cozy Prehistoric Sanctuary Details (Sprout on Side Branch, Amber Fruits, Root Mushrooms & Pebbles!)
# ---------------------------------------------------------------------------

def add_sprout_cluster(bm, origin, scale=1.0, yaw=0.0, lean=(0.0, 0.0), stem_mat=0, leaf_mat=1):
    rot = Euler((lean[0], lean[1], yaw), 'XYZ').to_matrix().to_4x4()
    xf = Matrix.Translation(origin) @ rot @ Matrix.Diagonal((scale, scale, scale, 1.0))

    stem_tip = Vector((0.0, 0.0, 0.28))
    s_pts = [xf @ p for p in eval_catmull_rom([Vector((0.0, 0.0, -0.04)), Vector((0.02, 0.0, 0.14)), stem_tip], 2)]
    s_rads = [scale * (0.032 - 0.008 * (i / float(len(s_pts) - 1))) for i in range(len(s_pts))]
    add_watertight_tube(bm, s_pts, s_rads, segs=6, domed_ends=True, mat_index=stem_mat)
    add_ellipsoid(bm, xf @ (stem_tip + Vector((0.0, 0.0, 0.010))), (0.038 * scale, 0.038 * scale, 0.040 * scale), u_segs=6, v_segs=4, mat_index=stem_mat)

    for sign, h_ang, droop in ((1.0, 0.075, 0.026), (-1.0, 0.088, 0.062)):
        ctrl = [
            stem_tip + Vector((-sign * 0.008, 0.0, -0.005)),
            stem_tip + Vector(( sign * 0.085, -0.014, h_ang)),
            stem_tip + Vector(( sign * 0.195, -0.026, h_ang + 0.022)),
            stem_tip + Vector(( sign * 0.285, -0.034, droop)),
        ]
        l_pts = [xf @ p for p in eval_catmull_rom(ctrl, 2)]
        n_l = len(l_pts)
        l_rads = [(scale * (0.018 + 0.088 * math.sin(((i / float(n_l - 1)) ** 0.72) * math.pi)),
                   scale * (0.016 + 0.018 * math.sin((i / float(n_l - 1)) * math.pi))) for i in range(n_l)]
        add_watertight_tube(bm, l_pts, l_rads, segs=6, domed_ends=True, mat_index=leaf_mat)


def add_cozy_mushroom(bm, pos, scale=1.0, tilt=(0.0, 0.0, 0.0), stem_mat=4, cap_mat=3, spot_mat=4):
    xf = Matrix.Translation(pos) @ Euler(tilt, 'XYZ').to_matrix().to_4x4() @ Matrix.Diagonal((scale, scale, scale, 1.0))
    # Plump storybook cream mushroom stalk cleanly grounded (clamped to Z >= 0.0 afterwards!)
    st_pts = [xf @ Vector((0.0, 0.0, 0.04)), xf @ Vector((0.02, 0.0, 0.24)), xf @ Vector((0.0, 0.0, 0.44))]
    add_watertight_tube(bm, st_pts, [0.14 * scale, 0.115 * scale, 0.10 * scale], segs=10, domed_ends=False, mat_index=stem_mat)
    # Silky-smooth Pixar rounded coral-terracotta cap (16 segs!)
    cap_segs = 16
    cap_prof = [
        (0.06, 0.36),
        (0.28, 0.37),
        (0.36, 0.44),
        (0.33, 0.57),
        (0.19, 0.67),
        (0.05, 0.70),
    ]
    c_rings = [[xf @ Vector((math.cos(2 * math.pi * s / cap_segs) * r, math.sin(2 * math.pi * s / cap_segs) * r, z)) for s in range(cap_segs)] for (r, z) in cap_prof]
    add_loft(bm, c_rings, cap_start=True, cap_end=True, mat_index=cap_mat)
    # 4 crisp adorable cream dots perched proudly ON the outer coral cap surface!
    for (ang, r_dot, z_dot) in ((0.35, 0.28, 0.56), (1.95, 0.29, 0.54), (3.55, 0.27, 0.58), (5.10, 0.28, 0.53)):
        dp = xf @ Vector((math.cos(ang) * r_dot, math.sin(ang) * r_dot, z_dot))
        add_ellipsoid(bm, dp, (0.062 * scale, 0.062 * scale, 0.048 * scale), u_segs=7, v_segs=5, mat_index=spot_mat)


def build_cozy_accents(col):
    bm = bmesh.new()
    # mat_index:
    # 0 = Sprout Stem (#48A63E)
    # 1 = Fresh Bright Leaf (#82E36A)
    # 2 = Glowing Prehistoric Amber Fruit (#F5B942)
    # 3 = Terracotta Coral Mushroom Cap & Fruit Blush (#E46448)
    # 4 = Butter Cream Stalk & Spots (#FAF1D6)
    # 5 = Warm Sandstone Root Pebble (#DFD0B5)

    # A) Signature Lush 2-Leaf Sprout rooted SOLIDLY inside the post-smooth side branch stub (ZERO gap!)
    add_sprout_cluster(bm, LOW_STUB_TIP + Vector((-0.34, 0.12, -0.14)), scale=2.15, yaw=-0.35, lean=(0.12, 0.20), stem_mat=0, leaf_mat=1)

    # B) 6 Plump Golden-Amber Prehistoric Fruits hanging FREELY beneath the lower canopy edge on visible stems!
    fruits = [
        Vector((-2.95, -2.55, 6.52)),
        Vector(( 2.55, -2.35, 6.28)),
        Vector((-0.35, -3.22, 6.72)),
        Vector(( 3.85,  0.45, 6.45)),
        Vector((-3.45,  1.25, 6.95)),
        Vector(( 1.35,  3.15, 6.85)),
    ]
    for fp in fruits:
        # Visible lush green fruit stem anchoring solidly UP into the canopy underside!
        add_watertight_tube(bm, [fp + Vector((0, 0, 0.25)), fp + Vector((0, 0, 0.92))], [0.058, 0.048], segs=6, domed_ends=True, mat_index=0)
        # Cute little green leaf calyx collar atop fruit!
        add_ellipsoid(bm, fp + Vector((0, 0, 0.34)), (0.20, 0.20, 0.08), u_segs=8, v_segs=5, mat_index=1)
        # Plump cozy golden-amber prehistoric berry hanging completely free!
        add_ellipsoid(bm, fp, (0.35, 0.35, 0.40), u_segs=10, v_segs=7, mat_index=2)

    # C) Adorable Cozy Coral Mushroom Trio + Smooth Sandstone Pebbles nestled cleanly between flared roots!
    add_cozy_mushroom(bm, Vector((-1.15, -1.25, 0.0)), scale=1.25, tilt=( 0.06, -0.08,  0.4), stem_mat=4, cap_mat=3, spot_mat=4)
    add_cozy_mushroom(bm, Vector((-1.62, -0.92, 0.0)), scale=0.84, tilt=(-0.08, -0.10, -0.5), stem_mat=4, cap_mat=3, spot_mat=4)
    add_cozy_mushroom(bm, Vector(( 1.35,  0.95, 0.0)), scale=1.05, tilt=(-0.05,  0.09,  1.2), stem_mat=4, cap_mat=3, spot_mat=4)

    # Pebbles placed cleanly in the open ground pocket between flared roots (ZERO root swallowing!)
    pebbles = [
        (Vector(( 0.85, -1.68, 0.18)), (0.40, 0.34, 0.22), (0.04, 0.06, 0.35)),
        (Vector(( 1.28, -1.52, 0.12)), (0.25, 0.22, 0.15), (-0.04, 0.05, -0.25)),
        (Vector((-0.95,  1.58, 0.17)), (0.36, 0.30, 0.21), (0.04, -0.05, 0.60)),
    ]
    for (pos, rad, rot) in pebbles:
        add_ellipsoid(bm, pos, rad, rot_euler=rot, u_segs=8, v_segs=5, mat_index=5, clamp_z_min=0.0)

    # Strict Ground Safety Clamp: guarantee ZERO vertices below Z = 0.0000 across all accents!
    for v in bm.verts:
        if v.co.z < 0.0:
            v.co.z = 0.0

    obj_acc = make_obj_from_bm("Tree_CozyAccents", bm, col, smooth=True)

    def acc_mat(name, col_hex, ao_hex, rough=0.45, coat=0.0):
        m = bpy.data.materials.new(name)
        nt = m.node_tree
        ns, ls = nt.nodes, nt.links
        bsdf = ns.get("Principled BSDF")
        bsdf.inputs["Roughness"].default_value = rough
        if "Coat Weight" in bsdf.inputs and coat > 0.0:
            bsdf.inputs["Coat Weight"].default_value = coat
        ao = ns.new("ShaderNodeAmbientOcclusion")
        ao.samples = 12
        ao.inputs["Distance"].default_value = 0.45
        ar = ns.new("ShaderNodeValToRGB")
        ar.color_ramp.elements[0].position = 0.14
        ar.color_ramp.elements[0].color = hex_rgba(ao_hex)
        ar.color_ramp.elements[1].position = 0.86
        ar.color_ramp.elements[1].color = (1, 1, 1, 1)
        ls.new(ao.outputs["AO"], ar.inputs["Fac"])
        mx = ns.new("ShaderNodeMix")
        mx.data_type = 'RGBA'
        mx.blend_type = 'MULTIPLY'
        mx.inputs["Factor"].default_value = 0.34
        mx.inputs["A"].default_value = hex_rgba(col_hex)
        ls.new(ar.outputs["Color"], mx.inputs["B"])
        ls.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
        return m

    obj_acc.data.materials.append(acc_mat("Mat_TreeStem",     "#48A63E", "#265E24", rough=0.46))
    obj_acc.data.materials.append(acc_mat("Mat_TreeLeafSp",   "#82E36A", "#3B8638", rough=0.38))
    obj_acc.data.materials.append(acc_mat("Mat_AmberFruit",   "#F8BE44", "#B36A1B", rough=0.28, coat=0.35))
    obj_acc.data.materials.append(acc_mat("Mat_MushCoral",    "#E46448", "#8F3524", rough=0.48, coat=0.15))
    obj_acc.data.materials.append(acc_mat("Mat_MushCream",    "#FAF1D6", "#C4B48E", rough=0.44))
    obj_acc.data.materials.append(acc_mat("Mat_RootPebble",   "#DFD0B5", "#96856C", rough=0.62))

    bake_procedural_to_png(obj_acc, "Tree_CozyAccents_Albedo", res=512, samples=14, roughness=0.44, coat=0.18, supersample=2)
    return obj_acc


# ---------------------------------------------------------------------------
# Audit, Export, 4-Angle QC Sheet, Side-by-Side T-Rex Match & FBX Verify!
# ---------------------------------------------------------------------------

def run_roblox_audit(parts, tag="v1"):
    bpy.context.view_layer.update()
    print("\n" + "=" * 72)
    print(f"ROBLOX 3D QUALITY AUDIT — Asset #04: Sanctuary_Cozy_Tree ({tag})")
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
    print(f"  TOTAL TRIANGLES   : {total_tris} (Instanced Tree Target <= 7,500 | Roblox Max: 20,000)")
    print(f"  TOTAL VERTICES    : {total_verts}")
    print(f"  NON-MANIFOLD EDGES: {total_nm} (Target: 0)")
    print(f"  ZERO-AREA FACES   : {total_za} (Target: 0)")
    print(f"  BBOX (Studs WxDxH): {dims.x:.3f} x {dims.y:.3f} x {dims.z:.3f} studs")
    print(f"  MIN Z (Ground)    : {min_co.z:.4f} studs (Target: 0.0000)")
    print("=" * 72 + "\n")


def export_all(root, parts):
    bpy.ops.file.pack_all()
    blend_path = os.path.join(OUT_DIR, "Sanctuary_Cozy_Tree.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[EXPORT] Saved .blend: {blend_path}")

    bpy.ops.object.select_all(action='DESELECT')
    root.select_set(True)
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = root

    glb_path = os.path.join(OUT_DIR, "Sanctuary_Cozy_Tree.glb")
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', use_selection=True, export_apply=True, export_yup=True)
    print(f"[EXPORT] Saved .glb: {glb_path}")

    fbx_path = os.path.join(OUT_DIR, "Sanctuary_Cozy_Tree.fbx")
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
    bmesh.ops.create_grid(bm_floor, x_segments=1, y_segments=1, size=50.0)
    bmesh.ops.translate(bm_floor, verts=bm_floor.verts, vec=Vector((0, 0, -0.002)))
    mat_floor = bpy.data.materials.new("QC_StudioFloor")
    nt = mat_floor.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.88
    tc = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 40.0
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

    c = (0.0, 0.0, 6.2)
    add_light("KeyLight",  (-14.0, -16.0, 18.0), c, 3600, 12.0, "#FFF8EA")
    add_light("FillLight", ( 16.0, -10.0, 11.0), c, 1550, 14.0, "#E3F2FF")
    add_light("RimLight",  (  6.0,  16.0, 15.0), c, 2100,  9.0, "#FFECD0")

    cam_d = bpy.data.cameras.new("QC_Cam")
    cam_obj = bpy.data.objects.new("QC_Cam", cam_d)
    link_only(cam_obj, studio_col)
    scene.camera = cam_obj

    views = [
        (f"01_hero_front34_{tag}.png",  Vector((-12.5, -15.5,  8.8)), Vector((0.0, 0.0, 6.0)), 44),
        (f"02_back34_{tag}.png",        Vector(( 13.0,  15.0,  9.2)), Vector((0.0, 0.0, 6.0)), 44),
        (f"03_top_canopy_{tag}.png",    Vector((  0.0,  -5.5, 22.5)), Vector((0.0, 0.0, 7.5)), 48),
        (f"04_closeup_roots_{tag}.png", Vector(( -5.2,  -7.8,  3.2)), Vector((0.2, -0.3, 2.2)), 48),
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

    # Side-by-Side Style Match with Baby_TRex_Gardener v6 standing cheerfully right under the tree!
    if os.path.exists(TREX_BLEND):
        with bpy.data.libraries.load(TREX_BLEND, link=False) as (df, dt):
            if "Baby_TRex_Gardener" in df.collections:
                dt.collections = ["Baby_TRex_Gardener"]
        for ca in dt.collections:
            if ca:
                scene.collection.children.link(ca)
                for o in ca.objects:
                    if o.parent is None:
                        o.location = Vector((3.35, -2.55, 0.0))
                        o.rotation_euler = Euler((0.0, 0.0, math.radians(-28.0)), 'XYZ')
        scene.render.resolution_x = 1024
        scene.render.resolution_y = 960
        cam_obj.data.lens = 40
        cam_obj.location = Vector((-10.8, -19.8, 7.0))
        cam_obj.rotation_euler = (Vector((0.6, -0.4, 6.1)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
        sbs_p = os.path.join(QC_DIR, f"05_style_match_trex_{tag}.png")
        scene.render.filepath = sbs_p
        bpy.ops.render.render(write_still=True)
        print(f"[STYLE MATCH] Saved side-by-side render with Baby T-Rex v6: {sbs_p}")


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
    assert tex_ok == len(meshes) and len(meshes) == 3, "FBX texture verify failed!"
    assert abs(min_z) < 0.005, f"FBX MIN Z drift: {min_z}"


def main():
    clear_scene()
    col = get_or_create_collection("Sanctuary_Cozy_Tree")
    root = bpy.data.objects.new("Sanctuary_Cozy_Tree", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 1.0
    link_only(root, col)

    obj_trunk = build_sculpted_trunk(col)
    obj_canopy = build_lush_canopy(col)
    obj_acc = build_cozy_accents(col)

    parts = [obj_trunk, obj_canopy, obj_acc]
    for p in parts:
        p.parent = root
        p.matrix_parent_inverse = root.matrix_world.inverted()

    run_roblox_audit(parts, tag="v2")
    fbx_path = export_all(root, parts)
    setup_qc_studio_and_render(tag="v2")
    verify_fbx_roundtrip(fbx_path)
    print("[DONE] Asset #04 Sanctuary_Cozy_Tree v2 COMPLETE!")


if __name__ == "__main__":
    main()
