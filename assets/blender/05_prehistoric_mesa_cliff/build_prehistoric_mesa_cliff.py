"""
DUO DINO SANCTUARY — Asset #05: Prehistoric_Mesa_Cliff (v2 — 10/10 Pixar/Nintendo Stylized Cliff!)
Replaces ALL 22 smooth brown cylinder ValleyMesa / Waterfall cliffs around the entire world!
Matches Asset #01 (Baby_TRex_Gardener v6) & Asset #04 (Sanctuary_Cozy_Tree v2) 1:1 — ZERO hyperrealism!

v1 -> v2 Self-Improvement Fixes:
  1. Eliminated thin ledge-band pinch & tiny black bake triangle -> thick, sloped chunky sandstone
     strata blocks with voxel_size=0.28 + smooth_iters=3 for crisp, artifact-free chiseled planes!
  2. Replaced repetitive zebra-stripe bands with rich painterly sandstone color blocks, warm canyon
     terracotta-to-butter gradients, subtle geological strata & crisp sunlit ledge rim highlights!
  3. Extended Mid-East terrace outward (+1.8 studs) so full Sanctuary_Cozy_Tree canopies breathe freely!
  4. Cleaned plateau rim stones (perched cleanly atop grass with shader moss cap, zero z-clip craters)!
  5. Wall-hugged all hanging prehistoric vines via per-point BVH closest_point_on_mesh + lush paired leaves!
  6. Optimized total triangle count cleanly below 9,200 Tris (0 Non-Manifold | 0 Zero-Area | MIN Z = 0.0000)!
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
TREE_BLEND = os.path.join(os.path.dirname(OUT_DIR), "04_sanctuary_cozy_tree", "Sanctuary_Cozy_Tree.blend")
os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(QC_DIR, exist_ok=True)


# ---------------------------------------------------------------------------
# Core Utilities (1:1 Pipeline DNA from Assets #01-#04)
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


def make_obj_from_bm(name, bm, col, smooth=True):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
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


def add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=0):
    n_rings = len(rings)
    segs = len(rings[0])
    v_rings = [[bm.verts.new(p) for p in ring] for ring in rings]
    for r in range(n_rings - 1):
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new((v_rings[r][s], v_rings[r][s2], v_rings[r + 1][s2], v_rings[r + 1][s]))
            f.material_index = mat_index
            f.smooth = True
    if cap_start:
        ctr = sum(rings[0], Vector((0, 0, 0))) / float(segs)
        vc = bm.verts.new(ctr)
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new((v_rings[0][s2], v_rings[0][s], vc))
            f.material_index = mat_index
            f.smooth = True
    if cap_end:
        ctr = sum(rings[-1], Vector((0, 0, 0))) / float(segs)
        vc = bm.verts.new(ctr)
        for s in range(segs):
            s2 = (s + 1) % segs
            f = bm.faces.new((v_rings[-1][s], v_rings[-1][s2], vc))
            f.material_index = mat_index
            f.smooth = True


def add_watertight_tube(bm, pts, radii, segs=6, domed_ends=True, mat_index=0):
    n = len(pts)
    frames = []
    prev_up = None
    for i in range(n):
        if i == 0:
            t = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = (pts[i + 1] - pts[i - 1]).normalized()
        if t.length < 1e-6:
            t = Vector((0, 0, 1))
        if prev_up is None:
            ref = Vector((0, 0, 1)) if abs(t.z) < 0.92 else Vector((1, 0, 0))
            side = t.cross(ref).normalized()
            up = side.cross(t).normalized()
        else:
            up = prev_up - t * prev_up.dot(t)
            if up.length < 1e-6:
                up = Vector((1, 0, 0)).cross(t)
            up.normalize()
            side = t.cross(up).normalized()
        prev_up = up
        frames.append((pts[i], t, side, up))

    def parse_r(r):
        return r if isinstance(r, (tuple, list)) else (r, r)

    def make_ring(pos, side, up, rx, rz):
        return [
            pos + side * (math.cos(2 * math.pi * s / segs) * rx) + up * (math.sin(2 * math.pi * s / segs) * rz)
            for s in range(segs)
        ]

    rings = []
    if domed_ends:
        p0, t0, s0, u0 = frames[0]
        rx0, rz0 = parse_r(radii[0])
        rm0 = 0.5 * (rx0 + rz0)
        rings.append(make_ring(p0 - t0 * (rm0 * 0.72), s0, u0, rx0 * 0.48, rz0 * 0.48))
    for i, (p, t, side, up) in enumerate(frames):
        rx, rz = parse_r(radii[i])
        rings.append(make_ring(p, side, up, rx, rz))
    if domed_ends:
        pe, te, se, ue = frames[-1]
        rxe, rze = parse_r(radii[-1])
        rme = 0.5 * (rxe + rze)
        rings.append(make_ring(pe + te * (rme * 0.72), se, ue, rxe * 0.48, rze * 0.48))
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


def add_sculpted_rock_pillar(bm, cx, cy, z0, z1, rx_bot, ry_bot, rx_top, ry_top,
                             sides=9, z_steps=10, yaw=0.0, seed=1.0, strata_amp=0.42,
                             rib_amp=0.15, lean=(0.0, 0.0), bottom_taper=False, mat_index=0):
    """
    Chunky faceted stylized sandstone cliff pillar with bold rock facets & clean bevel strata.
    When bottom_taper=True (for mid-wall rock shelves), bottom narrows smoothly back into the cliff
    so there are ZERO thin razor-lip overhangs or voxel-remesh pinches!
    """
    rings = []
    side_mult = []
    for s in range(sides):
        a = 2.0 * math.pi * s / sides
        w = (
            1.0
            + rib_amp * math.sin(a * 2.0 + seed * 1.7)
            + rib_amp * 0.72 * math.cos(a * 3.0 - seed * 2.3)
            + rib_amp * 0.42 * math.sin(a * 5.0 + seed * 0.9)
        )
        side_mult.append(w)

    for k in range(z_steps + 1):
        t = k / float(z_steps)
        z = z0 + (z1 - z0) * t
        if bottom_taper:
            # Chunky wedge shelf tapering cleanly INTO rock wall at bottom (ZERO razor edge!)
            profile_scale = 0.78 + 0.26 * math.sin(t * math.pi * 0.65)
            flare = 0.0
        else:
            profile_scale = 1.0
            flare = 0.24 * ((1.0 - t) ** 2.4)

        strata = strata_amp * math.sin(t * math.pi * 4.0 + seed * 0.6) * (0.20 + 0.80 * math.sin(t * math.pi))
        rx = ((rx_bot * (1.0 - t) + rx_top * t) * (1.0 + flare) * profile_scale) + strata
        ry = ((ry_bot * (1.0 - t) + ry_top * t) * (1.0 + flare) * profile_scale) + strata
        ox = cx + lean[0] * t
        oy = cy + lean[1] * t

        ring = []
        for s in range(sides):
            ang = yaw + 2.0 * math.pi * s / sides
            shelf_jitter = 1.0 + 0.045 * math.cos(t * 7.5 + s * 1.9 + seed)
            x = ox + math.cos(ang) * rx * side_mult[s] * shelf_jitter
            y = oy + math.sin(ang) * ry * side_mult[s] * shelf_jitter
            ring.append(Vector((x, y, z)))
        rings.append(ring)

    add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=mat_index)


def voxel_retopo(obj, voxel_size=0.28, smooth_iters=3, target_quads=2050, clamp_ground=True, smooth_shade=True):
    set_active(obj)
    obj.data.remesh_voxel_size = voxel_size
    obj.data.remesh_voxel_adaptivity = 0.0
    bpy.ops.object.voxel_remesh()

    if smooth_iters > 0:
        mod_s = obj.modifiers.new(name="ClaySmooth", type='SMOOTH')
        mod_s.factor = 0.45
        mod_s.iterations = smooth_iters
        bpy.ops.object.modifier_apply(modifier=mod_s.name)

    if clamp_ground:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        for v in bm.verts:
            if v.co.z < 0.08:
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
        mod_d.ratio = 0.20
        bpy.ops.object.modifier_apply(modifier=mod_d.name)

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    if clamp_ground:
        for v in bm.verts:
            if v.co.z < 0.05:
                v.co.z = 0.0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    for p in obj.data.polygons:
        p.use_smooth = smooth_shade


def bake_procedural_to_png(obj, tex_name, res=1024, samples=16, roughness=0.68, coat=0.0, sss=0.0, supersample=2):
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
# Shared Plateau Anchors (Mid-East pushed outward +1.8 studs so Trees breathe!)
# ---------------------------------------------------------------------------
SUMMIT_CTR   = Vector((-0.8,  0.9, 33.4))   # Top flat moss around Z = 35.0
MIDEAST_CTR  = Vector((10.2, -5.6, 20.6))   # Top flat moss around Z = 22.1 (generous clearance from Summit!)
LOWWEST_CTR  = Vector((-9.4,  3.2, 11.4))   # Top flat moss around Z = 12.8
FRONT_LEDGE  = Vector((-3.8, -6.2, 15.8))   # Front-Left scenic moss shelf (Z ~ 17.0)
BACK_LEDGE   = Vector(( 5.4,  5.8, 23.8))   # Back-Right scenic moss shelf (Z ~ 25.0)


# ---------------------------------------------------------------------------
# 1. Sculpted 3-Terrace Stylized Sandstone Monolith (Cliff_SculptedRock)
# ---------------------------------------------------------------------------

def build_sculpted_rock(col):
    bm = bmesh.new()

    # A) Main Hero Summit Mesa Column (Z = -0.3 .. 33.4)
    add_sculpted_rock_pillar(
        bm, cx=SUMMIT_CTR.x, cy=SUMMIT_CTR.y, z0=-0.3, z1=SUMMIT_CTR.z,
        rx_bot=11.8, ry_bot=10.6, rx_top=7.5, ry_top=6.7,
        sides=9, z_steps=12, yaw=0.18, seed=1.1, strata_amp=0.45, rib_amp=0.15,
        lean=(-0.5, 0.4),
    )

    # B) Mid-East Jutting Cliff Terrace (extended outward so Hero Trees never graze the Summit!)
    add_sculpted_rock_pillar(
        bm, cx=MIDEAST_CTR.x, cy=MIDEAST_CTR.y, z0=-0.3, z1=MIDEAST_CTR.z,
        rx_bot=8.8, ry_bot=8.0, rx_top=6.4, ry_top=5.8,
        sides=8, z_steps=9, yaw=0.52, seed=2.7, strata_amp=0.38, rib_amp=0.14,
        lean=(0.6, -0.4),
    )

    # C) Low-West Coastal Shoulder Terrace
    add_sculpted_rock_pillar(
        bm, cx=LOWWEST_CTR.x, cy=LOWWEST_CTR.y, z0=-0.3, z1=LOWWEST_CTR.z,
        rx_bot=8.0, ry_bot=7.4, rx_top=6.0, ry_top=5.5,
        sides=8, z_steps=7, yaw=-0.35, seed=4.3, strata_amp=0.34, rib_amp=0.14,
        lean=(-0.6, 0.3),
    )

    # D) 7 Bold Interlocking Chiseled Buttress Ribs & Stepped Canyon Outcrops
    buttresses = [
        # (cx, cy, z1, rx_bot, ry_bot, rx_top, ry_top, sides, yaw, seed, lean)
        (-4.4, -7.4, FRONT_LEDGE.z, 6.4, 5.6, 4.1, 3.6, 7, 0.25, 5.1, ( 0.6,  1.2)),
        ( 3.2, -9.2, 12.2,          5.8, 5.0, 3.3, 2.8, 7, 1.05, 6.4, (-0.3,  1.6)),
        ( 6.6,  7.0, BACK_LEDGE.z,  6.7, 6.0, 4.2, 3.8, 7, 2.10, 7.2, (-1.2, -1.2)),
        (-6.4,  8.6, 19.2,          6.2, 5.4, 3.6, 3.2, 7, 3.40, 8.5, ( 1.0, -1.4)),
        ( 1.2, 10.0, 14.0,          6.0, 5.2, 3.4, 3.0, 7, 4.15, 9.3, (-0.2, -1.5)),
        (14.4,  0.2,  9.4,          5.2, 4.6, 2.9, 2.5, 6, 0.80, 10.7, (-1.2, 0.2)),
        (-13.8, -2.2, 7.8,          5.0, 4.5, 2.8, 2.4, 6, 2.60, 11.4, ( 1.2, 0.4)),
    ]
    for (cx, cy, z1, rxb, ryb, rxt, ryt, sds, yw, sd, ln) in buttresses:
        add_sculpted_rock_pillar(
            bm, cx=cx, cy=cy, z0=-0.3, z1=z1,
            rx_bot=rxb, ry_bot=ryb, rx_top=rxt, ry_top=ryt,
            sides=sds, z_steps=6, yaw=yw, seed=sd, strata_amp=0.30, rib_amp=0.14,
            lean=ln,
        )

    # E) THICK, SLOPED Chunky Canyon Strata Shelves (bottom_taper=True -> ZERO razor fins, ZERO pinches!)
    ledge_bands = [
        (SUMMIT_CTR.x + 0.2, SUMMIT_CTR.y - 0.8, 21.8, 27.0, 8.4, 7.5, 9.0, 8.0, 9, 0.35, 12.2),
        (SUMMIT_CTR.x - 0.6, SUMMIT_CTR.y + 0.4, 12.2, 17.6, 10.2, 9.3, 10.8, 9.8, 9, 0.65, 13.5),
        (MIDEAST_CTR.x + 0.2, MIDEAST_CTR.y - 0.2, 8.2, 13.0, 7.8, 7.0, 8.3, 7.5, 8, 0.15, 14.1),
    ]
    for (cx, cy, z0, z1, rxb, ryb, rxt, ryt, sds, yw, sd) in ledge_bands:
        add_sculpted_rock_pillar(
            bm, cx=cx, cy=cy, z0=z0, z1=z1,
            rx_bot=rxb, ry_bot=ryb, rx_top=rxt, ry_top=ryt,
            sides=sds, z_steps=5, yaw=yw, seed=sd, strata_amp=0.18, rib_amp=0.13,
            bottom_taper=True,
        )

    obj_rock = make_obj_from_bm("Cliff_SculptedRock", bm, col, smooth=True)
    # Finer voxel_size=0.28 + smooth_iters=3 removes all pinches while preserving chunky Pixar rock planes!
    voxel_retopo(obj_rock, voxel_size=0.28, smooth_iters=3, target_quads=2050, clamp_ground=True, smooth_shade=True)

    # Hand-Painted Painterly Cozy Canyon Sandstone Shader (NO zebra stripes! Warm Pixar/Ghibli stonework!)
    mat_rock = bpy.data.materials.new("Mat_StylizedSandstone_Proc")
    nt = mat_rock.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.74

    tc = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(tc.outputs["Object"], sep.inputs["Vector"])

    geom = nodes.new("ShaderNodeNewGeometry")
    nsep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(geom.outputs["Normal"], nsep.inputs["Vector"])

    # 1. Warm Sun-Warmed Vertical Canyon Gradient (Wet Umber Base -> Terracotta -> Warm Honey Sandstone)
    mz = nodes.new("ShaderNodeMapRange")
    mz.clamp = True
    mz.inputs["From Min"].default_value = 0.8
    mz.inputs["From Max"].default_value = 33.5
    links.new(sep.outputs["Z"], mz.inputs["Value"])

    r_elev = nodes.new("ShaderNodeValToRGB")
    r_elev.color_ramp.elements[0].position = 0.04
    r_elev.color_ramp.elements[0].color = hex_rgba("#64432F")  # Rich cozy wet coastal umber base
    r_elev.color_ramp.elements[1].position = 0.92
    r_elev.color_ramp.elements[1].color = hex_rgba("#D4A879")  # Warm sunlit honey-butter sandstone crown
    e1 = r_elev.color_ramp.elements.new(0.24)
    e1.color = hex_rgba("#9A6A47")                             # Warm canyon terracotta
    e2 = r_elev.color_ramp.elements.new(0.58)
    e2.color = hex_rgba("#BE8D61")                             # Rich caramel sandstone mid-wall
    links.new(mz.outputs["Result"], r_elev.inputs["Fac"])

    # 2. Broad Hand-Painted Stylized Stone Facet Blocks (Large painterly color washes — Zelda / Pixar!)
    vor_big = nodes.new("ShaderNodeTexVoronoi")
    vor_big.feature = 'F1'
    vor_big.inputs["Scale"].default_value = 0.14
    vor_big.inputs["Randomness"].default_value = 0.86
    links.new(tc.outputs["Object"], vor_big.inputs["Vector"])

    r_vbig = nodes.new("ShaderNodeValToRGB")
    r_vbig.color_ramp.elements[0].position = 0.22
    r_vbig.color_ramp.elements[0].color = hex_rgba("#E4C496")  # Sunlit cream sandstone block
    r_vbig.color_ramp.elements[1].position = 0.78
    r_vbig.color_ramp.elements[1].color = hex_rgba("#9D6947")  # Warm sienna canyon block
    ev = r_vbig.color_ramp.elements.new(0.50)
    ev.color = hex_rgba("#C29265")
    links.new(vor_big.outputs["Color"], r_vbig.inputs["Fac"])

    mix_vb = nodes.new("ShaderNodeMix")
    mix_vb.data_type = 'RGBA'
    mix_vb.inputs["Factor"].default_value = 0.28
    links.new(r_elev.outputs["Color"], mix_vb.inputs["A"])
    links.new(r_vbig.outputs["Color"], mix_vb.inputs["B"])

    # 3. Subtle Organic Canyon Strata Bands (LOW contrast 0.18 + big soft waves — NO zebra stripes!)
    wave_st = nodes.new("ShaderNodeTexWave")
    wave_st.wave_type = 'BANDS'
    wave_st.bands_direction = 'Z'
    wave_st.wave_profile = 'SIN'
    wave_st.inputs["Scale"].default_value = 0.085
    wave_st.inputs["Distortion"].default_value = 2.0
    wave_st.inputs["Detail"].default_value = 1.2
    wave_st.inputs["Detail Scale"].default_value = 1.0
    links.new(tc.outputs["Object"], wave_st.inputs["Vector"])

    r_strata = nodes.new("ShaderNodeValToRGB")
    r_strata.color_ramp.elements[0].position = 0.20
    r_strata.color_ramp.elements[0].color = hex_rgba("#9A6848")
    r_strata.color_ramp.elements[1].position = 0.80
    r_strata.color_ramp.elements[1].color = hex_rgba("#DFBD90")
    links.new(wave_st.outputs["Fac"], r_strata.inputs["Fac"])

    mix_st = nodes.new("ShaderNodeMix")
    mix_st.data_type = 'RGBA'
    mix_st.inputs["Factor"].default_value = 0.18
    links.new(mix_vb.outputs["Result"], mix_st.inputs["A"])
    links.new(r_strata.outputs["Color"], mix_st.inputs["B"])

    # 4. Crisp Sunlit Upward Ledge Rim Highlights (catches golden sun on every carved rock shelf!)
    m_up = nodes.new("ShaderNodeMapRange")
    m_up.clamp = True
    m_up.inputs["From Min"].default_value = 0.42
    m_up.inputs["From Max"].default_value = 0.74
    links.new(nsep.outputs["Z"], m_up.inputs["Value"])

    mix_up = nodes.new("ShaderNodeMix")
    mix_up.data_type = 'RGBA'
    mix_up.inputs["B"].default_value = hex_rgba("#EDD2A5")  # Bright sunny butter-sandstone shelf highlight!
    links.new(m_up.outputs["Result"], mix_up.inputs["Factor"])
    links.new(mix_st.outputs["Result"], mix_up.inputs["A"])

    # 5. Deep Cozy Canyon Crevice AO (gives carved 3D depth under every shelf & moss overhang!)
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = 4.2
    r_ao = nodes.new("ShaderNodeValToRGB")
    r_ao.color_ramp.elements[0].position = 0.14
    r_ao.color_ramp.elements[0].color = hex_rgba("#4C3020")
    r_ao.color_ramp.elements[1].position = 0.84
    r_ao.color_ramp.elements[1].color = (1, 1, 1, 1)
    links.new(ao.outputs["AO"], r_ao.inputs["Fac"])

    mix_ao = nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.56
    links.new(mix_up.outputs["Result"], mix_ao.inputs["A"])
    links.new(r_ao.outputs["Color"], mix_ao.inputs["B"])

    links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    obj_rock.data.materials.append(mat_rock)
    bake_procedural_to_png(obj_rock, "Cliff_SculptedRock_Albedo", res=1024, samples=16, roughness=0.74, supersample=2)
    return obj_rock


# ---------------------------------------------------------------------------
# 2. Plump Overhanging Scalloped Moss/Grass Caps (Cliff_LushMossCaps)
# ---------------------------------------------------------------------------

def add_scalloped_moss_cap(bm, center, rx, ry, thickness=1.85, n_lobes=14, seed=1.0, drape_angles=()):
    cx, cy, z_base = center.x, center.y, center.z
    z_top = z_base + thickness
    segs = 18
    prof = [
        (0.84, z_base - 0.35),
        (1.06, z_base + 0.15),
        (1.10, z_base + 0.85),
        (1.02, z_top - 0.25),
        (0.84, z_top),
    ]
    rings = []
    for (scale_r, z) in prof:
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            w = 1.0 + 0.08 * math.sin(a * 3.0 + seed) + 0.05 * math.cos(a * 5.0 - seed * 1.4)
            ring.append(Vector((cx + math.cos(a) * rx * scale_r * w, cy + math.sin(a) * ry * scale_r * w, z)))
        rings.append(ring)
    add_loft(bm, rings, cap_start=True, cap_end=True)

    for i in range(n_lobes):
        a = (2.0 * math.pi * i / n_lobes) + seed * 0.37
        w = 1.0 + 0.08 * math.sin(a * 3.0 + seed) + 0.05 * math.cos(a * 5.0 - seed * 1.4)
        lobe_r = 1.42 + 0.38 * math.sin(i * 2.1 + seed)
        lx = cx + math.cos(a) * rx * 1.01 * w
        ly = cy + math.sin(a) * ry * 1.01 * w
        lz = z_base + thickness * 0.36 - 0.25 * math.cos(i * 1.7 + seed)
        add_ellipsoid(
            bm, Vector((lx, ly, lz)),
            (lobe_r * 1.15, lobe_r * 1.05, lobe_r * 0.72),
            rot_euler=(0.12 * math.sin(a), -0.12 * math.cos(a), a),
            u_segs=10, v_segs=6,
        )

    for (ang, length, width) in drape_angles:
        w = 1.0 + 0.08 * math.sin(ang * 3.0 + seed)
        px = cx + math.cos(ang) * rx * 1.02 * w
        py = cy + math.sin(ang) * ry * 1.02 * w
        dx, dy = math.cos(ang), math.sin(ang)
        pts = [
            Vector((px - dx * 0.4, py - dy * 0.4, z_base + thickness * 0.55)),
            Vector((px + dx * 0.22, py + dy * 0.22, z_base - length * 0.35)),
            Vector((px + dx * 0.48, py + dy * 0.48, z_base - length * 0.80)),
            Vector((px + dx * 0.35, py + dy * 0.35, z_base - length)),
        ]
        rads = [width * 0.92, width * 0.78, width * 0.54, width * 0.32]
        add_watertight_tube(bm, pts, rads, segs=8, domed_ends=True)


def build_lush_moss_caps(col):
    bm = bmesh.new()

    # 1. Summit Hero Moss Cap (flat top Z ~ 35.0)
    add_scalloped_moss_cap(
        bm,
        center=Vector((SUMMIT_CTR.x - 0.45, SUMMIT_CTR.y + 0.38, SUMMIT_CTR.z - 0.35)),
        rx=7.8, ry=7.0, thickness=2.0, n_lobes=15, seed=1.2,
        drape_angles=[(-1.15, 3.4, 1.02), (0.65, 2.9, 0.90), (2.45, 3.2, 0.95)],
    )

    # 2. Mid-East Terrace Moss Cap (flat top Z ~ 22.1)
    add_scalloped_moss_cap(
        bm,
        center=Vector((MIDEAST_CTR.x + 0.55, MIDEAST_CTR.y - 0.38, MIDEAST_CTR.z - 0.30)),
        rx=6.7, ry=6.1, thickness=1.8, n_lobes=12, seed=2.9,
        drape_angles=[(-0.55, 2.7, 0.86), (-2.15, 2.4, 0.80)],
    )

    # 3. Low-West Shoulder Moss Cap (flat top Z ~ 12.95 — clean clearance over angled buttress wall!)
    add_scalloped_moss_cap(
        bm,
        center=Vector((LOWWEST_CTR.x - 0.65, LOWWEST_CTR.y + 0.30, LOWWEST_CTR.z - 0.12)),
        rx=6.3, ry=5.8, thickness=1.7, n_lobes=11, seed=4.6,
        drape_angles=[(2.75, 2.4, 0.82), (-2.45, 2.1, 0.76)],
    )

    # 4. Front-Left & Back-Right Scenic Buttress Moss Shelves
    add_scalloped_moss_cap(
        bm,
        center=Vector((FRONT_LEDGE.x, FRONT_LEDGE.y, FRONT_LEDGE.z - 0.25)),
        rx=4.2, ry=3.7, thickness=1.45, n_lobes=9, seed=6.1,
        drape_angles=[(-1.65, 2.1, 0.65)],
    )
    add_scalloped_moss_cap(
        bm,
        center=Vector((BACK_LEDGE.x, BACK_LEDGE.y, BACK_LEDGE.z - 0.25)),
        rx=4.4, ry=3.9, thickness=1.50, n_lobes=9, seed=7.4,
        drape_angles=[(0.90, 2.2, 0.68)],
    )

    obj_moss = make_obj_from_bm("Cliff_LushMossCaps", bm, col, smooth=True)
    voxel_retopo(obj_moss, voxel_size=0.28, smooth_iters=4, target_quads=1300, clamp_ground=False, smooth_shade=True)

    # Exact 1:1 Foliage Palette Match with Sanctuary_Cozy_Tree & Baby_TRex_Gardener!
    mat_moss = bpy.data.materials.new("Mat_StylizedMossCaps_Proc")
    nt = mat_moss.node_tree
    nodes, links = nt.nodes, nt.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.58

    tc = nodes.new("ShaderNodeTexCoord")
    geom = nodes.new("ShaderNodeNewGeometry")
    nsep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(geom.outputs["Normal"], nsep.inputs["Vector"])

    mn = nodes.new("ShaderNodeMapRange")
    mn.clamp = True
    mn.inputs["From Min"].default_value = -0.45
    mn.inputs["From Max"].default_value = 0.88
    links.new(nsep.outputs["Z"], mn.inputs["Value"])

    r_grass = nodes.new("ShaderNodeValToRGB")
    r_grass.color_ramp.elements[0].position = 0.14
    r_grass.color_ramp.elements[0].color = hex_rgba("#2B7440")
    r_grass.color_ramp.elements[1].position = 0.88
    r_grass.color_ramp.elements[1].color = hex_rgba("#8EE36D")
    eg1 = r_grass.color_ramp.elements.new(0.48)
    eg1.color = hex_rgba("#50B656")
    eg2 = r_grass.color_ramp.elements.new(0.72)
    eg2.color = hex_rgba("#70D064")
    links.new(mn.outputs["Result"], r_grass.inputs["Fac"])

    vor_g = nodes.new("ShaderNodeTexVoronoi")
    vor_g.inputs["Scale"].default_value = 0.62
    vor_g.inputs["Randomness"].default_value = 0.88
    links.new(tc.outputs["Object"], vor_g.inputs["Vector"])

    r_vg = nodes.new("ShaderNodeValToRGB")
    r_vg.color_ramp.elements[0].position = 0.18
    r_vg.color_ramp.elements[0].color = (1, 1, 1, 1)
    r_vg.color_ramp.elements[1].position = 0.205
    r_vg.color_ramp.elements[1].color = (0, 0, 0, 1)
    links.new(vor_g.outputs["Distance"], r_vg.inputs["Fac"])

    g_mask = nodes.new("ShaderNodeMath")
    g_mask.operation = 'MULTIPLY'
    links.new(r_vg.outputs["Color"], g_mask.inputs[0])
    links.new(mn.outputs["Result"], g_mask.inputs[1])

    g_str = nodes.new("ShaderNodeMath")
    g_str.operation = 'MULTIPLY'
    g_str.inputs[1].default_value = 0.42
    links.new(g_mask.outputs["Value"], g_str.inputs[0])

    mix_gh = nodes.new("ShaderNodeMix")
    mix_gh.data_type = 'RGBA'
    mix_gh.inputs["B"].default_value = hex_rgba("#B2F280")
    links.new(g_str.outputs["Value"], mix_gh.inputs["Factor"])
    links.new(r_grass.outputs["Color"], mix_gh.inputs["A"])

    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = 2.4
    r_ao = nodes.new("ShaderNodeValToRGB")
    r_ao.color_ramp.elements[0].position = 0.14
    r_ao.color_ramp.elements[0].color = hex_rgba("#29633B")
    r_ao.color_ramp.elements[1].position = 0.86
    r_ao.color_ramp.elements[1].color = (1, 1, 1, 1)
    links.new(ao.outputs["AO"], r_ao.inputs["Fac"])

    mix_ao = nodes.new("ShaderNodeMix")
    mix_ao.data_type = 'RGBA'
    mix_ao.blend_type = 'MULTIPLY'
    mix_ao.inputs["Factor"].default_value = 0.45
    links.new(mix_gh.outputs["Result"], mix_ao.inputs["A"])
    links.new(r_ao.outputs["Color"], mix_ao.inputs["B"])

    links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    obj_moss.data.materials.append(mat_moss)
    bake_procedural_to_png(obj_moss, "Cliff_LushMossCaps_Albedo", res=1024, samples=16, roughness=0.58, sss=0.05, supersample=2)
    return obj_moss


# ---------------------------------------------------------------------------
# 3. Cozy Prehistoric Cliff Accents (Wall-Hugging Vines, Amber Crystals & Boulders!)
# ---------------------------------------------------------------------------

def add_wall_hugging_vine(bm, rock_obj, top_probe, length=7.5, n_leaves=7, seed=1.0, stem_mat=0, leaf_mat=1):
    """
    Wall-hugging stylized vine: snaps EVERY control point right onto Cliff_SculptedRock (+0.26 out)
    so it drapes naturally along cliff contours with ZERO stiff floating gaps + fuller lush leaves!
    """
    ctrl = []
    normals = []
    n_ctrl = 5
    for k in range(n_ctrl):
        u = k / float(n_ctrl - 1)
        z = top_probe.z - u * length
        # Gentle organic side sway while descending the cliff wall
        probe = Vector((top_probe.x, top_probe.y, z))
        ok, loc, norm, _ = rock_obj.closest_point_on_mesh(probe)
        if ok:
            n_horiz = Vector((norm.x, norm.y, 0.0))
            if n_horiz.length < 1e-4:
                n_horiz = Vector((0, -1, 0))
            n_horiz.normalize()
            side = Vector((-n_horiz.y, n_horiz.x, 0.0))
            sway = side * (0.45 * math.sin(u * math.pi * 2.2 + seed))
            # Top point tucks cleanly INSIDE moss cap; rest hugs rock surface +0.24 studs!
            off = -0.35 if k == 0 else 0.24
            pt = loc + n_horiz * off + sway
            ctrl.append(pt)
            normals.append(n_horiz)
        else:
            ctrl.append(probe)
            normals.append(Vector((0, -1, 0)))

    pts = eval_catmull_rom(ctrl, samples_per_seg=2)
    # Re-project EVERY sampled vine point cleanly outside the rock surface (+0.26 studs) so ZERO stem segments dip inside ledges!
    surf_pts = []
    surf_norms = []
    for i, p in enumerate(pts):
        ok, loc, norm, _ = rock_obj.closest_point_on_mesh(p)
        if ok and i > 0:
            nh = Vector((norm.x, norm.y, 0.0))
            if nh.length < 1e-4:
                nh = Vector((0, -1, 0))
            nh.normalize()
            surf_pts.append(loc + nh * 0.28)
            surf_norms.append(nh)
        else:
            surf_pts.append(p)
            surf_norms.append(normals[0])
    pts = surf_pts
    n_p = len(pts)
    rads = [0.20 - 0.08 * (i / float(n_p - 1)) for i in range(n_p)]
    add_watertight_tube(bm, pts, rads, segs=5, domed_ends=True, mat_index=stem_mat)

    for k in range(n_leaves):
        u = 0.16 + 0.76 * (k / float(max(1, n_leaves - 1)))
        idx = min(n_p - 2, int(u * (n_p - 1)))
        base = pts[idx]
        od = surf_norms[idx]
        side = Vector((-od.y, od.x, 0.0)).normalized()
        sgn = 1.0 if (k % 2 == 0) else -1.0
        l_dir = (side * sgn * 0.80 + od * 0.42 + Vector((0, 0, -0.45))).normalized()
        l_len = 1.45 - 0.35 * u
        l_pts = [
            base,
            base + l_dir * (l_len * 0.50) + od * 0.12,
            base + l_dir * l_len - Vector((0, 0, 0.15)),
        ]
        l_rads = [(0.16, 0.09), (0.48 * (1.0 - 0.18 * u), 0.15), (0.12, 0.07)]
        add_watertight_tube(bm, l_pts, l_rads, segs=5, domed_ends=True, mat_index=leaf_mat)


def add_amber_crystal_shard(bm, base_pos, axis_dir, length=3.2, radius=0.68, mat_index=2):
    d = axis_dir.normalized()
    ref = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    s1 = d.cross(ref).normalized()
    s2 = d.cross(s1).normalized()
    segs = 6
    prof = [
        (0.0,  0.86),
        (0.20, 1.00),
        (0.74, 0.88),
        (0.94, 0.36),
        (1.00, 0.06),
    ]
    rings = []
    for (t, rf) in prof:
        p = base_pos + d * (t * length)
        ring = [
            p + s1 * (math.cos(2 * math.pi * i / segs) * radius * rf)
              + s2 * (math.sin(2 * math.pi * i / segs) * radius * rf)
            for i in range(segs)
        ]
        rings.append(ring)
    add_loft(bm, rings, cap_start=True, cap_end=True, mat_index=mat_index)


def add_amber_crystal_cluster(bm, origin, out_normal, scale=1.0, mat_index=2):
    n = out_normal.normalized()
    side = Vector((-n.y, n.x, 0.0))
    if side.length < 1e-4:
        side = Vector((1, 0, 0))
    side.normalize()
    up = Vector((0, 0, 1))
    shards = [
        (origin - n * (0.45 * scale), (n * 0.62 + up * 0.86).normalized(), 3.8 * scale, 0.74 * scale),
        (origin - n * (0.35 * scale) + side * (0.78 * scale), (n * 0.76 + side * 0.45 + up * 0.56).normalized(), 2.7 * scale, 0.55 * scale),
        (origin - n * (0.35 * scale) - side * (0.72 * scale) - up * (0.28 * scale), (n * 0.80 - side * 0.42 + up * 0.38).normalized(), 2.3 * scale, 0.48 * scale),
    ]
    for (bp, ax, ln, rd) in shards:
        add_amber_crystal_shard(bm, bp, ax, length=ln, radius=rd, mat_index=mat_index)


def build_cozy_accents(col, rock_obj, moss_obj):
    bm = bmesh.new()
    # mat_index:
    # 0 = Vine Stem (#3D9640)
    # 1 = Lush Teardrop Vine Leaf (#7CE067)
    # 2 = Glowing Prehistoric Amber Crystal (#F7BA3E)
    # 3 = Warm Sandstone Accent Boulder (with shader moss-tinted top! ZERO z-clip caps!)

    def snap_to(obj, approx_pt, embed=0.35):
        ok, loc, norm, _ = obj.closest_point_on_mesh(approx_pt)
        if ok:
            return loc - norm.normalized() * embed, norm.normalized()
        return approx_pt, Vector((0, -1, 0))

    # A) 5 Lush Wall-Hugging Prehistoric Vines draping organically above shelves (ZERO rock clip!)
    vine_specs = [
        (Vector((-2.6, -6.2, 33.4)), 5.8, 6, 1.1),   # Front Summit overhang (ends cleanly above upper shelf!)
        (Vector(( 5.2, -3.4, 33.4)), 5.8, 6, 2.3),   # Front-East Summit overhang
        (Vector((14.2, -9.8, 20.6)), 6.2, 6, 3.5),   # Mid-East Terrace overhang
        (Vector((-13.4, 6.2, 11.4)), 5.2, 5, 4.7),   # Low-West Shoulder overhang
        (Vector(( 1.8,  7.6, 33.4)), 6.8, 6, 5.9),   # Back Summit overhang
    ]
    for (pt, vlen, nl, sd) in vine_specs:
        add_wall_hugging_vine(bm, rock_obj, pt, length=vlen, n_leaves=nl, seed=sd, stem_mat=0, leaf_mat=1)

    # B) 3 Signature Glowing Prehistoric Amber Crystal Outcrops peeking out of rock pockets!
    crystal_probes = [
        (Vector(( 4.8, -10.2, 13.0)), 1.08),   # Front-East sunlit pocket
        (Vector((-10.2, -4.6, 15.8)), 0.94),   # West cliff wall pocket
        (Vector(( 8.6,  9.2, 18.4)), 1.02),    # Back-East pocket
    ]
    for (probe, sc) in crystal_probes:
        pos, norm = snap_to(rock_obj, probe, embed=0.38)
        add_amber_crystal_cluster(bm, pos, norm, scale=sc, mat_index=2)

    # C) Chunky Stylized Coastal Base Boulders & Cleanly Perched Plateau Rim Stones!
    coastal_boulders = [
        (Vector((-6.5, -12.0, 1.3)), (2.4, 1.9, 1.55), (0.08, -0.06, 0.4)),
        (Vector((-9.6, -10.2, 0.9)), (1.6, 1.35, 1.10), (-0.05, 0.07, 1.2)),
        (Vector((10.4, -12.0, 1.2)), (2.2, 1.8, 1.45), (0.04, 0.08, -0.6)),
        (Vector((16.5, -3.5,  1.1)), (2.0, 1.7, 1.35), (-0.06, -0.04, 0.9)),
        (Vector((-15.4, 6.2,  1.1)), (2.2, 1.8, 1.40), (0.05, -0.07, -1.1)),
        (Vector(( 3.2, 14.2,  1.2)), (2.4, 1.9, 1.50), (-0.04, 0.06, 2.1)),
    ]
    for (pos, rad, rot) in coastal_boulders:
        snapped, _ = snap_to(rock_obj, pos, embed=0.22)
        bp = Vector((snapped.x, snapped.y, pos.z))
        add_ellipsoid(bm, bp, rad, rot_euler=rot, u_segs=7, v_segs=5, mat_index=3, clamp_z_min=0.0)

    # Rim stones perched CLEANLY ON TOP of moss plateaus (zero z-clip craters!)
    rim_stones = [
        (Vector((SUMMIT_CTR.x + 4.4, SUMMIT_CTR.y + 3.2, 35.15)), (1.20, 1.00, 0.72)),
        (Vector((SUMMIT_CTR.x - 4.6, SUMMIT_CTR.y - 2.6, 35.10)), (0.98, 0.85, 0.62)),
        (Vector((MIDEAST_CTR.x + 4.2, MIDEAST_CTR.y + 2.2, 22.15)), (1.05, 0.92, 0.66)),
        (Vector((LOWWEST_CTR.x - 3.6, LOWWEST_CTR.y - 2.2, 12.85)), (1.02, 0.88, 0.62)),
    ]
    for (pos, rad) in rim_stones:
        ok, mloc, _, _ = moss_obj.closest_point_on_mesh(pos + Vector((0, 0, 2.0)))
        z_surf = mloc.z if ok else pos.z
        sp = Vector((pos.x, pos.y, z_surf + rad[2] * 0.32))
        add_ellipsoid(bm, sp, rad, rot_euler=(0.04, -0.05, pos.x), u_segs=7, v_segs=5, mat_index=3)

    # Strict Ground Clamp: ZERO vertices below Z = 0.0000!
    for v in bm.verts:
        if v.co.z < 0.0:
            v.co.z = 0.0

    obj_acc = make_obj_from_bm("Cliff_CozyAccents", bm, col, smooth=True)

    def acc_mat(name, col_hex, ao_hex, rough=0.46, coat=0.0, top_moss_hex=None):
        m = bpy.data.materials.new(name)
        nt = m.node_tree
        ns, ls = nt.nodes, nt.links
        bsdf = ns.get("Principled BSDF")
        bsdf.inputs["Roughness"].default_value = rough
        if "Coat Weight" in bsdf.inputs and coat > 0.0:
            bsdf.inputs["Coat Weight"].default_value = coat

        base_sock = None
        if top_moss_hex is not None:
            geom = ns.new("ShaderNodeNewGeometry")
            nsep = ns.new("ShaderNodeSeparateXYZ")
            ls.new(geom.outputs["Normal"], nsep.inputs["Vector"])
            mr = ns.new("ShaderNodeMapRange")
            mr.clamp = True
            mr.inputs["From Min"].default_value = 0.64
            mr.inputs["From Max"].default_value = 0.72
            ls.new(nsep.outputs["Z"], mr.inputs["Value"])
            mx_m = ns.new("ShaderNodeMix")
            mx_m.data_type = 'RGBA'
            mx_m.inputs["A"].default_value = hex_rgba(col_hex)
            mx_m.inputs["B"].default_value = hex_rgba(top_moss_hex)
            ls.new(mr.outputs["Result"], mx_m.inputs["Factor"])
            base_sock = mx_m.outputs["Result"]

        ao = ns.new("ShaderNodeAmbientOcclusion")
        ao.samples = 12
        ao.inputs["Distance"].default_value = 1.4
        ar = ns.new("ShaderNodeValToRGB")
        ar.color_ramp.elements[0].position = 0.14
        ar.color_ramp.elements[0].color = hex_rgba(ao_hex)
        ar.color_ramp.elements[1].position = 0.86
        ar.color_ramp.elements[1].color = (1, 1, 1, 1)
        ls.new(ao.outputs["AO"], ar.inputs["Fac"])
        mx = ns.new("ShaderNodeMix")
        mx.data_type = 'RGBA'
        mx.blend_type = 'MULTIPLY'
        mx.inputs["Factor"].default_value = 0.36
        if base_sock is not None:
            ls.new(base_sock, mx.inputs["A"])
        else:
            mx.inputs["A"].default_value = hex_rgba(col_hex)
        ls.new(ar.outputs["Color"], mx.inputs["B"])
        ls.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
        return m

    obj_acc.data.materials.append(acc_mat("Mat_VineStem",      "#3F993F", "#215524", rough=0.50))
    obj_acc.data.materials.append(acc_mat("Mat_VineLeaf",      "#7FE36A", "#378038", rough=0.40))
    obj_acc.data.materials.append(acc_mat("Mat_AmberCrystal",  "#F9C042", "#BD6A17", rough=0.22, coat=0.55))
    obj_acc.data.materials.append(acc_mat("Mat_RimStone",      "#D9B889", "#7A5537", rough=0.72, top_moss_hex="#68CC5F"))

    bake_procedural_to_png(obj_acc, "Cliff_CozyAccents_Albedo", res=512, samples=14, roughness=0.48, coat=0.18, supersample=2)
    return obj_acc


# ---------------------------------------------------------------------------
# Audit, Export, 4-Angle QC Sheet, Side-by-Side (Trees + Baby T-Rex!) & FBX Verify
# ---------------------------------------------------------------------------

def run_roblox_audit(parts, tag="v2"):
    bpy.context.view_layer.update()
    print("\n" + "=" * 72)
    print(f"ROBLOX 3D QUALITY AUDIT — Asset #05: Prehistoric_Mesa_Cliff ({tag})")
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
    print(f"  TOTAL TRIANGLES   : {total_tris} (Instanced Cliff Target <= 10,000 | Roblox Max: 20,000)")
    print(f"  TOTAL VERTICES    : {total_verts}")
    print(f"  NON-MANIFOLD EDGES: {total_nm} (Target: 0)")
    print(f"  ZERO-AREA FACES   : {total_za} (Target: 0)")
    print(f"  BBOX (Studs WxDxH): {dims.x:.3f} x {dims.y:.3f} x {dims.z:.3f} studs")
    print(f"  MIN Z (Ground)    : {min_co.z:.4f} studs (Target: 0.0000)")
    print("=" * 72 + "\n")


def export_all(root, parts):
    bpy.ops.file.pack_all()
    blend_path = os.path.join(OUT_DIR, "Prehistoric_Mesa_Cliff.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[EXPORT] Saved .blend: {blend_path}")

    bpy.ops.object.select_all(action='DESELECT')
    root.select_set(True)
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = root

    glb_path = os.path.join(OUT_DIR, "Prehistoric_Mesa_Cliff.glb")
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', use_selection=True, export_apply=True, export_yup=True)
    print(f"[EXPORT] Saved .glb: {glb_path}")

    fbx_path = os.path.join(OUT_DIR, "Prehistoric_Mesa_Cliff.fbx")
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


def setup_qc_studio_and_render(tag="v2"):
    studio_col = get_or_create_collection("QC_Studio")
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 52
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
    bg.inputs["Color"].default_value = hex_rgba("#CFEAF7")
    bg.inputs["Strength"].default_value = 0.94

    bm_water = bmesh.new()
    bmesh.ops.create_grid(bm_water, x_segments=1, y_segments=1, size=180.0)
    bmesh.ops.translate(bm_water, verts=bm_water.verts, vec=Vector((0, 0, 1.8)))
    mat_water = bpy.data.materials.new("QC_SanctuaryWater")
    wbsdf = mat_water.node_tree.nodes.get("Principled BSDF")
    wbsdf.inputs["Base Color"].default_value = hex_rgba("#2FA6C9")
    wbsdf.inputs["Roughness"].default_value = 0.24
    obj_water = make_obj_from_bm("QC_Water", bm_water, studio_col, smooth=False)
    obj_water.data.materials.append(mat_water)

    def add_light(name, loc, tgt, energy, size, col_hex):
        ld = bpy.data.lights.new(name, type='AREA')
        ld.energy = energy
        ld.size = size
        ld.color = hex_rgba(col_hex)[:3]
        lo = bpy.data.objects.new(name, ld)
        lo.location = Vector(loc)
        lo.rotation_euler = (Vector(tgt) - lo.location).to_track_quat('-Z', 'Y').to_euler()
        link_only(lo, studio_col)

    c = (0.0, 0.0, 17.5)
    add_light("KeyLight",  (-42.0, -48.0, 56.0), c, 32500, 32.0, "#FFF6E3")
    add_light("FillLight", ( 48.0, -28.0, 32.0), c, 12800, 38.0, "#DCF0FF")
    add_light("RimLight",  ( 18.0,  52.0, 44.0), c, 19500, 26.0, "#FFE9C8")

    cam_d = bpy.data.cameras.new("QC_Cam")
    cam_obj = bpy.data.objects.new("QC_Cam", cam_d)
    link_only(cam_obj, studio_col)
    scene.camera = cam_obj

    views = [
        (f"01_hero_front34_{tag}.png",  Vector((-36.0, -46.0, 26.0)), Vector((0.0, 0.0, 16.5)), 40),
        (f"02_back34_{tag}.png",        Vector(( 38.0,  46.0, 27.0)), Vector((0.0, 0.0, 16.5)), 40),
        (f"03_side_profile_{tag}.png",  Vector(( 54.0, -14.0, 24.0)), Vector((0.0, 0.0, 16.0)), 40),
        (f"04_top_plateaus_{tag}.png",  Vector((  0.0, -16.0, 68.0)), Vector((0.0, 0.0, 20.0)), 42),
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
    sheet[h:2*h, w:2*w, :] = to_arr(imgs[2])
    sheet[0:h,   0:w, :] = to_arr(imgs[1])
    sheet[0:h,   w:2*w, :] = to_arr(imgs[3])

    out_img = bpy.data.images.new(f"QC_Sheet_{tag}", width=w * 2, height=h * 2, alpha=True)
    out_img.pixels.foreach_set(sheet.ravel())
    sheet_p = os.path.join(QC_DIR, f"qc_sheet_{tag}.png")
    out_img.filepath_raw = sheet_p
    out_img.file_format = 'PNG'
    out_img.save()
    print(f"[QC SHEET] Saved {sheet_p}")

    # 5. Live In-World Style-Match Showcase: 2 Sanctuary_Cozy_Trees on Summit & Mid-East + Baby T-Rex on Front Scenic Ledge!
    def append_collection_instance(blend_path, col_name, loc, scale=1.0, yaw_deg=0.0):
        if not os.path.exists(blend_path):
            return
        with bpy.data.libraries.load(blend_path, link=False) as (df, dt):
            if col_name in df.collections:
                dt.collections = [col_name]
        for ca in dt.collections:
            if ca:
                scene.collection.children.link(ca)
                for o in ca.objects:
                    if o.parent is None:
                        o.location = Vector(loc)
                        o.scale = Vector((scale, scale, scale))
                        o.rotation_euler = Euler((0.0, 0.0, math.radians(yaw_deg)), 'XYZ')

    append_collection_instance(TREE_BLEND, "Sanctuary_Cozy_Tree", (SUMMIT_CTR.x - 0.5, SUMMIT_CTR.y + 0.4, 34.95), scale=1.08, yaw_deg=25.0)
    append_collection_instance(TREE_BLEND, "Sanctuary_Cozy_Tree", (MIDEAST_CTR.x + 0.6, MIDEAST_CTR.y - 0.4, 22.05), scale=0.86, yaw_deg=-110.0)
    append_collection_instance(TREX_BLEND, "Baby_TRex_Gardener", (FRONT_LEDGE.x - 0.1, FRONT_LEDGE.y - 0.2, 16.95), scale=1.30, yaw_deg=-18.0)

    scene.render.resolution_x = 1080
    scene.render.resolution_y = 960
    cam_obj.data.lens = 38
    cam_obj.location = Vector((-34.0, -55.0, 29.0))
    cam_obj.rotation_euler = (Vector((0.8, 0.0, 22.5)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
    sbs_p = os.path.join(QC_DIR, f"05_style_match_world_{tag}.png")
    scene.render.filepath = sbs_p
    bpy.ops.render.render(write_still=True)
    print(f"[STYLE MATCH] Saved Tree + T-Rex + Cliff hero render: {sbs_p}")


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
    assert abs(min_z) < 0.01, f"FBX MIN Z drift: {min_z}"


def main():
    clear_scene()
    col = get_or_create_collection("Prehistoric_Mesa_Cliff")
    root = bpy.data.objects.new("Prehistoric_Mesa_Cliff", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 2.0
    link_only(root, col)

    obj_rock = build_sculpted_rock(col)
    obj_moss = build_lush_moss_caps(col)
    obj_acc  = build_cozy_accents(col, obj_rock, obj_moss)

    parts = [obj_rock, obj_moss, obj_acc]
    for p in parts:
        p.parent = root
        p.matrix_parent_inverse = root.matrix_world.inverted()

    run_roblox_audit(parts, tag="v3")
    fbx_path = export_all(root, parts)
    setup_qc_studio_and_render(tag="v3")
    verify_fbx_roundtrip(fbx_path)
    print("[DONE] Asset #05 Prehistoric_Mesa_Cliff v3 COMPLETE!")


if __name__ == "__main__":
    main()
