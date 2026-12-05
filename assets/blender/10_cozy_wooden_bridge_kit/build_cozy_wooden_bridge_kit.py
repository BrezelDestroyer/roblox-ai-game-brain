"""
DUO DINO SANCTUARY — Asset #10: Cozy_Wooden_Bridge_Kit (v1 — Modular Bridge + Duo Welcome Arch!)
Map-Overhaul #6 / 10 — Replaces ALL 12 blocky wooden bridges & 3 DuoWelcomeArches!

Exports TWO ready-to-import FBX/GLB models from one unified Pixar/Nintendo Neo-Stud kit:
  1. Cozy_Bridge_Section.fbx (12.4 W x 18.0 L x 4.4 H Studs):
     - Bridge_PlankDeck    : Gently arched beveled sandstone abutments (MIN Z = 0.0000), twin curved
                             walnut stringer beams & 15 individual chamfered honey-oak deck planks!
     - Bridge_RailsAndRope : 8 stout chamfered handrail posts with brass Neo-Stud caps & thick
                             gracefully sagging hemp rope rails!
  2. Duo_Welcome_Arch.fbx (12.4 W x 2.6 D x 10.2 H Studs):
     - Arch_TimberAndStone : Twin beveled sandstone pillar plinths (MIN Z = 0.0000), stout carved
                             timber arch posts + curved knee braces + arched roof lintel + lush
                             climbing prehistoric vines & brass stud accents!
     - Arch_SignFace       : Double-sided clean cream signboard plaque ready for SurfaceGui!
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


def add_beveled_box(bm, center, size, rot_euler=(0, 0, 0), bevel=0.07, segs=1, mat_index=0):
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


def add_beveled_prism(bm, center, r_bot, r_top, height, sides=8, yaw=0.0, bevel=0.04, mat_index=0):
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


def make_ao_mat(name, col_hex, ao_hex, rough=0.54, coat=0.0, ao_dist=0.9):
    m = bpy.data.materials.new(name)
    nt = m.node_tree; ns, ls = nt.nodes, nt.links
    bsdf = ns.get("Principled BSDF"); bsdf.inputs["Roughness"].default_value = rough
    if "Coat Weight" in bsdf.inputs and coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
    ao = ns.new("ShaderNodeAmbientOcclusion"); ao.samples = 12; ao.inputs["Distance"].default_value = ao_dist
    ar = ns.new("ShaderNodeValToRGB")
    ar.color_ramp.elements[0].position = 0.14; ar.color_ramp.elements[0].color = hex_rgba(ao_hex)
    ar.color_ramp.elements[1].position = 0.86; ar.color_ramp.elements[1].color = (1, 1, 1, 1)
    ls.new(ao.outputs["AO"], ar.inputs["Fac"])
    mx = ns.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.inputs["Factor"].default_value = 0.38; mx.inputs["A"].default_value = hex_rgba(col_hex)
    ls.new(ar.outputs["Color"], mx.inputs["B"]); ls.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    return m


def bake_procedural_to_png(obj, tex_name, res=1024, samples=16, roughness=0.56, coat=0.0, supersample=2):
    set_active(obj)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.012)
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
# MODEL A: Cozy_Bridge_Section (12.4 W x 18.0 L x 4.4 H Studs — Arched!)
# ---------------------------------------------------------------------------

def bridge_arch_z(y):
    """Gentle storybook arch curve peaking +1.25 studs at center Y=0, flush at Y=±8.5!"""
    u = max(-1.0, min(1.0, y / 8.5))
    return 0.42 + 1.15 * (1.0 - u * u)


def build_bridge_section(col):
    root = bpy.data.objects.new("Cozy_Bridge_Section", None)
    root.empty_display_type = 'PLAIN_AXES'
    link_only(root, col)

    # 1. Bridge_PlankDeck (Sandstone end abutments + curved walnut stringers + 15 beveled oak planks!)
    bm_d = bmesh.new()
    # 0 = Sandstone Abutments (#E0C69A), 1 = Honey-Oak Plank A (#DF9F5B), 2 = Honey-Oak Plank B (#C98643), 3 = Walnut Beams (#6E4121)
    for sy in (-8.55, 8.55):
        add_beveled_box(bm_d, Vector((0, sy, 0.28)), (12.2, 1.15, 0.56), bevel=0.08, mat_index=0)

    # 3 Curved under-deck walnut support stringer beams (X = -5.2, 0.0, +5.2 — cleanly above Z=0.15!)
    for sx in (-5.2, 0.0, 5.2):
        pts = [Vector((sx, -7.8 + 15.6 * (i / 10.0), bridge_arch_z(-7.8 + 15.6 * (i / 10.0)) - 0.24)) for i in range(11)]
        add_watertight_tube(bm_d, pts, [(0.32, 0.24)] * len(pts), segs=6, domed_ends=False, mat_index=3)

    # 15 Individual Beveled Honey-Oak Deck Planks following the gentle arch!
    n_planks = 15
    for i in range(n_planks):
        y = -7.7 + 15.4 * (i / float(n_planks - 1))
        z = bridge_arch_z(y)
        slope = -2.30 * (y / (8.5 * 8.5))  # derivative of arch curve
        pitch = math.atan(slope)
        add_beveled_box(bm_d, Vector((0, y, z)), (11.6, 0.96, 0.34), rot_euler=(pitch, 0, 0), bevel=0.06, mat_index=1 if (i % 2 == 0) else 2)

    for v in bm_d.verts:
        if v.co.z < 0.0:
            v.co.z = 0.0
    obj_deck = make_obj_from_bm("Bridge_PlankDeck", bm_d, col, smooth=True, weighted_normal=True)
    obj_deck.data.materials.append(make_ao_mat("Mat_BrStone",  "#E0C69A", "#846848", rough=0.72))
    obj_deck.data.materials.append(make_ao_mat("Mat_BrOakA",   "#E3A662", "#8A5624", rough=0.56))
    obj_deck.data.materials.append(make_ao_mat("Mat_BrOakB",   "#CC8B48", "#75451C", rough=0.58))
    obj_deck.data.materials.append(make_ao_mat("Mat_BrWalnut", "#724423", "#361C0B", rough=0.58))
    bake_procedural_to_png(obj_deck, "Bridge_PlankDeck_Albedo", res=1024, samples=16, roughness=0.58, supersample=2)

    # 2. Bridge_RailsAndRope (8 Carved Posts with Brass Neo-Stud Caps + Sagging Hemp Rope Rails!)
    bm_r = bmesh.new()
    # 0 = Walnut Posts (#744625), 1 = Brass Neo-Stud Caps (#F2BE46), 2 = Braided Warm Hemp Rope (#DEC088)
    post_ys = [-8.1, -2.7, 2.7, 8.1]
    for sx in (-5.65, 5.65):
        post_tops = []
        for py in post_ys:
            bz = bridge_arch_z(py)
            ph = 2.65
            # Solid post seated into deck beam (starts bz - 0.35!)
            add_beveled_box(bm_r, Vector((sx, py, bz - 0.25 + ph * 0.5)), (0.64, 0.64, ph), bevel=0.07, mat_index=0)
            # Decorative wooden cap + golden brass Neo-Stud finial!
            add_beveled_box(bm_r, Vector((sx, py, bz + ph - 0.22)), (0.78, 0.78, 0.24), bevel=0.05, mat_index=0)
            add_beveled_prism(bm_r, Vector((sx, py, bz + ph - 0.02)), 0.26, 0.24, 0.16, sides=10, bevel=0.03, mat_index=1)
            post_tops.append(Vector((sx, py, bz + ph - 0.65)))

        # Twin sagging braided hemp rope spans (upper + lower rail) between consecutive posts!
        for k in range(len(post_tops) - 1):
            p0, p1 = post_tops[k], post_tops[k + 1]
            # Offset endpoints slightly inside posts so adjacent rope end-caps never share vertices!
            a0 = p0 + Vector((0,  0.08, 0))
            a1 = p1 + Vector((0, -0.08, 0))
            for (dz, sag) in ((0.0, 0.32), (-0.95, 0.26)):
                mid = (a0 + a1) * 0.5 + Vector((0, 0, dz - sag))
                r_pts = eval_catmull_rom([a0 + Vector((0, 0, dz)), mid, a1 + Vector((0, 0, dz))], samples_per_seg=3)
                add_watertight_tube(bm_r, r_pts, [0.11] * len(r_pts), segs=6, domed_ends=False, mat_index=2)

    obj_rails = make_obj_from_bm("Bridge_RailsAndRope", bm_r, col, smooth=True)
    obj_rails.data.materials.append(make_ao_mat("Mat_RailWood",  "#744625", "#381D0C", rough=0.56))
    obj_rails.data.materials.append(make_ao_mat("Mat_RailBrass", "#F4C147", "#9C6916", rough=0.28, coat=0.30))
    obj_rails.data.materials.append(make_ao_mat("Mat_RailRope",  "#E2C58E", "#8F7042", rough=0.76))
    bake_procedural_to_png(obj_rails, "Bridge_RailsAndRope_Albedo", res=512, samples=16, roughness=0.56, supersample=2)

    parts = [obj_deck, obj_rails]
    for p in parts:
        p.parent = root; p.matrix_parent_inverse = root.matrix_world.inverted()
    return root, parts


# ---------------------------------------------------------------------------
# MODEL B: Duo_Welcome_Arch (12.4 W x 2.6 D x 10.2 H Studs!)
# ---------------------------------------------------------------------------

def build_welcome_arch(col):
    root = bpy.data.objects.new("Duo_Welcome_Arch", None)
    root.empty_display_type = 'PLAIN_AXES'
    link_only(root, col)

    bm = bmesh.new()
    # 0 = Sandstone Plinths (#E0C69A), 1 = Walnut Timber Posts/Lintel (#744625), 2 = Golden Oak Trim (#DFA360), 3 = Brass (#F2BE46), 4 = Lush Vine/Leaf (#66CF5E)
    for sx in (-5.0, 5.0):
        # Wide stepped octagonal sandstone base (100% grounded at MIN Z = 0.0000!)
        add_beveled_prism(bm, Vector((sx, 0, 0.55)), 1.38, 1.20, 1.10, sides=8, yaw=math.pi/8, bevel=0.08, mat_index=0)
        # Stout chamfered vertical timber pillar (Z = 1.0 .. 8.8)
        add_beveled_box(bm, Vector((sx, 0, 4.90)), (1.12, 1.12, 7.80), bevel=0.10, mat_index=1)
        # Brass collar bands
        add_beveled_box(bm, Vector((sx, 0, 1.85)), (1.24, 1.24, 0.34), bevel=0.05, mat_index=3)
        add_beveled_box(bm, Vector((sx, 0, 8.15)), (1.24, 1.24, 0.34), bevel=0.05, mat_index=3)
        # Curved inward knee braces
        sgn_in = -1.0 if sx > 0 else 1.0
        add_beveled_box(bm, Vector((sx + sgn_in * 1.15, 0, 7.35)), (2.45, 0.54, 0.52), rot_euler=(0, sgn_in * math.radians(-42), 0), bevel=0.06, mat_index=2)
        # Top wooden cap + brass finial ball
        add_beveled_box(bm, Vector((sx, 0, 9.05)), (1.52, 1.52, 0.44), bevel=0.07, mat_index=2)
        add_ellipsoid(bm, Vector((sx, 0, 9.65)), (0.38, 0.38, 0.38), u_segs=8, v_segs=6, mat_index=3)

    # Chunky slightly arched overhead timber lintel beam + framed signboard backing!
    add_beveled_box(bm, Vector((0, 0, 8.85)), (11.6, 1.18, 0.88), bevel=0.09, mat_index=1)
    add_beveled_box(bm, Vector((0, 0, 9.62)), (8.6, 0.72, 1.92), bevel=0.09, mat_index=1)
    # Cozy pitched mini-roof cap over signboard with walnut ridge beam (ZERO coplanar black overlap!)
    add_beveled_box(bm, Vector((-2.48, 0, 10.82)), (4.85, 1.38, 0.34), rot_euler=(0, math.radians(-10), 0), bevel=0.06, mat_index=2)
    add_beveled_box(bm, Vector(( 2.48, 0, 10.82)), (4.85, 1.38, 0.34), rot_euler=(0, math.radians( 10), 0), bevel=0.06, mat_index=2)
    add_beveled_box(bm, Vector(( 0.00, 0, 11.24)), (0.52, 1.52, 0.44), bevel=0.06, mat_index=1)

    # Lush climbing vine wrapping the left pillar & cozy moss cushion atop left beam!
    v_pts = eval_catmull_rom([
        Vector((-5.62, -0.58, 1.15)), Vector((-4.38, -0.62, 3.20)),
        Vector((-4.35,  0.60, 5.40)), Vector((-5.62,  0.58, 7.45)), Vector((-4.85, -0.52, 8.85)),
    ], samples_per_seg=3)
    add_watertight_tube(bm, v_pts, [0.13] * len(v_pts), segs=5, domed_ends=True, mat_index=4)
    for idx in range(2, len(v_pts) - 1, 2):
        add_ellipsoid(bm, v_pts[idx] + Vector((0.28 * (1 if idx % 4 == 0 else -1), -0.22, 0.08)), (0.34, 0.24, 0.16), u_segs=6, v_segs=4, mat_index=4)

    for v in bm.verts:
        if v.co.z < 0.0:
            v.co.z = 0.0
    obj_arch = make_obj_from_bm("Arch_TimberAndStone", bm, col, smooth=True, weighted_normal=True)
    obj_arch.data.materials.append(make_ao_mat("Mat_ArchStone",  "#E0C69A", "#846848", rough=0.72))
    obj_arch.data.materials.append(make_ao_mat("Mat_ArchWalnut", "#744625", "#381D0C", rough=0.56))
    obj_arch.data.materials.append(make_ao_mat("Mat_ArchOak",    "#E3A662", "#8A5624", rough=0.54))
    obj_arch.data.materials.append(make_ao_mat("Mat_ArchBrass",  "#F4C147", "#9C6916", rough=0.28, coat=0.30))
    obj_arch.data.materials.append(make_ao_mat("Mat_ArchVine",   "#68D25F", "#2D7236", rough=0.46))
    bake_procedural_to_png(obj_arch, "Arch_TimberAndStone_Albedo", res=1024, samples=16, roughness=0.56, supersample=2)

    # Double-sided SignFace (slightly proud on both -Y and +Y faces -> ZERO coplanar z-fighting!)
    bm_s = bmesh.new()
    add_beveled_box(bm_s, Vector((0, 0, 9.62)), (7.85, 0.82, 1.38), bevel=0.04, mat_index=0)
    obj_sign = make_obj_from_bm("Arch_SignFace", bm_s, col, smooth=False)
    obj_sign.data.materials.append(make_ao_mat("Mat_ArchSignCream", "#FAF1D6", "#C4B48C", rough=0.60, ao_dist=0.5))
    bake_procedural_to_png(obj_sign, "Arch_SignFace_Albedo", res=512, samples=12, roughness=0.60, supersample=2)

    parts = [obj_arch, obj_sign]
    for p in parts:
        p.parent = root; p.matrix_parent_inverse = root.matrix_world.inverted()
    return root, parts


def audit_and_export(name, root, parts):
    bpy.context.view_layer.update()
    tot_t, tot_nm, tot_za = 0, 0, 0
    min_z = 1e9
    for obj in parts:
        bm = bmesh.new(); bm.from_mesh(obj.data); bmesh.ops.triangulate(bm, faces=bm.faces)
        tot_t += len(bm.faces); tot_nm += sum(1 for e in bm.edges if not e.is_manifold); tot_za += sum(1 for f in bm.faces if f.calc_area() < 1e-8)
        bm.free()
        for v in obj.data.vertices:
            min_z = min(min_z, (obj.matrix_world @ v.co).z)
    print(f"[AUDIT] {name:22s} | Tris: {tot_t:5d} | NonManifold: {tot_nm} | ZeroArea: {tot_za} | MIN Z: {min_z:.4f}")
    assert tot_nm == 0 and tot_za == 0 and abs(min_z) < 0.01

    bpy.ops.object.select_all(action='DESELECT')
    root.select_set(True)
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT_DIR, f"{name}.glb"), export_format='GLB', use_selection=True, export_apply=True, export_yup=True)
    fbx_p = os.path.join(OUT_DIR, f"{name}.fbx")
    bpy.ops.export_scene.fbx(
        filepath=fbx_p, use_selection=True, apply_scale_options='FBX_SCALE_UNITS',
        axis_forward='-Z', axis_up='Y', bake_anim=False, add_leaf_bones=False,
        path_mode='COPY', embed_textures=True,
    )
    return fbx_p


def verify_fbx(fbx_path, expected_meshes):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fbx_path)
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    tex_ok = sum(1 for m in meshes if any(n.type == 'TEX_IMAGE' and n.image is not None for mat in m.data.materials if mat and mat.node_tree for n in mat.node_tree.nodes))
    min_z = min((m.matrix_world @ v.co).z for m in meshes for v in m.data.vertices)
    print(f"[FBX VERIFY] {os.path.basename(fbx_path)} | Meshes with Texture: {tex_ok}/{len(meshes)} | MIN Z: {min_z:.4f}")
    assert tex_ok == len(meshes) and len(meshes) == expected_meshes
    assert abs(min_z) < 0.01


def main():
    clear_scene()
    col = get_or_create_collection("Cozy_Wooden_Bridge_Kit")
    b_root, b_parts = build_bridge_section(col)
    a_root, a_parts = build_welcome_arch(col)

    # Export each model cleanly at origin (0,0,0)!
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "Cozy_Wooden_Bridge_Kit.blend"))
    fbx_b = audit_and_export("Cozy_Bridge_Section", b_root, b_parts)
    fbx_a = audit_and_export("Duo_Welcome_Arch", a_root, a_parts)

    # Assemble scenic QC showcase (Arch framing the Bridge entrance + Baby T-Rex crossing!)
    a_root.location = Vector((0.0, -9.6, 0.0))
    studio_col = get_or_create_collection("QC_Studio")
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 44
    scene.cycles.use_denoising = True; scene.render.resolution_x = 1080; scene.render.resolution_y = 860
    scene.render.image_settings.file_format = 'PNG'; scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
    world = bpy.data.worlds.new("QC_World"); scene.world = world
    bg = world.node_tree.nodes.get("Background"); bg.inputs["Color"].default_value = hex_rgba("#D6EEFA"); bg.inputs["Strength"].default_value = 0.92
    bm_f = bmesh.new(); bmesh.ops.create_grid(bm_f, x_segments=1, y_segments=1, size=90.0)
    bmesh.ops.translate(bm_f, verts=bm_f.verts, vec=Vector((0, 0, -0.002)))
    mf = bpy.data.materials.new("QC_WaterFloor"); mf.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = hex_rgba("#32A9CC")
    obj_f = make_obj_from_bm("QC_Water", bm_f, studio_col, smooth=False); obj_f.data.materials.append(mf)

    def add_light(name, loc, tgt, energy, size, col_hex):
        ld = bpy.data.lights.new(name, type='AREA'); ld.energy = energy; ld.size = size; ld.color = hex_rgba(col_hex)[:3]
        lo = bpy.data.objects.new(name, ld); lo.location = Vector(loc)
        lo.rotation_euler = (Vector(tgt) - lo.location).to_track_quat('-Z', 'Y').to_euler()
        link_only(lo, studio_col)

    c = (0.0, -2.0, 4.0)
    add_light("Key",  (-20.0, -26.0, 24.0), c, 10500, 16.0, "#FFF6E3")
    add_light("Fill", ( 22.0, -14.0, 15.0), c,  4200, 18.0, "#DCF0FF")
    add_light("Rim",  (  8.0,  24.0, 18.0), c,  6000, 14.0, "#FFE9C8")

    if os.path.exists(TREX_BLEND):
        with bpy.data.libraries.load(TREX_BLEND, link=False) as (df, dt):
            if "Baby_TRex_Gardener" in df.collections:
                dt.collections = ["Baby_TRex_Gardener"]
        for ca in dt.collections:
            if ca:
                scene.collection.children.link(ca)
                for o in ca.objects:
                    if o.parent is None:
                        o.location = Vector((0.0, -2.0, bridge_arch_z(-2.0) + 0.16))
                        o.rotation_euler = Euler((0.0, 0.0, math.radians(-18.0)), 'XYZ')

    cam_d = bpy.data.cameras.new("QC_Cam"); cam_obj = bpy.data.objects.new("QC_Cam", cam_d)
    link_only(cam_obj, studio_col); scene.camera = cam_obj
    cam_obj.data.lens = 38; cam_obj.location = Vector((-16.5, -26.5, 10.2))
    cam_obj.rotation_euler = (Vector((0.0, -2.5, 4.2)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(QC_DIR, "01_bridge_arch_hero_v1.png")
    bpy.ops.render.render(write_still=True)

    cam_obj.location = Vector((19.5, -8.5, 8.2))
    cam_obj.rotation_euler = (Vector((0.0, -2.0, 3.6)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(QC_DIR, "02_bridge_side_arch_v1.png")
    bpy.ops.render.render(write_still=True)

    verify_fbx(fbx_b, 2)
    verify_fbx(fbx_a, 2)
    print("[DONE] Asset #10 Cozy_Wooden_Bridge_Kit v1 COMPLETE!")


if __name__ == "__main__":
    main()
