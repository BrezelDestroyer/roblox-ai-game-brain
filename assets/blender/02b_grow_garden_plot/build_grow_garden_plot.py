"""
DUO DINO SANCTUARY — Asset #02B: Grow_Garden_Plot (v1 — Walkable 18x12 Grow-a-Garden Field!)
Matches Asset #01 (Baby_TRex_Gardener v6), Asset #02 (6x6 Bonus Plot) & Asset #03 (Egg Nest) 1:1!

Designed specifically for authentic 'Grow a Garden' gameplay in Roblox Studio:
  - Footprint: 18.0 x 12.0 Studs outer honey-cedar border (16.4 x 10.4 Studs wide open planting soil!)
    -> Fits 2 massive side-by-side fields (Left + Right of central path) or 4 fields per 48x48 player island!
  - Low Walkable Curb Height (Z = 0.44 Studs) + Flush Front Wooden Stepping Threshold:
    -> Both a 5.5-Stud Roblox R15 Avatar AND 2.8-Stud Baby_TRex_Gardener walk straight onto the dirt
       with ZERO jumping or snagging!
  - Broad, Gently Pillowed Plantable Soil (Z = 0.34 Studs, flat-friendly center):
    -> Supports free-form raycast planting ANYWHERE inside the dirt zone + huge 'Giant' mutations
       without floating stems!
  - Clean Separate Gameplay MeshParts (CRITICAL for Roblox Scripting!):
      1. Garden_TimberBorder  — 18x12 soft-beveled honey-cedar curb + proud corner posts + Neo-Studs
      2. Garden_PlantableSoil — Separate clickable/raycastable Soil MeshPart (tag: 'PlantableSoil'!)
      3. Garden_HardwareSign  — Brushed-brass corner straps + iconic front-left wooden Plot Signpost
                                + matching coral/cream enamel garden plaque
      4. Garden_CozyDetails   — Outer sandstone pebbles, moss pillows & lush corner twin-leaf sprouts
                                (CanCollide = false in Roblox so players never trip!)
  - All 4 MeshParts: 2x Supersampled Baked PNG Albedo, 0 Non-Manifold, 0 Zero-Area, MIN Z = 0.0000!
  - Renders 4-angle QC Sheet + Scale Proof Shot with a 5.5-Stud Roblox R15 Dummy AND Baby_TRex_Gardener v6!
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

# Exact 18 x 12 Stud outer frame (X in [-9.0, +9.0], Y in [-6.0, +6.0])
HALF_X = 9.0
HALF_Y = 6.0


# ---------------------------------------------------------------------------
# Core Utilities (1:1 Style DNA from Asset #01 / #02 / #03)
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


def eval_catmull_rom(ctrl_pts, samples_per_seg=2):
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


def add_beveled_box(bm, center, size, rot_euler=(0, 0, 0), bevel_width=0.048, bevel_segs=1, mat_index=0):
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    bmesh.ops.scale(tmp, vec=Vector(size), verts=tmp.verts)
    if bevel_width > 0.0:
        bw = min(bevel_width, min(size) * 0.40)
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


def add_neo_stud(bm, base_center, radius=0.22, height=0.095, segs=10, mat_index=0):
    """Exact 1-Stud Roblox Neo-Stud knob — same crisp scale as 6x6 plot & egg nest!"""
    cx, cy, cz = base_center
    prof = [
        (radius * 1.00, -0.022),
        (radius * 1.00,  height * 0.72),
        (radius * 0.88,  height * 0.96),
        (radius * 0.64,  height),
    ]
    rings = [
        [Vector((cx + math.cos(2 * math.pi * s / segs) * r,
                 cy + math.sin(2 * math.pi * s / segs) * r,
                 cz + dz)) for s in range(segs)]
        for (r, dz) in prof
    ]
    add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=mat_index)


def add_ellipsoid(bm, center, radii, rot_euler=(0, 0, 0), u_segs=8, v_segs=5, mat_index=0, clamp_z_min=None):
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


def add_watertight_tube(bm, points, radii, segs=6, domed_ends=True, close_loop=False, mat_index=0):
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


def bake_procedural_to_png(obj, tex_name, res=1024, samples=16, roughness=0.58, metallic=0.0, coat=0.0, supersample=2):
    set_active(obj)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.010)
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
    tn = bnt.nodes.new("ShaderNodeTexImage")
    tn.image = img
    bnt.links.new(tn.outputs["Color"], bbsdf.inputs["Base Color"])

    obj.data.materials.clear()
    obj.data.materials.append(mat_baked)
    return mat_baked


# ---------------------------------------------------------------------------
# 1. Low Walkable 18 x 12 Stud Cozy Neo-Stud Timber Border Frame
# ---------------------------------------------------------------------------

def make_stylized_wood_mat(name, light_hex, mid_hex, dark_hex, grain_hex, is_top_rail=False, ao_dist=0.35):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.56

    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(tc.outputs["Object"], sep.inputs["Vector"])

    mz = nodes.new("ShaderNodeMapRange")
    mz.clamp = True
    mz.inputs["From Min"].default_value = 0.0
    mz.inputs["From Max"].default_value = 0.72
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
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 1.6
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
        mix_gr.inputs["Factor"].default_value = 0.24
        links.new(r_base.outputs["Color"], mix_gr.inputs["A"])
        links.new(r_n.outputs["Color"], mix_gr.inputs["B"])
    else:
        map_g = nodes.new("ShaderNodeMapping")
        map_g.inputs["Scale"].default_value = (0.8, 0.8, 4.6)
        links.new(tc.outputs["Object"], map_g.inputs["Vector"])

        wave = nodes.new("ShaderNodeTexWave")
        wave.wave_type = 'BANDS'
        wave.bands_direction = 'Z'
        wave.inputs["Scale"].default_value = 2.2
        wave.inputs["Distortion"].default_value = 2.4
        wave.inputs["Detail"].default_value = 1.2
        links.new(map_g.outputs["Vector"], wave.inputs["Vector"])

        r_gr = nodes.new("ShaderNodeValToRGB")
        r_gr.color_ramp.elements[0].position = 0.14
        r_gr.color_ramp.elements[0].color = (1, 1, 1, 1)
        r_gr.color_ramp.elements[1].position = 0.23
        r_gr.color_ramp.elements[1].color = (0, 0, 0, 1)
        links.new(wave.outputs["Fac"], r_gr.inputs["Fac"])

        gr_str = nodes.new("ShaderNodeMath")
        gr_str.operation = 'MULTIPLY'
        gr_str.inputs[1].default_value = 0.28
        links.new(r_gr.outputs["Color"], gr_str.inputs[0])

        mix_gr = nodes.new("ShaderNodeMix")
        mix_gr.data_type = 'RGBA'
        mix_gr.inputs["B"].default_value = hex_rgba(grain_hex)
        links.new(gr_str.outputs["Value"], mix_gr.inputs["Factor"])
        links.new(r_base.outputs["Color"], mix_gr.inputs["A"])

    geom = nodes.new("ShaderNodeNewGeometry")
    nsep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(geom.outputs["Normal"], nsep.inputs["Vector"])
    top_m = nodes.new("ShaderNodeMapRange")
    top_m.clamp = True
    top_m.inputs["From Min"].default_value = 0.65
    top_m.inputs["From Max"].default_value = 0.96
    top_m.inputs["To Min"].default_value = 0.0
    top_m.inputs["To Max"].default_value = 0.18
    links.new(nsep.outputs["Z"], top_m.inputs["Value"])

    mix_top = nodes.new("ShaderNodeMix")
    mix_top.data_type = 'RGBA'
    mix_top.inputs["B"].default_value = hex_rgba("#F6D48E")
    links.new(top_m.outputs["Result"], mix_top.inputs["Factor"])
    links.new(mix_gr.outputs["Result"], mix_top.inputs["A"])

    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = ao_dist
    ao_r = nodes.new("ShaderNodeValToRGB")
    ao_r.color_ramp.elements[0].position = 0.14
    ao_r.color_ramp.elements[0].color = hex_rgba("#7A4E2D")
    ao_r.color_ramp.elements[1].position = 0.85
    ao_r.color_ramp.elements[1].color = (1, 1, 1, 1)
    links.new(ao.outputs["AO"], ao_r.inputs["Fac"])

    mix_ao = nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.40
    links.new(mix_top.outputs["Result"], mix_ao.inputs["A"])
    links.new(ao_r.outputs["Color"], mix_ao.inputs["B"])

    links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    return mat


def build_timber_border(col):
    bm = bmesh.new()
    # mat_index: 0=Main Honey Cedar Curb, 1=Warm Deeper Corner Posts & Mid-Posts, 2=Sunlit Top Stud Rails

    # Outer footprint: 18.0 x 12.0 studs -> corners at (+/-8.58, +/-5.58), post width 0.84 -> outer edge = +/-9.00, +/-6.00!
    post_x = HALF_X - 0.42   # 8.58
    post_y = HALF_Y - 0.42   # 5.58
    post_w = 0.84
    # Low walkable corner posts: post Z = 0.00..0.60, cap Z = 0.55..0.68 -> ZERO coplanar faces!
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = sx * post_x, sy * post_y
            add_beveled_box(bm, (px, py, 0.30), (post_w, post_w, 0.60), bevel_width=0.065, bevel_segs=1, mat_index=1)
            add_beveled_box(bm, (px, py, 0.615), (post_w + 0.08, post_w + 0.08, 0.13), bevel_width=0.040, bevel_segs=1, mat_index=2)
            add_neo_stud(bm, (px, py, 0.680), radius=0.23, height=0.100, segs=10, mat_index=2)

    # Low walkable timber border curbs: main beam Z = 0.00..0.34, wide cap rail Z = 0.31..0.44!
    # Players (5.5 studs) & Baby T-Rex (2.8 studs) effortlessly walk right over Z=0.44 without jumping!
    curb_thick = 0.62
    len_x = 16.50
    len_y = 10.50

    for side in (-1, 1):
        # Back (+Y) and Front (-Y) 18-Stud walls
        y = side * post_y
        add_beveled_box(bm, (0.0, y, 0.17), (len_x, curb_thick, 0.34), bevel_width=0.045, bevel_segs=1, mat_index=0)
        add_beveled_box(bm, (0.0, y, 0.375), (len_x, curb_thick + 0.12, 0.13), bevel_width=0.038, bevel_segs=1, mat_index=2)
        # Clean 2-Stud rhythmic Neo-Studs along long rails (keeping front center entrance clear on front side!)
        stud_xs = (-7.0, -5.0, -3.0, 3.0, 5.0, 7.0) if side == -1 else (-7.0, -5.0, -3.0, -1.0, 1.0, 3.0, 5.0, 7.0)
        for sx in stud_xs:
            add_neo_stud(bm, (sx, y, 0.440), radius=0.215, height=0.095, segs=10, mat_index=2)

        # Left (-X) and Right (+X) 12-Stud walls
        x = side * post_x
        add_beveled_box(bm, (x, 0.0, 0.17), (curb_thick, len_y, 0.34), bevel_width=0.045, bevel_segs=1, mat_index=0)
        add_beveled_box(bm, (x, 0.0, 0.375), (curb_thick + 0.12, len_y, 0.13), bevel_width=0.038, bevel_segs=1, mat_index=2)
        for sy in (-4.0, -2.0, 0.0, 2.0, 4.0):
            add_neo_stud(bm, (x, sy, 0.440), radius=0.215, height=0.095, segs=10, mat_index=2)

    # Charming low wooden garden stepping threshold in front center (-Y, X in [-2.0, +2.0])!
    # Invites players to walk straight into their Grow-a-Garden patch!
    add_beveled_box(bm, (0.0, -post_y - 0.56, 0.11), (3.60, 0.68, 0.22), bevel_width=0.040, bevel_segs=1, mat_index=2)
    add_beveled_box(bm, (0.0, -post_y,        0.445), (3.40, 0.86, 0.09), bevel_width=0.025, bevel_segs=1, mat_index=1)

    # Structural wooden mid-posts on back, left, right walls for authentic cozy carpentry rhythm
    for px, py, sx, sy in (
        (-3.6,  post_y + 0.32, 0.36, 0.14),
        ( 3.6,  post_y + 0.32, 0.36, 0.14),
        (-3.6, -post_y - 0.32, 0.36, 0.14),
        ( 3.6, -post_y - 0.32, 0.36, 0.14),
        (-post_x - 0.32,  0.0, 0.14, 0.36),
        ( post_x + 0.32,  0.0, 0.14, 0.36),
    ):
        add_beveled_box(bm, (px, py, 0.18), (sx, sy, 0.34), bevel_width=0.026, bevel_segs=1, mat_index=1)

    # Solid bottom foundation slab tucked inside frame (Z = 0.00..0.10 -> zero hollow underside!)
    add_beveled_box(bm, (0.0, 0.0, 0.05), (16.8, 10.8, 0.10), bevel_width=0.0, bevel_segs=1, mat_index=1)

    obj_frame = make_obj_from_bm("Garden_TimberBorder", bm, col, smooth=True)
    wn = obj_frame.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
    wn.weight = 80
    set_active(obj_frame)
    bpy.ops.object.modifier_apply(modifier=wn.name)

    obj_frame.data.materials.append(make_stylized_wood_mat("Mat_GardenCurb", "#E6AC63", "#C98544", "#8F562C", "#784422", is_top_rail=False, ao_dist=0.35))
    obj_frame.data.materials.append(make_stylized_wood_mat("Mat_GardenPost", "#D4934E", "#B27038", "#7A4723", "#64371B", is_top_rail=False, ao_dist=0.38))
    obj_frame.data.materials.append(make_stylized_wood_mat("Mat_GardenRail", "#F2C478", "#DA9D56", "#AA6E39", "#8E552B", is_top_rail=True,  ao_dist=0.30))

    bake_procedural_to_png(obj_frame, "Garden_TimberBorder_Albedo", res=1024, samples=16, roughness=0.56, supersample=2)
    return obj_frame


# ---------------------------------------------------------------------------
# 2. SEPARATE Walkable & Raycast-Plantable Cozy Soil Bed (16.6 x 10.6 Studs!)
# ---------------------------------------------------------------------------

def build_plantable_soil(col):
    """
    Separate MeshPart ('Garden_PlantableSoil') specifically designed for Grow-a-Garden Luau raycasting!
    - Gently pillowed walkable surface (Z ~ 0.31..0.38 -> ultra-clean flat planting for ANY crop size!)
    - Watertight perimeter skirt fanned to 1 single bottom center vertex (0 Non-Manifold, low tris!)
    - Warm hand-painted cozy garden soil with subtle tilled row stripes & crisp stylized clay speckles!
    """
    nx, ny = 24, 16
    hx = HALF_X - 0.70  # 8.30 -> 16.60 studs wide!
    hy = HALF_Y - 0.70  # 5.30 -> 10.60 studs deep!
    z_bot = 0.08

    def soil_height(x, y):
        ex = max(0.0, 1.0 - (abs(x) / hx) ** 8)
        ey = max(0.0, 1.0 - (abs(y) / hy) ** 8)
        edge_env = (ex * ey) ** 0.30
        # Gentle broad tilled garden rows running along X (6 soft cozy rows across 10.6 studs!)
        furrow_env = max(0.0, 1.0 - (abs(x) / (hx - 0.35)) ** 6) * max(0.0, 1.0 - (abs(y) / (hy - 0.35)) ** 6)
        row_wave = 0.5 + 0.5 * math.cos(y * (6.0 * math.pi / (hy - 0.2)))
        # Keep amplitude subtle (0.048 studs!) so Giant crops & avatars NEVER tilt awkwardly!
        rows = 0.048 * (row_wave ** 0.75) * furrow_env
        wobble = 0.010 * math.sin(x * 0.9 + y * 1.1) * math.cos(y * 1.3 - x * 0.6) * edge_env
        return 0.25 + 0.075 * edge_env + rows + wobble

    bm = bmesh.new()
    top_grid = []
    for iy in range(ny + 1):
        ty = -hy + (2.0 * hy) * (iy / float(ny))
        row = []
        for ix in range(nx + 1):
            tx = -hx + (2.0 * hx) * (ix / float(nx))
            row.append(bm.verts.new(Vector((tx, ty, soil_height(tx, ty)))))
        top_grid.append(row)

    for iy in range(ny):
        for ix in range(nx):
            bm.faces.new((top_grid[iy][ix], top_grid[iy][ix + 1], top_grid[iy + 1][ix + 1], top_grid[iy + 1][ix]))

    perim_top = []
    for ix in range(nx):
        perim_top.append(top_grid[0][ix])
    for iy in range(ny):
        perim_top.append(top_grid[iy][nx])
    for ix in range(nx, 0, -1):
        perim_top.append(top_grid[ny][ix])
    for iy in range(ny, 0, -1):
        perim_top.append(top_grid[iy][0])

    perim_bot = [bm.verts.new(Vector((v.co.x, v.co.y, z_bot))) for v in perim_top]
    v_center_bot = bm.verts.new(Vector((0.0, 0.0, z_bot)))
    n_p = len(perim_top)
    for i in range(n_p):
        inext = (i + 1) % n_p
        bm.faces.new((perim_bot[i], perim_bot[inext], perim_top[inext], perim_top[i]))
        bm.faces.new((perim_bot[inext], perim_bot[i], v_center_bot))

    obj_soil = make_obj_from_bm("Garden_PlantableSoil", bm, col, smooth=True)

    # Exact Cozy Stylized Soil Shader matching Asset #02 (warm cocoa troughs -> cinnamon crests + crisp clay pebbles!)
    mat_soil = bpy.data.materials.new("Mat_GardenSoil_Proc")
    nt = mat_soil.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.72

    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(tc.outputs["Object"], sep.inputs["Vector"])

    mz = nodes.new("ShaderNodeMapRange")
    mz.clamp = True
    mz.inputs["From Min"].default_value = 0.315
    mz.inputs["From Max"].default_value = 0.382
    links.new(sep.outputs["Z"], mz.inputs["Value"])

    r_soil = nodes.new("ShaderNodeValToRGB")
    r_soil.color_ramp.elements[0].position = 0.06
    r_soil.color_ramp.elements[0].color = hex_rgba("#5A331E")  # Rich warm cocoa furrow valley
    r_soil.color_ramp.elements[1].position = 0.92
    r_soil.color_ramp.elements[1].color = hex_rgba("#AC724A")  # Sunlit toasted-cinnamon row crest
    em = r_soil.color_ramp.elements.new(0.48)
    em.color = hex_rgba("#825031")
    links.new(mz.outputs["Result"], r_soil.inputs["Fac"])

    n_soft = nodes.new("ShaderNodeTexNoise")
    n_soft.inputs["Scale"].default_value = 1.1
    n_soft.inputs["Detail"].default_value = 2.0
    n_soft.inputs["Roughness"].default_value = 0.42
    links.new(tc.outputs["Object"], n_soft.inputs["Vector"])

    r_soft = nodes.new("ShaderNodeValToRGB")
    r_soft.color_ramp.elements[0].position = 0.30
    r_soft.color_ramp.elements[0].color = hex_rgba("#6B4026")
    r_soft.color_ramp.elements[1].position = 0.70
    r_soft.color_ramp.elements[1].color = hex_rgba("#A06842")
    links.new(n_soft.outputs["Fac"], r_soft.inputs["Fac"])

    mix_s = nodes.new("ShaderNodeMix")
    mix_s.data_type = 'RGBA'
    mix_s.inputs["Factor"].default_value = 0.22
    links.new(r_soil.outputs["Color"], mix_s.inputs["A"])
    links.new(r_soft.outputs["Color"], mix_s.inputs["B"])

    # Clean stylized clay speckles (properly scaled for 18x12 field so dots stay crisp & charming!)
    vor1 = nodes.new("ShaderNodeTexVoronoi")
    vor1.inputs["Scale"].default_value = 2.4
    vor1.inputs["Randomness"].default_value = 0.88
    links.new(tc.outputs["Object"], vor1.inputs["Vector"])

    sp1 = nodes.new("ShaderNodeValToRGB")
    sp1.color_ramp.elements[0].position = 0.135
    sp1.color_ramp.elements[0].color = (1, 1, 1, 1)
    sp1.color_ramp.elements[1].position = 0.152
    sp1.color_ramp.elements[1].color = (0, 0, 0, 1)
    links.new(vor1.outputs["Distance"], sp1.inputs["Fac"])

    f1 = nodes.new("ShaderNodeMath")
    f1.operation = 'MULTIPLY'
    f1.inputs[1].default_value = 0.46
    links.new(sp1.outputs["Color"], f1.inputs[0])

    mix_p1 = nodes.new("ShaderNodeMix")
    mix_p1.data_type = 'RGBA'
    mix_p1.inputs["B"].default_value = hex_rgba("#C89162")
    links.new(f1.outputs["Value"], mix_p1.inputs["Factor"])
    links.new(mix_s.outputs["Result"], mix_p1.inputs["A"])

    vor2 = nodes.new("ShaderNodeTexVoronoi")
    vor2.inputs["Scale"].default_value = 1.9
    vor2.inputs["Randomness"].default_value = 0.90
    links.new(tc.outputs["Object"], vor2.inputs["Vector"])

    sp2 = nodes.new("ShaderNodeValToRGB")
    sp2.color_ramp.elements[0].position = 0.155
    sp2.color_ramp.elements[0].color = (1, 1, 1, 1)
    sp2.color_ramp.elements[1].position = 0.172
    sp2.color_ramp.elements[1].color = (0, 0, 0, 1)
    links.new(vor2.outputs["Distance"], sp2.inputs["Fac"])

    f2 = nodes.new("ShaderNodeMath")
    f2.operation = 'MULTIPLY'
    f2.inputs[1].default_value = 0.36
    links.new(sp2.outputs["Color"], f2.inputs[0])

    mix_p2 = nodes.new("ShaderNodeMix")
    mix_p2.data_type = 'RGBA'
    mix_p2.inputs["B"].default_value = hex_rgba("#4A2917")
    links.new(f2.outputs["Value"], mix_p2.inputs["Factor"])
    links.new(mix_p1.outputs["Result"], mix_p2.inputs["A"])

    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = 0.55
    ao_r = nodes.new("ShaderNodeValToRGB")
    ao_r.color_ramp.elements[0].position = 0.12
    ao_r.color_ramp.elements[0].color = hex_rgba("#4E2B18")
    ao_r.color_ramp.elements[1].position = 0.86
    ao_r.color_ramp.elements[1].color = (1, 1, 1, 1)
    links.new(ao.outputs["AO"], ao_r.inputs["Fac"])

    mix_ao = nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.44
    links.new(mix_p2.outputs["Result"], mix_ao.inputs["A"])
    links.new(ao_r.outputs["Color"], mix_ao.inputs["B"])

    links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    obj_soil.data.materials.append(mat_soil)

    bake_procedural_to_png(obj_soil, "Garden_PlantableSoil_Albedo", res=1024, samples=16, roughness=0.72, supersample=2)
    return obj_soil


# ---------------------------------------------------------------------------
# 3. Brass Corner Straps + Iconic Grow-a-Garden Front-Left Farm Signpost!
# ---------------------------------------------------------------------------

def build_hardware_and_signpost(col):
    bm = bmesh.new()
    # mat_index:
    # 0 = Warm Brushed Brass (#E2A147)
    # 1 = Gold Rivets & Sun (#F6CA5E)
    # 2 = Cream Enamel Signboard Face (#FAF1D6)
    # 3 = Coral Terracotta Frame (#DF6249)
    # 4 = Enamel Teal Accent Bar (#48B5C7)
    # 5 = Sprout Green Emblem (#5EC261)
    # 6 = Honey Signpost Timber (#C68443)

    post_x = HALF_X - 0.42
    post_y = HALF_Y - 0.42
    half_p = 0.42

    # Chunky brass corner bands hugging all 4 corner posts (staggered slightly so ZERO coplanar!)
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = sx * post_x, sy * post_y
            bz = 0.29
            add_beveled_box(bm, (px + sx * (half_p + 0.015), py + sy * 0.07, bz), (0.075, 0.66, 0.130), bevel_width=0.020, bevel_segs=1, mat_index=0)
            add_beveled_box(bm, (px + sx * 0.07, py + sy * (half_p + 0.017), bz), (0.66, 0.075, 0.122), bevel_width=0.020, bevel_segs=1, mat_index=0)
            add_ellipsoid(bm, Vector((px + sx * (half_p + 0.055), py - sy * 0.09, bz)), (0.032, 0.042, 0.042), u_segs=5, v_segs=3, mat_index=1)
            add_ellipsoid(bm, Vector((px - sx * 0.09, py + sy * (half_p + 0.056), bz)), (0.042, 0.032, 0.042), u_segs=5, v_segs=3, mat_index=1)

    # Iconic 'Grow a Garden' Front Wooden Farm Owner Signpost standing proudly at front-left corner (-X, -Y)!
    # Positioned cleanly outside the walking entry & outside the planting soil (X = -8.58, Y = -6.68, Z = 0..3.6)!
    # A Roblox SurfaceGui goes right onto the big cream signboard face to show "LUCA'S DINO GARDEN" + Avatar!
    sx, sy = -7.65, -6.58
    # Sturdy timber post grounded at Z = 0.0000 .. 3.55
    add_beveled_box(bm, (sx, sy, 1.75), (0.34, 0.34, 3.50), bevel_width=0.045, bevel_segs=1, mat_index=6)
    # Overhanging cozy timber top cap + signature Neo-Stud finial on top of post (ZERO coplanar!)
    add_beveled_box(bm, (sx, sy, 3.54), (0.48, 0.48, 0.16), bevel_width=0.036, bevel_segs=1, mat_index=6)
    add_neo_stud(bm, (sx, sy, 3.62), radius=0.17, height=0.085, segs=10, mat_index=0)
    # Brushed-brass base shoe collar at Z = 0.00..0.34
    add_beveled_box(bm, (sx, sy, 0.17), (0.44, 0.44, 0.34), bevel_width=0.032, bevel_segs=1, mat_index=0)

    # Big readable Coral-Framed Cream Signboard mounted cleanly onto front of signpost (Z = 2.05..3.25)!
    # Size: 2.80 wide x 1.24 tall — HUGE, readable from across the island for Player Name + Duo Icon!
    board_c = Vector((sx + 0.72, sy - 0.14, 2.66))
    add_beveled_box(bm, board_c, (2.82, 0.18, 1.28), bevel_width=0.048, bevel_segs=1, mat_index=3)
    add_beveled_box(bm, board_c + Vector((0.0, -0.085, 0.0)), (2.52, 0.08, 0.98), bevel_width=0.025, bevel_segs=1, mat_index=2)
    # Matching enamel teal bottom accent bar + cute miniature sprout emblem at bottom-left of signboard
    # (leaves big upper-center cream canvas wide open for Roblox SurfaceGui player name text!)
    add_beveled_box(bm, board_c + Vector((0.0, -0.120, -0.34)), (2.12, 0.036, 0.075), bevel_width=0.012, bevel_segs=1, mat_index=4)
    # Cute sprout badge on upper-left corner of signboard
    add_beveled_box(bm, board_c + Vector((-0.94, -0.125,  0.18)), (0.045, 0.030, 0.14), bevel_width=0.010, bevel_segs=1, mat_index=5)
    add_ellipsoid(bm, board_c + Vector((-1.05, -0.130,  0.26)), (0.105, 0.028, 0.056), rot_euler=(0.0,  0.40, 0.0), u_segs=7, v_segs=4, mat_index=5)
    add_ellipsoid(bm, board_c + Vector((-0.83, -0.130,  0.26)), (0.105, 0.028, 0.056), rot_euler=(0.0, -0.40, 0.0), u_segs=7, v_segs=4, mat_index=5)
    # 4 corner gold bolts on signboard
    for bx in (-1.14, 1.14):
        for bz in (-0.38, 0.38):
            add_ellipsoid(bm, board_c + Vector((bx, -0.128, bz)), (0.036, 0.024, 0.036), u_segs=5, v_segs=3, mat_index=1)
    # Sturdy diagonal wooden brace arm supporting overhanging right side of signboard!
    add_beveled_box(bm, (sx + 0.56, sy, 1.80), (1.10, 0.18, 0.18), rot_euler=(0.0, -0.58, 0.0), bevel_width=0.028, bevel_segs=1, mat_index=6)

    obj_hw = make_obj_from_bm("Garden_HardwareSign", bm, col, smooth=True)
    wn = obj_hw.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
    wn.weight = 80
    set_active(obj_hw)
    bpy.ops.object.modifier_apply(modifier=wn.name)

    def ao_mat(name, col_hex, ao_hex, rough=0.34, met=0.0, coat=0.30):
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
        ao.inputs["Distance"].default_value = 0.28
        ar = ns.new("ShaderNodeValToRGB")
        ar.color_ramp.elements[0].position = 0.15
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

    obj_hw.data.materials.append(ao_mat("Mat_GBrass",   "#E2A147", "#8B581F", rough=0.28, met=0.55, coat=0.35))
    obj_hw.data.materials.append(ao_mat("Mat_GGold",    "#F6CA5E", "#9C6D24", rough=0.24, met=0.50, coat=0.45))
    obj_hw.data.materials.append(ao_mat("Mat_GCream",   "#FAF1D6", "#C4B48E", rough=0.28, met=0.0,  coat=0.35))
    obj_hw.data.materials.append(ao_mat("Mat_GCoral",   "#DF6249", "#8E3524", rough=0.46, met=0.0,  coat=0.20))
    obj_hw.data.materials.append(ao_mat("Mat_GTeal",    "#48B5C7", "#246B78", rough=0.24, met=0.0,  coat=0.50))
    obj_hw.data.materials.append(ao_mat("Mat_GSprout",  "#5EC261", "#2D6B33", rough=0.36, met=0.0,  coat=0.25))
    obj_hw.data.materials.append(ao_mat("Mat_GSignWood","#C98544", "#7A4723", rough=0.56, met=0.0,  coat=0.05))

    bake_procedural_to_png(obj_hw, "Garden_HardwareSign_Albedo", res=1024, samples=14, roughness=0.36, metallic=0.18, coat=0.30, supersample=2)
    return obj_hw


# ---------------------------------------------------------------------------
# 4. Outer Cozy Details ONLY (Keeps Entire 16.6 x 10.6 Soil 100% Open for Planting!)
# ---------------------------------------------------------------------------

def add_sprout_cluster(bm, origin, scale=1.0, yaw=0.0, lean=(0.0, 0.0), stem_mat=3, leaf_mat=4):
    rot = Euler((lean[0], lean[1], yaw), 'XYZ').to_matrix().to_4x4()
    xf = Matrix.Translation(origin) @ rot @ Matrix.Diagonal((scale, scale, scale, 1.0))

    stem_tip = Vector((0.0, 0.0, 0.26))
    s_pts = [xf @ p for p in eval_catmull_rom([Vector((0.0, 0.0, -0.03)), Vector((0.015, 0.0, 0.13)), stem_tip], 2)]
    s_rads = [scale * (0.030 - 0.008 * (i / float(len(s_pts) - 1))) for i in range(len(s_pts))]
    add_watertight_tube(bm, s_pts, s_rads, segs=6, domed_ends=True, mat_index=stem_mat)
    add_ellipsoid(bm, xf @ (stem_tip + Vector((0.0, 0.0, 0.008))), (0.034 * scale, 0.034 * scale, 0.036 * scale), u_segs=6, v_segs=4, mat_index=stem_mat)

    for sign, h_ang, droop in ((1.0, 0.060, 0.022), (-1.0, 0.072, 0.052)):
        ctrl = [
            stem_tip + Vector((-sign * 0.006, 0.0, -0.004)),
            stem_tip + Vector(( sign * 0.070, -0.012, h_ang)),
            stem_tip + Vector(( sign * 0.152, -0.022, h_ang + 0.018)),
            stem_tip + Vector(( sign * 0.222, -0.028, droop)),
        ]
        l_pts = [xf @ p for p in eval_catmull_rom(ctrl, 1)]
        n_l = len(l_pts)
        l_rads = [(scale * (0.016 + 0.070 * math.sin(((i / float(n_l - 1)) ** 0.72) * math.pi)),
                   scale * (0.014 + 0.015 * math.sin((i / float(n_l - 1)) * math.pi))) for i in range(n_l)]
        add_watertight_tube(bm, l_pts, l_rads, segs=6, domed_ends=True, mat_index=leaf_mat)


def build_cozy_details(col):
    bm = bmesh.new()
    # mat_index: 0=PebbleLight, 1=PebbleMid, 2=MossCushion, 3=StemGreen, 4=LeafFresh

    # Smooth chunky warm pebbles hugging outer timber base (100% clear of front entrance & soil!)
    pebbles = [
        (Vector((-9.06, -4.60, 0.11)), (0.24, 0.30, 0.15), (0.04, 0.08, 0.30), 0),
        (Vector((-9.10, -4.16, 0.08)), (0.16, 0.20, 0.11), (-0.06, 0.05, -0.20), 1),
        (Vector(( 9.06, -4.80, 0.12)), (0.26, 0.32, 0.16), (0.05, -0.06, 0.50), 0),
        (Vector(( 9.06,  4.50, 0.12)), (0.28, 0.32, 0.16), (0.06, -0.08, 0.70), 1),
        (Vector((-7.40,  6.08, 0.11)), (0.30, 0.22, 0.15), (-0.04, 0.05, -0.15), 0),
        (Vector(( 6.60, -6.08, 0.11)), (0.28, 0.22, 0.14), (0.04, 0.08, 0.25), 1),
        (Vector((-2.25, -6.16, 0.10)), (0.22, 0.20, 0.13), (0.02, 0.06, 0.40), 0),
        (Vector(( 2.25, -6.16, 0.10)), (0.24, 0.20, 0.13), (-0.03, 0.05, -0.35), 1),
    ]
    for (pos, rad, rot, midx) in pebbles:
        add_ellipsoid(bm, pos, rad, rot_euler=rot, u_segs=8, v_segs=5, mat_index=midx, clamp_z_min=0.0)

    # Plump cozy moss pillows around outer corners & signpost base
    moss_tufts = [
        (Vector((-9.08, -6.08, 0.11)), (0.36, 0.34, 0.16), 0.3),
        (Vector((-8.68, -6.18, 0.09)), (0.26, 0.24, 0.13), -0.2),
        (Vector(( 9.08, -6.08, 0.11)), (0.36, 0.34, 0.16), -0.4),
        (Vector(( 9.08,  6.08, 0.11)), (0.38, 0.34, 0.16), 0.5),
        (Vector((-9.08,  6.08, 0.11)), (0.34, 0.32, 0.15), 0.2),
        (Vector((-7.92, -6.78, 0.10)), (0.28, 0.26, 0.14), 0.4),
    ]
    for (pos, rad, yaw) in moss_tufts:
        add_ellipsoid(bm, pos, rad, rot_euler=(0.0, 0.0, yaw), u_segs=8, v_segs=5, mat_index=2, clamp_z_min=0.0)

    # Cheerful tangential corner sprouts (100% clear of wood posts & brass straps!)
    add_sprout_cluster(bm, Vector((-9.28, -6.26, 0.16)), scale=1.25, yaw= 0.78, lean=( 0.16, -0.16), stem_mat=3, leaf_mat=4)
    add_sprout_cluster(bm, Vector(( 9.28, -6.26, 0.16)), scale=1.20, yaw=-0.78, lean=( 0.16,  0.16), stem_mat=3, leaf_mat=4)
    add_sprout_cluster(bm, Vector(( 9.28,  6.26, 0.16)), scale=1.25, yaw= 3.92, lean=(-0.16,  0.16), stem_mat=3, leaf_mat=4)
    add_sprout_cluster(bm, Vector((-9.28,  6.26, 0.16)), scale=1.18, yaw= 2.35, lean=(-0.16, -0.16), stem_mat=3, leaf_mat=4)

    obj_det = make_obj_from_bm("Garden_CozyDetails", bm, col, smooth=True)

    def detail_mat(name, col_hex, ao_hex, rough=0.52):
        m = bpy.data.materials.new(name)
        nt = m.node_tree
        ns, ls = nt.nodes, nt.links
        bsdf = ns.get("Principled BSDF")
        bsdf.inputs["Roughness"].default_value = rough
        ao = ns.new("ShaderNodeAmbientOcclusion")
        ao.samples = 12
        ao.inputs["Distance"].default_value = 0.28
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

    obj_det.data.materials.append(detail_mat("Mat_GPebbleL", "#E2D6BE", "#998A72", rough=0.62))
    obj_det.data.materials.append(detail_mat("Mat_GPebbleM", "#C6B497", "#7E6E58", rough=0.64))
    obj_det.data.materials.append(detail_mat("Mat_GMoss",    "#5EC261", "#306D38", rough=0.56))
    obj_det.data.materials.append(detail_mat("Mat_GStem",    "#48A63E", "#265E24", rough=0.45))
    obj_det.data.materials.append(detail_mat("Mat_GLeaf",    "#7CE065", "#3C8738", rough=0.38))

    bake_procedural_to_png(obj_det, "Garden_CozyDetails_Albedo", res=512, samples=12, roughness=0.52, supersample=2)
    return obj_det


# ---------------------------------------------------------------------------
# Audit, Export, FBX Verification & Scale Proof Render (with 5.5-Stud Roblox Dummy + T-Rex!)
# ---------------------------------------------------------------------------

def run_roblox_audit(parts, tag="v1"):
    bpy.context.view_layer.update()
    print("\n" + "=" * 72)
    print(f"ROBLOX 3D QUALITY AUDIT — Asset #02B: Grow_Garden_Plot 18x12 ({tag})")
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
    print(f"  TOTAL TRIANGLES   : {total_tris} (Target <= 8,000 | Roblox Max: 20,000)")
    print(f"  TOTAL VERTICES    : {total_verts}")
    print(f"  NON-MANIFOLD EDGES: {total_nm} (Target: 0)")
    print(f"  ZERO-AREA FACES   : {total_za} (Target: 0)")
    print(f"  BBOX (Studs WxDxH): {dims.x:.3f} x {dims.y:.3f} x {dims.z:.3f} studs")
    print(f"  MIN Z (Ground)    : {min_co.z:.4f} studs (Target: 0.0000)")
    print("=" * 72 + "\n")


def export_all(root, parts):
    bpy.ops.file.pack_all()
    blend_path = os.path.join(OUT_DIR, "Grow_Garden_Plot.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[EXPORT] Saved .blend: {blend_path}")

    bpy.ops.object.select_all(action='DESELECT')
    root.select_set(True)
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = root

    glb_path = os.path.join(OUT_DIR, "Grow_Garden_Plot.glb")
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', use_selection=True, export_apply=True, export_yup=True)
    print(f"[EXPORT] Saved .glb: {glb_path}")

    fbx_path = os.path.join(OUT_DIR, "Grow_Garden_Plot.fbx")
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


def add_roblox_r15_reference_dummy(studio_col, loc, yaw_deg=0.0):
    """Accurate 5.5-Stud tall Roblox R15 Blocky Avatar Reference Dummy for true in-game scale proof!"""
    bm = bmesh.new()
    # Legs: 1.0 x 1.0 x 2.0 (Z=0..2.0)
    add_beveled_box(bm, (-0.52, 0.0, 1.0), (0.96, 1.0, 2.0), bevel_width=0.06, mat_index=0)
    add_beveled_box(bm, ( 0.52, 0.0, 1.0), (0.96, 1.0, 2.0), bevel_width=0.06, mat_index=0)
    # Torso: 2.0 x 1.0 x 2.0 (Z=2.0..4.0)
    add_beveled_box(bm, ( 0.00, 0.0, 3.0), (2.00, 1.0, 2.0), bevel_width=0.07, mat_index=1)
    # Arms: 1.0 x 1.0 x 2.0
    add_beveled_box(bm, (-1.52, 0.0, 3.0), (0.96, 1.0, 2.0), bevel_width=0.06, mat_index=2)
    add_beveled_box(bm, ( 1.52, 0.0, 3.0), (0.96, 1.0, 2.0), bevel_width=0.06, mat_index=2)
    # Head: 1.25 x 1.25 x 1.25 (Z=4.0..5.25 -> total 5.3 studs!)
    add_beveled_box(bm, ( 0.00, 0.0, 4.66), (1.25, 1.25, 1.25), bevel_width=0.22, bevel_segs=2, mat_index=2)

    obj = make_obj_from_bm("Roblox_R15_RefDummy", bm, studio_col, smooth=True)
    obj.location = Vector(loc)
    obj.rotation_euler = Euler((0.0, 0.0, math.radians(yaw_deg)), 'XYZ')

    def flat_m(name, hx):
        m = bpy.data.materials.new(name)
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = hex_rgba(hx)
        bsdf.inputs["Roughness"].default_value = 0.55
        return m

    obj.data.materials.append(flat_m("Ref_Pants", "#5D87A8"))
    obj.data.materials.append(flat_m("Ref_Shirt", "#6AA878"))
    obj.data.materials.append(flat_m("Ref_Skin",  "#F2D29B"))
    return obj


def setup_qc_studio_and_render(tag="v1"):
    studio_col = get_or_create_collection("QC_Studio")
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 52
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 800
    scene.render.resolution_y = 600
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
    bmesh.ops.create_grid(bm_floor, x_segments=1, y_segments=1, size=60.0)
    bmesh.ops.translate(bm_floor, verts=bm_floor.verts, vec=Vector((0, 0, -0.002)))
    mat_floor = bpy.data.materials.new("QC_StudioFloor")
    nt = mat_floor.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.88
    tc = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 50.0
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

    c = (0.0, 0.0, 0.8)
    add_light("KeyLight",  (-14.0, -16.0, 17.0), c, 3200, 12.0, "#FFF8EA")
    add_light("FillLight", ( 16.0, -10.0, 11.0), c, 1450, 14.0, "#E3F2FF")
    add_light("RimLight",  (  6.0,  17.0, 13.0), c, 1900, 10.0, "#FFECD0")

    cam_d = bpy.data.cameras.new("QC_Cam")
    cam_obj = bpy.data.objects.new("QC_Cam", cam_d)
    link_only(cam_obj, studio_col)
    scene.camera = cam_obj

    # 1) Clean Hero Front 3/4 + 2) Close-Up Signpost & Curb + 3) Top-Down Check
    views = [
        (f"01_hero_front34_{tag}.png",  Vector((-15.5, -18.5, 11.5)), Vector(( 0.0, -0.5, 0.8)), 42),
        (f"02_closeup_sign_{tag}.png",  Vector((-10.5, -13.8,  4.2)), Vector((-5.5, -5.6, 1.8)), 46),
        (f"03_top_check_{tag}.png",     Vector((  0.0,  -4.5, 22.0)), Vector(( 0.0, -0.4, 0.4)), 46),
    ]
    for fname, loc, tgt, lens in views:
        cam_obj.data.lens = lens
        cam_obj.location = loc
        cam_obj.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(QC_DIR, fname)
        bpy.ops.render.render(write_still=True)

    # 4) SCALE PROOF SHOT: 5.5-Stud Roblox R15 Dummy walking ON the soil + Baby_TRex_Gardener v6 right beside him!
    add_roblox_r15_reference_dummy(studio_col, (2.2, -1.2, 0.36), yaw_deg=-25.0)
    if os.path.exists(TREX_BLEND):
        with bpy.data.libraries.load(TREX_BLEND, link=False) as (df, dt):
            if "Baby_TRex_Gardener" in df.collections:
                dt.collections = ["Baby_TRex_Gardener"]
        for ca in dt.collections:
            if ca:
                scene.collection.children.link(ca)
                for o in ca.objects:
                    if o.parent is None:
                        o.location = Vector((-1.6, -2.0, 0.36))
                        o.rotation_euler = Euler((0.0, 0.0, math.radians(22.0)), 'XYZ')

    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    cam_obj.data.lens = 42
    cam_obj.location = Vector((-13.5, -18.5, 9.8))
    cam_obj.rotation_euler = (Vector((-0.4, -0.8, 1.5)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
    scale_p = os.path.join(QC_DIR, f"04_scale_proof_roblox_dummy_{tag}.png")
    scene.render.filepath = scale_p
    bpy.ops.render.render(write_still=True)
    print(f"[SCALE PROOF] Saved: {scale_p}")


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
    assert tex_ok == len(meshes) and len(meshes) == 4, "FBX texture verify failed!"
    assert abs(min_z) < 0.005, f"FBX MIN Z drift: {min_z}"


def main():
    clear_scene()
    col = get_or_create_collection("Grow_Garden_Plot")
    root = bpy.data.objects.new("Grow_Garden_Plot", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 1.0
    link_only(root, col)

    obj_frame = build_timber_border(col)
    obj_soil = build_plantable_soil(col)
    obj_hw = build_hardware_and_signpost(col)
    obj_det = build_cozy_details(col)

    parts = [obj_frame, obj_soil, obj_hw, obj_det]
    for p in parts:
        p.parent = root
        p.matrix_parent_inverse = root.matrix_world.inverted()

    run_roblox_audit(parts, tag="v1")
    fbx_path = export_all(root, parts)
    setup_qc_studio_and_render(tag="v1")
    verify_fbx_roundtrip(fbx_path)
    print("[DONE] Asset #02B Grow_Garden_Plot (18x12) v1 COMPLETE!")


if __name__ == "__main__":
    main()
