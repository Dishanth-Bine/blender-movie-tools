"""Mocap retargeting: CMU BVH clips -> any humanoid armature (mixamo-style names).

Method: world-space rotation deltas.
  W_s(b, f) = R_s(b, f) @ R_s_ref(b)^-1     (how much a source bone rotated since the T-pose frame)
  R_t(b, f) = W(b, f) @ R_t_ref(b)          (apply the same delta to the target's matched T-pose)
The target's reference pose is built by aiming each target bone along the source
T-pose bone direction, so A-pose / posed rest targets work too.
Overlay bones (e.g. a waving arm) use their delta relative to the chest of the overlay clip,
re-applied on top of the body clip's chest.
"""
import bpy, math
from mathutils import Matrix, Vector, Quaternion

MOCAP = "C:/Users/disha/movie/assets/mocap"

# CMU bone -> target bone suffix (target names are prefix + suffix)
MAP = {
    "Hips": "Hips",
    "LeftUpLeg": "LeftUpLeg", "LeftLeg": "LeftLeg", "LeftFoot": "LeftFoot", "LeftToeBase": "LeftToeBase",
    "RightUpLeg": "RightUpLeg", "RightLeg": "RightLeg", "RightFoot": "RightFoot", "RightToeBase": "RightToeBase",
    "LowerBack": "Spine", "Spine": "Spine1", "Spine1": "Spine2",
    "Neck1": "Neck", "Head": "Head",
    "LeftShoulder": "LeftShoulder", "LeftArm": "LeftArm", "LeftForeArm": "LeftForeArm", "LeftHand": "LeftHand",
    "RightShoulder": "RightShoulder", "RightArm": "RightArm", "RightForeArm": "RightForeArm", "RightHand": "RightHand",
}
RIGHT_ARM = ["RightShoulder", "RightArm", "RightForeArm", "RightHand"]
LEFT_ARM = ["LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand"]


def load_bvh(name):
    """Import a CMU clip at 24 fps; returns (armature, first_frame, last_frame)."""
    before = set(bpy.data.objects)
    bpy.ops.import_anim.bvh(filepath=f"{MOCAP}/{name}.bvh", global_scale=0.056444, use_fps_scale=True,
                            update_scene_fps=False, update_scene_duration=False, rotate_mode='NATIVE')
    arm = [o for o in bpy.data.objects if o not in before and o.type == 'ARMATURE'][0]
    arm.name = "SRC_" + name
    a, b = arm.animation_data.action.frame_range
    arm.hide_render = True
    return arm, int(a), int(b)


def sample(arm, frames):
    """World rotation (3x3) and head position of every CMU bone for each frame."""
    sc = bpy.context.scene
    out = []
    for f in frames:
        sc.frame_set(int(f))
        d = {}
        for pb in arm.pose.bones:
            m = arm.matrix_world @ pb.matrix
            d[pb.name] = (m.to_3x3().normalized(), m.translation.copy())
        out.append(d)
    return out


def facing_yaw(ref):
    """Yaw that turns the source T-pose to face -Y (hips: left-right axis -> +X... facing -Y)."""
    l = ref["LeftUpLeg"][1]; r = ref["RightUpLeg"][1]
    side = (l - r); side.z = 0; side.normalize()        # points to character's left
    # character facing -Y means its left is +X
    ang = math.atan2(side.y, side.x)
    return Matrix.Rotation(-ang, 3, 'Z')


def align(samples, Y):
    return [{k: (Y @ R, Y @ p) for k, (R, p) in s.items()} for s in samples]


def rest_matrices(tgt):
    return {b.name: b.matrix_local.copy() for b in tgt.data.bones}


def bone_order(tgt):
    order = []
    def rec(b):
        order.append(b.name)
        for c in b.children: rec(c)
    for b in tgt.data.bones:
        if b.parent is None: rec(b)
    return order


class Retargeter:
    def __init__(self, tgt, prefix="mixamorig:"):
        self.tgt = tgt; self.prefix = prefix
        self.rest = rest_matrices(tgt)
        self.order = bone_order(tgt)
        self.t2s = {prefix + v: k for k, v in MAP.items() if (prefix + v) in tgt.data.bones}

    def build_ref(self, src_ref):
        """Target reference pose (armature space 4x4 per bone) matching source T-pose directions."""
        tgt = self.tgt
        pose = {}
        for name in self.order:
            b = tgt.data.bones[name]
            if b.parent:
                pm = pose[b.parent.name]
                m = pm @ (self.rest[b.parent.name].inverted() @ self.rest[name])
            else:
                m = self.rest[name].copy()
            s = self.t2s.get(name)
            if s and s != "Hips":
                # source bone direction = towards its child in the T-pose
                src_dir = self.src_dir(src_ref, s)
                if src_dir is not None:
                    cur = (m.to_3x3() @ Vector((0, 1, 0))).normalized()
                    q = cur.rotation_difference(src_dir)
                    rot = q.to_matrix() @ m.to_3x3()
                    m = Matrix.Translation(m.translation) @ rot.to_4x4()
            pose[name] = m
        self.ref = pose
        return pose

    @staticmethod
    def src_dir(ref, s):
        child = {"LeftUpLeg": "LeftLeg", "LeftLeg": "LeftFoot", "LeftFoot": "LeftToeBase",
                 "RightUpLeg": "RightLeg", "RightLeg": "RightFoot", "RightFoot": "RightToeBase",
                 "LowerBack": "Spine1", "Spine": "Spine1", "Spine1": "Neck", "Neck1": "Head",
                 "LeftShoulder": "LeftArm", "LeftArm": "LeftForeArm", "LeftForeArm": "LeftHand", "LeftHand": "LeftHandIndex1",
                 "RightShoulder": "RightArm", "RightArm": "RightForeArm", "RightForeArm": "RightHand", "RightHand": "RightHandIndex1"}.get(s)
        if s == "Head":
            return Vector((0, 0, 1))
        if s in ("LeftToeBase", "RightToeBase"):
            return None
        if not child or child not in ref: return None
        d = ref[child][1] - ref[s][1]
        return d.normalized() if d.length > 1e-5 else None

    def pose_frame(self, W, hips_pos, extra=None):
        """W: dict cmu_bone -> 3x3 world delta. hips_pos: armature-space hips head. Returns basis per bone."""
        out = {}
        pose = {}
        for name in self.order:
            b = self.tgt.data.bones[name]
            local_rest = (self.rest[b.parent.name].inverted() @ self.rest[name]) if b.parent else self.rest[name]
            if b.parent:
                chain = pose[b.parent.name] @ local_rest
            else:
                chain = local_rest
            s = self.t2s.get(name)
            if s and s in W:
                R = W[s] @ self.ref[name].to_3x3()
                if extra and name in extra:
                    R = extra[name] @ R
                head = hips_pos if s == "Hips" else chain.translation
                desired = Matrix.Translation(head) @ R.to_4x4()
            else:
                desired = chain if not b.parent else pose[b.parent.name] @ (self.ref_local(name))
            pose[name] = desired
            out[name] = chain.inverted() @ desired
        return out

    def ref_local(self, name):
        b = self.tgt.data.bones[name]
        return self.ref[b.parent.name].inverted() @ self.ref[name]

    def bake(self, frames_W, frame_start, action_name):
        """frames_W: list of (W dict, hips_pos, extra) -> keyframes from frame_start."""
        tgt = self.tgt
        if tgt.animation_data is None: tgt.animation_data_create()
        act = bpy.data.actions.new(action_name)
        tgt.animation_data.action = act
        for pb in tgt.pose.bones: pb.rotation_mode = 'QUATERNION'
        for i, (W, hp, extra) in enumerate(frames_W):
            f = frame_start + i
            basis = self.pose_frame(W, hp, extra)
            for name, m in basis.items():
                pb = tgt.pose.bones[name]
                loc, rot, _ = m.decompose()
                pb.rotation_quaternion = rot
                pb.keyframe_insert("rotation_quaternion", frame=f)
                if self.t2s.get(name) == "Hips":
                    pb.location = loc
                    pb.keyframe_insert("location", frame=f)
        # keep quaternions continuous
        return act


def deltas(samples, ref):
    out = []
    for s in samples:
        out.append({k: s[k][0] @ ref[k][0].inverted() for k in s if k in ref})
    return out


def find_cycle(samples, lo, hi, min_len=18, max_len=40):
    """Find (a, b) frames in [lo, hi) where the pose repeats best (one gait cycle)."""
    keys = ["LeftUpLeg", "LeftLeg", "RightUpLeg", "RightLeg", "LeftArm", "RightArm"]
    best = None
    for a in range(lo, hi):
        for b in range(a + min_len, min(a + max_len, hi)):
            e = 0
            for k in keys:
                ra = samples[a][k][0]; rb = samples[b][k][0]
                e += (ra.to_quaternion().rotation_difference(rb.to_quaternion())).angle
            if best is None or e < best[0]:
                best = (e, a, b)
    return best
