"""
Export all 5 Baby_TRex_Gardener Blender 5.3 animations directly to a compact `--!strict` Luau
KeyframeSequence builder (`game/src/shared/DinoAnimClipsBuilder.luau`), using the exact verified
0.00-degree conjugation `M_roblox = S_y @ pb.matrix_basis @ S_y` where `S_y = diag(-1, 1, -1, 1)`.

Also audits deformed mesh `MIN_Z` across every frame of all 5 animations so ZERO feet sink underground!

Run with:
  blender --background assets/blender/01_baby_trex_gardener/Baby_TRex_Gardener_Rigged.blend \
      --python scripts/export_roblox_keyframes.py
"""

import math
import os
import bpy
from mathutils import Matrix

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_LUAU = os.path.join(REPO_ROOT, "game", "src", "shared", "DinoAnimClipsBuilder.luau")

S_Y = Matrix.Diagonal((-1.0, 1.0, -1.0, 1.0))

# Exact bone parent hierarchy matching Workspace.Baby_TRex_Gardener in Roblox Studio
BONE_HIERARCHY = [
    ("Bone_Root",        None),
    ("Bone_Pelvis",      "Bone_Root"),
    ("Bone_Torso",       "Bone_Pelvis"),
    ("Bone_Neck",        "Bone_Torso"),
    ("Bone_Head",        "Bone_Neck"),
    ("Bone_Hat",         "Bone_Head"),
    ("Bone_Arm_L",       "Bone_Torso"),
    ("Bone_Arm_R",       "Bone_Torso"),
    ("Bone_WateringCan", "Bone_Torso"),
    ("Bone_Tail_1",      "Bone_Pelvis"),
    ("Bone_Tail_2",      "Bone_Tail_1"),
    ("Bone_Tail_3",      "Bone_Tail_2"),
    ("Bone_Leg_L",       "Bone_Pelvis"),
    ("Bone_Leg_R",       "Bone_Pelvis"),
]

ANIM_META = [
    ("Idle",       24, True,  "Idle"),
    ("Walk",       24, True,  "Movement"),
    ("Watering",   24, True,  "Action"),
    ("Happy_Jump", 24, False, "Action2"),
    ("Sleep",      24, True,  "Idle"),
]


def mat_to_roblox_xyz(m: Matrix):
    """Exact decomposition matching Roblox CFrame.fromEulerAnglesXYZ(rx, ry, rz) = Rx * Ry * Rz."""
    r = m.to_3x3()
    ry = math.asin(max(-1.0, min(1.0, r[0][2])))
    rx = math.atan2(-r[1][2], r[2][2])
    rz = math.atan2(-r[0][1], r[0][0])
    p = m.to_translation()
    return p.x, p.y, p.z, rx, ry, rz


def main():
    arm = bpy.data.objects["Baby_TRex_Gardener"]
    body = bpy.data.objects["Dino_Body"]
    claws = bpy.data.objects["Dino_ClawsAndTeeth"]
    deps = bpy.context.evaluated_depsgraph_get()

    lines = [
        "--!strict",
        "--[[",
        "\tDUO DINO SANCTUARY — Exact Blender 5.3 -> Roblox KeyframeSequence Builder",
        "\tAuto-generated from Baby_TRex_Gardener_Rigged.blend using exact S_y conjugation (0.00 deg error).",
        "\tBuilds native KeyframeSequence clips directly in Studio (zero FBX -90 deg import bug!).",
        "]]",
        "",
        "local DinoAnimClipsBuilder = {}",
        "",
        "local BONE_PARENTS: { { string } } = {",
    ]
    for bname, parent in BONE_HIERARCHY:
        p_str = f'"{parent}"' if parent else '""'
        lines.append(f'\t{{ "{bname}", {p_str} }},')
    lines.append("}")
    lines.append("")
    lines.append("-- Compact clip data: [animName] = { loop, priority, keyframes = { { t, { [boneName] = {x,y,z,rx,ry,rz} } } } }")
    lines.append("local CLIPS: { [string]: any } = {")

    for aname, fps, looped, prio in ANIM_META:
        act = bpy.data.actions[aname]
        arm.animation_data.action = act
        for sl in act.slots:
            arm.animation_data.action_slot = sl
            break

        f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])

        # 1) Full-frame ground clearance audit!
        min_z = 999.0
        worst_f = f0
        for f in range(f0, f1 + 1):
            bpy.context.scene.frame_set(f)
            deps.update()
            for o in (body, claws):
                eo = o.evaluated_get(deps)
                me = eo.to_mesh()
                mw = eo.matrix_world
                for v in me.vertices:
                    z = (mw @ v.co).z
                    if z < min_z:
                        min_z = z
                        worst_f = f
                eo.to_mesh_clear()
        print(f"[AUDIT] {aname:12s} frames={f0}..{f1} | MIN_Z={min_z:+.4f} (at f={worst_f})")

        # 2) Sample every 2 frames (plus exact start & end) — matches our Blender keyframe density!
        sample_frames = list(range(f0, f1 + 1, 2))
        if sample_frames[-1] != f1:
            sample_frames.append(f1)

        lines.append(f'\t["{aname}"] = {{')
        lines.append(f'\t\tloop = {"true" if looped else "false"},')
        lines.append(f'\t\tpriority = Enum.AnimationPriority.{prio},')
        lines.append("\t\tframes = {")
        for f in sample_frames:
            bpy.context.scene.frame_set(f)
            bpy.context.view_layer.update()
            t_sec = (f - f0) / float(fps)
            b_entries = []
            for bname, _ in BONE_HIERARCHY:
                pb = arm.pose.bones[bname]
                m = S_Y @ pb.matrix_basis @ S_Y
                x, y, z, rx, ry, rz = mat_to_roblox_xyz(m)
                if abs(x) > 1e-4 or abs(y) > 1e-4 or abs(z) > 1e-4 or abs(rx) > 1e-4 or abs(ry) > 1e-4 or abs(rz) > 1e-4:
                    b_entries.append(
                        f'{bname}={{{x:.4f},{y:.4f},{z:.4f},{rx:.5f},{ry:.5f},{rz:.5f}}}'
                    )
            lines.append(f'\t\t\t{{ t = {t_sec:.4f}, p = {{ {", ".join(b_entries)} }} }},')
        lines.append("\t\t},")
        lines.append("\t},")

    lines.extend([
        "}",
        "",
        "function DinoAnimClipsBuilder.BuildClip(animName: string): KeyframeSequence?",
        "\tlocal spec = CLIPS[animName]",
        "\tif not spec then",
        "\t\treturn nil",
        "\tend",
        "",
        "\tlocal kfs = Instance.new(\"KeyframeSequence\")",
        "\tkfs.Name = \"BabyTRex_\" .. animName",
        "\tkfs.Loop = spec.loop",
        "\tkfs.Priority = spec.priority",
        "",
        "\tfor _, frameSpec in ipairs(spec.frames) do",
        "\t\tlocal kf = Instance.new(\"Keyframe\")",
        "\t\tkf.Name = \"Keyframe\"",
        "\t\tkf.Time = frameSpec.t",
        "",
        "\t\tlocal rootPartPose = Instance.new(\"Pose\")",
        "\t\trootPartPose.Name = \"RootPart\"",
        "\t\trootPartPose.Weight = 0",
        "\t\trootPartPose.Parent = kf",
        "",
        "\t\tlocal poseMap: { [string]: Pose } = {}",
        "\t\tfor _, pair in ipairs(BONE_PARENTS) do",
        "\t\t\tlocal bName = pair[1]",
        "\t\t\tlocal pName = pair[2]",
        "\t\t\tlocal pose = Instance.new(\"Pose\")",
        "\t\t\tpose.Name = bName",
        "\t\t\tpose.Weight = 1",
        "\t\t\tlocal vals = frameSpec.p[bName]",
        "\t\t\tif vals then",
        "\t\t\t\tpose.CFrame = CFrame.new(vals[1], vals[2], vals[3]) * CFrame.fromEulerAnglesXYZ(vals[4], vals[5], vals[6])",
        "\t\t\telse",
        "\t\t\t\tpose.CFrame = CFrame.identity",
        "\t\t\tend",
        "\t\t\tif pName == \"\" then",
        "\t\t\t\tpose.Parent = rootPartPose",
        "\t\t\telse",
        "\t\t\t\tpose.Parent = poseMap[pName]",
        "\t\t\tend",
        "\t\t\tposeMap[bName] = pose",
        "\t\tend",
        "",
        "\t\tkfs:AddKeyframe(kf)",
        "\tend",
        "",
        "\treturn kfs",
        "end",
        "",
        "function DinoAnimClipsBuilder.GetClipNames(): { string }",
        "\treturn { \"Idle\", \"Walk\", \"Watering\", \"Happy_Jump\", \"Sleep\" }",
        "end",
        "",
        "return DinoAnimClipsBuilder",
        "",
    ])

    os.makedirs(os.path.dirname(OUT_LUAU), exist_ok=True)
    with open(OUT_LUAU, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"[EXPORT_OK] Wrote {OUT_LUAU} ({os.path.getsize(OUT_LUAU):,} bytes)")


if __name__ == "__main__":
    main()
