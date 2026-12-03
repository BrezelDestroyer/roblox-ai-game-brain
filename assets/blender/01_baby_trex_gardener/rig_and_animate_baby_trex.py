"""
DUO DINO SANCTUARY — Asset #01: Baby_TRex_Gardener Rigging, 5 Animations, QC & MP4 Showcase
Engine: Blender 5.3.0 (Headless Python)

Pipeline:
  1. Loads QC-passed v4 Master `Baby_TRex_Gardener.blend` (preserving all 3 packed textures!)
  2. Creates 13-bone Roblox-safe Armature (`Bone_*` prefix — NEVER collides with MeshPart names!)
  3. Applies smooth analytical vertex skinning + weight smoothing + rigid accessory binding
  4. Authors 5 full-personality animations (24 fps):
       - Idle       (60 frames = 2.5s seamless loop)
       - Walk       (24 frames = 1.0s bouncy waddle loop)
       - Watering   (72 frames = 3.0s signature pouring action + fast happy tail wag)
       - Happy_Jump (48 frames = 2.0s anticipation -> spring jump -> hat pop -> cushioned landing)
       - Sleep      (72 frames = 3.0s cozy seated nap + slow deep breathing)
  5. Renders 6-panel Key-Pose QC Sheet (`qc_anim_poses.png`) for visual inspection
  6. Exports Roblox-Studio-ready files:
       - `Baby_TRex_Gardener_Rigged.blend` (all 5 Actions preserved with fake_user)
       - `Baby_TRex_Gardener_Rigged.fbx` & `.glb` (rest pose rigged character, 3 embedded textures)
       - `animations/anim_01_Idle.fbx` .. `anim_05_Sleep.fbx` (clean per-clip Roblox Animation Editor FBXs)
  7. Renders smooth 960x720 24fps H.264 MP4 showcase playing all 5 animations back-to-back with
     live floating 3D title banner, animated watering drops (Watering), and cozy Zzz (Sleep)!
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_BLEND = os.path.join(OUT_DIR, "Baby_TRex_Gardener.blend")
ANIM_DIR = os.path.join(OUT_DIR, "animations")
QC_DIR = os.path.join(OUT_DIR, "qc_renders")
os.makedirs(ANIM_DIR, exist_ok=True)
os.makedirs(QC_DIR, exist_ok=True)

RENDER_MP4 = "--render-mp4" in sys.argv
EXPORT_FBX = "--export" in sys.argv or RENDER_MP4


# ---------------------------------------------------------------------------
# Color & Helper Utilities
# ---------------------------------------------------------------------------

def srgb_to_linear(c):
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def hex_rgba(hex_str, alpha=1.0):
    h = hex_str.lstrip('#')
    return (
        srgb_to_linear(int(h[0:2], 16) / 255.0),
        srgb_to_linear(int(h[2:4], 16) / 255.0),
        srgb_to_linear(int(h[4:6], 16) / 255.0),
        alpha,
    )


def set_active(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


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


def smoothstep(edge0, edge1, x):
    if edge1 == edge0:
        return 1.0 if x >= edge1 else 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def pt_seg_dist(p, a, b):
    ab = b - a
    l2 = ab.length_squared
    if l2 < 1e-8:
        return (p - a).length, 0.0
    t = max(0.0, min(1.0, (p - a).dot(ab) / l2))
    proj = a + ab * t
    return (p - proj).length, t


# ---------------------------------------------------------------------------
# 1. Build 13-Bone Roblox-Safe Armature (`Bone_*` prefix)
# ---------------------------------------------------------------------------

BONE_SPECS = [
    # (name, parent, head, tail)
    ("Bone_Root",        None,          (0.00,  0.00, 0.00), (0.00,  0.00, 0.36)),
    ("Bone_Pelvis",      "Bone_Root",   (0.00,  0.04, 0.68), (0.00, -0.02, 0.96)),
    ("Bone_Torso",       "Bone_Pelvis", (0.00, -0.02, 0.96), (0.00, -0.15, 1.40)),
    ("Bone_Neck",        "Bone_Torso",  (0.00, -0.15, 1.40), (0.00, -0.24, 1.72)),
    ("Bone_Head",        "Bone_Neck",   (0.00, -0.24, 1.72), (0.00, -0.58, 2.24)),
    ("Bone_Hat",         "Bone_Head",   (0.02, -0.19, 2.44), (0.02, -0.19, 2.82)),
    ("Bone_Arm_L",       "Bone_Torso",  (0.36, -0.22, 1.10), (0.26, -0.78, 0.78)),
    ("Bone_Arm_R",       "Bone_Torso",  (-0.36, -0.22, 1.10), (-0.22, -0.78, 0.78)),
    ("Bone_WateringCan", "Bone_Torso",  (0.02, -0.82, 0.78), (0.02, -1.24, 0.90)),
    ("Bone_Tail_1",      "Bone_Pelvis", (0.00,  0.30, 0.67), (0.00,  0.72, 0.66)),
    ("Bone_Tail_2",      "Bone_Tail_1", (0.00,  0.72, 0.66), (0.00,  1.06, 0.74)),
    ("Bone_Tail_3",      "Bone_Tail_2", (0.00,  1.06, 0.74), (0.00,  1.40, 0.98)),
    ("Bone_Leg_L",       "Bone_Pelvis", (0.40,  0.06, 0.62), (0.40, -0.06, 0.05)),
    ("Bone_Leg_R",       "Bone_Pelvis", (-0.40, 0.06, 0.62), (-0.40, -0.06, 0.05)),
]


def build_armature(col):
    arm_data = bpy.data.armatures.new("Baby_TRex_Armature")
    arm_data.display_type = 'OCTAHEDRAL'
    arm_obj = bpy.data.objects.new("Baby_TRex_Armature", arm_data)
    link_only(arm_obj, col)
    set_active(arm_obj)

    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm_data.edit_bones
    created = {}
    for name, parent_name, head, tail in BONE_SPECS:
        b = eb.new(name)
        b.head = Vector(head)
        b.tail = Vector(tail)
        b.use_deform = True
        if parent_name is not None:
            b.parent = created[parent_name]
            b.use_connect = False
        created[name] = b

    bpy.ops.object.mode_set(mode='OBJECT')
    # Set all pose bones to XYZ Euler for clean Roblox FBX animation curves
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = 'XYZ'
    return arm_obj


# ---------------------------------------------------------------------------
# 2. Smooth Analytical Vertex Weighting + Rigid Accessory Binding
# ---------------------------------------------------------------------------

def bind_mesh_to_armature(obj, arm_obj):
    # Clear old empty parent & parent directly to armature for clean Roblox FBX SkinnedMesh
    world_mat = obj.matrix_world.copy()
    obj.parent = arm_obj
    obj.matrix_parent_inverse = arm_obj.matrix_world.inverted()
    obj.matrix_world = world_mat

    # Remove old armature modifiers / vertex groups
    for m in list(obj.modifiers):
        if m.type == 'ARMATURE':
            obj.modifiers.remove(m)
    obj.vertex_groups.clear()

    mod = obj.modifiers.new(name="Armature", type='ARMATURE')
    mod.object = arm_obj
    mod.use_vertex_groups = True

    vgs = {}
    for name, _, _, _ in BONE_SPECS:
        vgs[name] = obj.vertex_groups.new(name=name)
    return vgs


def assign_rigid_weights(obj, arm_obj, bone_name):
    vgs = bind_mesh_to_armature(obj, arm_obj)
    all_idx = [v.index for v in obj.data.vertices]
    vgs[bone_name].add(all_idx, 1.0, 'REPLACE')


def skin_all_meshes(arm_obj, mesh_objs):
    # Remove old plain-axis root Empty if present (Armature IS the Roblox Rig Root!)
    old_root = bpy.data.objects.get("Baby_TRex_Gardener")
    if old_root and old_root.type == 'EMPTY':
        for c in list(old_root.children):
            mw = c.matrix_world.copy()
            c.parent = None
            c.matrix_world = mw
        bpy.data.objects.remove(old_root, do_unlink=True)

    # Rename armature cleanly so Roblox imports the Model named `Baby_TRex_Gardener`
    arm_obj.name = "Baby_TRex_Gardener"

    for obj in mesh_objs:
        name = obj.name
        if name in ("Dino_Eyes", "Dino_EyeDetails"):
            assign_rigid_weights(obj, arm_obj, "Bone_Head")
        elif name in ("Gardener_Hat", "Gardener_HatTrim"):
            assign_rigid_weights(obj, arm_obj, "Bone_Hat")
        elif name in ("Gardener_Bandana", "Bandana_Clasp"):
            assign_rigid_weights(obj, arm_obj, "Bone_Neck")
        elif name == "WateringCan":
            assign_rigid_weights(obj, arm_obj, "Bone_WateringCan")
        elif name == "Dino_ClawsAndTeeth":
            vgs = bind_mesh_to_armature(obj, arm_obj)
            for v in obj.data.vertices:
                p = obj.matrix_world @ v.co
                if p.z > 1.45:
                    b = "Bone_Head"
                elif p.z > 0.45:
                    b = "Bone_Arm_L" if p.x > 0.0 else "Bone_Arm_R"
                else:
                    b = "Bone_Leg_L" if p.x > 0.0 else "Bone_Leg_R"
                vgs[b].add([v.index], 1.0, 'REPLACE')
        elif name == "Dino_DorsalPlates":
            # Assign each connected plate island rigidly so plates never warp like jelly!
            vgs = bind_mesh_to_armature(obj, arm_obj)
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bm.verts.ensure_lookup_table()
            visited = set()
            for v in bm.verts:
                if v.index in visited:
                    continue
                # Flood-fill connected component
                stack = [v]
                comp = []
                while stack:
                    cur = stack.pop()
                    if cur.index in visited:
                        continue
                    visited.add(cur.index)
                    comp.append(cur)
                    for e in cur.link_edges:
                        other = e.other_vert(cur)
                        if other.index not in visited:
                            stack.append(other)
                center = sum((obj.matrix_world @ cv.co for cv in comp), Vector()) / len(comp)
                if center.z > 1.55:
                    b = "Bone_Head"
                elif center.y < 0.60:
                    b = "Bone_Torso"
                elif center.y < 0.85:
                    b = "Bone_Tail_1"
                elif center.y < 1.10:
                    b = "Bone_Tail_2"
                else:
                    b = "Bone_Tail_3"
                vgs[b].add([cv.index for cv in comp], 1.0, 'REPLACE')
            bm.free()
        elif name == "Dino_Body":
            skin_dino_body_smooth(obj, arm_obj)


def skin_dino_body_smooth(dino_obj, arm_obj):
    """
    Deterministic smooth anatomical skinning for Dino_Body:
    - Face/skull (z > 1.66) locked strictly 100% to Bone_Head so eyes/teeth NEVER drift!
    - Smooth cosine transitions across neck, hips, shoulders, and 3-segment tail!
    - Followed by Blender vertex_group_smooth (except locked face) + normalize_all!
    """
    vgs = bind_mesh_to_armature(dino_obj, arm_obj)

    arm_l_a, arm_l_b = Vector((0.36, -0.22, 1.10)), Vector((0.26, -0.78, 0.78))
    arm_r_a, arm_r_b = Vector((-0.36, -0.22, 1.10)), Vector((-0.22, -0.78, 0.78))
    leg_l_a, leg_l_b = Vector((0.40, 0.06, 0.56)), Vector((0.40, -0.10, 0.06))
    leg_r_a, leg_r_b = Vector((-0.40, 0.06, 0.56)), Vector((-0.40, -0.10, 0.06))

    locked_head_verts = []

    for v in dino_obj.data.vertices:
        p = dino_obj.matrix_world @ v.co
        w = {}

        # 1) Head & Neck (z >= 1.38)
        if p.z >= 1.66:
            w["Bone_Head"] = 1.0
            locked_head_verts.append(v.index)
        elif p.z >= 1.36:
            # Smooth Torso -> Neck -> Head transition
            if p.z >= 1.52:
                t = smoothstep(1.52, 1.66, p.z)
                w["Bone_Head"] = t
                w["Bone_Neck"] = 1.0 - t
            else:
                t = smoothstep(1.36, 1.52, p.z)
                w["Bone_Neck"] = t
                w["Bone_Torso"] = 1.0 - t
        else:
            # 2) Check Arms (distinct lateral forward capsules protruding from upper chest)
            dl, tl = pt_seg_dist(p, arm_l_a, arm_l_b)
            dr, tr = pt_seg_dist(p, arm_r_a, arm_r_b)
            # Arm membership: close to arm bone segment & outside central torso core
            arm_l_w = 0.0
            arm_r_w = 0.0
            if p.x > 0.14 and p.y < -0.24 and 0.58 < p.z < 1.28 and dl < 0.22:
                # Ramp cleanly from shoulder (tl=0.0..0.32) to full arm
                arm_l_w = smoothstep(0.05, 0.34, tl) * (1.0 - smoothstep(0.14, 0.22, dl))
            if p.x < -0.14 and p.y < -0.24 and 0.58 < p.z < 1.28 and dr < 0.22:
                arm_r_w = smoothstep(0.05, 0.34, tr) * (1.0 - smoothstep(0.14, 0.22, dr))

            # 3) Check Legs (below hip z < 0.68, away from tail)
            leg_l_w = 0.0
            leg_r_w = 0.0
            if p.z < 0.66 and p.y < 0.44:
                if p.x > 0.05:
                    d_ll, _ = pt_seg_dist(p, leg_l_a, leg_l_b)
                    # Feet/ankles (z < 0.44) are 100% leg; upper thigh blends softly with Pelvis
                    leg_l_w = (1.0 - smoothstep(0.42, 0.66, p.z)) * smoothstep(0.06, 0.20, p.x)
                    if p.z < 0.36:
                        leg_l_w = 1.0
                elif p.x < -0.05:
                    leg_r_w = (1.0 - smoothstep(0.42, 0.66, p.z)) * smoothstep(0.06, 0.20, -p.x)
                    if p.z < 0.36:
                        leg_r_w = 1.0

            # 4) Check Tail (sweeping backward y > 0.30)
            tail_w = 0.0
            if p.y > 0.30 and p.z < 1.15:
                tail_w = smoothstep(0.30, 0.52, p.y)

            # Combine cleanly
            if leg_l_w > 0.99:
                w["Bone_Leg_L"] = 1.0
            elif leg_r_w > 0.99:
                w["Bone_Leg_R"] = 1.0
            else:
                limb_total = min(1.0, arm_l_w + arm_r_w + leg_l_w + leg_r_w + tail_w)
                rem = max(0.0, 1.0 - limb_total)

                if arm_l_w > 0.0:
                    w["Bone_Arm_L"] = arm_l_w
                if arm_r_w > 0.0:
                    w["Bone_Arm_R"] = arm_r_w
                if leg_l_w > 0.0:
                    w["Bone_Leg_L"] = leg_l_w
                if leg_r_w > 0.0:
                    w["Bone_Leg_R"] = leg_r_w
                if tail_w > 0.0:
                    # Distribute across 3 overlapping tail bones smoothly!
                    if p.y < 0.72:
                        t12 = smoothstep(0.56, 0.72, p.y)
                        w["Bone_Tail_1"] = tail_w * (1.0 - t12 * 0.5)
                        w["Bone_Tail_2"] = tail_w * (t12 * 0.5)
                    elif p.y < 1.06:
                        t23 = smoothstep(0.72, 1.06, p.y)
                        w["Bone_Tail_1"] = tail_w * (1.0 - smoothstep(0.72, 0.86, p.y)) * 0.5
                        w["Bone_Tail_3"] = tail_w * smoothstep(0.92, 1.06, p.y) * 0.5
                        w["Bone_Tail_2"] = max(0.0, tail_w - w["Bone_Tail_1"] - w["Bone_Tail_3"])
                    else:
                        t3 = smoothstep(1.06, 1.18, p.y)
                        w["Bone_Tail_2"] = tail_w * (1.0 - t3) * 0.5
                        w["Bone_Tail_3"] = tail_w - w["Bone_Tail_2"]

                if rem > 0.0:
                    # Pelvis <-> Torso vertical blend
                    t_torso = smoothstep(0.78, 1.08, p.z)
                    w["Bone_Torso"] = rem * t_torso
                    w["Bone_Pelvis"] = rem * (1.0 - t_torso)

        # Normalize & assign
        s = sum(w.values())
        if s < 1e-6:
            w = {"Bone_Pelvis": 1.0}
            s = 1.0
        for bname, val in w.items():
            if val / s > 0.001:
                vgs[bname].add([v.index], val / s, 'REPLACE')

    # Pure-Python Laplacian vertex-weight smoothing (zero context errors, ultra-smooth joints!)
    bm_sm = bmesh.new()
    bm_sm.from_mesh(dino_obj.data)
    bm_sm.verts.ensure_lookup_table()
    adj = [[e.other_vert(v).index for e in v.link_edges] for v in bm_sm.verts]
    bm_sm.free()

    locked_set = set(locked_head_verts)
    bone_names = [b[0] for b in BONE_SPECS]
    n_verts = len(dino_obj.data.vertices)

    # Read current weights into dict-per-vert
    cur_w = []
    for vi in range(n_verts):
        d = {}
        for g in dino_obj.data.vertices[vi].groups:
            d[dino_obj.vertex_groups[g.group].name] = g.weight
        cur_w.append(d)

    # 4 smooth Laplacian passes (keeping locked head vertices 100% rigid on Bone_Head!)
    for _ in range(4):
        nxt_w = []
        for vi in range(n_verts):
            if vi in locked_set or not adj[vi]:
                nxt_w.append(cur_w[vi])
                continue
            acc = {}
            # Self weight 0.5 + average of edge neighbors 0.5
            for k, val in cur_w[vi].items():
                acc[k] = acc.get(k, 0.0) + val * 0.5
            inv_n = 0.5 / len(adj[vi])
            for nb in adj[vi]:
                for k, val in cur_w[nb].items():
                    acc[k] = acc.get(k, 0.0) + val * inv_n
            # Keep max 4 influences (Roblox SkinnedMesh max 4 bones per vertex!) & normalize!
            top4 = sorted(acc.items(), key=lambda kv: kv[1], reverse=True)[:4]
            tot = sum(val for _, val in top4) or 1.0
            nxt_w.append({k: val / tot for k, val in top4 if val / tot > 0.005})
        cur_w = nxt_w

    # Write smoothed, normalized <=4-bone weights back (100% Roblox SkinnedMesh compliant!)
    for vg in dino_obj.vertex_groups:
        vg.remove(list(range(n_verts)))
    for vi, wd in enumerate(cur_w):
        tot = sum(wd.values()) or 1.0
        for bname, val in wd.items():
            vgs[bname].add([vi], val / tot, 'REPLACE')


# ---------------------------------------------------------------------------
# 3. Exact World-Space Pose Helper (Zero Gimbal Mystery!)
# ---------------------------------------------------------------------------

def clear_pose(arm_obj):
    for pb in arm_obj.pose.bones:
        pb.location = Vector((0, 0, 0))
        pb.rotation_euler = Euler((0, 0, 0), 'XYZ')
        pb.scale = Vector((1, 1, 1))


def set_bone_world(arm_obj, bone_name, rx_deg=0.0, ry_deg=0.0, rz_deg=0.0, loc_world=(0.0, 0.0, 0.0), scale=(1.0, 1.0, 1.0)):
    """
    Applies intuitive world-space rotation (degrees) and translation around the bone's own pivot!
      +rx_deg : pitch UP / tilt nose UP (since front = -Y, right-hand rule around +X tilts -Y toward -Z?
                Wait: check cross(+X, -Y) = -Z! So +X rotation tilts -Y DOWN and +Z toward +Y!
                Let's define our convention explicitly:
                  pitch_up > 0 tilts FRONT (-Y) UPWARD (+Z) -> world Euler X = -radians(pitch_up)!)
    To keep animations 100% intuitive & bug-free, rx_deg IS `pitch_up_deg` (+ = nose/front UP, - = nose/front DOWN)!
      ry_deg : + = lean character's LEFT (+X) DOWN / tilt head right
      rz_deg : + = turn character's nose toward character's RIGHT (-X) / counter-clockwise from top
    """
    pb = arm_obj.pose.bones[bone_name]
    R = pb.bone.matrix_local.to_3x3()
    # Right-hand rule: rotating around +X by -theta moves (0, -1, 0) -> (0, -cos, +sin) = UP!
    W_rot = Euler((-math.radians(rx_deg), math.radians(ry_deg), math.radians(rz_deg)), 'XYZ').to_matrix()
    L_rot = R.transposed() @ W_rot @ R
    pb.rotation_mode = 'XYZ'
    pb.rotation_euler = L_rot.to_euler('XYZ')
    pb.location = R.transposed() @ Vector(loc_world)
    pb.scale = Vector(scale)


def key_all_bones(arm_obj, frame):
    for pb in arm_obj.pose.bones:
        pb.keyframe_insert(data_path="location", frame=frame)
        pb.keyframe_insert(data_path="rotation_euler", frame=frame)
        pb.keyframe_insert(data_path="scale", frame=frame)


# ---------------------------------------------------------------------------
# 4. Author All 5 Charming Animations (Evaluated smoothly per frame!)
# ---------------------------------------------------------------------------

def eval_idle(arm_obj, t):
    """t in [0, 1] seamless cozy breathing + curious head tilt + gentle S-wave tail wag."""
    clear_pose(arm_obj)
    w1 = math.sin(2.0 * math.pi * t)
    w2 = math.sin(4.0 * math.pi * t)

    # Gentle cozy breathing bob
    set_bone_world(arm_obj, "Bone_Pelvis", rx_deg=w1 * 1.5, loc_world=(0, 0, w1 * 0.022))
    set_bone_world(arm_obj, "Bone_Torso",  rx_deg=w1 * 2.8)
    set_bone_world(arm_obj, "Bone_Neck",   rx_deg=-w1 * 1.5, ry_deg=math.sin(2.0 * math.pi * t - 0.5) * 2.5)
    # Curious warm head tilt & tiny look around
    set_bone_world(
        arm_obj, "Bone_Head",
        rx_deg=math.sin(2.0 * math.pi * t - 0.4) * 3.0,
        ry_deg=math.sin(2.0 * math.pi * t) * 5.5,
        rz_deg=math.sin(2.0 * math.pi * t - 0.3) * 6.0,
    )
    # Subtle delayed hat bob
    set_bone_world(arm_obj, "Bone_Hat", rx_deg=math.sin(2.0 * math.pi * t - 1.1) * 2.5, ry_deg=math.sin(2.0 * math.pi * t - 0.8) * 2.0)

    # Overlapping S-wave happy tail wag (2 wags per 2.5s cycle)
    set_bone_world(arm_obj, "Bone_Tail_1", rx_deg=w2 * 2.5, rz_deg=math.sin(4.0 * math.pi * t) * 8.0)
    set_bone_world(arm_obj, "Bone_Tail_2", rx_deg=w2 * 2.0, rz_deg=math.sin(4.0 * math.pi * t - 0.7) * 12.0)
    set_bone_world(arm_obj, "Bone_Tail_3", rx_deg=w2 * 1.5, rz_deg=math.sin(4.0 * math.pi * t - 1.4) * 16.0)

    # Tiny cozy watering can sway with breathing (arms stay glued!)
    can_sway = w1 * 2.5
    set_bone_world(arm_obj, "Bone_WateringCan", rx_deg=can_sway, loc_world=(0, 0, w1 * 0.012))
    set_bone_world(arm_obj, "Bone_Arm_L", rx_deg=can_sway * 0.8)
    set_bone_world(arm_obj, "Bone_Arm_R", rx_deg=can_sway * 0.8)

    # Keep feet subtly planted against tiny pelvis breathing
    set_bone_world(arm_obj, "Bone_Leg_L", rx_deg=-w1 * 1.5, loc_world=(0, 0, -w1 * 0.022))
    set_bone_world(arm_obj, "Bone_Leg_R", rx_deg=-w1 * 1.5, loc_world=(0, 0, -w1 * 0.022))


def eval_walk(arm_obj, t):
    """t in [0, 1] adorable bouncy waddling baby dino walk cycle — strictly MIN_Z >= 0.000!"""
    clear_pose(arm_obj)
    phase = 2.0 * math.pi * t
    s = math.sin(phase)
    c = math.cos(phase)
    bounce = abs(math.sin(phase))  # Double-frequency joyful bounce on each step!

    # Pelvis: cheerful double bounce + toddler side waddle + slight yaw (always above rest height!)
    pelvis_dz = 0.042 + bounce * 0.068
    set_bone_world(arm_obj, "Bone_Pelvis", rx_deg=-4.0 + bounce * 3.0, ry_deg=s * 5.0, rz_deg=-s * 5.0, loc_world=(0, 0, pelvis_dz))
    set_bone_world(arm_obj, "Bone_Torso",  rx_deg=-3.5 + math.sin(2.0 * phase - 0.4) * 3.0, ry_deg=-s * 3.5, rz_deg=s * 4.0)
    set_bone_world(arm_obj, "Bone_Neck",   rx_deg=3.0)
    set_bone_world(arm_obj, "Bone_Head",   rx_deg=4.0 + math.sin(2.0 * phase - 0.8) * 3.5, ry_deg=-s * 4.0, rz_deg=-s * 3.0)
    set_bone_world(arm_obj, "Bone_Hat",    rx_deg=math.sin(2.0 * phase - 1.4) * 4.5, loc_world=(0, 0, max(0.0, math.sin(2.0 * phase - 1.1)) * 0.025))

    # Alternating waddle footsteps — lift foot clearly on swing + compensate pitch toe/heel dip so MIN_Z >= 0!
    # Left leg forward when s > 0, right leg forward when s < 0
    stride_deg = 18.0
    toe_clear = abs(s) * 0.062  # Compensates stiff-foot toe/heel rotation dip
    lift_l = max(0.0, c) * 0.12 + toe_clear
    lift_r = max(0.0, -c) * 0.12 + toe_clear
    # Counteract pelvis roll drop on whichever side dips down
    roll_comp_l = max(0.0, s) * 0.036
    roll_comp_r = max(0.0, -s) * 0.036
    set_bone_world(arm_obj, "Bone_Leg_L", rx_deg=s * stride_deg, ry_deg=-s * 4.0, loc_world=(0, -s * 0.035, lift_l + roll_comp_l - pelvis_dz * 0.42))
    set_bone_world(arm_obj, "Bone_Leg_R", rx_deg=-s * stride_deg, ry_deg=-s * 4.0, loc_world=(0, s * 0.035, lift_r + roll_comp_r - pelvis_dz * 0.42))

    # Energetic joyful overlapping tail counter-wag
    set_bone_world(arm_obj, "Bone_Tail_1", rx_deg=4.0 + bounce * 3.0, rz_deg=-s * 14.0)
    set_bone_world(arm_obj, "Bone_Tail_2", rx_deg=3.0, rz_deg=-math.sin(phase - 0.65) * 18.0)
    set_bone_world(arm_obj, "Bone_Tail_3", rx_deg=2.0, rz_deg=-math.sin(phase - 1.30) * 22.0)

    # Cozy watering can bounces in lockstep with paws!
    can_b = math.sin(2.0 * phase - 0.6)
    set_bone_world(arm_obj, "Bone_WateringCan", rx_deg=can_b * 4.5, ry_deg=s * 3.0, loc_world=(0, 0, can_b * 0.018))
    set_bone_world(arm_obj, "Bone_Arm_L", rx_deg=can_b * 4.0)
    set_bone_world(arm_obj, "Bone_Arm_R", rx_deg=can_b * 4.0)


def eval_watering(arm_obj, t):
    """t in [0, 1] signature Gardener pouring animation (3.0s): lean, lift can, 2 happy pours, excited tail wag!"""
    clear_pose(arm_obj)
    # Envelope: smoothly enters pouring pose [0.0..0.22], holds & pours [0.22..0.78], returns [0.78..1.0]
    env = smoothstep(0.0, 0.22, t) * (1.0 - smoothstep(0.78, 1.0, t))
    # Two adorable gentle pouring dips during the hold phase!
    pour_pulse = 0.0
    if 0.20 < t < 0.80:
        u = (t - 0.20) / 0.60
        pour_pulse = math.sin(2.0 * math.pi * 2.0 * u) * 0.5 + 0.5  # 2 smooth dips!

    # Eager forward gardener lean
    pelvis_dz = -0.025 * env
    set_bone_world(arm_obj, "Bone_Pelvis", rx_deg=-4.5 * env, loc_world=(0, -0.04 * env, pelvis_dz))
    set_bone_world(arm_obj, "Bone_Torso",  rx_deg=-10.0 * env - pour_pulse * 4.0 * env)
    set_bone_world(arm_obj, "Bone_Neck",   rx_deg=-3.0 * env)
    # Looks lovingly down at the plants with a sweet curious head tilt!
    set_bone_world(
        arm_obj, "Bone_Head",
        rx_deg=-11.0 * env - pour_pulse * 3.0 * env,
        ry_deg=7.5 * env,
        rz_deg=4.5 * env,
    )
    set_bone_world(arm_obj, "Bone_Hat", rx_deg=-3.5 * env - pour_pulse * 2.5 * env, ry_deg=3.0 * env)

    # Coordinated 2-hand watering can lift & forward pour tilt (paws stay snugly locked onto the can!)
    can_lift_z = 0.11 * env + pour_pulse * 0.025 * env
    can_fwd_y = -0.09 * env - pour_pulse * 0.03 * env
    can_pitch = -20.0 * env - pour_pulse * 12.0 * env  # Tilts spout downward to pour!
    set_bone_world(arm_obj, "Bone_WateringCan", rx_deg=can_pitch, ry_deg=-4.0 * env, loc_world=(0, can_fwd_y, can_lift_z))
    # Arms rotate upward/forward smoothly to follow can lift & tilt!
    arm_pitch = 16.0 * env - pour_pulse * 4.5 * env
    set_bone_world(arm_obj, "Bone_Arm_L", rx_deg=arm_pitch, loc_world=(0, can_fwd_y * 0.45, can_lift_z * 0.35))
    set_bone_world(arm_obj, "Bone_Arm_R", rx_deg=arm_pitch, loc_world=(0, can_fwd_y * 0.45, can_lift_z * 0.35))

    # Fast excited happy tail wag while watering! (5 wags!)
    wag_phase = 2.0 * math.pi * 5.0 * t
    wag_amp = 0.4 + 0.6 * env
    set_bone_world(arm_obj, "Bone_Tail_1", rx_deg=10.0 * env, rz_deg=math.sin(wag_phase) * 14.0 * wag_amp)
    set_bone_world(arm_obj, "Bone_Tail_2", rx_deg=8.0 * env,  rz_deg=math.sin(wag_phase - 0.6) * 20.0 * wag_amp)
    set_bone_world(arm_obj, "Bone_Tail_3", rx_deg=6.0 * env,  rz_deg=math.sin(wag_phase - 1.2) * 26.0 * wag_amp)

    # Feet stay firmly grounded!
    set_bone_world(arm_obj, "Bone_Leg_L", rx_deg=4.5 * env, loc_world=(0, 0.04 * env, -pelvis_dz))
    set_bone_world(arm_obj, "Bone_Leg_R", rx_deg=4.5 * env, loc_world=(0, 0.04 * env, -pelvis_dz))


def eval_happy_jump(arm_obj, t):
    """t in [0, 1] joyful celebration hop (2.0s): anticipation crouch -> spring jump + hat pop -> bouncy landing!"""
    clear_pose(arm_obj)
    # 4 clean phases:
    # 0.00 - 0.22: Anticipation crouch
    # 0.22 - 0.62: Joyful airborne arc (peak at t=0.42!)
    # 0.62 - 0.80: Cushioned landing squash
    # 0.80 - 1.00: Springy recovery to proud smile
    if t < 0.22:
        u = math.sin((t / 0.22) * math.pi * 0.5)
        pelvis_z = -0.14 * u
        torso_rx = -11.0 * u
        head_rx = -7.0 * u
        leg_rx = 16.0 * u
        leg_splay = 8.0 * u
        air_f = 0.0
        hat_z = -0.015 * u
        hat_rx = -4.0 * u
    elif t < 0.62:
        u = (t - 0.22) / 0.40  # 0 -> 1 across air arc
        arc = math.sin(u * math.pi)  # 0 -> 1 -> 0 smooth parabolic jump!
        crouch_blend = max(0.0, 1.0 - u * 4.0)
        pelvis_z = -0.14 * crouch_blend + 0.54 * arc
        torso_rx = -11.0 * crouch_blend + 10.0 * arc
        head_rx = -7.0 * crouch_blend + 14.0 * arc
        leg_rx = 16.0 * crouch_blend - 26.0 * arc  # Cute happy kicked-back dino feet in midair!
        leg_splay = 8.0 * crouch_blend + 10.0 * arc
        air_f = arc
        # Subtle jaunty spring hat bounce staying snug on the crown!
        hat_arc = math.sin(max(0.0, min(1.0, (u - 0.08) / 0.92)) * math.pi)
        hat_z = 0.038 * hat_arc
        hat_rx = 6.0 * hat_arc
    elif t < 0.80:
        u = (t - 0.62) / 0.18
        sq = math.sin(u * math.pi)
        pelvis_z = -0.11 * sq
        torso_rx = -9.0 * sq
        head_rx = -6.0 * sq
        leg_rx = 13.0 * sq
        leg_splay = 6.0 * sq
        air_f = 0.0
        hat_z = -0.01 * sq
        hat_rx = -7.0 * sq
    else:
        u = (t - 0.80) / 0.20
        settle = math.sin(u * math.pi) * (1.0 - u)
        pelvis_z = 0.02 * settle
        torso_rx = 3.0 * settle
        head_rx = 4.0 * settle
        leg_rx = -2.0 * settle
        leg_splay = 0.0
        air_f = 0.0
        hat_z = 0.01 * settle
        hat_rx = 3.0 * settle

    set_bone_world(arm_obj, "Bone_Pelvis", rx_deg=torso_rx * 0.35, ry_deg=math.sin(t * 2.0 * math.pi) * 4.0 * air_f, loc_world=(0, 0, pelvis_z))
    set_bone_world(arm_obj, "Bone_Torso",  rx_deg=torso_rx)
    set_bone_world(arm_obj, "Bone_Neck",   rx_deg=head_rx * 0.3)
    set_bone_world(arm_obj, "Bone_Head",   rx_deg=head_rx, ry_deg=math.sin(t * 4.0 * math.pi) * 6.0 * air_f)
    set_bone_world(arm_obj, "Bone_Hat",    rx_deg=hat_rx, ry_deg=-math.sin(t * 4.0 * math.pi) * 8.0 * air_f, loc_world=(0, 0, hat_z))

    # Keep grounded legs strictly >= Z 0 during crouch/landing!
    grounded_comp = (-pelvis_z + 0.030 * (abs(pelvis_z) / 0.14)) if pelvis_z < 0 else 0.0
    set_bone_world(arm_obj, "Bone_Leg_L", rx_deg=leg_rx, ry_deg=-leg_splay, loc_world=(0, 0, grounded_comp))
    set_bone_world(arm_obj, "Bone_Leg_R", rx_deg=leg_rx, ry_deg= leg_splay, loc_world=(0, 0, grounded_comp))

    # Happy midair watering can + arm lift (paws stay 100% locked onto can sides!)
    can_dz = 0.045 * air_f
    can_rx = 6.0 * air_f + torso_rx * 0.25
    set_bone_world(arm_obj, "Bone_WateringCan", rx_deg=can_rx, loc_world=(0, 0, can_dz))
    set_bone_world(arm_obj, "Bone_Arm_L", rx_deg=8.0 * air_f, loc_world=(0, 0, can_dz * 0.45))
    set_bone_world(arm_obj, "Bone_Arm_R", rx_deg=8.0 * air_f, loc_world=(0, 0, can_dz * 0.45))

    # Wild joyful tail wiggle in the air!
    tw = math.sin(2.0 * math.pi * 4.0 * t)
    set_bone_world(arm_obj, "Bone_Tail_1", rx_deg=12.0 * air_f - 6.0 * (1.0 - air_f), rz_deg=tw * 18.0)
    set_bone_world(arm_obj, "Bone_Tail_2", rx_deg=10.0 * air_f, rz_deg=math.sin(2.0 * math.pi * 4.0 * t - 0.6) * 24.0)
    set_bone_world(arm_obj, "Bone_Tail_3", rx_deg=8.0 * air_f,  rz_deg=math.sin(2.0 * math.pi * 4.0 * t - 1.2) * 30.0)


def eval_sleep(arm_obj, t):
    """t in [0, 1] cozy seated nap loop (3.0s): tucked legs, curled tail, peaceful nodding head, slow breathing!"""
    clear_pose(arm_obj)
    breath = math.sin(2.0 * math.pi * t)

    # Settles comfortably low into a cute seated baby dino nap!
    pelvis_dz = -0.17 + breath * 0.018
    set_bone_world(arm_obj, "Bone_Pelvis", rx_deg=6.0, loc_world=(0, 0.02, pelvis_dz))
    set_bone_world(arm_obj, "Bone_Torso",  rx_deg=-10.0 + breath * 3.8)
    set_bone_world(arm_obj, "Bone_Neck",   rx_deg=-7.0 + breath * 1.5)
    # Peaceful nodding head resting gently sideways with straw hat pulled cozily down over brow!
    set_bone_world(
        arm_obj, "Bone_Head",
        rx_deg=-21.0 + breath * 3.8,
        ry_deg=13.0 + math.sin(2.0 * math.pi * t - 0.6) * 2.2,
        rz_deg=7.0,
    )
    set_bone_world(arm_obj, "Bone_Hat", rx_deg=-9.0 + breath * 1.8, ry_deg=5.0)

    # Feet tucked forward & comfortably resting flush on ground (Z >= 0!)
    set_bone_world(arm_obj, "Bone_Leg_L", rx_deg=22.0, ry_deg=-9.0, rz_deg=-13.0, loc_world=(0.03, -0.04, 0.165))
    set_bone_world(arm_obj, "Bone_Leg_R", rx_deg=22.0, ry_deg= 9.0, rz_deg= 13.0, loc_world=(-0.03, -0.04, 0.165))

    # Tail curls cozily around the side in rest!
    set_bone_world(arm_obj, "Bone_Tail_1", rx_deg=-6.0, rz_deg=24.0 + breath * 2.5)
    set_bone_world(arm_obj, "Bone_Tail_2", rx_deg=-4.0, rz_deg=30.0 + breath * 3.0)
    set_bone_world(arm_obj, "Bone_Tail_3", rx_deg=-2.0, rz_deg=34.0 + breath * 3.5)

    # Watering can rests snugly in the dino's lap/paws!
    set_bone_world(arm_obj, "Bone_WateringCan", rx_deg=-5.0 + breath * 2.0, loc_world=(0, 0.02, -0.03))
    set_bone_world(arm_obj, "Bone_Arm_L", rx_deg=-4.0 + breath * 2.0)
    set_bone_world(arm_obj, "Bone_Arm_R", rx_deg=-4.0 + breath * 2.0)


ANIM_CATALOG = [
    ("Idle",       60, eval_idle,       True),
    ("Walk",       24, eval_walk,       True),
    ("Watering",   72, eval_watering,   True),
    ("Happy_Jump", 48, eval_happy_jump, False),
    ("Sleep",      72, eval_sleep,      True),
]


def bake_action(arm_obj, name, num_frames, eval_fn):
    """Creates a clean Blender 5.3 Slotted Action keyed every 2 frames (+ exact start/end) for crisp curves."""
    if not arm_obj.animation_data:
        arm_obj.animation_data_create()
    action = bpy.data.actions.new(name=name)
    action.use_fake_user = True
    arm_obj.animation_data.action = action

    # Key every 2 frames so Blender BEZIER curves stay silky smooth & lightweight in Roblox FBX!
    sample_frames = list(range(1, num_frames + 1, 2))
    if sample_frames[-1] != num_frames + 1:
        sample_frames.append(num_frames + 1)

    for f in sample_frames:
        t = (f - 1) / float(num_frames)
        eval_fn(arm_obj, t)
        key_all_bones(arm_obj, f)

    clear_pose(arm_obj)
    return action


# ---------------------------------------------------------------------------
# 5. Export Roblox-Studio-Ready Rigged FBX/GLB + Per-Animation FBX Clips
# ---------------------------------------------------------------------------

def export_roblox_rig_and_animations(arm_obj, mesh_objs, actions_dict):
    # Reset to clean Rest Pose first!
    if arm_obj.animation_data:
        arm_obj.animation_data.action = None
    clear_pose(arm_obj)
    bpy.context.view_layer.update()

    # Save complete Rigged & Animated .blend with ALL 5 Actions & 3 packed textures!
    bpy.ops.file.pack_all()
    rigged_blend = os.path.join(OUT_DIR, "Baby_TRex_Gardener_Rigged.blend")
    bpy.ops.wm.save_as_mainfile(filepath=rigged_blend)
    print(f"[EXPORT] Saved Rigged+Animated .blend: {rigged_blend}")

    # Select Armature + All Character Meshes (ONLY!)
    bpy.ops.object.select_all(action='DESELECT')
    arm_obj.select_set(True)
    for m in mesh_objs:
        m.select_set(True)
    bpy.context.view_layer.objects.active = arm_obj

    # 1) Export Base Rigged Character FBX (Rest Pose, No Animation baked -> Avatar > 3D Importer!)
    rigged_fbx = os.path.join(OUT_DIR, "Baby_TRex_Gardener_Rigged.fbx")
    bpy.ops.export_scene.fbx(
        filepath=rigged_fbx,
        use_selection=True,
        apply_scale_options='FBX_SCALE_UNITS',
        axis_forward='-Z',
        axis_up='Y',
        bake_anim=False,
        add_leaf_bones=False,
        path_mode='COPY',
        embed_textures=True,
    )
    print(f"[EXPORT] Saved Roblox Rigged FBX: {rigged_fbx}")

    # 2) Export Combined Rigged GLB (contains all animations + embedded textures!)
    rigged_glb = os.path.join(OUT_DIR, "Baby_TRex_Gardener_Rigged.glb")
    bpy.ops.export_scene.gltf(
        filepath=rigged_glb,
        export_format='GLB',
        use_selection=True,
        export_yup=True,
        export_animations=True,
    )
    print(f"[EXPORT] Saved Roblox Rigged GLB: {rigged_glb}")

    # 3) Export ONE clean FBX per Animation Clip (Ideal for Roblox Animation Editor -> Import From FBX!)
    scene = bpy.context.scene
    scene.render.fps = 24
    for idx, (aname, nframes, _, _) in enumerate(ANIM_CATALOG, start=1):
        act = actions_dict[aname]
        arm_obj.animation_data.action = act
        scene.frame_start = 1
        scene.frame_end = nframes + 1

        # Select Armature + Meshes for Roblox Animation Editor FBX compatibility
        bpy.ops.object.select_all(action='DESELECT')
        arm_obj.select_set(True)
        for m in mesh_objs:
            m.select_set(True)
        bpy.context.view_layer.objects.active = arm_obj

        clip_path = os.path.join(ANIM_DIR, f"anim_{idx:02d}_{aname}.fbx")
        bpy.ops.export_scene.fbx(
            filepath=clip_path,
            use_selection=True,
            apply_scale_options='FBX_SCALE_UNITS',
            axis_forward='-Z',
            axis_up='Y',
            bake_anim=True,
            bake_anim_use_all_bones=True,
            bake_anim_use_nla_strips=False,
            bake_anim_use_all_actions=False,
            bake_anim_step=1.0,
            add_leaf_bones=False,
            path_mode='AUTO',
            embed_textures=False,
        )
        print(f"[EXPORT] Saved Roblox Animation FBX: {clip_path} ({nframes} frames @ 24fps)")

    arm_obj.animation_data.action = None
    clear_pose(arm_obj)


# ---------------------------------------------------------------------------
# 6. Studio Setup, 6-Panel Key-Pose QC Sheet & Full MP4 Showcase Video!
# ---------------------------------------------------------------------------

def setup_showcase_studio(use_eevee=True):
    studio_col = get_or_create_collection("QC_Showcase_Studio")
    scene = bpy.context.scene
    if use_eevee:
        scene.render.engine = 'BLENDER_EEVEE'
        if hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = 32
    else:
        scene.render.engine = 'CYCLES'
        scene.cycles.device = 'CPU'
        scene.cycles.samples = 32
        scene.cycles.use_denoising = True

    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass

    world = bpy.data.worlds.new("Showcase_World")
    scene.world = world
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = hex_rgba("#EFE8DA")
    bg.inputs["Strength"].default_value = 0.55

    # Warm cozy studio floor with subtle 1-stud checker grid
    bm_floor = bmesh.new()
    bmesh.ops.create_grid(bm_floor, x_segments=1, y_segments=1, size=20.0)
    bmesh.ops.translate(bm_floor, verts=bm_floor.verts, vec=Vector((0, 0, -0.002)))
    mesh_f = bpy.data.meshes.new("Showcase_Floor_Mesh")
    bm_floor.to_mesh(mesh_f)
    bm_floor.free()
    obj_f = bpy.data.objects.new("Showcase_Floor", mesh_f)
    link_only(obj_f, studio_col)

    mat_f = bpy.data.materials.new("Showcase_FloorMat")
    nt = mat_f.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.86
    tc = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 20.0
    chk.inputs["Color1"].default_value = hex_rgba("#FAF6EE")
    chk.inputs["Color2"].default_value = hex_rgba("#EAE2D2")
    nt.links.new(tc.outputs["Object"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])
    obj_f.data.materials.append(mat_f)

    # Crisp soft Sun Key (gives clear grounded jump shadow in EEVEE!) + Cozy Fill & Rim
    sun_d = bpy.data.lights.new("SunKey", type='SUN')
    sun_d.energy = 2.6
    sun_d.angle = math.radians(14.0)
    sun_d.color = hex_rgba("#FFF6E5")[:3]
    sun_o = bpy.data.objects.new("SunKey", sun_d)
    sun_o.location = Vector((-4.0, -4.5, 6.0))
    sun_o.rotation_euler = (Vector((0, 0, 1.0)) - sun_o.location).to_track_quat('-Z', 'Y').to_euler()
    link_only(sun_o, studio_col)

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
    add_light("KeyLight",  (-4.2, -4.8, 5.4), c, 190, 3.8, "#FFF8EA")
    add_light("FillLight", ( 4.8, -3.0, 3.2), c, 155, 5.2, "#DCEEFF")
    add_light("RimLight",  ( 2.2,  5.2, 4.4), c, 280, 2.8, "#FFE6C2")

    cam_d = bpy.data.cameras.new("Showcase_Cam")
    cam_d.lens = 50
    cam_obj = bpy.data.objects.new("Showcase_Cam", cam_d)
    cam_obj.location = Vector((-3.9, -4.9, 2.38))
    cam_obj.rotation_euler = (Vector((0.0, -0.12, 1.48)) - cam_obj.location).to_track_quat('-Z', 'Y').to_euler()
    link_only(cam_obj, studio_col)
    scene.camera = cam_obj
    return studio_col, cam_obj


def render_key_pose_qc_sheet(arm_obj, cam_obj):
    """Renders 6 peak-action key poses into one crisp 3x2 QC sheet to verify deformations visually!"""
    scene = bpy.context.scene
    scene.render.image_settings.media_type = 'IMAGE'
    scene.render.image_settings.file_format = 'PNG'
    scene.render.resolution_x = 512
    scene.render.resolution_y = 512

    if arm_obj.animation_data:
        arm_obj.animation_data.action = None

    # 6 critical deformation stress-test poses!
    poses = [
        ("01_idle",        eval_idle,       0.25, Vector((-3.8, -4.8, 2.35))),
        ("02_walk_L",      eval_walk,       0.25, Vector((-4.6, -2.8, 2.15))),
        ("03_walk_R",      eval_walk,       0.75, Vector((-4.6, -2.8, 2.15))),
        ("04_watering",    eval_watering,   0.40, Vector((-4.2, -4.4, 2.30))),
        ("05_happy_jump",  eval_happy_jump, 0.42, Vector((-4.2, -5.0, 2.55))),
        ("06_sleep",       eval_sleep,      0.25, Vector((-3.8, -4.8, 2.20))),
    ]

    paths = []
    for pname, fn, t_val, cam_loc in poses:
        fn(arm_obj, t_val)
        bpy.context.view_layer.update()
        cam_obj.location = cam_loc
        cam_obj.rotation_euler = (Vector((0.0, -0.12, 1.38)) - cam_loc).to_track_quat('-Z', 'Y').to_euler()
        p = os.path.join(QC_DIR, f"_tmp_pose_{pname}.png")
        scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)

    # Composite 3x2 contact sheet
    import numpy as np
    imgs = [bpy.data.images.load(p) for p in paths]
    w, h = imgs[0].size[0], imgs[0].size[1]
    sheet = np.zeros((h * 2, w * 3, 4), dtype=np.float32)

    def to_arr(im):
        return np.array(im.pixels[:], dtype=np.float32).reshape((h, w, 4))

    # Top row: Idle, Walk L, Walk R | Bottom row: Watering, Happy Jump, Sleep
    sheet[h:2*h, 0:w,     :] = to_arr(imgs[0])
    sheet[h:2*h, w:2*w,   :] = to_arr(imgs[1])
    sheet[h:2*h, 2*w:3*w, :] = to_arr(imgs[2])
    sheet[0:h,   0:w,     :] = to_arr(imgs[3])
    sheet[0:h,   w:2*w,   :] = to_arr(imgs[4])
    sheet[0:h,   2*w:3*w, :] = to_arr(imgs[5])

    out_img = bpy.data.images.new("QC_AnimPoses", width=w * 3, height=h * 2, alpha=True)
    out_img.pixels.foreach_set(sheet.ravel())
    sheet_p = os.path.join(QC_DIR, "qc_anim_poses.png")
    out_img.filepath_raw = sheet_p
    out_img.file_format = 'PNG'
    out_img.save()
    print(f"[QC POSES] Saved 3x2 key-pose verification sheet: {sheet_p}")

    # Clean temp individual pose files
    for p in paths:
        try:
            os.remove(p)
        except OSError:
            pass
    clear_pose(arm_obj)


def render_mp4_showcase(arm_obj, studio_col, cam_obj):
    """
    Renders a single smooth 960x720 24fps H.264 MP4 showcasing all 5 animations back-to-back,
    complete with clean floating 3D label banner, animated water droplets during Watering,
    and cozy floating Zzz during Sleep!
    """
    scene = bpy.context.scene
    scene.render.fps = 24
    scene.render.resolution_x = 960
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.media_type = 'VIDEO'
    scene.render.image_settings.file_format = 'FFMPEG'
    scene.render.ffmpeg.format = 'MPEG4'
    scene.render.ffmpeg.codec = 'H264'
    scene.render.ffmpeg.constant_rate_factor = 'HIGH'
    scene.render.ffmpeg.ffmpeg_preset = 'GOOD'

    # Camera framed comfortably for all poses including Happy_Jump apex + top title banner with generous headroom!
    cam_obj.data.lens = 46
    cam_base_loc = Vector((-4.35, -5.55, 2.52))
    cam_tgt = Vector((0.0, -0.08, 1.66))
    cam_obj.location = cam_base_loc
    cam_obj.rotation_euler = (cam_tgt - cam_base_loc).to_track_quat('-Z', 'Y').to_euler()

    # Floating 3D Title Banner cleanly positioned high above jump apex, facing camera!
    mat_txt = bpy.data.materials.new("Mat_LabelText")
    bsdf_t = mat_txt.node_tree.nodes.get("Principled BSDF")
    bsdf_t.inputs["Base Color"].default_value = hex_rgba("#2B4A34")
    bsdf_t.inputs["Roughness"].default_value = 0.4

    mat_pill = bpy.data.materials.new("Mat_LabelPill")
    bsdf_p = mat_pill.node_tree.nodes.get("Principled BSDF")
    bsdf_p.inputs["Base Color"].default_value = hex_rgba("#FFF9EC")
    bsdf_p.inputs["Roughness"].default_value = 0.6

    # Build 5 clean 3D title objects (toggled cleanly per segment via hide_render keyframes!)
    segments = [
        ("1 / 5  IDLE",       eval_idle,       60, 1),   # 2.5s
        ("2 / 5  WALK",       eval_walk,       24, 3),   # 3.0s (3 full waddle cycles!)
        ("3 / 5  WATERING",   eval_watering,   72, 1),   # 3.0s
        ("4 / 5  HAPPY JUMP", eval_happy_jump, 48, 2),   # 4.0s (2 cheerful hops!)
        ("5 / 5  SLEEP",      eval_sleep,      72, 1),   # 3.0s
    ]
    total_frames = sum(nf * reps for (_, _, nf, reps) in segments)  # 372 frames = 15.5 seconds @ 24fps!

    # Align banner plane strictly facing camera with generous headroom above Happy Jump!
    cam_quat = cam_obj.rotation_euler.to_quaternion()
    banner_pos = Vector((0.0, -0.10, 3.55))

    # Subtle cream backdrop bar behind text
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=banner_pos + cam_quat @ Vector((0, 0, -0.04)))
    pill = bpy.context.active_object
    pill.name = "Showcase_BannerPill"
    pill.scale = (2.45, 0.36, 0.04)
    pill.rotation_euler = cam_obj.rotation_euler.copy()
    pill.data.materials.append(mat_pill)
    link_only(pill, studio_col)

    label_objs = []
    for i, (label_str, _, _, _) in enumerate(segments):
        fc = bpy.data.curves.new(f"Label_{i}", type='FONT')
        fc.body = label_str
        fc.align_x = 'CENTER'
        fc.align_y = 'CENTER'
        fc.size = 0.24
        fc.extrude = 0.015
        fo = bpy.data.objects.new(f"Showcase_Label_{i}", fc)
        fo.location = banner_pos
        fo.rotation_euler = cam_obj.rotation_euler.copy()
        fo.data.materials.append(mat_txt)
        link_only(fo, studio_col)
        label_objs.append(fo)

    # Exact Rest-Pose Brass Shower Rose center & outward spray direction (from build_baby_trex_gardener.py!)
    can_rest_xf = Matrix.Translation((0.02, -0.82, 0.78)) @ Euler((0.04, 0.05, 0.34), 'XYZ').to_matrix().to_4x4()
    rose_axis_local = Vector((0.0, -0.76, 0.65)).normalized()
    rose_origin_local = Vector((0.0, -0.55, 0.16)) + rose_axis_local * 0.132
    rose_center_rest = can_rest_xf @ rose_origin_local
    rose_dir_rest = (can_rest_xf.to_3x3() @ rose_axis_local).normalized()
    # Exact 7 sprinkler hole local offsets on the brass rose face!
    hole_offsets_2d = [(0.0, 0.0)] + [
        (math.cos(2.0 * math.pi * hi / 6.0) * 0.055, math.sin(2.0 * math.pi * hi / 6.0) * 0.055)
        for hi in range(6)
    ]

    # Cozy animated sparkling water droplets spraying DIRECTLY out of the 7 brass rose sprinkler holes!
    mat_drop = bpy.data.materials.new("Mat_ShowcaseWater")
    bsdf_w = mat_drop.node_tree.nodes.get("Principled BSDF")
    bsdf_w.inputs["Base Color"].default_value = hex_rgba("#5FD4FF")
    bsdf_w.inputs["Roughness"].default_value = 0.06
    if "Emission Color" in bsdf_w.inputs:
        bsdf_w.inputs["Emission Color"].default_value = hex_rgba("#7EE4FF")
        bsdf_w.inputs["Emission Strength"].default_value = 0.50

    num_drops = 14  # 2 droplets per sprinkler hole -> lush continuous shower stream!
    drops = []
    for d_i in range(num_drops):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.030)
        do = bpy.context.active_object
        do.name = f"Showcase_Drop_{d_i}"
        do.scale = (0.70, 0.70, 1.65)
        do.data.materials.append(mat_drop)
        do.location = Vector((0, 0, -5.0))
        link_only(do, studio_col)
        drops.append(do)

    # Cute floating "Z" letters for SLEEP segment (showcase only!)
    mat_z = bpy.data.materials.new("Mat_ShowcaseZzz")
    bsdf_z = mat_z.node_tree.nodes.get("Principled BSDF")
    bsdf_z.inputs["Base Color"].default_value = hex_rgba("#6E8CE8")
    bsdf_z.inputs["Roughness"].default_value = 0.35

    zzz_objs = []
    for z_i in range(3):
        zc = bpy.data.curves.new(f"Zzz_{z_i}", type='FONT')
        zc.body = "Z"
        zc.align_x = 'CENTER'
        zc.align_y = 'CENTER'
        zc.size = 0.16 + z_i * 0.05
        zc.extrude = 0.015
        zo = bpy.data.objects.new(f"Showcase_Zzz_{z_i}", zc)
        zo.rotation_euler = cam_obj.rotation_euler.copy()
        zo.location = Vector((0, 0, -5.0))
        zo.data.materials.append(mat_z)
        link_only(zo, studio_col)
        zzz_objs.append(zo)

    # Bake full continuous timeline into a temporary Showcase Action!
    if not arm_obj.animation_data:
        arm_obj.animation_data_create()
    show_act = bpy.data.actions.new("Showcase_Timeline_Temp")
    arm_obj.animation_data.action = show_act

    cur_f = 1
    seg_ranges = []
    for s_idx, (label_str, eval_fn, nf, reps) in enumerate(segments):
        seg_start = cur_f
        seg_len = nf * reps
        seg_end = seg_start + seg_len - 1
        seg_ranges.append((seg_start, seg_end))

        # Toggle label visibility cleanly
        for l_idx, lo in enumerate(label_objs):
            hidden = (l_idx != s_idx)
            lo.hide_render = hidden
            lo.hide_viewport = hidden
            lo.keyframe_insert("hide_render", frame=seg_start)
            lo.keyframe_insert("hide_render", frame=seg_end)

        # Key character pose across this segment (with 5-frame smooth cross-fade at start of segments 2..5!)
        prev_fn = segments[s_idx - 1][1] if s_idx > 0 else None
        for k in range(seg_len):
            frame = seg_start + k
            t_local = (k % nf) / float(nf)

            # Smooth 5-frame blend from previous animation's rest end into new animation start
            if k < 5 and prev_fn is not None:
                blend = smoothstep(0.0, 5.0, float(k))
                prev_fn(arm_obj, 0.0)
                prev_pose = {pb.name: (pb.location.copy(), pb.rotation_euler.copy(), pb.scale.copy()) for pb in arm_obj.pose.bones}
                eval_fn(arm_obj, t_local)
                for pb in arm_obj.pose.bones:
                    pl, pr, ps = prev_pose[pb.name]
                    pb.location = pl.lerp(pb.location, blend)
                    pb.rotation_euler = Euler((
                        pr.x + (pb.rotation_euler.x - pr.x) * blend,
                        pr.y + (pb.rotation_euler.y - pr.y) * blend,
                        pr.z + (pb.rotation_euler.z - pr.z) * blend,
                    ), 'XYZ')
                    pb.scale = ps.lerp(pb.scale, blend)
            else:
                eval_fn(arm_obj, t_local)

            # Key every 2 frames + segment boundaries for silky playback
            if (k % 2 == 0) or (k == seg_len - 1):
                key_all_bones(arm_obj, frame)

            # Animate pouring water droplets spraying EXACTLY out of the 7 animated brass rose holes!
            is_pouring = (s_idx == 2) and (0.20 <= t_local <= 0.80)
            if is_pouring:
                # Evaluate exact live world transform of Bone_WateringCan on this frame!
                bpy.context.view_layer.update()
                pb_can = arm_obj.pose.bones["Bone_WateringCan"]
                bone_delta = arm_obj.matrix_world @ pb_can.matrix @ pb_can.bone.matrix_local.inverted()
                live_rose_pos = bone_delta @ rose_center_rest
                live_rose_dir = (bone_delta.to_3x3() @ rose_dir_rest).normalized()
                live_side = live_rose_dir.cross(Vector((0.0, 0.0, 1.0)))
                if live_side.length < 1e-4:
                    live_side = Vector((1.0, 0.0, 0.0))
                live_side.normalize()
                live_up = live_side.cross(live_rose_dir).normalized()

            for d_i, do in enumerate(drops):
                if is_pouring:
                    hole_i = d_i % len(hole_offsets_2d)
                    wave_i = d_i // len(hole_offsets_2d)
                    hx, hy = hole_offsets_2d[hole_i]
                    # Phase du in [0, 1) staggered smoothly across all 14 droplets
                    du = ((t_local - 0.20) * 5.2 + wave_i * 0.50 + hole_i * 0.13) % 1.0
                    # Start STRICTLY on the specific sprinkler hole on the brass rose disc!
                    hole_world = live_rose_pos + live_side * hx + live_up * hy
                    # Slight natural fan-out from outer holes + realistic parabolic gravity arc!
                    fan_dir = (live_rose_dir + live_side * (hx * 3.0) + live_up * (hy * 3.0)).normalized()
                    vel = fan_dir * 0.68
                    grav = Vector((0.0, 0.0, -1.65))
                    pos = hole_world + vel * du + 0.5 * grav * (du * du)
                    if pos.z < 0.025:
                        pos.z = 0.025
                    do.location = pos
                    # Align teardrop cleanly along live velocity tangent!
                    tang = (vel + grav * du).normalized()
                    do.rotation_euler = tang.to_track_quat('Z', 'Y').to_euler()
                    # Fade smoothly out of the sprinkler hole and hide cleanly at wrap boundaries!
                    visible = (0.08 <= du <= 0.92)
                    do.hide_render = not visible
                    if not visible:
                        sc = 0.01
                    else:
                        sc = min(1.0, (du - 0.08) * 6.0) * min(1.0, (0.92 - du) * 5.0)
                    do.scale = (0.72 * sc, 0.72 * sc, 1.75 * sc)
                else:
                    do.hide_render = True
                    do.location = Vector((0, 0, -5.0))
                    do.scale = (0.01, 0.01, 0.01)
                # Key every single frame during Watering segment so zero wrap/teleport glitches occur!
                if (s_idx == 2) or (k % 2 == 0) or (k == seg_len - 1):
                    do.keyframe_insert("hide_render", frame=frame)
                    do.keyframe_insert("location", frame=frame)
                    do.keyframe_insert("rotation_euler", frame=frame)
                    do.keyframe_insert("scale", frame=frame)

            # Animate cozy floating Zzz ONLY during Sleep!
            is_sleeping = (s_idx == 4)
            for z_i, zo in enumerate(zzz_objs):
                if is_sleeping:
                    zu = (t_local * 1.5 + z_i / 3.0) % 1.0
                    zo.location = Vector((
                        -0.25 - zu * 0.35 + math.sin(zu * 6.0) * 0.08,
                        -0.65,
                        2.15 + zu * 0.75,
                    ))
                    zsc = math.sin(zu * math.pi)
                    zo.scale = (zsc, zsc, zsc)
                else:
                    zo.location = Vector((0, 0, -5.0))
                    zo.scale = (0.01, 0.01, 0.01)
                if (k % 2 == 0) or (k == seg_len - 1):
                    zo.keyframe_insert("location", frame=frame)
                    zo.keyframe_insert("scale", frame=frame)

        cur_f = seg_end + 1

    scene.frame_start = 1
    scene.frame_end = total_frames
    mp4_path = os.path.join(OUT_DIR, "Baby_TRex_Gardener_Animations_Showcase.mp4")
    scene.render.filepath = mp4_path
    print(f"[MP4] Rendering {total_frames} frames ({total_frames/24.0:.1f}s @ 24fps) to {mp4_path}...")
    bpy.ops.render.render(animation=True)
    print(f"[MP4] Finished showcase video: {mp4_path}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    bpy.ops.wm.open_mainfile(filepath=SRC_BLEND)
    asset_col = bpy.data.collections.get("Baby_TRex_Gardener") or bpy.context.scene.collection

    # Gather all 10 QC-verified character meshes
    mesh_objs = [o for o in asset_col.objects if o.type == 'MESH']
    print(f"[RIG] Loaded {len(mesh_objs)} QC-passed meshes from {SRC_BLEND}")

    arm_obj = build_armature(asset_col)
    skin_all_meshes(arm_obj, mesh_objs)

    # Bake all 5 named Actions
    actions_dict = {}
    for aname, nframes, eval_fn, _ in ANIM_CATALOG:
        actions_dict[aname] = bake_action(arm_obj, aname, nframes, eval_fn)
        print(f"[ANIM] Authored Action '{aname}' ({nframes} frames @ 24fps)")

    if EXPORT_FBX:
        export_roblox_rig_and_animations(arm_obj, mesh_objs, actions_dict)

    studio_col, cam_obj = setup_showcase_studio(use_eevee=True)
    render_key_pose_qc_sheet(arm_obj, cam_obj)

    if RENDER_MP4:
        render_mp4_showcase(arm_obj, studio_col, cam_obj)

    print("[DONE] Rigging + Animations script complete!")


if __name__ == "__main__":
    main()
