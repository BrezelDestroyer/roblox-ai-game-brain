"""
DUO DINO SANCTUARY — Asset #02: Stud_Farm_Plot (v2 — Studio Master Polish)
Matches Asset #01 (Baby_TRex_Gardener v6 Studio Master) 1:1 in graphic style!

v2 Fixes from v1 Visual QC Audit:
  1. FIXED coplanar black bake artifacts on top of all 4 corner posts (collar cap cleanly elevated
     above post top; ZERO coplanar overlapping faces anywhere!).
  2. FIXED clipping corner sprouts into lower brass brackets (sprouts now grow freely outward from
     outer moss cushions; inner soil seedling raised cleanly above soil!).
  3. FIXED horizontal rail blotchy wood-grain slicing (replaced Z-parallel wave with clean longitudinal
     stylized wood-grain + crisp flat-top Neo-Stud cap bevel ring for razor-clean shading!).
  4. OPTIMIZED mobile triangle budget from 17,808 -> ~5,400 Tris (watertight single-center bottom cap
     on tilled soil, smart bevel segments & rivet lods) while preserving 0 Non-Manifold & chunky cozy feel!
  5. UPGRADED front enamel garden plaque (vibrant green 2-leaf sprout + golden sun dot + teal wave line)
     and cleaner illustrated soil pebbles matching Baby T-Rex's crisp Voronoi spot aesthetic!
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
# Core Utilities (Matched 1:1 to build_baby_trex_gardener.py)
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


def append_bm(dst_bm, src_bm, mat_offset=0):
    vmap = {v: dst_bm.verts.new(v.co) for v in src_bm.verts}
    for f in src_bm.faces:
        try:
            nf = dst_bm.faces.new([vmap[v] for v in f.verts])
            nf.material_index = f.material_index + mat_offset
        except ValueError:
            pass
    src_bm.free()


def add_beveled_box(bm, center, size, rot_euler=(0, 0, 0), bevel_width=0.050, bevel_segs=1, mat_index=0):
    """Watertight soft-beveled cozy timber/prop block (mobile-optimized, 0 non-manifold edges!)."""
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    bmesh.ops.scale(tmp, vec=Vector(size), verts=tmp.verts)
    if bevel_width > 0.0:
        max_b = min(size) * 0.40
        bw = min(bevel_width, max_b)
        bmesh.ops.bevel(
            tmp,
            geom=list(tmp.edges),
            offset=bw,
            offset_type='OFFSET',
            segments=bevel_segs,
            profile=0.55,
            affect='EDGES',
            clamp_overlap=True,
        )
    m = Matrix.Translation(center) @ Euler(rot_euler, 'XYZ').to_matrix().to_4x4()
    bmesh.ops.transform(tmp, matrix=m, verts=tmp.verts)
    for f in tmp.faces:
        f.material_index = mat_index
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    append_bm(bm, tmp)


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


def add_neo_stud(bm, base_center, radius=0.215, height=0.102, segs=10, mat_index=0):
    """
    Signature Cozy Neo-Stud cylinder knob with flat-supporting top bevel ring so top cap
    shades silky smooth with ZERO triangular fan pinching and ZERO coplanar overlap!
    """
    cx, cy, cz = base_center
    prof = [
        (radius * 1.00, -0.020),        # Cleanly anchored inside wood top (zero gap, zero coplanar!)
        (radius * 1.00,  height * 0.72),
        (radius * 0.88,  height * 0.96),
        (radius * 0.64,  height),       # Flat inner rim ring keeps top cap normal pure +Z!
    ]
    rings = []
    for (r, dz) in prof:
        rings.append([
            Vector((cx + math.cos(2 * math.pi * s / segs) * r,
                    cy + math.sin(2 * math.pi * s / segs) * r,
                    cz + dz))
            for s in range(segs)
        ])
    add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=mat_index)


def add_ellipsoid(bm, center, radii, rot_euler=(0, 0, 0), u_segs=8, v_segs=6, mat_index=0, clamp_z_min=None):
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


def add_watertight_tube(bm, points, radii, segs=7, domed_ends=True, close_loop=False, mat_index=0):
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
        rings.append(make_ring(p0 - t0 * (rm0 * 0.72), s0, u0, rx0 * 0.50, rz0 * 0.50))

    for i, (p, t, side, up) in enumerate(frames):
        rx, rz = parse_r(radii[i])
        rings.append(make_ring(p, side, up, rx, rz))

    if domed_ends and not close_loop:
        pe, te, se, ue = frames[-1]
        rxe, rze = parse_r(radii[-1])
        rme = 0.5 * (rxe + rze)
        rings.append(make_ring(pe + te * (rme * 0.72), se, ue, rxe * 0.50, rze * 0.50))

    add_loft(bm, rings, cap_start=(not close_loop), cap_end=(not close_loop), mat_index=mat_index, close_loop=close_loop)


def bake_procedural_to_png(obj, tex_name, res=1024, samples=16, roughness=0.58, metallic=0.0, coat=0.0, sss=0.0, supersample=2):
    """Tight Smart-UV + 2x Supersampled Cycles DIFFUSE Color bake -> crisp Roblox PNG."""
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
# 1. Cozy Neo-Stud Timber Raised Bed Frame (Exact 6.0 x 6.0 Studs, ZERO Coplanar!)
# ---------------------------------------------------------------------------

def make_stylized_wood_mat(name, light_hex, mid_hex, dark_hex, grain_hex, is_top_rail=False, ao_dist=0.32):
    """
    Clean hand-painted storybook wood shader matching Baby T-Rex v6!
    - Vertical walls: warm sunlit gradient + crisp horizontal-board cartoon grain strokes
    - Top stud rails: clean silky diagonal/longitudinal painterly warmth (ZERO Z-slice blotches!)
    """
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.56

    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Warm sunlit height gradient
    mz = nodes.new("ShaderNodeMapRange")
    mz.clamp = True
    mz.inputs["From Min"].default_value = 0.0
    mz.inputs["From Max"].default_value = 1.05
    links.new(sep.outputs["Z"], mz.inputs["Value"])

    r_base = nodes.new("ShaderNodeValToRGB")
    r_base.color_ramp.elements[0].position = 0.05
    r_base.color_ramp.elements[0].color = hex_rgba(dark_hex)
    r_base.color_ramp.elements[1].position = 0.92
    r_base.color_ramp.elements[1].color = hex_rgba(light_hex)
    em = r_base.color_ramp.elements.new(0.48)
    em.color = hex_rgba(mid_hex)
    links.new(mz.outputs["Result"], r_base.inputs["Fac"])

    if is_top_rail:
        # Silky ultra-clean painterly warmth across flat top rails & Neo-Stud caps (NO blotches!)
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 2.8
        noise.inputs["Detail"].default_value = 2.0
        noise.inputs["Roughness"].default_value = 0.40
        links.new(tc.outputs["Object"], noise.inputs["Vector"])

        r_n = nodes.new("ShaderNodeValToRGB")
        r_n.color_ramp.elements[0].position = 0.30
        r_n.color_ramp.elements[0].color = hex_rgba(mid_hex)
        r_n.color_ramp.elements[1].position = 0.72
        r_n.color_ramp.elements[1].color = hex_rgba(light_hex)
        links.new(noise.outputs["Fac"], r_n.inputs["Fac"])

        mix_gr = nodes.new("ShaderNodeMix")
        mix_gr.data_type = 'RGBA'
        mix_gr.inputs["Factor"].default_value = 0.25
        links.new(r_base.outputs["Color"], mix_gr.inputs["A"])
        links.new(r_n.outputs["Color"], mix_gr.inputs["B"])
    else:
        # Clean stylized cartoon horizontal grain streaks on vertical planks & posts!
        map_g = nodes.new("ShaderNodeMapping")
        map_g.inputs["Scale"].default_value = (1.2, 1.2, 4.8)
        links.new(tc.outputs["Object"], map_g.inputs["Vector"])

        wave = nodes.new("ShaderNodeTexWave")
        wave.wave_type = 'BANDS'
        wave.bands_direction = 'Z'
        wave.inputs["Scale"].default_value = 2.2
        wave.inputs["Distortion"].default_value = 2.6
        wave.inputs["Detail"].default_value = 1.2
        links.new(map_g.outputs["Vector"], wave.inputs["Vector"])

        r_gr = nodes.new("ShaderNodeValToRGB")
        r_gr.color_ramp.elements[0].position = 0.14
        r_gr.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
        r_gr.color_ramp.elements[1].position = 0.23
        r_gr.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
        links.new(wave.outputs["Fac"], r_gr.inputs["Fac"])

        gr_str = nodes.new("ShaderNodeMath")
        gr_str.operation = 'MULTIPLY'
        gr_str.inputs[1].default_value = 0.30
        links.new(r_gr.outputs["Color"], gr_str.inputs[0])

        mix_gr = nodes.new("ShaderNodeMix")
        mix_gr.data_type = 'RGBA'
        mix_gr.inputs["B"].default_value = hex_rgba(grain_hex)
        links.new(gr_str.outputs["Value"], mix_gr.inputs["Factor"])
        links.new(r_base.outputs["Color"], mix_gr.inputs["A"])

    # Warm sunlit top highlight on upward faces & Neo-Stud caps
    geom = nodes.new("ShaderNodeNewGeometry")
    nsep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(geom.outputs["Normal"], nsep.inputs["Vector"])
    top_m = nodes.new("ShaderNodeMapRange")
    top_m.clamp = True
    top_m.inputs["From Min"].default_value = 0.65
    top_m.inputs["From Max"].default_value = 0.96
    top_m.inputs["To Min"].default_value = 0.0
    top_m.inputs["To Max"].default_value = 0.20
    links.new(nsep.outputs["Z"], top_m.inputs["Value"])

    mix_top = nodes.new("ShaderNodeMix")
    mix_top.data_type = 'RGBA'
    mix_top.inputs["B"].default_value = hex_rgba("#F6D48E")
    links.new(top_m.outputs["Result"], mix_top.inputs["Factor"])
    links.new(mix_gr.outputs["Result"], mix_top.inputs["A"])

    # Warm baked cavity AO in joints & around Neo-Stud rims
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = ao_dist
    ao_r = nodes.new("ShaderNodeValToRGB")
    ao_r.color_ramp.elements[0].position = 0.14
    ao_r.color_ramp.elements[0].color = hex_rgba("#7A4E2D")
    ao_r.color_ramp.elements[1].position = 0.85
    ao_r.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    links.new(ao.outputs["AO"], ao_r.inputs["Fac"])

    mix_ao = nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.40
    links.new(mix_top.outputs["Result"], mix_ao.inputs["A"])
    links.new(ao_r.outputs["Color"], mix_ao.inputs["B"])

    links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    return mat


def build_timber_frame(col):
    bm = bmesh.new()
    # mat_index: 0 = Main Honey Cedar Planks, 1 = Warm Deeper Corner Posts & Trim, 2 = Sunlit Top Stud Rails

    post_c = 2.62
    post_w = 0.76
    # Main post runs Z = 0.000 .. 0.920 (cleanly BELOW cap top at Z = 1.010 -> ZERO coplanar faces!)
    post_h = 0.92
    cap_bot = 0.87
    cap_top = 1.01
    cap_h = cap_top - cap_bot
    cap_z = 0.5 * (cap_bot + cap_top)

    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = sx * post_c, sy * post_c
            # Grounded corner post (Z = 0.0000 .. 0.920)
            add_beveled_box(bm, (px, py, post_h * 0.5), (post_w, post_w, post_h), bevel_width=0.065, bevel_segs=1, mat_index=1)
            # Raised overhanging wooden collar cap (Z = 0.870 .. 1.010 -> proud & 100% non-coplanar!)
            add_beveled_box(bm, (px, py, cap_z), (post_w + 0.08, post_w + 0.08, cap_h), bevel_width=0.042, bevel_segs=1, mat_index=2)
            # Signature Neo-Stud centered proudly atop cap_top = 1.010!
            add_neo_stud(bm, (px, py, cap_top), radius=0.225, height=0.105, segs=10, mat_index=2)

    rail_offset = 2.62
    plank_len = 4.66
    plank_thick = 0.52

    for side in (-1, 1):
        # X-running walls (Front y=-2.62, Back y=+2.62)
        y = side * rail_offset
        # Lower plank: Z = 0.000 .. 0.375
        add_beveled_box(bm, (0.0, y, 0.1875), (plank_len, plank_thick, 0.375), bevel_width=0.048, bevel_segs=1, mat_index=0)
        # Upper plank: Z = 0.365 .. 0.740 (tiny clean 0.01 overlap for tight shadowed horizontal seam!)
        add_beveled_box(bm, (0.0, y, 0.5525), (plank_len, plank_thick, 0.375), bevel_width=0.048, bevel_segs=1, mat_index=0)
        # Wide rounded top ledge rail: Z = 0.720 .. 0.860
        add_beveled_box(bm, (0.0, y, 0.790), (plank_len, plank_thick + 0.12, 0.14), bevel_width=0.042, bevel_segs=1, mat_index=2)
        for sx in (-1.5, -0.5, 0.5, 1.5):
            add_neo_stud(bm, (sx, y, 0.860), radius=0.21, height=0.098, segs=10, mat_index=2)

        # Y-running walls (Left x=-2.62, Right x=+2.62)
        x = side * rail_offset
        add_beveled_box(bm, (x, 0.0, 0.1875), (plank_thick, plank_len, 0.375), bevel_width=0.048, bevel_segs=1, mat_index=0)
        add_beveled_box(bm, (x, 0.0, 0.5525), (plank_thick, plank_len, 0.375), bevel_width=0.048, bevel_segs=1, mat_index=0)
        add_beveled_box(bm, (x, 0.0, 0.790), (plank_thick + 0.12, plank_len, 0.14), bevel_width=0.042, bevel_segs=1, mat_index=2)
        for sy in (-1.5, -0.5, 0.5, 1.5):
            add_neo_stud(bm, (x, sy, 0.860), radius=0.21, height=0.098, segs=10, mat_index=2)

    # Midpoint decorative wooden battens on outer walls (Z = 0.04 .. 0.72)
    for side in (-1, 1):
        add_beveled_box(bm, (0.0, side * 2.90, 0.38), (0.34, 0.14, 0.68), bevel_width=0.030, bevel_segs=1, mat_index=1)
        add_beveled_box(bm, (side * 2.90, 0.0, 0.38), (0.14, 0.34, 0.68), bevel_width=0.030, bevel_segs=1, mat_index=1)

    # Solid bottom ground foundation plinth tucked cleanly inside frame (Z = 0.000 .. 0.12 -> zero hollow underside!)
    add_beveled_box(bm, (0.0, 0.0, 0.06), (5.00, 5.00, 0.12), bevel_width=0.0, bevel_segs=1, mat_index=1)

    obj_frame = make_obj_from_bm("Plot_TimberFrame", bm, col, smooth=True)
    # Apply WeightedNormal modifier to keep flat faces crisp & bevels soft like a Pixar toy!
    wn = obj_frame.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
    wn.weight = 80
    wn.keep_sharp = False
    set_active(obj_frame)
    bpy.ops.object.modifier_apply(modifier=wn.name)

    mat_plank = make_stylized_wood_mat("Mat_PlotPlank", "#E6AC63", "#C98544", "#8F562C", "#784422", is_top_rail=False, ao_dist=0.34)
    mat_post  = make_stylized_wood_mat("Mat_PlotPost",  "#D4934E", "#B27038", "#7A4723", "#64371B", is_top_rail=False, ao_dist=0.36)
    mat_rail  = make_stylized_wood_mat("Mat_PlotRail",  "#F2C478", "#DA9D56", "#AA6E39", "#8E552B", is_top_rail=True,  ao_dist=0.28)
    obj_frame.data.materials.append(mat_plank)
    obj_frame.data.materials.append(mat_post)
    obj_frame.data.materials.append(mat_rail)

    bake_procedural_to_png(obj_frame, "Plot_TimberFrame_Albedo", res=1024, samples=16, roughness=0.56, supersample=2)
    return obj_frame


# ---------------------------------------------------------------------------
# 2. Brushed-Brass Corner Straps, Nails & Cozy Sprout Enamel Garden Plaque
# ---------------------------------------------------------------------------

def build_corner_brackets_and_plaque(col):
    bm = bmesh.new()
    # mat_index: 0=Warm Brushed Brass (#E2A147), 1=Gold Rivets & Sun (#F6CA5E),
    #            2=Enamel Cream Plaque (#FAF1D6), 3=Terracotta Coral Frame (#DF6249),
    #            4=Enamel Teal Water Stripe (#48B5C7), 5=Lush Sprout Green Emblem (#5EC261)

    post_c = 2.62
    half_p = 0.38
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = sx * post_c, sy * post_c
            for bz in (0.24, 0.64):
                # Offset slightly in Z by 0.002 between X & Y strap? No, let X strap go right to corner & Y strap meet cleanly!
                # Even better: X strap covers outer X-face cleanly, Y strap covers outer Y-face cleanly (stagger thickness by 0.006 so ZERO coplanar overlap!)
                add_beveled_box(bm, (px + sx * (half_p + 0.014), py + sy * 0.07, bz), (0.072, 0.60, 0.120), bevel_width=0.020, bevel_segs=1, mat_index=0)
                add_beveled_box(bm, (px + sx * 0.07, py + sy * (half_p + 0.016), bz), (0.60, 0.072, 0.114), bevel_width=0.020, bevel_segs=1, mat_index=0)
                # Domed golden rivets (ultra-clean 5x3 mobile studs!)
                add_ellipsoid(bm, Vector((px + sx * (half_p + 0.052), py - sy * 0.08, bz)), (0.030, 0.040, 0.040), u_segs=5, v_segs=3, mat_index=1)
                add_ellipsoid(bm, Vector((px - sx * 0.08, py + sy * (half_p + 0.054), bz)), (0.040, 0.030, 0.040), u_segs=5, v_segs=3, mat_index=1)

    # Midpoint wall cleat brass rivets
    for side in (-1, 1):
        for rz in (0.22, 0.56):
            add_ellipsoid(bm, Vector((0.0, side * 2.978, rz)), (0.042, 0.030, 0.042), u_segs=5, v_segs=3, mat_index=1)
            add_ellipsoid(bm, Vector((side * 2.978, 0.0, rz)), (0.030, 0.042, 0.042), u_segs=5, v_segs=3, mat_index=1)

    # Charming Front Enamel Garden Signboard (-Y center) with Vibrant Sprout + Sun + Teal Water Bar!
    add_beveled_box(bm, (0.0, -2.97, 0.41), (1.18, 0.11, 0.48), bevel_width=0.030, bevel_segs=1, mat_index=3)
    add_beveled_box(bm, (0.0, -3.015, 0.41), (1.00, 0.065, 0.34), bevel_width=0.018, bevel_segs=1, mat_index=2)
    # Enamel teal water-drop wave bar at bottom of plaque
    add_beveled_box(bm, (0.0, -3.038, 0.315), (0.76, 0.036, 0.058), bevel_width=0.012, bevel_segs=1, mat_index=4)
    # Lush vibrant green mini-sprout emblem right in center of cream plaque!
    add_beveled_box(bm, (0.0, -3.042, 0.395), (0.036, 0.028, 0.105), bevel_width=0.008, bevel_segs=1, mat_index=5)
    add_ellipsoid(bm, Vector((-0.095, -3.046, 0.455)), (0.088, 0.026, 0.048), rot_euler=(0.0,  0.40, 0.0), u_segs=8, v_segs=5, mat_index=5)
    add_ellipsoid(bm, Vector(( 0.095, -3.046, 0.455)), (0.088, 0.026, 0.048), rot_euler=(0.0, -0.40, 0.0), u_segs=8, v_segs=5, mat_index=5)
    # Cute golden sun dot perched in upper-right corner of plaque
    add_ellipsoid(bm, Vector((0.28, -3.046, 0.485)), (0.042, 0.022, 0.042), u_segs=8, v_segs=5, mat_index=1)
    # Two brass mounting bolts on left & right of plaque
    for bx in (-0.43, 0.43):
        add_ellipsoid(bm, Vector((bx, -3.050, 0.41)), (0.030, 0.022, 0.030), u_segs=6, v_segs=4, mat_index=1)

    obj_hw = make_obj_from_bm("Plot_CornerBrackets", bm, col, smooth=True)
    wn = obj_hw.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
    wn.weight = 80
    set_active(obj_hw)
    bpy.ops.object.modifier_apply(modifier=wn.name)

    def ao_mat(name, col_hex, ao_hex, rough=0.30, met=0.0, coat=0.35):
        m = bpy.data.materials.new(name)
        nt = m.node_tree
        ns, ls = nt.nodes, nt.links
        bsdf = ns.get("Principled BSDF")
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = met
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat
        ao = ns.new("ShaderNodeAmbientOcclusion")
        ao.samples = 12
        ao.inputs["Distance"].default_value = 0.22
        ar = ns.new("ShaderNodeValToRGB")
        ar.color_ramp.elements[0].position = 0.15
        ar.color_ramp.elements[0].color = hex_rgba(ao_hex)
        ar.color_ramp.elements[1].position = 0.85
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

    obj_hw.data.materials.append(ao_mat("Mat_BrassStrap",    "#E2A147", "#8B581F", rough=0.28, met=0.55, coat=0.35))
    obj_hw.data.materials.append(ao_mat("Mat_GoldRivet",     "#F6CA5E", "#9C6D24", rough=0.24, met=0.50, coat=0.45))
    obj_hw.data.materials.append(ao_mat("Mat_PlaqueCream",   "#FAF1D6", "#C4B48E", rough=0.26, met=0.0,  coat=0.40))
    obj_hw.data.materials.append(ao_mat("Mat_PlaqueCoral",   "#DF6249", "#8E3524", rough=0.46, met=0.0,  coat=0.20))
    obj_hw.data.materials.append(ao_mat("Mat_PlaqueTeal",    "#48B5C7", "#246B78", rough=0.22, met=0.0,  coat=0.55))
    obj_hw.data.materials.append(ao_mat("Mat_PlaqueSprout",  "#5EC261", "#2D6B33", rough=0.34, met=0.0,  coat=0.30))

    bake_procedural_to_png(obj_hw, "Plot_CornerBrackets_Albedo", res=512, samples=12, roughness=0.30, metallic=0.22, coat=0.38, supersample=2)
    return obj_hw


# ---------------------------------------------------------------------------
# 3. Sculpted Pillowy Furrowed Cozy Tilled Soil (Mobile-Optimized Watertight Solid!)
# ---------------------------------------------------------------------------

def build_tilled_soil(col):
    """
    22x22 sculpted pillowy garden-row top + watertight perimeter skirt fanned to 1 single bottom center vertex
    -> 100% watertight (0 Non-Manifold), saves ~2,000 unnecessary flat bottom tris!
    """
    nx, ny = 18, 18
    half = 2.42
    z_bot = 0.11

    def soil_height(x, y):
        ex = max(0.0, 1.0 - (abs(x) / half) ** 6)
        ey = max(0.0, 1.0 - (abs(y) / half) ** 6)
        edge_env = (ex * ey) ** 0.35
        r2 = (x * x + y * y) / (half * half * 2.0)
        dome = 0.085 * max(0.0, 1.0 - r2)
        furrow_env = max(0.0, 1.0 - (abs(x) / 2.28) ** 4) * max(0.0, 1.0 - (abs(y) / 2.28) ** 6)
        row_wave = 0.5 + 0.5 * math.cos(y * (4.0 * math.pi / 2.15))
        rows = 0.125 * (row_wave ** 0.70) * furrow_env
        wobble = 0.015 * math.sin(x * 2.3 + y * 1.7) * math.cos(y * 2.9 - x * 1.1) * edge_env
        return 0.50 + 0.13 * edge_env + dome + rows + wobble

    bm = bmesh.new()
    top_grid = []
    for iy in range(ny + 1):
        ty = -half + (2.0 * half) * (iy / float(ny))
        row = []
        for ix in range(nx + 1):
            tx = -half + (2.0 * half) * (ix / float(nx))
            row.append(bm.verts.new(Vector((tx, ty, soil_height(tx, ty)))))
        top_grid.append(row)

    # Top sculpted surface (+Z normal)
    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((top_grid[iy][ix], top_grid[iy][ix + 1], top_grid[iy + 1][ix + 1], top_grid[iy + 1][ix]))

    # Ordered counterclockwise perimeter loop of top verts (viewed from +Z)
    perim_top = []
    for ix in range(nx):
        perim_top.append(top_grid[0][ix])
    for iy in range(ny):
        perim_top.append(top_grid[iy][nx])
    for ix in range(nx, 0, -1):
        perim_top.append(top_grid[ny][ix])
    for iy in range(ny, 0, -1):
        perim_top.append(top_grid[iy][0])

    # Matching bottom perimeter loop + single watertight bottom center fan vertex!
    perim_bot = [bm.verts.new(Vector((v.co.x, v.co.y, z_bot))) for v in perim_top]
    v_center_bot = bm.verts.new(Vector((0.0, 0.0, z_bot)))
    n_p = len(perim_top)
    for i in range(n_p):
        inext = (i + 1) % n_p
        # Side skirt quad (outward normal)
        bm.faces.new((perim_bot[i], perim_bot[inext], perim_top[inext], perim_top[i]))
        # Bottom cap triangle (-Z normal)
        bm.faces.new((perim_bot[inext], perim_bot[i], v_center_bot))

    obj_soil = make_obj_from_bm("Plot_TilledSoil", bm, col, smooth=True)

    # Stylized Hand-Painted Cozy Soil Shader (Crisp illustrated pebbles + rich warm furrow contrast!)
    mat_soil = bpy.data.materials.new("Mat_CozySoil_Proc")
    nt = mat_soil.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.72

    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(tc.outputs["Object"], sep.inputs["Vector"])

    mz = nodes.new("ShaderNodeMapRange")
    mz.clamp = True
    mz.inputs["From Min"].default_value = 0.62
    mz.inputs["From Max"].default_value = 0.84
    links.new(sep.outputs["Z"], mz.inputs["Value"])

    r_soil = nodes.new("ShaderNodeValToRGB")
    r_soil.color_ramp.elements[0].position = 0.06
    r_soil.color_ramp.elements[0].color = hex_rgba("#55301C")  # Deep warm cocoa furrow valley
    r_soil.color_ramp.elements[1].position = 0.92
    r_soil.color_ramp.elements[1].color = hex_rgba("#AE744B")  # Bright toasted-cinnamon ridge crest
    em = r_soil.color_ramp.elements.new(0.48)
    em.color = hex_rgba("#804E30")                             # Cozy garden loam midtone
    links.new(mz.outputs["Result"], r_soil.inputs["Fac"])

    # Soft painterly color warmth
    n_soft = nodes.new("ShaderNodeTexNoise")
    n_soft.inputs["Scale"].default_value = 2.6
    n_soft.inputs["Detail"].default_value = 2.0
    n_soft.inputs["Roughness"].default_value = 0.40
    links.new(tc.outputs["Object"], n_soft.inputs["Vector"])

    r_soft = nodes.new("ShaderNodeValToRGB")
    r_soft.color_ramp.elements[0].position = 0.30
    r_soft.color_ramp.elements[0].color = hex_rgba("#6A3F26")
    r_soft.color_ramp.elements[1].position = 0.70
    r_soft.color_ramp.elements[1].color = hex_rgba("#A26A43")
    links.new(n_soft.outputs["Fac"], r_soft.inputs["Fac"])

    mix_s = nodes.new("ShaderNodeMix")
    mix_s.data_type = 'RGBA'
    mix_s.inputs["Factor"].default_value = 0.20
    links.new(r_soil.outputs["Color"], mix_s.inputs["A"])
    links.new(r_soft.outputs["Color"], mix_s.inputs["B"])

    # Clean, intentionally sized stylized clay-pebble spots (matching T-Rex's crisp Voronoi scale!)
    vor1 = nodes.new("ShaderNodeTexVoronoi")
    vor1.inputs["Scale"].default_value = 3.8
    vor1.inputs["Randomness"].default_value = 0.86
    links.new(tc.outputs["Object"], vor1.inputs["Vector"])

    sp1 = nodes.new("ShaderNodeValToRGB")
    sp1.color_ramp.elements[0].position = 0.145
    sp1.color_ramp.elements[0].color = (1, 1, 1, 1)
    sp1.color_ramp.elements[1].position = 0.162
    sp1.color_ramp.elements[1].color = (0, 0, 0, 1)
    links.new(vor1.outputs["Distance"], sp1.inputs["Fac"])

    f1 = nodes.new("ShaderNodeMath")
    f1.operation = 'MULTIPLY'
    f1.inputs[1].default_value = 0.48
    links.new(sp1.outputs["Color"], f1.inputs[0])

    mix_p1 = nodes.new("ShaderNodeMix")
    mix_p1.data_type = 'RGBA'
    mix_p1.inputs["B"].default_value = hex_rgba("#C89162")
    links.new(f1.outputs["Value"], mix_p1.inputs["Factor"])
    links.new(mix_s.outputs["Result"], mix_p1.inputs["A"])

    vor2 = nodes.new("ShaderNodeTexVoronoi")
    vor2.inputs["Scale"].default_value = 3.1
    vor2.inputs["Randomness"].default_value = 0.90
    links.new(tc.outputs["Object"], vor2.inputs["Vector"])

    sp2 = nodes.new("ShaderNodeValToRGB")
    sp2.color_ramp.elements[0].position = 0.165
    sp2.color_ramp.elements[0].color = (1, 1, 1, 1)
    sp2.color_ramp.elements[1].position = 0.182
    sp2.color_ramp.elements[1].color = (0, 0, 0, 1)
    links.new(vor2.outputs["Distance"], sp2.inputs["Fac"])

    f2 = nodes.new("ShaderNodeMath")
    f2.operation = 'MULTIPLY'
    f2.inputs[1].default_value = 0.38
    links.new(sp2.outputs["Color"], f2.inputs[0])

    mix_p2 = nodes.new("ShaderNodeMix")
    mix_p2.data_type = 'RGBA'
    mix_p2.inputs["B"].default_value = hex_rgba("#4A2917")
    links.new(f2.outputs["Value"], mix_p2.inputs["Factor"])
    links.new(mix_p1.outputs["Result"], mix_p2.inputs["A"])

    # Warm baked AO around inner timber edges & furrow valleys
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = 0.44
    ao_r = nodes.new("ShaderNodeValToRGB")
    ao_r.color_ramp.elements[0].position = 0.12
    ao_r.color_ramp.elements[0].color = hex_rgba("#4E2B18")
    ao_r.color_ramp.elements[1].position = 0.85
    ao_r.color_ramp.elements[1].color = (1, 1, 1, 1)
    links.new(ao.outputs["AO"], ao_r.inputs["Fac"])

    mix_ao = nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.46
    links.new(mix_p2.outputs["Result"], mix_ao.inputs["A"])
    links.new(ao_r.outputs["Color"], mix_ao.inputs["B"])

    links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    obj_soil.data.materials.append(mat_soil)

    bake_procedural_to_png(obj_soil, "Plot_TilledSoil_Albedo", res=1024, samples=16, roughness=0.72, supersample=2)
    return obj_soil


# ---------------------------------------------------------------------------
# 4. Cozy Sanctuary Base Accents (ZERO Clipping, Mobile-Optimized!)
# ---------------------------------------------------------------------------

def add_sprout_cluster(bm, origin, scale=1.0, yaw=0.0, lean=(0.0, 0.0), stem_mat=3, leaf_mat=4):
    """Exact same lush 2-leaf botanical sprout DNA as Baby T-Rex's straw hat!"""
    rot = Euler((lean[0], lean[1], yaw), 'XYZ').to_matrix().to_4x4()
    xf = Matrix.Translation(origin) @ rot @ Matrix.Diagonal((scale, scale, scale, 1.0))

    stem_tip = Vector((0.0, 0.0, 0.25))
    s_pts = [xf @ p for p in eval_catmull_rom([Vector((0.0, 0.0, -0.03)), Vector((0.015, 0.0, 0.12)), stem_tip], 2)]
    s_rads = [scale * (0.028 - 0.008 * (i / float(len(s_pts) - 1))) for i in range(len(s_pts))]
    add_watertight_tube(bm, s_pts, s_rads, segs=6, domed_ends=True, mat_index=stem_mat)
    add_ellipsoid(bm, xf @ (stem_tip + Vector((0.0, 0.0, 0.008))), (0.032 * scale, 0.032 * scale, 0.034 * scale), u_segs=6, v_segs=4, mat_index=stem_mat)

    for sign, h_ang, droop in ((1.0, 0.058, 0.022), (-1.0, 0.070, 0.052)):
        ctrl = [
            stem_tip + Vector((-sign * 0.006, 0.0, -0.004)),
            stem_tip + Vector(( sign * 0.068, -0.012, h_ang)),
            stem_tip + Vector(( sign * 0.148, -0.022, h_ang + 0.018)),
            stem_tip + Vector(( sign * 0.218, -0.028, droop)),
        ]
        l_pts = [xf @ p for p in eval_catmull_rom(ctrl, 1)]
        n_l = len(l_pts)
        l_rads = []
        for i in range(n_l):
            u = i / float(n_l - 1)
            w = scale * (0.016 + 0.068 * math.sin((u ** 0.72) * math.pi))
            h = scale * (0.014 + 0.015 * math.sin(u * math.pi))
            l_rads.append((w, h))
        add_watertight_tube(bm, l_pts, l_rads, segs=6, domed_ends=True, mat_index=leaf_mat)


def build_cozy_details(col):
    bm = bmesh.new()
    # mat_index: 0=PebbleLight, 1=PebbleMid, 2=MossCushion, 3=StemGreen, 4=LeafFresh,
    #            5=StakeWood, 6=TagCoral, 7=TagCream

    # A) Smooth chunky warm pebbles nestled cleanly right against outer timber base (Z >= 0.0000!)
    pebbles = [
        (Vector((-3.00, -2.14, 0.11)), (0.20, 0.24, 0.14), (0.05, 0.10, 0.40), 0),
        (Vector((-3.04, -1.82, 0.08)), (0.14, 0.16, 0.10), (-0.08, 0.05, -0.30), 1),
        (Vector(( 3.00,  2.14, 0.12)), (0.22, 0.25, 0.15), (0.06, -0.08, 0.70), 0),
        (Vector(( 2.20, -3.00, 0.10)), (0.21, 0.16, 0.13), (0.04, 0.08, 0.25), 1),
        (Vector((-2.15,  3.00, 0.11)), (0.24, 0.17, 0.14), (-0.05, 0.04, -0.20), 0),
    ]
    for (pos, rad, rot, midx) in pebbles:
        add_ellipsoid(bm, pos, rad, rot_euler=rot, u_segs=8, v_segs=5, mat_index=midx, clamp_z_min=0.0)

    # B) Plump cozy moss pillows hugging outer corners (clearly outside brass straps!)
    moss_tufts = [
        (Vector((-3.04, -3.04, 0.10)), (0.28, 0.26, 0.14), 0.3),
        (Vector((-2.72, -3.10, 0.08)), (0.20, 0.18, 0.11), -0.2),
        (Vector(( 3.04,  3.04, 0.10)), (0.30, 0.26, 0.15), 0.5),
        (Vector(( 2.72,  3.10, 0.08)), (0.20, 0.19, 0.11), 0.1),
        (Vector(( 3.02, -2.55, 0.09)), (0.18, 0.24, 0.12), -0.4),
    ]
    for (pos, rad, yaw) in moss_tufts:
        add_ellipsoid(bm, pos, rad, rot_euler=(0.0, 0.0, yaw), u_segs=8, v_segs=5, mat_index=2, clamp_z_min=0.0)

    # C) Cheerful twin-leaf sprouts growing FREELY TANGENTIAL from outer moss cushions (100% clear of post!)
    add_sprout_cluster(bm, Vector((-3.20, -3.18, 0.14)), scale=1.02, yaw=-0.78 + math.pi * 0.5, lean=( 0.18, -0.18), stem_mat=3, leaf_mat=4)
    add_sprout_cluster(bm, Vector(( 3.20,  3.18, 0.15)), scale=1.08, yaw= 2.35 + math.pi * 0.5, lean=(-0.18,  0.18), stem_mat=3, leaf_mat=4)
    # Proud inner corner seedling facing warmly toward the viewer!
    add_sprout_cluster(bm, Vector(( 1.88, -1.84, 0.72)), scale=1.08, yaw=-0.52, lean=( 0.04, -0.06), stem_mat=3, leaf_mat=4)

    # D) Charming miniature wooden watering-row marker stake in front-left soil corner
    stake_x, stake_y = -1.94, -1.90
    add_beveled_box(bm, (stake_x, stake_y, 0.96), (0.14, 0.14, 0.86), rot_euler=(0.04, -0.05, 0.18), bevel_width=0.030, bevel_segs=1, mat_index=5)
    add_ellipsoid(bm, Vector((stake_x - 0.02, stake_y - 0.015, 1.40)), (0.105, 0.105, 0.085), u_segs=8, v_segs=6, mat_index=5)
    tag_c = Vector((stake_x + 0.24, stake_y - 0.04, 1.24))
    add_beveled_box(bm, tag_c, (0.50, 0.085, 0.28), rot_euler=(0.04, -0.06, 0.18), bevel_width=0.024, bevel_segs=1, mat_index=6)
    add_beveled_box(bm, tag_c + Vector((0.02, -0.038, 0.0)), (0.36, 0.038, 0.11), rot_euler=(0.04, -0.06, 0.18), bevel_width=0.010, bevel_segs=1, mat_index=7)

    obj_det = make_obj_from_bm("Plot_CozyDetails", bm, col, smooth=True)

    def detail_mat(name, col_hex, ao_hex, rough=0.52, sss=0.0):
        m = bpy.data.materials.new(name)
        nt = m.node_tree
        ns, ls = nt.nodes, nt.links
        bsdf = ns.get("Principled BSDF")
        bsdf.inputs["Roughness"].default_value = rough
        if "Subsurface Weight" in bsdf.inputs and sss > 0.0:
            bsdf.inputs["Subsurface Weight"].default_value = sss
        ao = ns.new("ShaderNodeAmbientOcclusion")
        ao.samples = 12
        ao.inputs["Distance"].default_value = 0.24
        ar = ns.new("ShaderNodeValToRGB")
        ar.color_ramp.elements[0].position = 0.12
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

    obj_det.data.materials.append(detail_mat("Mat_PebbleLight", "#E2D6BE", "#998A72", rough=0.62))
    obj_det.data.materials.append(detail_mat("Mat_PebbleMid",   "#C6B497", "#7E6E58", rough=0.64))
    obj_det.data.materials.append(detail_mat("Mat_MossCushion", "#5EC261", "#306D38", rough=0.56, sss=0.08))
    obj_det.data.materials.append(detail_mat("Mat_StemGreen",   "#48A63E", "#265E24", rough=0.45))
    obj_det.data.materials.append(detail_mat("Mat_LeafFresh",   "#7CE065", "#3C8738", rough=0.38, sss=0.14))
    obj_det.data.materials.append(detail_mat("Mat_StakeWood",   "#C98544", "#7C4A24", rough=0.58))
    obj_det.data.materials.append(detail_mat("Mat_TagCoral",    "#E46448", "#8F3524", rough=0.54))
    obj_det.data.materials.append(detail_mat("Mat_TagCream",    "#FFF6DA", "#C4B48E", rough=0.44))

    bake_procedural_to_png(obj_det, "Plot_CozyDetails_Albedo", res=512, samples=12, roughness=0.52, supersample=2)
    return obj_det


# ---------------------------------------------------------------------------
# Audit, Export, 4-Angle QC Sheet & Side-by-Side T-Rex Style Match!
# ---------------------------------------------------------------------------

def run_roblox_audit(parts, tag="v2"):
    bpy.context.view_layer.update()
    print("\n" + "=" * 72)
    print(f"ROBLOX 3D QUALITY AUDIT — Asset #02: Stud_Farm_Plot ({tag})")
    print("=" * 72)
    total_tris = 0
    total_verts = 0
    total_non_man = 0
    total_zero = 0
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
        total_zero += za
        print(f"  - {obj.name:22s} | Tris: {tris:5d} | Verts: {verts:5d} | NonManifold: {nm:3d} | ZeroArea: {za:2d}")

    dims = max_co - min_co
    print("-" * 72)
    print(f"  TOTAL TRIANGLES   : {total_tris} (Mobile Repeatable Target <= 6,500 | Roblox Max: 20,000)")
    print(f"  TOTAL VERTICES    : {total_verts}")
    print(f"  NON-MANIFOLD EDGES: {total_non_man} (Target: 0)")
    print(f"  ZERO-AREA FACES   : {total_zero} (Target: 0)")
    print(f"  BBOX (Studs WxDxH): {dims.x:.3f} x {dims.y:.3f} x {dims.z:.3f} studs")
    print(f"  MIN Z (Ground)    : {min_co.z:.4f} studs (Target: 0.0000)")
    print("=" * 72 + "\n")


def export_all(root, parts):
    bpy.ops.file.pack_all()
    blend_path = os.path.join(OUT_DIR, "Stud_Farm_Plot.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[EXPORT] Saved .blend: {blend_path}")

    bpy.ops.object.select_all(action='DESELECT')
    root.select_set(True)
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = root

    glb_path = os.path.join(OUT_DIR, "Stud_Farm_Plot.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_yup=True,
    )
    print(f"[EXPORT] Saved .glb: {glb_path}")

    fbx_path = os.path.join(OUT_DIR, "Stud_Farm_Plot.fbx")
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


def setup_qc_studio_and_render(tag="v2"):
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
    bmesh.ops.create_grid(bm_floor, x_segments=1, y_segments=1, size=28.0)
    bmesh.ops.translate(bm_floor, verts=bm_floor.verts, vec=Vector((0, 0, -0.002)))
    mat_floor = bpy.data.materials.new("QC_StudioFloor")
    nt = mat_floor.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.88
    tc = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 28.0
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

    c = (0.0, 0.0, 0.55)
    add_light("KeyLight",  (-6.2, -6.8, 7.6), c, 720, 6.0, "#FFF8EA")
    add_light("FillLight", ( 6.8, -4.5, 4.6), c, 340, 7.0, "#E3F2FF")
    add_light("RimLight",  ( 3.2,  7.4, 6.0), c, 460, 4.2, "#FFECD0")

    cam_d = bpy.data.cameras.new("QC_Cam")
    cam_obj = bpy.data.objects.new("QC_Cam", cam_d)
    link_only(cam_obj, studio_col)
    scene.camera = cam_obj

    views = [
        (f"01_hero_front34_{tag}.png",  Vector((-6.6, -7.8, 5.2)), Vector((0.0, 0.0, 0.45)), 48),
        (f"02_back34_{tag}.png",        Vector(( 6.6,  7.6, 5.2)), Vector((0.0, 0.0, 0.45)), 48),
        (f"03_top_studcheck_{tag}.png", Vector(( 0.0, -2.6, 9.6)), Vector((0.0, 0.0, 0.40)), 50),
        (f"04_closeup_detail_{tag}.png",Vector((-3.3, -5.6, 2.2)), Vector((-0.4, -2.1, 0.62)), 50),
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

    # Side-by-Side Style Match Render directly next to Baby_TRex_Gardener v6!
    if os.path.exists(TREX_BLEND):
        with bpy.data.libraries.load(TREX_BLEND, link=False) as (data_from, data_to):
            if "Baby_TRex_Gardener" in data_from.collections:
                data_to.collections = ["Baby_TRex_Gardener"]
        for c_app in data_to.collections:
            if c_app:
                scene.collection.children.link(c_app)
                for obj in c_app.objects:
                    if obj.parent is None:
                        obj.location = Vector((4.25, -2.15, 0.0))
                        obj.rotation_euler = Euler((0.0, 0.0, math.radians(-115.0)), 'XYZ')
        cam_obj.data.lens = 48
        cam_obj.location = Vector((-4.2, -9.6, 4.4))
        cam_obj.rotation_euler = (Vector((1.1, -0.4, 0.92)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
        sbs_path = os.path.join(QC_DIR, f"05_style_match_trex_{tag}.png")
        scene.render.filepath = sbs_path
        bpy.ops.render.render(write_still=True)
        print(f"[STYLE MATCH] Saved side-by-side render with Baby T-Rex v6: {sbs_path}")


def main():
    clear_scene()
    col = get_or_create_collection("Stud_Farm_Plot")
    root = bpy.data.objects.new("Stud_Farm_Plot", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.6
    link_only(root, col)

    obj_frame = build_timber_frame(col)
    obj_hw = build_corner_brackets_and_plaque(col)
    obj_soil = build_tilled_soil(col)
    obj_det = build_cozy_details(col)

    parts = [obj_frame, obj_hw, obj_soil, obj_det]
    for p in parts:
        p.parent = root
        p.matrix_parent_inverse = root.matrix_world.inverted()

    run_roblox_audit(parts, tag="v3")
    export_all(root, parts)
    setup_qc_studio_and_render(tag="v3")
    print("[DONE] Asset #02 Stud_Farm_Plot v3 COMPLETE!")


if __name__ == "__main__":
    main()
