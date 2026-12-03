"""
DUO DINO SANCTUARY — Asset #03: Prehistoric_Egg_Nest (v1 — Cozy Neo-Stud Hybrid)
Matches Asset #01 (Baby_TRex_Gardener v6) & Asset #02 (Stud_Farm_Plot v3) 1:1 in style!

4 Clean Modular Roblox MeshParts (EVERY ONE with 2x Supersampled Baked PNG Albedo!):
  1. Nest_StonePedestal  — Octagonal warm sandstone Neo-Stud sanctuary base + timber cradle rim
  2. Nest_WovenBowl      — Plush sculpted golden-straw nest bowl + braided twigs (matches T-Rex hat!)
  3. Nest_PrehistoricEgg — SEPARATE Hero Dino Egg (wobble/hatch-ready in Luau!) with crisp
                           butter-cream shell, vivid sage/emerald dino spots & warm amber accent!
  4. Nest_CozyAccents    — Matching coral/cream enamel egg-plaque, miniature brass warming lantern
                           on curved wooden hook, moss cushions, pebbles & lush twin-leaf sprouts!

Strict Quality Guardrails:
  - 0 Non-Manifold Edges, 0 Zero-Area Faces, MIN Z = 0.0000 Studs, ZERO coplanar faces
  - Target ~6,000 - 7,500 Tris (mobile-ready!), 4-angle QC sheet + Side-by-Side next to Baby T-Rex v6!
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
# Core Utilities (Exact 1:1 DNA from Asset #01 & Asset #02)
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


def add_beveled_box(bm, center, size, rot_euler=(0, 0, 0), bevel_width=0.05, bevel_segs=1, mat_index=0):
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


def add_neo_stud(bm, base_center, radius=0.20, height=0.095, segs=10, mat_index=0):
    cx, cy, cz = base_center
    prof = [
        (radius * 1.00, -0.022),
        (radius * 1.00,  height * 0.72),
        (radius * 0.88,  height * 0.96),
        (radius * 0.64,  height),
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


def add_watertight_tube(bm, points, radii, segs=8, domed_ends=True, close_loop=False, mat_index=0):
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


def bake_procedural_to_png(obj, tex_name, res=1024, samples=16, roughness=0.55, metallic=0.0, coat=0.0, sss=0.0, supersample=2):
    set_active(obj)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(68), island_margin=0.012)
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
# 1. Stepped Cozy Neo-Stud Warm Sandstone & Timber Sanctuary Pedestal
# ---------------------------------------------------------------------------

def make_stylized_stone_mat(name, light_hex, mid_hex, dark_hex, speck_hex, ao_dist=0.35):
    """Hand-painted warm limestone / sandstone shader (ZERO grey photoreal concrete!)."""
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.62

    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(tc.outputs["Object"], sep.inputs["Vector"])

    mz = nodes.new("ShaderNodeMapRange")
    mz.clamp = True
    mz.inputs["From Min"].default_value = 0.0
    mz.inputs["From Max"].default_value = 0.80
    links.new(sep.outputs["Z"], mz.inputs["Value"])

    r_st = nodes.new("ShaderNodeValToRGB")
    r_st.color_ramp.elements[0].position = 0.06
    r_st.color_ramp.elements[0].color = hex_rgba(dark_hex)
    r_st.color_ramp.elements[1].position = 0.90
    r_st.color_ramp.elements[1].color = hex_rgba(light_hex)
    em = r_st.color_ramp.elements.new(0.46)
    em.color = hex_rgba(mid_hex)
    links.new(mz.outputs["Result"], r_st.inputs["Fac"])

    # Soft painterly limestone warmth
    n = nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 3.2
    n.inputs["Detail"].default_value = 2.0
    n.inputs["Roughness"].default_value = 0.40
    links.new(tc.outputs["Object"], n.inputs["Vector"])

    rn = nodes.new("ShaderNodeValToRGB")
    rn.color_ramp.elements[0].position = 0.30
    rn.color_ramp.elements[0].color = hex_rgba(dark_hex)
    rn.color_ramp.elements[1].position = 0.72
    rn.color_ramp.elements[1].color = hex_rgba(light_hex)
    links.new(n.outputs["Fac"], rn.inputs["Fac"])

    mix_n = nodes.new("ShaderNodeMix")
    mix_n.data_type = 'RGBA'
    mix_n.inputs["Factor"].default_value = 0.20
    links.new(r_st.outputs["Color"], mix_n.inputs["A"])
    links.new(rn.outputs["Color"], mix_n.inputs["B"])

    # Subtle crisp stylized stone-mineral dots (same illustrated dot DNA as T-Rex & Farm Plot!)
    vor = nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 4.5
    vor.inputs["Randomness"].default_value = 0.85
    links.new(tc.outputs["Object"], vor.inputs["Vector"])

    vr = nodes.new("ShaderNodeValToRGB")
    vr.color_ramp.elements[0].position = 0.135
    vr.color_ramp.elements[0].color = (1, 1, 1, 1)
    vr.color_ramp.elements[1].position = 0.152
    vr.color_ramp.elements[1].color = (0, 0, 0, 1)
    links.new(vor.outputs["Distance"], vr.inputs["Fac"])

    vs = nodes.new("ShaderNodeMath")
    vs.operation = 'MULTIPLY'
    vs.inputs[1].default_value = 0.32
    links.new(vr.outputs["Color"], vs.inputs[0])

    mix_v = nodes.new("ShaderNodeMix")
    mix_v.data_type = 'RGBA'
    mix_v.inputs["B"].default_value = hex_rgba(speck_hex)
    links.new(vs.outputs["Value"], mix_v.inputs["Factor"])
    links.new(mix_n.outputs["Result"], mix_v.inputs["A"])

    # Warm cavity AO
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = ao_dist
    ao_r = nodes.new("ShaderNodeValToRGB")
    ao_r.color_ramp.elements[0].position = 0.14
    ao_r.color_ramp.elements[0].color = hex_rgba("#7C6851")
    ao_r.color_ramp.elements[1].position = 0.85
    ao_r.color_ramp.elements[1].color = (1, 1, 1, 1)
    links.new(ao.outputs["AO"], ao_r.inputs["Fac"])

    mix_ao = nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.42
    links.new(mix_v.outputs["Result"], mix_ao.inputs["A"])
    links.new(ao_r.outputs["Color"], mix_ao.inputs["B"])

    links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    return mat


def build_stone_pedestal(col):
    bm = bmesh.new()
    # mat_index: 0=Warm Light Sandstone Curb, 1=Warm Deeper Sandstone Base, 2=Honey Timber Inner Cradle Ring, 3=Warm Brass Trim

    # A) Solid octagonal stepped base plinth grounded cleanly at Z = 0.0000 .. 0.24
    segs = 16
    plinth_prof = [
        (1.92, 0.000),
        (1.94, 0.050),
        (1.90, 0.210),
        (1.82, 0.245),
        (1.62, 0.245),
    ]
    p_rings = [[Vector((math.cos(2 * math.pi * s / segs) * r, math.sin(2 * math.pi * s / segs) * r, z)) for s in range(segs)] for (r, z) in plinth_prof]
    add_loft(bm, p_rings, cap_start=True, cap_end=True, mat_index=1)

    # B) 8 Chunky Soft-Beveled Warm Sandstone Sanctuary Curb Blocks arranged around the ring!
    #    Block i=5 (back-left, ang=3*pi/4) carries the brass collar + incubator lantern crook cleanly centered!
    n_blocks = 8
    for i in range(n_blocks):
        ang = -math.pi * 0.5 + i * (2.0 * math.pi / n_blocks)
        r_blk = 1.58
        bx = math.cos(ang) * r_blk
        by = math.sin(ang) * r_blk
        bh = 0.48 if (i % 2 == 0) else 0.52
        z_bot = 0.18
        z_top = z_bot + bh
        midx = 0 if (i % 2 == 0) else 1
        add_beveled_box(
            bm,
            (bx, by, z_bot + bh * 0.5),
            (0.64, 1.16, bh),
            rot_euler=(0.0, 0.0, ang),
            bevel_width=0.068,
            bevel_segs=1,
            mat_index=midx,
        )
        # Signature Cozy Neo-Stud knob atop every block EXCEPT i=5 where the lantern brass socket sits!
        if i != 5:
            add_neo_stud(bm, (bx, by, z_top), radius=0.185, height=0.090, segs=10, mat_index=0)

    # C) Chunky Honey-Timber Inner Cradle Ring nestled cleanly inside the stones (matches Stud_Farm_Plot wood!)
    #    Sits Z = 0.22 .. 0.72 -> ZERO coplanar faces with stones or plinth!
    wood_prof = [
        (1.36, 0.22),
        (1.40, 0.30),
        (1.38, 0.66),
        (1.32, 0.73),
        (1.18, 0.73),
        (1.12, 0.64),
        (1.12, 0.28),
    ]
    w_rings = [[Vector((math.cos(2 * math.pi * s / segs) * r, math.sin(2 * math.pi * s / segs) * r, z)) for s in range(segs)] for (r, z) in wood_prof]
    add_loft(bm, w_rings, cap_start=True, cap_end=True, mat_index=2)

    # D) Warm Brushed-Brass Decorative Hoop Band hugging the lower pedestal waist (Z = 0.14)!
    band_pts = [Vector((math.cos(2 * math.pi * s / 20) * 1.93, math.sin(2 * math.pi * s / 20) * 1.93, 0.135)) for s in range(20)]
    add_watertight_tube(bm, band_pts, [0.036] * len(band_pts), segs=6, close_loop=True, mat_index=3)

    obj_ped = make_obj_from_bm("Nest_StonePedestal", bm, col, smooth=True)
    wn = obj_ped.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
    wn.weight = 80
    set_active(obj_ped)
    bpy.ops.object.modifier_apply(modifier=wn.name)

    obj_ped.data.materials.append(make_stylized_stone_mat("Mat_StoneLight", "#F4E8CC", "#DECBA6", "#B19874", "#927C5E", ao_dist=0.35))
    obj_ped.data.materials.append(make_stylized_stone_mat("Mat_StoneMid",   "#E9DAC0", "#CEB995", "#A0896A", "#846F55", ao_dist=0.38))
    obj_ped.data.materials.append(make_stylized_stone_mat("Mat_NestTimber", "#E8AF67", "#C98544", "#8F562C", "#754220", ao_dist=0.30))
    obj_ped.data.materials.append(make_stylized_stone_mat("Mat_PedBrass",   "#F4C65E", "#E2A147", "#A36B24", "#8B581F", ao_dist=0.22))

    bake_procedural_to_png(obj_ped, "Nest_StonePedestal_Albedo", res=1024, samples=16, roughness=0.58, supersample=2)
    return obj_ped


# ---------------------------------------------------------------------------
# 2. Plush Sculpted Braided Straw & Cozy Twig Nest Bowl (Matches T-Rex Straw Hat!)
# ---------------------------------------------------------------------------

def build_woven_nest_bowl(col):
    bm = bmesh.new()
    # mat_index: 0 = Braided Golden Straw Cushion (T-Rex hat palette!), 1 = Cozy Warm Honey-Bark Twigs

    # A) Plump sculpted concave straw cushion filling the pedestal snugly (Z = 0.36 .. 1.04)
    segs = 22
    bowl_prof = [
        (0.18, 0.36),
        (1.08, 0.38),
        (1.24, 0.56),
        (1.36, 0.80),
        (1.33, 0.96),
        (1.18, 1.04),  # Thick plush cozy rim!
        (1.00, 0.99),
        (0.84, 0.84),
        (0.68, 0.68),  # Soft deep cradle pocket for the Dino egg!
        (0.42, 0.60),
        (0.14, 0.58),
    ]
    b_rings = []
    for (r, z) in bowl_prof:
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            # Gentle hand-woven organic rim undulation!
            rim_w = max(0.0, (z - 0.72) / 0.34)
            dz = (0.032 * math.sin(a * 3.0 + 0.4) + 0.018 * math.cos(a * 5.0 - 0.6)) * rim_w
            dr = (0.035 * math.cos(a * 4.0 + 0.2)) * rim_w
            ring.append(Vector((math.cos(a) * (r + dr), math.sin(a) * (r + dr), z + dz)))
        b_rings.append(ring)
    add_loft(bm, b_rings, cap_start=True, cap_end=True, mat_index=0)

    # B) Chunky Stylized Woven Straw & Cozy Twigs wrapping smoothly around the nest rim!
    #    12 sweeping overlapping storybook straw-twigs (chunky & super readable, NOT noisy thin sticks!)
    n_twigs = 12
    for i in range(n_twigs):
        a0 = i * (2.0 * math.pi / n_twigs)
        span = math.radians(74.0) if (i % 2 == 0) else math.radians(62.0)
        z_base = 0.86 + (0.11 if (i % 2 == 0) else 0.03)
        r_mid = 1.24 if (i % 2 == 0) else 1.32
        pts = []
        rads = []
        steps = 6
        for k in range(steps):
            u = k / float(steps - 1)
            ang = a0 + u * span
            # Slight playful crisscross weave wave over/under neighbors!
            r_cur = r_mid + 0.055 * math.sin(u * math.pi) + (0.04 if k == steps - 1 else 0.0)
            z_cur = z_base + 0.085 * math.sin(u * math.pi + (0.3 if i % 2 == 0 else -0.4)) + 0.025 * (u - 0.5)
            pts.append(Vector((math.cos(ang) * r_cur, math.sin(ang) * r_cur, z_cur)))
            rad = 0.048 + 0.026 * math.sin(u * math.pi)
            rads.append((rad, rad * 0.78))
        # Alternate bright golden braided straw coils & warm honey-cinnamon twigs!
        midx = 0 if (i % 3 != 0) else 1
        add_watertight_tube(bm, pts, rads, segs=6, domed_ends=True, mat_index=midx)

    # C) Extra cozy braided inner straw ring tucking snugly around the egg belly!
    in_pts = []
    for s in range(18):
        a = 2.0 * math.pi * s / 18
        in_pts.append(Vector((math.cos(a) * 0.94, math.sin(a) * 0.94, 0.94 + 0.028 * math.sin(a * 4.0))))
    add_watertight_tube(bm, in_pts, [0.072] * len(in_pts), segs=7, close_loop=True, mat_index=0)

    obj_nest = make_obj_from_bm("Nest_WovenBowl", bm, col, smooth=True)

    # Material 0: Exact Baby T-Rex Gardener Hat Woven Golden Straw Shader!
    mat_straw = bpy.data.materials.new("Mat_NestStraw_Proc")
    nt = mat_straw.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes.get("Principled BSDF")
    tc = nodes.new("ShaderNodeTexCoord")

    w1 = nodes.new("ShaderNodeTexWave")
    w1.wave_type = 'RINGS'
    w1.rings_direction = 'Z'
    w1.inputs["Scale"].default_value = 14.0
    w1.inputs["Distortion"].default_value = 2.4
    links.new(tc.outputs["Object"], w1.inputs["Vector"])

    mix_st = nodes.new("ShaderNodeMix")
    mix_st.data_type = 'RGBA'
    mix_st.inputs["A"].default_value = hex_rgba("#F3D380")  # Sunlit golden straw (matches T-Rex hat!)
    mix_st.inputs["B"].default_value = hex_rgba("#CE9F4E")  # Warm braided honey shadow
    links.new(w1.outputs["Fac"], mix_st.inputs["Factor"])

    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = 0.36
    ao_r = nodes.new("ShaderNodeValToRGB")
    ao_r.color_ramp.elements[0].position = 0.10
    ao_r.color_ramp.elements[0].color = hex_rgba("#8A5B2A")
    ao_r.color_ramp.elements[1].position = 0.85
    ao_r.color_ramp.elements[1].color = (1, 1, 1, 1)
    links.new(ao.outputs["AO"], ao_r.inputs["Fac"])

    mix_ao = nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.44
    links.new(mix_st.outputs["Result"], mix_ao.inputs["A"])
    links.new(ao_r.outputs["Color"], mix_ao.inputs["B"])
    links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])

    # Material 1: Cozy Cinnamon-Bark Twigs (warm contrast against golden straw!)
    mat_twig = make_stylized_stone_mat("Mat_NestTwigs", "#D49553", "#B27038", "#7A4723", "#64371B", ao_dist=0.30)

    obj_nest.data.materials.append(mat_straw)
    obj_nest.data.materials.append(mat_twig)
    bake_procedural_to_png(obj_nest, "Nest_WovenBowl_Albedo", res=1024, samples=16, roughness=0.68, supersample=2)
    return obj_nest


# ---------------------------------------------------------------------------
# 3. SEPARATE Hero Prehistoric Spotted Dino Egg (Luau Wobble & Hatch Ready!)
# ---------------------------------------------------------------------------

def build_prehistoric_egg(col):
    """
    Plump, charming storybook Dino egg nestled snugly inside the straw nest!
    Separate MeshPart with local origin near nest cradle center so Roblox scripts can
    wobble, pulse, or swap eggs effortlessly!
    """
    bm = bmesh.new()
    u_segs = 26
    v_rings = 20
    # Plump storybook egg formula: height = 1.84 studs, max width ~1.40 studs (iconic Yoshi/Prehistoric silhouette!)
    egg_h = 1.84
    max_r = 0.72

    rings = []
    for iv in range(1, v_rings):
        t = iv / float(v_rings)  # 0 = bottom pole -> 1 = top pole
        theta = t * math.pi      # 0 -> pi
        # Asymmetric cozy egg profile: plump rounded lower belly, soft cuddly taper toward top!
        z = (0.5 - 0.5 * math.cos(theta)) * egg_h
        base_r = math.sin(theta) * max_r
        # Slight widening below equator (t ~ 0.35), gentle playful taper near crown (t ~ 0.80)
        asymm = 1.0 + 0.16 * math.cos(theta) - 0.04 * math.cos(2.0 * theta)
        r = base_r * asymm
        ring = [Vector((math.cos(2 * math.pi * s / u_segs) * r, math.sin(2 * math.pi * s / u_segs) * r, z)) for s in range(u_segs)]
        rings.append(ring)

    # Cap poles smoothly at exact bottom (0,0,0) and top (0,0,egg_h)
    vrings = [[bm.verts.new(p) for p in ring] for ring in rings]
    for i in range(len(vrings) - 1):
        r0, r1 = vrings[i], vrings[i + 1]
        for s in range(u_segs):
            sn = (s + 1) % u_segs
            bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
    v_bot = bm.verts.new(Vector((0.0, 0.0, 0.0)))
    v_top = bm.verts.new(Vector((0.0, 0.0, egg_h)))
    for s in range(u_segs):
        sn = (s + 1) % u_segs
        bm.faces.new((vrings[0][sn], vrings[0][s], v_bot))
        bm.faces.new((vrings[-1][s], vrings[-1][sn], v_top))

    # Build in local space, then position the object nicely nestled & slightly tilted inside the straw nest!
    obj_egg = make_obj_from_bm("Nest_PrehistoricEgg", bm, col, smooth=True)
    obj_egg.location = Vector((0.03, 0.02, 0.66))
    obj_egg.rotation_euler = Euler((math.radians(-5.5), math.radians(7.0), math.radians(-12.0)), 'XYZ')

    # CRISP Hand-Painted Prehistoric Egg Shader (Matching Baby T-Rex v6's RAZOR-CRISP Spot Style!)
    mat_egg = bpy.data.materials.new("Mat_PrehistoricEgg_Proc")
    nt = mat_egg.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.34
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.32

    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(tc.outputs["Object"], sep.inputs["Vector"])

    def ellip_mask(center, radii, softness=0.025):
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
        return mr.outputs["Result"]

    # 1) Warm sunlit butter-cream eggshell vertical gradient (matches T-Rex belly cream!)
    mz = nodes.new("ShaderNodeMapRange")
    mz.clamp = True
    mz.inputs["From Min"].default_value = 0.05
    mz.inputs["From Max"].default_value = egg_h
    links.new(sep.outputs["Z"], mz.inputs["Value"])

    r_shell = nodes.new("ShaderNodeValToRGB")
    r_shell.color_ramp.elements[0].position = 0.05
    r_shell.color_ramp.elements[0].color = hex_rgba("#E4CF9D")  # Warm toasted vanilla base
    r_shell.color_ramp.elements[1].position = 0.90
    r_shell.color_ramp.elements[1].color = hex_rgba("#FFF9E6")  # Luminous butter-ivory crown
    em = r_shell.color_ramp.elements.new(0.45)
    em.color = hex_rgba("#FAF0D2")                             # Soft creamy eggshell midtone
    links.new(mz.outputs["Result"], r_shell.inputs["Fac"])

    # 2) Crisp Illustrated HERO Dino Spots (deliberately placed, Nintendo/Yoshi/T-Rex-style organic spots!)
    #    Each big spot has a thin crisp darker forest-green outline ring + bright spring-sage fill (just like T-Rex!)
    hero_spots = [
        # Front-facing hero spots (-Y)
        (( 0.24, -0.66, 1.04), (0.28, 0.28, 0.30)),  # Big cheerful front-right hero spot!
        ((-0.34, -0.58, 0.72), (0.24, 0.26, 0.25)),  # Mid front-left belly spot
        ((-0.14, -0.54, 1.46), (0.17, 0.20, 0.16)),  # Cute upper crown spot
        (( 0.44, -0.46, 0.56), (0.16, 0.18, 0.17)),  # Lower right small spot
        # Left & Right side spots
        ((-0.68,  0.04, 1.12), (0.26, 0.28, 0.28)),
        (( 0.68,  0.14, 0.98), (0.27, 0.29, 0.29)),
        ((-0.52,  0.34, 0.58), (0.18, 0.20, 0.18)),
        (( 0.48,  0.42, 1.40), (0.17, 0.18, 0.16)),
        # Rear spots (+Y)
        ((-0.16,  0.66, 0.96), (0.29, 0.28, 0.31)),
        (( 0.32,  0.58, 0.62), (0.21, 0.22, 0.21)),
        (( 0.04,  0.48, 1.48), (0.16, 0.18, 0.15)),
    ]

    cur_in = None
    cur_out = None
    for (ctr, rad) in hero_spots:
        m_in = ellip_mask(ctr, rad, softness=0.032)
        m_out = ellip_mask(ctr, (rad[0] * 1.11, rad[1] * 1.11, rad[2] * 1.11), softness=0.028)
        if cur_in is None:
            cur_in = m_in
            cur_out = m_out
        else:
            mx_i = nodes.new("ShaderNodeMath")
            mx_i.operation = 'MAXIMUM'
            links.new(cur_in, mx_i.inputs[0])
            links.new(m_in, mx_i.inputs[1])
            cur_in = mx_i.outputs["Value"]

            mx_o = nodes.new("ShaderNodeMath")
            mx_o.operation = 'MAXIMUM'
            links.new(cur_out, mx_o.inputs[0])
            links.new(m_out, mx_o.inputs[1])
            cur_out = mx_o.outputs["Value"]

    # Crisp dark-emerald rim band around every hero spot
    rim_band = nodes.new("ShaderNodeMath")
    rim_band.operation = 'SUBTRACT'
    rim_band.use_clamp = True
    links.new(cur_out, rim_band.inputs[0])
    links.new(cur_in, rim_band.inputs[1])

    mix_rim = nodes.new("ShaderNodeMix")
    mix_rim.data_type = 'RGBA'
    mix_rim.inputs["B"].default_value = hex_rgba("#388246")  # Crisp dark meadow-emerald spot outline!
    links.new(rim_band.outputs["Value"], mix_rim.inputs["Factor"])
    links.new(r_shell.outputs["Color"], mix_rim.inputs["A"])

    # Vibrant sunlit spring-sage spot fill (exact Baby T-Rex body green!)
    mix_spots = nodes.new("ShaderNodeMix")
    mix_spots.data_type = 'RGBA'
    mix_spots.inputs["B"].default_value = hex_rgba("#62C664")
    links.new(cur_in, mix_spots.inputs["Factor"])
    links.new(mix_rim.outputs["Result"], mix_spots.inputs["A"])

    # 3) Cute tiny secondary golden-amber prehistoric speckles GUARANTEED mathematically clear of green spots!
    amber_dots = [
        ((-0.08, -0.70, 1.06), (0.068, 0.078, 0.068)),  # Clean open cream pocket between front-left & front-right green spots!
        (( 0.24, -0.46, 1.54), (0.070, 0.080, 0.070)),  # Clean upper-right cream crown
        ((-0.44, -0.44, 1.24), (0.068, 0.078, 0.068)),  # Clean upper-left cheek
        (( 0.05, -0.68, 0.56), (0.068, 0.078, 0.068)),  # Clean lower-front belly gap
        ((-0.62, -0.24, 0.72), (0.068, 0.078, 0.068)),  # Clean left side gap
        (( 0.62, -0.20, 1.32), (0.072, 0.080, 0.072)),  # Clean right upper gap
        (( 0.28,  0.60, 1.18), (0.074, 0.082, 0.074)),  # Clean rear-right gap
        ((-0.42,  0.52, 1.28), (0.070, 0.078, 0.070)),  # Clean rear-left gap
    ]
    # Mathematical separation guard: skip any amber dot closer than r_green*1.16 + r_amber + 0.04!
    safe_amber = []
    for (ac, ar) in amber_dots:
        av = Vector(ac)
        ok = True
        for (gc, gr) in hero_spots:
            if (av - Vector(gc)).length < (max(gr) * 1.16 + max(ar) + 0.04):
                ok = False
                break
        if ok:
            safe_amber.append((ac, ar))

    cur_amb = None
    for (ctr, rad) in safe_amber:
        ma = ellip_mask(ctr, rad, softness=0.04)
        if cur_amb is None:
            cur_amb = ma
        else:
            mxa = nodes.new("ShaderNodeMath")
            mxa.operation = 'MAXIMUM'
            links.new(cur_amb, mxa.inputs[0])
            links.new(ma, mxa.inputs[1])
            cur_amb = mxa.outputs["Value"]

    mix_amb = nodes.new("ShaderNodeMix")
    mix_amb.data_type = 'RGBA'
    mix_amb.inputs["B"].default_value = hex_rgba("#F3BB4D")  # Exact Baby T-Rex golden-amber dorsal plate gold!
    if cur_amb is not None:
        links.new(cur_amb, mix_amb.inputs["Factor"])
    else:
        mix_amb.inputs["Factor"].default_value = 0.0
    links.new(mix_spots.outputs["Result"], mix_amb.inputs["A"])

    # 4) Subtle warm nest-cradle AO at bottom of egg
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = 0.25
    ao_r = nodes.new("ShaderNodeValToRGB")
    ao_r.color_ramp.elements[0].position = 0.14
    ao_r.color_ramp.elements[0].color = hex_rgba("#B59E76")
    ao_r.color_ramp.elements[1].position = 0.86
    ao_r.color_ramp.elements[1].color = (1, 1, 1, 1)
    links.new(ao.outputs["AO"], ao_r.inputs["Fac"])

    mix_ao = nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.30
    links.new(mix_amb.outputs["Result"], mix_ao.inputs["A"])
    links.new(ao_r.outputs["Color"], mix_ao.inputs["B"])

    links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    obj_egg.data.materials.append(mat_egg)

    # Bake 2048->1024 supersampled PNG with velvety satin porcelain finish matching Baby T-Rex's soft clay skin!
    bake_procedural_to_png(obj_egg, "Nest_PrehistoricEgg_Albedo", res=1024, samples=16, roughness=0.45, coat=0.14, supersample=2)
    return obj_egg


# ---------------------------------------------------------------------------
# 4. Cozy Sanctuary Accents (Enamel Egg Plaque, Miniature Warming Lantern, Moss & Sprouts!)
# ---------------------------------------------------------------------------

def add_sprout_cluster(bm, origin, scale=1.0, yaw=0.0, lean=(0.0, 0.0), stem_mat=6, leaf_mat=7):
    rot = Euler((lean[0], lean[1], yaw), 'XYZ').to_matrix().to_4x4()
    xf = Matrix.Translation(origin) @ rot @ Matrix.Diagonal((scale, scale, scale, 1.0))

    stem_tip = Vector((0.0, 0.0, 0.24))
    s_pts = [xf @ p for p in eval_catmull_rom([Vector((0.0, 0.0, -0.03)), Vector((0.015, 0.0, 0.12)), stem_tip], 2)]
    s_rads = [scale * (0.026 - 0.007 * (i / float(len(s_pts) - 1))) for i in range(len(s_pts))]
    add_watertight_tube(bm, s_pts, s_rads, segs=6, domed_ends=True, mat_index=stem_mat)
    add_ellipsoid(bm, xf @ (stem_tip + Vector((0.0, 0.0, 0.008))), (0.030 * scale, 0.030 * scale, 0.032 * scale), u_segs=6, v_segs=4, mat_index=stem_mat)

    for sign, h_ang, droop in ((1.0, 0.055, 0.020), (-1.0, 0.068, 0.048)):
        ctrl = [
            stem_tip + Vector((-sign * 0.006, 0.0, -0.004)),
            stem_tip + Vector(( sign * 0.065, -0.012, h_ang)),
            stem_tip + Vector(( sign * 0.140, -0.020, h_ang + 0.016)),
            stem_tip + Vector(( sign * 0.205, -0.026, droop)),
        ]
        l_pts = [xf @ p for p in eval_catmull_rom(ctrl, 1)]
        n_l = len(l_pts)
        l_rads = []
        for i in range(n_l):
            u = i / float(n_l - 1)
            w = scale * (0.015 + 0.064 * math.sin((u ** 0.72) * math.pi))
            h = scale * (0.013 + 0.014 * math.sin(u * math.pi))
            l_rads.append((w, h))
        add_watertight_tube(bm, l_pts, l_rads, segs=6, domed_ends=True, mat_index=leaf_mat)


def build_cozy_accents(col):
    bm = bmesh.new()
    # mat_index:
    # 0 = Coral Enamel Frame (#DF6249)
    # 1 = Cream Enamel Center (#FAF1D6)
    # 2 = Warm Brushed Brass (#E2A147)
    # 3 = Glowing Honey-Amber Lantern Core & Gold Accent (#FFD15C)
    # 4 = Honey Wooden Lantern Post (#C68443)
    # 5 = Cozy Moss Cushion (#5EC261)
    # 6 = Sprout Stem (#48A63E)
    # 7 = Fresh Bright Leaf (#7CE065)
    # 8 = Warm Sandstone Pebble (#E2D6BE)

    # A) Matching Coral & Cream Enamel Hatchery Plaque mounted on the front sandstone block (-Y)!
    #    Mirrors Stud_Farm_Plot's plaque design 1:1 (coral bezel + cream center + teal underline + mini spotted egg + golden sun!)
    add_beveled_box(bm, (0.0, -1.92, 0.42), (0.90, 0.09, 0.39), bevel_width=0.024, bevel_segs=1, mat_index=0)
    add_beveled_box(bm, (0.0, -1.958, 0.42), (0.76, 0.055, 0.27), bevel_width=0.014, bevel_segs=1, mat_index=1)
    # Matching enamel teal accent bar along bottom of plaque (ties straight to Stud_Farm_Plot & T-Rex watering can!)
    add_beveled_box(bm, (0.0, -1.982, 0.335), (0.56, 0.026, 0.040), bevel_width=0.008, bevel_segs=1, mat_index=9)
    # Cute miniature sculpted spotted egg emblem right in center + golden sun dot!
    add_ellipsoid(bm, Vector((0.0, -1.986, 0.445)), (0.066, 0.024, 0.084), u_segs=8, v_segs=5, mat_index=5)
    add_ellipsoid(bm, Vector((0.020, -2.002, 0.462)), (0.024, 0.012, 0.024), u_segs=6, v_segs=4, mat_index=3)
    add_ellipsoid(bm, Vector((0.20, -1.986, 0.485)), (0.032, 0.018, 0.032), u_segs=6, v_segs=4, mat_index=3)
    for bx in (-0.30, 0.30):
        add_ellipsoid(bm, Vector((bx, -1.988, 0.42)), (0.024, 0.018, 0.024), u_segs=5, v_segs=3, mat_index=2)

    # B) Silky-Smooth Curved Wooden Incubator-Lantern Crook anchored SQUARELY on top center of Block i=5!
    #    Block i=5 (back-left) center = (-1.117, +1.117, z_top = 0.70)!
    b5_ang = -math.pi * 0.5 + 5.0 * (2.0 * math.pi / 8.0)  # 3*pi/4 = 135 deg
    b5x = math.cos(b5_ang) * 1.58  # -1.117
    b5y = math.sin(b5_ang) * 1.58  # +1.117
    # Direction outward from nest center along block i=5
    ux, uy = math.cos(b5_ang), math.sin(b5_ang)

    crook_ctrl = [
        Vector((b5x,            b5y,            0.62)),  # Anchored solidly inside center of Block i=5!
        Vector((b5x + ux*0.24,  b5y + uy*0.24,  1.28)),
        Vector((b5x + ux*0.28,  b5y + uy*0.28,  2.02)),
        Vector((b5x + ux*0.08,  b5y + uy*0.08,  2.48)),
        Vector((b5x - ux*0.22,  b5y - uy*0.22,  2.54)),  # Silky high arch!
        Vector((b5x - ux*0.36,  b5y - uy*0.36,  2.36)),  # Clean downward hook tip!
    ]
    c_pts = eval_catmull_rom(crook_ctrl, 5)
    c_rads = [0.095 - 0.042 * (i / float(len(c_pts) - 1)) for i in range(len(c_pts))]
    add_watertight_tube(bm, c_pts, c_rads, segs=9, domed_ends=True, mat_index=4)

    # Chunky stepped brushed-brass socket collar centered cleanly atop Block i=5 (Z = 0.68 .. 0.78)!
    add_ellipsoid(bm, Vector((b5x, b5y, 0.72)), (0.20, 0.20, 0.085), u_segs=10, v_segs=6, mat_index=2)

    # Cute suspended Cozy Brass & Glowing Honey-Amber Warming Lantern hanging cleanly from hook tip!
    lx, ly = b5x - ux * 0.36, b5y - uy * 0.36
    # Brass suspension ring + chain link
    add_watertight_tube(bm, [Vector((lx, ly, 2.36)), Vector((lx, ly, 2.20))], [0.022, 0.022], segs=6, domed_ends=True, mat_index=2)
    l_segs = 10
    roof_prof = [
        (0.26, 2.02),
        (0.28, 2.06),
        (0.19, 2.15),
        (0.08, 2.21),
        (0.04, 2.24),
    ]
    r_rings = [[Vector((lx + math.cos(2 * math.pi * s / l_segs) * r, ly + math.sin(2 * math.pi * s / l_segs) * r, z)) for s in range(l_segs)] for (r, z) in roof_prof]
    add_loft(bm, r_rings, cap_start=True, cap_end=True, mat_index=2)

    # Warm glowing honey-amber glass core (Z = 1.66 .. 2.03)
    core_prof = [
        (0.16, 1.66),
        (0.21, 1.84),
        (0.18, 2.03),
    ]
    g_rings = [[Vector((lx + math.cos(2 * math.pi * s / l_segs) * r, ly + math.sin(2 * math.pi * s / l_segs) * r, z)) for s in range(l_segs)] for (r, z) in core_prof]
    add_loft(bm, g_rings, cap_start=True, cap_end=True, mat_index=3)

    # Chunky brass bottom saucer + 4 vertical lantern cage bars
    bot_prof = [
        (0.05, 1.56),
        (0.19, 1.61),
        (0.24, 1.67),
        (0.17, 1.68),
    ]
    b_rings = [[Vector((lx + math.cos(2 * math.pi * s / l_segs) * r, ly + math.sin(2 * math.pi * s / l_segs) * r, z)) for s in range(l_segs)] for (r, z) in bot_prof]
    add_loft(bm, b_rings, cap_start=True, cap_end=True, mat_index=2)
    for bi in range(4):
        ba = bi * (math.pi * 0.5) + math.pi * 0.25
        p_top = Vector((lx + math.cos(ba) * 0.215, ly + math.sin(ba) * 0.215, 2.03))
        p_bot = Vector((lx + math.cos(ba) * 0.190, ly + math.sin(ba) * 0.190, 1.66))
        add_watertight_tube(bm, [p_bot, p_top], [0.018, 0.018], segs=5, domed_ends=True, mat_index=2)

    # C) Plump Moss Cushions, Warm Pebbles & Lush Twin-Leaf Sprouts grounded at outer base (Z >= 0.0000!)
    moss = [
        (Vector((-1.86, -0.96, 0.10)), (0.28, 0.26, 0.14), 0.3),
        (Vector((-1.62, -1.24, 0.08)), (0.20, 0.18, 0.11), -0.2),
        (Vector(( 1.82,  0.86, 0.10)), (0.28, 0.24, 0.14), 0.5),
        (Vector(( 1.66, -1.16, 0.09)), (0.22, 0.20, 0.12), -0.4),
    ]
    for (pos, rad, yaw) in moss:
        add_ellipsoid(bm, pos, rad, rot_euler=(0.0, 0.0, yaw), u_segs=8, v_segs=5, mat_index=5, clamp_z_min=0.0)

    pebbles = [
        (Vector(( 1.88, -0.78, 0.10)), (0.20, 0.24, 0.13), (0.05, 0.08, 0.3), 8),
        (Vector(( 1.94, -0.46, 0.07)), (0.14, 0.15, 0.09), (-0.04, 0.06, -0.2), 8),
        (Vector((-1.26,  1.66, 0.11)), (0.22, 0.18, 0.13), (0.04, -0.05, 0.5), 8),
        (Vector(( 0.88,  1.86, 0.10)), (0.20, 0.17, 0.12), (-0.06, 0.04, -0.4), 8),
    ]
    for (pos, rad, rot, midx) in pebbles:
        add_ellipsoid(bm, pos, rad, rot_euler=rot, u_segs=8, v_segs=5, mat_index=midx, clamp_z_min=0.0)

    # Two cheerful twin-leaf sprouts growing freely outward from outer moss cushions (ZERO clipping!)
    add_sprout_cluster(bm, Vector((-2.00, -1.04, 0.14)), scale=1.08, yaw=-0.40, lean=(-0.18, -0.18), stem_mat=6, leaf_mat=7)
    add_sprout_cluster(bm, Vector(( 1.96,  0.94, 0.14)), scale=1.05, yaw= 2.65, lean=( 0.18,  0.18), stem_mat=6, leaf_mat=7)
    # One tiny playful sprout peeking from the warm golden nest edge on right side!
    add_sprout_cluster(bm, Vector(( 1.24, -0.46, 0.96)), scale=0.88, yaw=-0.35, lean=( 0.14,  0.18), stem_mat=6, leaf_mat=7)

    obj_acc = make_obj_from_bm("Nest_CozyAccents", bm, col, smooth=True)

    def accent_mat(name, col_hex, ao_hex, rough=0.50, met=0.0, coat=0.0, emit=0.0):
        m = bpy.data.materials.new(name)
        nt = m.node_tree
        ns, ls = nt.nodes, nt.links
        bsdf = ns.get("Principled BSDF")
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = met
        if "Coat Weight" in bsdf.inputs and coat > 0.0:
            bsdf.inputs["Coat Weight"].default_value = coat
        if "Emission Color" in bsdf.inputs and emit > 0.0:
            bsdf.inputs["Emission Color"].default_value = hex_rgba(col_hex)
            bsdf.inputs["Emission Strength"].default_value = emit
        ao = ns.new("ShaderNodeAmbientOcclusion")
        ao.samples = 12
        ao.inputs["Distance"].default_value = 0.24
        ar = ns.new("ShaderNodeValToRGB")
        ar.color_ramp.elements[0].position = 0.14
        ar.color_ramp.elements[0].color = hex_rgba(ao_hex)
        ar.color_ramp.elements[1].position = 0.86
        ar.color_ramp.elements[1].color = (1, 1, 1, 1)
        ls.new(ao.outputs["AO"], ar.inputs["Fac"])
        mx = ns.new("ShaderNodeMix")
        mx.data_type = 'RGBA'
        mx.blend_type = 'MULTIPLY'
        mx.inputs["Factor"].default_value = 0.34 if emit == 0.0 else 0.12
        mx.inputs["A"].default_value = hex_rgba(col_hex)
        ls.new(ar.outputs["Color"], mx.inputs["B"])
        ls.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
        return m

    obj_acc.data.materials.append(accent_mat("Mat_NestPlaqueCoral", "#DF6249", "#8E3524", rough=0.46, coat=0.20))
    obj_acc.data.materials.append(accent_mat("Mat_NestPlaqueCream", "#FAF1D6", "#C4B48E", rough=0.28, coat=0.38))
    obj_acc.data.materials.append(accent_mat("Mat_LanternBrass",    "#E2A147", "#8B581F", rough=0.28, met=0.55, coat=0.35))
    obj_acc.data.materials.append(accent_mat("Mat_AmberLantern",    "#FFE37E", "#F0AA2E", rough=0.18, coat=0.65, emit=0.0))
    obj_acc.data.materials.append(accent_mat("Mat_CrookWood",       "#C68443", "#7A4723", rough=0.56))
    obj_acc.data.materials.append(accent_mat("Mat_NestMoss",        "#5EC261", "#306D38", rough=0.56))
    obj_acc.data.materials.append(accent_mat("Mat_NestStem",        "#48A63E", "#265E24", rough=0.44))
    obj_acc.data.materials.append(accent_mat("Mat_NestLeaf",        "#7CE065", "#3C8738", rough=0.38))
    obj_acc.data.materials.append(accent_mat("Mat_NestPebble",      "#E2D6BE", "#998A72", rough=0.62))
    obj_acc.data.materials.append(accent_mat("Mat_NestPlaqueTeal",  "#48B5C7", "#246B78", rough=0.24, coat=0.50))

    bake_procedural_to_png(obj_acc, "Nest_CozyAccents_Albedo", res=1024, samples=14, roughness=0.45, coat=0.20, supersample=2)
    return obj_acc


# ---------------------------------------------------------------------------
# Audit, Export, 4-Angle QC Sheet & Side-by-Side T-Rex Style Match!
# ---------------------------------------------------------------------------

def run_roblox_audit(parts, tag="v1"):
    bpy.context.view_layer.update()
    print("\n" + "=" * 72)
    print(f"ROBLOX 3D QUALITY AUDIT — Asset #03: Prehistoric_Egg_Nest ({tag})")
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
    print(f"  TOTAL TRIANGLES   : {total_tris} (Hero Prop Target <= 8,000 | Roblox Max: 20,000)")
    print(f"  TOTAL VERTICES    : {total_verts}")
    print(f"  NON-MANIFOLD EDGES: {total_non_man} (Target: 0)")
    print(f"  ZERO-AREA FACES   : {total_zero} (Target: 0)")
    print(f"  BBOX (Studs WxDxH): {dims.x:.3f} x {dims.y:.3f} x {dims.z:.3f} studs")
    print(f"  MIN Z (Ground)    : {min_co.z:.4f} studs (Target: 0.0000)")
    print("=" * 72 + "\n")


def export_all(root, parts):
    bpy.ops.file.pack_all()
    blend_path = os.path.join(OUT_DIR, "Prehistoric_Egg_Nest.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[EXPORT] Saved .blend: {blend_path}")

    bpy.ops.object.select_all(action='DESELECT')
    root.select_set(True)
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = root

    glb_path = os.path.join(OUT_DIR, "Prehistoric_Egg_Nest.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format='GLB',
        use_selection=True,
        export_apply=True,
        export_yup=True,
    )
    print(f"[EXPORT] Saved .glb: {glb_path}")

    fbx_path = os.path.join(OUT_DIR, "Prehistoric_Egg_Nest.fbx")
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
    bmesh.ops.create_grid(bm_floor, x_segments=1, y_segments=1, size=24.0)
    bmesh.ops.translate(bm_floor, verts=bm_floor.verts, vec=Vector((0, 0, -0.002)))
    mat_floor = bpy.data.materials.new("QC_StudioFloor")
    nt = mat_floor.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.88
    tc = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 24.0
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

    c = (0.0, 0.0, 1.25)
    add_light("KeyLight",  (-4.8, -5.4, 6.2), c, 460, 4.6, "#FFF8EA")
    add_light("FillLight", ( 5.2, -3.4, 3.8), c, 210, 5.4, "#E3F2FF")
    add_light("RimLight",  ( 2.6,  5.8, 5.0), c, 320, 3.2, "#FFECD0")

    # Warm tiny point light inside the amber incubator lantern (centered at Block i=5 hook tip!)
    lpt = bpy.data.lights.new("LanternGlow", type='POINT')
    lpt.energy = 18.0
    lpt.shadow_soft_size = 0.22
    lpt.color = hex_rgba("#FFCC55")[:3]
    lpo = bpy.data.objects.new("LanternGlow", lpt)
    b5_ang = -math.pi * 0.5 + 5.0 * (2.0 * math.pi / 8.0)
    lpo.location = Vector((math.cos(b5_ang) * (1.58 - 0.36), math.sin(b5_ang) * (1.58 - 0.36), 1.84))
    link_only(lpo, studio_col)

    cam_d = bpy.data.cameras.new("QC_Cam")
    cam_obj = bpy.data.objects.new("QC_Cam", cam_d)
    link_only(cam_obj, studio_col)
    scene.camera = cam_obj

    views = [
        (f"01_hero_front34_{tag}.png",  Vector((-4.4, -5.6, 3.15)), Vector((-0.12, 0.05, 1.20)), 48),
        (f"02_back34_{tag}.png",        Vector(( 4.5,  5.5, 3.25)), Vector((-0.10, 0.05, 1.20)), 48),
        (f"03_top_nestcheck_{tag}.png", Vector(( 0.0, -2.2, 6.90)), Vector((-0.08, 0.05, 1.00)), 50),
        (f"04_closeup_egg_{tag}.png",   Vector(( 2.4, -4.1, 2.05)), Vector(( 0.00, -0.35, 1.15)), 50),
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

    # Side-by-Side Style Match directly next to Baby_TRex_Gardener v6!
    if os.path.exists(TREX_BLEND):
        with bpy.data.libraries.load(TREX_BLEND, link=False) as (data_from, data_to):
            if "Baby_TRex_Gardener" in data_from.collections:
                data_to.collections = ["Baby_TRex_Gardener"]
        for c_app in data_to.collections:
            if c_app:
                scene.collection.children.link(c_app)
                for obj in c_app.objects:
                    if obj.parent is None:
                        obj.location = Vector((2.95, -0.85, 0.0))
                        obj.rotation_euler = Euler((0.0, 0.0, math.radians(-52.0)), 'XYZ')
        cam_obj.data.lens = 48
        cam_obj.location = Vector((-3.6, -7.2, 3.25))
        cam_obj.rotation_euler = (Vector((0.95, -0.25, 1.25)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
        sbs_path = os.path.join(QC_DIR, f"05_style_match_trex_{tag}.png")
        scene.render.filepath = sbs_path
        bpy.ops.render.render(write_still=True)
        print(f"[STYLE MATCH] Saved side-by-side render with Baby T-Rex v6: {sbs_path}")


def main():
    clear_scene()
    col = get_or_create_collection("Prehistoric_Egg_Nest")
    root = bpy.data.objects.new("Prehistoric_Egg_Nest", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.6
    link_only(root, col)

    obj_ped = build_stone_pedestal(col)
    obj_nest = build_woven_nest_bowl(col)
    obj_egg = build_prehistoric_egg(col)
    obj_acc = build_cozy_accents(col)

    parts = [obj_ped, obj_nest, obj_egg, obj_acc]
    for p in parts:
        p.parent = root
        p.matrix_parent_inverse = root.matrix_world.inverted()

    run_roblox_audit(parts, tag="v2")
    export_all(root, parts)
    setup_qc_studio_and_render(tag="v2")
    print("[DONE] Asset #03 Prehistoric_Egg_Nest v2 COMPLETE!")


if __name__ == "__main__":
    main()
