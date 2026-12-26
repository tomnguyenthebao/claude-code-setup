# Build a Blender armature that mirrors a Roblox Motor6D rig, pose it, and bake each joint's
# Motor6D.Transform per frame into a Luau table. Works for any Motor6D rig exported as JSON
# (see references/blender-pipeline.md for the export snippet).
#
# Run inside Blender (execute_blender_code):
#   exec(open(r"<skill>/scripts/motor_rig.py").read())
#   build_rig(r"<project>/blender/rigs/rook_rig.json", "Rook")
#   new_action("Rook", "Light1", 25)
#   key("Rook", 0, {"Torso": (5, 0, 10), "Right Arm": (-30, 0, 0)}) ...
#   print(bake("Rook", "Light1"))
#
# Pose conventions (degrees, X/Y/Z about the rig's rest axes; rig faces -Y, +X is the
# character's LEFT, Z up):
#   Torso / Head:   +X lean or nod forward, +Z turn left, +Y tilt to the left
#   Arm (shoulder): -X swing forward/up, +Y right arm out / -Y left arm out, Z twists the arm
#   Lower arm:      -X bend the elbow (forearm forward/up)
#   Leg (hip):      -X thigh forward, +X thigh back
#   Lower leg:      +X bend the knee (shin back)
#   Torso location: (x, y, z) in studs, e.g. (0, 0, -0.3) crouches, (0, -0.2, 0) shifts forward
#   Double-biceps style arm (forearm up while the arm is out): {"r": (0, 80, -90), "o": "ZYX"} (left: (0, -80, 90))
# A part is posed relative to its parent, so an arm keeps its swing when the torso turns.
import json
import math

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector

M = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # Roblox axes <-> Blender axes (own inverse)


def _cf(c):
    x, y, z, r00, r01, r02, r10, r11, r12, r20, r21, r22 = c
    return Matrix(((r00, r01, r02, x), (r10, r11, r12, y), (r20, r21, r22, z), (0, 0, 0, 1)))


def _aff(height):
    return Matrix.Translation((0, 0, height)) @ M


def _rig(name):
    arm = bpy.data.objects[name]
    return arm, json.loads(arm["rig_json"]), _aff(arm["rig_height"])


def build_rig(json_path, name):
    with open(json_path) as f:
        d = json.load(f)
    parts, joints, root = d["parts"], d["joints"], d["root"]
    height = -min(p["cf"][1] - p["size"][1] / 2 for p in parts.values())
    A = _aff(height)
    Wr = {n: _cf(p["cf"]) for n, p in parts.items()}

    for o in list(bpy.data.objects):
        if o.get("motor_rig") == name:
            bpy.data.objects.remove(o, do_unlink=True)
    arm = bpy.data.objects.new(name, bpy.data.armatures.new(name))
    arm["motor_rig"], arm["rig_json"], arm["rig_height"] = name, json.dumps(d), height
    arm.data.display_type = "STICK"
    arm.show_in_front = True
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    for o in bpy.context.selected_objects:
        o.select_set(False)
    arm.select_set(True)

    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    rb = eb.new(root)
    rb.head = A @ Wr[root].translation
    rb.tail = rb.head + Vector((0, -0.6, 0))
    parents = {parts[j["p0"]]["owner"] for j in joints}  # bones that drive another joint
    for j in joints:
        b = eb.new(j["p1"])
        b.head = A @ (Wr[j["p0"]] @ _cf(j["c0"])).translation
        to = A @ Wr[j["p1"]].translation - b.head
        if j["p1"] not in parents and to.length > 0.05:
            to = to * 2  # leaf limb (shin, forearm): tail at the far end, so IK targets the sole / fist
        b.tail = b.head + (to.normalized() * max(0.5, to.length) if to.length > 0.05 else Vector((0, 0, 0.8)))
    for j in joints:
        eb[j["p1"]].parent = eb[parts[j["p0"]]["owner"]]
    bpy.ops.object.mode_set(mode="OBJECT")

    for n, p in parts.items():
        sx, sy, sz = p["size"]
        me = bpy.data.meshes.new(f"{name}:{n}")
        hx, hy, hz = sx / 2, sz / 2, sy / 2  # Roblox (x, y, z) size -> Blender (x, z, y)
        v = [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
             (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        me.from_pydata(v, [], f)
        ob = bpy.data.objects.new(f"{name}:{n}", me)
        ob["motor_rig"] = name
        bpy.context.scene.collection.objects.link(ob)
        mat = bpy.data.materials.get(f"{name}:{n}") or bpy.data.materials.new(f"{name}:{n}")
        mat.diffuse_color = (*p["color"], 1)
        ob.data.materials.append(mat)
        ob.color = (*p["color"], 1)
        if p["transp"] >= 0.99:
            ob.display_type, ob.hide_render = "WIRE", True
        ob.parent, ob.parent_type, ob.parent_bone = arm, "BONE", p["owner"]
        bpy.context.view_layer.update()
        ob.matrix_world = A @ Wr[n] @ M
    bpy.context.scene.render.fps = 30
    return f"rig {name}: {len(joints)} joints, {len(parts)} parts, height {height}"


def clear_keys(act):
    for fc in _fcurves(act):
        fc.keyframe_points.clear()


def new_action(name, action, frames):
    arm = bpy.data.objects[name]
    act = bpy.data.actions.get(action) or bpy.data.actions.new(action)
    act.use_fake_user = True
    clear_keys(act)  # re-keying must not keep keys an earlier run moved (overlap) or dropped
    arm.animation_data_create()
    arm.animation_data.action = act
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 0, frames
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return f"action {action} 0..{frames}"


def key(name, frame, spec, interp=None):
    """Key a full pose: every bone not in spec goes back to rest. spec values: (rx, ry, rz)
    or {"r": (rx, ry, rz), "t": (x, y, z)} with t only for the Torso/root."""
    arm = bpy.data.objects[name]
    for pb in arm.pose.bones:
        val = spec.get(pb.name, (0, 0, 0))
        r, t = (val.get("r", (0, 0, 0)), val.get("t", (0, 0, 0))) if isinstance(val, dict) else (val, (0, 0, 0))
        order = val.get("o", "XYZ") if isinstance(val, dict) else "XYZ"  # "ZYX" twists about the limb before swinging it
        rest = pb.bone.matrix_local.to_3x3()
        q = Euler([a * 0.0174533 for a in r], order).to_quaternion()
        pb.rotation_quaternion = (rest.inverted() @ q.to_matrix() @ rest).to_quaternion()
        pb.location = rest.inverted() @ Vector(t)
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        pb.keyframe_insert("location", frame=frame)
    if interp:
        set_interp(name, interp)


def _fcurves(act):
    # Blender 5 keeps F-curves in layered actions (layers > strips > channelbags)
    if hasattr(act, "layers"):
        return [fc for ly in act.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]
    return list(act.fcurves)


def set_interp(name, interp="BEZIER"):
    act = bpy.data.objects[name].animation_data.action
    for fc in _fcurves(act):
        for kp in fc.keyframe_points:
            kp.interpolation = interp
            if interp == "BEZIER":
                kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"


PRE_OFF = {"Torso": -1, "Head": 1}
POST_OFF = {"Right Arm": 1, "Left Arm": 1, "Right Arm Lower": 2, "Left Arm Lower": 2, "Head": 2}


def overlap(name, impact, pre=PRE_OFF, post=POST_OFF):
    """Break the full-pose keys into overlapping action (battle VFX guidelines: hips lead, limbs and head
    settle after). Keys before the impact frame shift by pre[bone], keys after it by post[bone]; the first,
    last and impact keys never move, so the impact pose (and any Kit muzzle numbers taken from it) stays exact.
    Run after set_interp and before plant."""
    act = bpy.data.objects[name].animation_data.action
    moved = 0
    for fc in _fcurves(act):
        if '"' not in fc.data_path:
            continue
        bone = fc.data_path.split('"')[1]
        if fc.data_path.endswith("location"):
            continue  # torso height stays in step with the foot keys, or the legs cannot reach the floor
        kps = sorted(fc.keyframe_points, key=lambda k: k.co.x)
        if len(kps) < 3:
            continue
        f0, f1 = kps[0].co.x, kps[-1].co.x
        want = []
        for kp in kps:
            f = kp.co.x
            off = 0 if f in (f0, f1, impact) else (pre.get(bone, 0) if f < impact else post.get(bone, 0))
            want.append(f + off)
        for i in range(1, len(want) - 1):  # keep keys strictly ordered and the ends fixed
            want[i] = max(want[i], want[i - 1] + 1)
        for i in range(len(want) - 2, 0, -1):
            want[i] = min(want[i], want[i + 1] - 1)
        for kp, w in zip(kps, want):
            d = w - kp.co.x
            if d:
                kp.co.x += d
                kp.handle_left.x += d
                kp.handle_right.x += d
                moved += 1
        fc.update()
    return f"overlap@{impact}: {moved} keys"


def head_follow(name, impact=None, lead=3, omega=17.0, zeta=0.5, head="Head", settle=4):
    """Battle guidelines Fix 2: make the head lead into the strike and lag + overshoot after it.
    Samples the head's armature-space rotation per frame, aims it `lead` frames ahead before the impact
    frame, then runs an underdamped spring (omega rad/s, zeta) toward that target in armature space, and
    rewrites the head's local keys on every frame. First frame exact; the last `settle` frames blend back to
    the clip so the next clip still starts clean. Run after overlap and before plant."""
    arm = bpy.data.objects[name]
    sc = bpy.context.scene
    act = arm.animation_data.action
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
    pb = arm.pose.bones[head]
    Q, T = [], []
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        Q.append(pb.matrix.to_quaternion())
        T.append(pb.matrix.translation.copy())
    n = len(Q)
    imp = (impact - f0) if impact is not None else n
    tgt = [Q[min(i + lead, imp, n - 1)] if i < imp else Q[i] for i in range(n)]
    cur, w, sub, dt = Q[0].copy(), Vector((0, 0, 0)), 8, 1 / 30
    out = [cur.copy()]
    for i in range(1, n):
        for _ in range(sub):
            err = tgt[i] @ cur.inverted()
            if err.w < 0:
                err.negate()
            ax, ang = err.to_axis_angle()
            w += (ax * ang * omega * omega - w * 2 * zeta * omega) * (dt / sub)
            step = w * (dt / sub)
            if step.length > 1e-9:
                cur = Quaternion(step.normalized(), step.length) @ cur
        k = max(0.0, (i - (n - 1 - settle)) / settle) if settle else 0.0
        out.append(cur.slerp(Q[i], k * k) if k > 0 else cur.copy())
    for fc in _fcurves(act):
        if fc.data_path == f'pose.bones["{head}"].rotation_quaternion':
            fc.keyframe_points.clear()
    peak = 0.0
    for i, f in enumerate(range(f0, f1 + 1)):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        pb.matrix = Matrix.Translation(T[i]) @ out[i].to_matrix().to_4x4()
        bpy.context.view_layer.update()
        pb.keyframe_insert("rotation_quaternion", frame=f)
        peak = max(peak, math.degrees(Q[i].rotation_difference(out[i]).angle))
    return f"head_follow: {n} f, max deviation {peak:.1f} deg"


LEGS = (("Left Leg", "Left Leg Lower", "FootL"), ("Right Leg", "Right Leg Lower", "FootR"))


def add_foot_targets(name, stance):
    """Ground target empties for the feet. stance = {"FootL": (x, y), "FootR": (x, y)}.
    plant() solves the legs onto them; Blender IK is not used because R6 hips pivot at the
    torso edge, which makes IK roll the leg blocks."""
    for tag, (x, y) in stance.items():
        o = bpy.data.objects.get(f"{name}:{tag}") or bpy.data.objects.new(f"{name}:{tag}", None)
        if o.name not in bpy.context.scene.collection.objects:
            bpy.context.scene.collection.objects.link(o)
        o["motor_rig"], o.empty_display_size, o.empty_display_type = name, 0.3, "CIRCLE"
        o.location, o.rotation_euler = (x, y, 0), (1.5708, 0, 0)
    return "foot targets " + ", ".join(stance)


def _set_rest_rot(pb, q):
    rest = pb.bone.matrix_local.to_3x3()
    pb.rotation_quaternion = (rest.inverted() @ q.to_matrix() @ rest).to_quaternion()


def _solve_leg(arm, thigh, shin, target, yaw=0.0):
    """Hinge-knee leg solve: sole (shin tail) lands on target, knee faces the foot's yaw."""
    pt, ps = arm.pose.bones[thigh], arm.pose.bones[shin]
    a = ps.bone.head_local - pt.bone.head_local  # hip -> knee (rest)
    b = ps.bone.tail_local - ps.bone.head_local  # knee -> sole (rest)
    torso = pt.parent
    Rt = (torso.matrix.to_3x3() @ torso.bone.matrix_local.to_3x3().inverted()).to_quaternion()
    _set_rest_rot(pt, Quaternion()); _set_rest_rot(ps, Quaternion())
    bpy.context.view_layer.update()
    D = Vector(target) - pt.head  # posed hip pivot -> target, armature space
    d = D.length
    S = lambda th: a + Quaternion((1, 0, 0), th) @ b
    lo, hi = 0.0, 2.6  # |S| shrinks as the knee bends
    if S(lo).length <= d:
        th = 0.0
    else:
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if S(mid).length > d else (lo, mid)
        th = (lo + hi) / 2
    s = S(th)
    R0 = s.normalized().rotation_difference(D.normalized())
    # twist about D so the leg's forward (-Y) points along the foot's yaw
    axis = D.normalized()
    f = R0 @ Vector((0, -1, 0)); fd = Quaternion((0, 0, 1), yaw) @ Vector((0, -1, 0))
    f -= axis * f.dot(axis); fd -= axis * fd.dot(axis)
    tw = f.angle(fd) if f.length > 1e-4 and fd.length > 1e-4 else 0.0
    if f.cross(fd).dot(axis) < 0:
        tw = -tw
    R = Quaternion(axis, tw) @ R0
    _set_rest_rot(pt, Rt.inverted() @ R)
    _set_rest_rot(ps, Quaternion((1, 0, 0), th))
    return th


def plant(name, f0=None, f1=None):
    """Per frame: read the (interpolated) torso pose and foot targets, solve both legs and key
    them. Run after all body keys and set_interp. Removes foot sliding entirely."""
    arm = bpy.data.objects[name]
    sc = bpy.context.scene
    f0 = sc.frame_start if f0 is None else f0
    f1 = sc.frame_end if f1 is None else f1
    worst = 0.0
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        for thigh, shin, tag in LEGS:
            tgt = bpy.data.objects[f"{name}:{tag}"]
            _solve_leg(arm, thigh, shin, tgt.matrix_world.translation, tgt.rotation_euler.z)
            bpy.context.view_layer.update()
            worst = max(worst, (arm.pose.bones[shin].tail - tgt.matrix_world.translation).length)
            for bn in (thigh, shin):
                arm.pose.bones[bn].keyframe_insert("rotation_quaternion", frame=f)
    return f"planted {f0}..{f1}, worst sole error {worst:.3f}"


def feet(name, frame, L=None, R=None):
    """Key the foot targets: L/R are (x, y) or (x, y, z) in studs; omitted = keep current."""
    for tag, v in (("FootL", L), ("FootR", R)):
        o = bpy.data.objects[f"{name}:{tag}"]
        if v is not None:
            o.location = (v[0], v[1], v[2] if len(v) > 2 else 0)
        o.keyframe_insert("location", frame=frame)


KEYS = {"RootJoint": "root", "Neck": "neck", "Right Shoulder": "rs", "Left Shoulder": "ls",
        "Right Hip": "rh", "Left Hip": "lh", "Right Elbow": "re", "Left Elbow": "le",
        "Right Knee": "rk", "Left Knee": "lk",
        "TridentGrip": "grip"}  # Tide: trident turning in the left fist (pseudo-joint, a Weld at runtime)


def transforms(name):
    """Motor6D.Transform per joint at the current frame: C0^-1 * Part0^-1 * Part1 * C1."""
    arm, d, A = _rig(name)
    Ai = A.inverted()
    bpy.context.view_layer.update()
    W = {n: Ai @ bpy.data.objects[f"{name}:{n}"].matrix_world @ M for n in d["parts"]}
    return {j["name"]: _cf(j["c0"]).inverted() @ W[j["p0"]].inverted() @ W[j["p1"]] @ _cf(j["c1"]) for j in d["joints"]}


def bake(name, action, out_path=None, step=1):
    """Sample every `step` frames; returns a Luau table entry `Action = { fps=..., <key> = {...} }`."""
    arm = bpy.data.objects[name]
    arm.animation_data.action = bpy.data.actions[action]
    sc = bpy.context.scene
    f0, f1 = int(arm.animation_data.action.frame_range[0]), int(arm.animation_data.action.frame_range[1])
    rig = json.loads(arm["rig_json"])
    data, prev = {KEYS[j["name"]]: [] for j in rig["joints"] if j["name"] in KEYS}, {}  # only joints this rig has
    for f in range(f0, f1 + 1, step):
        sc.frame_set(f)
        for jn, T in transforms(name).items():
            k = KEYS.get(jn)
            if not k:
                continue
            q = T.to_quaternion()
            if k in prev and prev[k].dot(q) < 0:
                q.negate()  # keep neighbours on the same hemisphere so the client lerp takes the short way
            prev[k] = q
            vals = ([T.translation.x, T.translation.y, T.translation.z] if k == "root" else []) + [q.x, q.y, q.z, q.w]
            data[k].extend(round(v, 4) for v in vals)
    body = ", ".join(f"{k} = {{ {', '.join(f'{v:g}' for v in vs)} }}" for k, vs in data.items())
    text = f"\t{action} = {{ fps = {30 // step}, n = {len(range(f0, f1 + 1, step))}, {body} }},\n"
    if out_path:
        with open(out_path, "w") as fh:
            fh.write(text)
    return text if len(text) < 600 else f"{action}: {len(text)} chars -> {out_path}"


def check_rest(name):
    """All transforms should be identity at rest; returns the largest error."""
    arm = bpy.data.objects[name]
    saved = arm.animation_data.action if arm.animation_data else None
    if arm.animation_data:
        arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion, pb.location = Quaternion(), Vector()
    err = max(max(abs(a - b) for ra, rb in zip(T, Matrix.Identity(4)) for a, b in zip(ra, rb)) for T in transforms(name).values())
    if saved:
        arm.animation_data.action = saved
    return f"max rest error {err:.5f}"
