"""Test scene: politician arrives by car, steps out, walks the red carpet waving to the crowd."""
import bpy, sys, math, random
sys.path.insert(0, "C:/Users/disha/movie/scripts")
import lib_retarget as L
from mathutils import Vector, Matrix, Quaternion, Euler

random.seed(7)
OUT = "C:/Users/disha/movie"
FPS = 24
F_END = 336
POL_FILE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else f"{OUT}/characters/div_suit.blend"
POL_RIG = "Div.rig"

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, F_END

# ------------------------------------------------------------------ materials
def mat(name, rgb, rough=0.5, metal=0.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit[0], 1); b.inputs["Emission Strength"].default_value = emit[1]
    return m

def noise_mat(name, c1, c2, scale, rough=0.8, bump=0.2):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = scale; tex.inputs["Detail"].default_value = 8
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*c1, 1); ramp.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = bump
    nt.links.new(tex.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough
    return m

def box(name, loc, size, material, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(material)
    if bevel:
        b = o.modifiers.new("b", 'BEVEL'); b.width = bevel; b.segments = 2
    return o

def cyl(name, loc, r, h, material, verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, vertices=verts); o = bpy.context.object
    o.name = name; o.data.materials.append(material); bpy.ops.object.shade_smooth(); return o

M_ASPH = noise_mat("Asphalt", (0.035, 0.035, 0.04), (0.08, 0.08, 0.085), 180, 0.85, 0.15)
M_STONE = noise_mat("Stone", (0.55, 0.53, 0.5), (0.68, 0.66, 0.62), 40, 0.6, 0.05)
M_CARPET = noise_mat("Carpet", (0.32, 0.015, 0.02), (0.45, 0.03, 0.035), 300, 0.95, 0.3)
M_CURB = mat("Curb", (0.6, 0.6, 0.58), 0.7)
M_GOLD = mat("Brass", (0.85, 0.62, 0.25), 0.25, 1.0)
M_ROPE = mat("Rope", (0.45, 0.02, 0.03), 0.6)
M_BARRIER = mat("Barrier", (0.75, 0.76, 0.78), 0.35, 1.0)
M_WALL = noise_mat("Facade", (0.78, 0.74, 0.66), (0.86, 0.83, 0.76), 20, 0.7, 0.05)
M_GLASS = mat("Glass", (0.05, 0.08, 0.1), 0.05, 0.6)
M_LINE = mat("RoadLine", (0.9, 0.9, 0.85), 0.6)
M_FLAG1 = mat("Flag1", (1.0, 0.45, 0.05), 0.8)
M_FLAG2 = mat("Flag2", (0.95, 0.95, 0.95), 0.8)
M_FLAG3 = mat("Flag3", (0.05, 0.45, 0.1), 0.8)
M_POLE = mat("Pole", (0.8, 0.8, 0.82), 0.3, 1.0)
M_BLD = [noise_mat(f"Bld{i}", c, tuple(min(1, v * 1.15) for v in c), 15, 0.7, 0.02)
         for i, c in enumerate([(0.55, 0.5, 0.45), (0.35, 0.38, 0.42), (0.62, 0.58, 0.52), (0.45, 0.42, 0.4)])]
M_TREE = noise_mat("Leaves", (0.05, 0.18, 0.04), (0.12, 0.3, 0.06), 6, 0.8, 0.4)
M_TRUNK = mat("Trunk", (0.18, 0.11, 0.06), 0.9)

# ------------------------------------------------------------------ ground & set
box("Road", (-8, 10, -0.05), (40, 80, 0.1), M_ASPH)
for y in range(-30, 50, 6):
    box("Lane", (-3.5, y, 0.002), (0.15, 3, 0.004), M_LINE)
box("Plaza", (15, 10, -0.05), (28, 80, 0.1), M_STONE).location.z = 0.07
box("Curb", (1.35, 10, 0.06), (0.3, 80, 0.14), M_CURB)
carpet = box("RedCarpet", (8.0, 0.0, 0.13), (13.0, 1.8, 0.02), M_CARPET)
# stanchions with ropes on both sides of the carpet
for side in (-1, 1):
    ys = side * 1.15
    xs = [2.6 + i * 1.6 for i in range(8)]
    for x in xs:
        cyl("Post", (x, ys, 0.6), 0.025, 0.95, M_GOLD)
        cyl("PostBase", (x, ys, 0.14), 0.13, 0.04, M_GOLD)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, location=(x, ys, 1.09)); s = bpy.context.object
        s.data.materials.append(M_GOLD); bpy.ops.object.shade_smooth()
    for a, b in zip(xs[:-1], xs[1:]):
        # sagging rope as a curve
        cu = bpy.data.curves.new("rope", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.018; cu.bevel_resolution = 3
        sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
        for i, (px, pz) in enumerate(((a, 1.0), ((a + b) / 2, 0.82), (b, 1.0))):
            bp = sp.bezier_points[i]; bp.co = (px, ys, pz); bp.handle_left_type = bp.handle_right_type = 'AUTO'
        ro = bpy.data.objects.new("Rope", cu); sc.collection.objects.link(ro); cu.materials.append(M_ROPE)
    # metal crowd barrier behind
    for i in range(6):
        x0 = 2.4 + i * 2.1
        for dx in (0.05, 2.0):
            cyl("BarLeg", (x0 + dx, side * 2.0, 0.6), 0.02, 1.0, M_BARRIER, 8)
        box("BarTop", (x0 + 1.02, side * 2.0, 1.08), (2.0, 0.04, 0.04), M_BARRIER)
        box("BarBot", (x0 + 1.02, side * 2.0, 0.3), (2.0, 0.04, 0.04), M_BARRIER)
        for k in range(12):
            cyl("BarRod", (x0 + 0.15 + k * 0.155, side * 2.0, 0.69), 0.008, 0.78, M_BARRIER, 6)

# building at the end of the carpet
box("Hall", (21, 0, 6), (12, 30, 12), M_WALL)
for i in range(4):
    box("Step", (14.4 + i * 0.4, 0, 0.14 + i * 0.15), (0.4 + (3 - i) * 0.0, 9 - i * 0.6, 0.15), M_STONE)
for y in (-3.5, -1.8, 1.8, 3.5):
    cyl("Column", (15.6, y, 4.7), 0.38, 9.0, M_WALL, 32)
box("Portico", (15.6, 0, 9.4), (1.4, 10, 0.8), M_WALL)
box("Door", (15.02, 0, 2.0), (0.05, 2.6, 3.6), M_GLASS)
for row in range(3):
    for y in (-11, -8, -5.5, 5.5, 8, 11):
        box("Win", (14.98, y, 2.5 + row * 3.2), (0.05, 1.6, 2.2), M_GLASS)
# flags
for y, mats in ((-5.0, (M_FLAG1, M_FLAG2, M_FLAG3)), (5.0, (M_FLAG1, M_FLAG2, M_FLAG3))):
    cyl("FlagPole", (13.5, y, 4), 0.05, 8, M_POLE)
    for k, m in enumerate(mats):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(13.5, y + 0.85, 7.55 - k * 0.32))
        f = bpy.context.object; f.scale = (0.02, 1.6, 0.32); f.rotation_euler = (math.radians(90), 0, math.radians(90))
        bpy.ops.object.transform_apply(scale=True)
        f.data.materials.append(m)
        w = f.modifiers.new("wave", 'WAVE'); w.use_normal = True; w.height = 0.08; w.width = 0.6; w.speed = 0.12
# city backdrop across the road
random.seed(3)
def facade_mat(name, wall, glass_tint):
    """Office facade: brick texture used as a window grid."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0; br.squash = 1.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.18
    br.inputs["Brick Width"].default_value = 1.6; br.inputs["Row Height"].default_value = 3.2
    br.inputs["Color1"].default_value = (*glass_tint, 1); br.inputs["Color2"].default_value = (*glass_tint, 1)
    br.inputs["Mortar"].default_value = (*wall, 1)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(br.outputs["Fac"], inv.inputs[1])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.05; mr.inputs["To Max"].default_value = 0.75
    nt.links.new(inv.outputs[0], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], b.inputs["Roughness"])
    met = nt.nodes.new("ShaderNodeMath"); met.operation = 'MULTIPLY'; met.inputs[1].default_value = 0.7
    nt.links.new(inv.outputs[0], met.inputs[0]); nt.links.new(met.outputs[0], b.inputs["Metallic"])
    return m
FAC = [facade_mat(f"Office{i}", w, g) for i, (w, g) in enumerate([
    ((0.62, 0.58, 0.52), (0.06, 0.09, 0.12)), ((0.3, 0.32, 0.35), (0.1, 0.14, 0.18)),
    ((0.7, 0.66, 0.6), (0.05, 0.07, 0.08)), ((0.45, 0.33, 0.27), (0.08, 0.1, 0.12))])]
for i in range(14):
    h = random.uniform(10, 34); y = -30 + i * 6.5
    o = box("City", (-21 - random.uniform(0, 4), y, h / 2), (8, 6, h), random.choice(FAC))
# street trees: several leafy clumps per tree
M_TREE2 = noise_mat("Leaves2", (0.03, 0.12, 0.02), (0.15, 0.32, 0.07), 25, 0.85, 0.8)
for i in range(10):
    y = -25 + i * 7 + random.uniform(-1, 1)
    cyl("Trunk", (-11, y, 1.6), 0.13, 3.2, M_TRUNK, 10)
    for k in range(7):
        r = random.uniform(0.9, 1.4)
        c = (-11 + random.uniform(-1, 1), y + random.uniform(-1, 1), 3.8 + random.uniform(-0.4, 1.0))
        bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=4, location=c); t = bpy.context.object
        t.data.materials.append(M_TREE2)
        d = t.modifiers.new("d", 'DISPLACE'); tx = bpy.data.textures.new("tt", 'CLOUDS'); tx.noise_scale = 0.35
        d.texture = tx; d.strength = 0.55
        bpy.ops.object.shade_smooth()

# ------------------------------------------------------------------ car
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=f"{OUT}/assets/car/CarConcept.glb")
car_objs = [o for o in bpy.data.objects if o not in before]
car_root = bpy.data.objects.new("CarRoot", None); sc.collection.objects.link(car_root)
for o in car_objs:
    if o.parent is None: o.parent = car_root
for m in bpy.data.materials:
    if m.name.startswith("Paint") and m.node_tree:
        b = m.node_tree.nodes.get("Principled BSDF")
        if b:
            for l in list(b.inputs["Base Color"].links): m.node_tree.links.remove(l)
            b.inputs["Base Color"].default_value = (0.008, 0.008, 0.01, 1)
            b.inputs["Metallic"].default_value = 0.6; b.inputs["Roughness"].default_value = 0.18
            b.inputs["Coat Weight"].default_value = 1.0
    if m.name == "Glass" and m.node_tree and m in [s.material for o in car_objs if o.type == 'MESH' for s in o.material_slots]:
        pass
for o in car_objs:
    if o.type == 'MESH':
        for s in o.material_slots:
            if s.material and s.material.name.lower().startswith("glass") and s.material.node_tree:
                b = s.material.node_tree.nodes.get("Principled BSDF")
                if b:
                    b.inputs["Base Color"].default_value = (0.01, 0.01, 0.012, 1)
                    b.inputs["Alpha"].default_value = 0.92
# drive in: from y=+24 to y=0 between frames 1-66 (ease out)
car_root.location = (0, 24, 0); car_root.keyframe_insert("location", frame=1)
car_root.location = (0, 0, 0); car_root.keyframe_insert("location", frame=66)
for fc in car_root.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = 'SINE'; kp.easing = 'EASE_OUT'
# wheels spin according to travel
wheels = [o for o in car_objs if o.name.startswith("Wheel") and o.type == 'EMPTY']
for f in range(1, 70):
    sc.frame_set(f)
    dist = 24 - car_root.location.y
    for w in wheels:
        w.delta_rotation_euler = (0, 0, 0)
        w.delta_rotation_euler.x = dist / 0.45
        w.keyframe_insert("delta_rotation_euler", frame=f)
# passenger door (+X side) on a hinge at its front edge
door = bpy.data.objects["BodyDoorLColor1"]
hinge = bpy.data.objects.new("DoorHinge", None); sc.collection.objects.link(hinge)
hinge.parent = car_root; hinge.location = (1.02, -0.97, 0.5)
sc.frame_set(1)
mw = door.matrix_world.copy(); door.parent = hinge; door.matrix_world = mw
hinge.rotation_euler = (0, 0, 0); hinge.keyframe_insert("rotation_euler", frame=90)
hinge.rotation_euler = (0, 0, math.radians(-68)); hinge.keyframe_insert("rotation_euler", frame=108)
for fc in hinge.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = 'BACK'; kp.easing = 'EASE_OUT'; kp.back = 0.6
sc.frame_set(1)

# ------------------------------------------------------------------ helpers for characters
def append_character(path, rig_name):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = [n for n in src.objects]
    rig = None
    keep = set()
    for o in dst.objects:
        if o is None: continue
        if o.name.startswith(rig_name) and o.type == 'ARMATURE': rig = o
    keep = {rig} | set(rig.children_recursive)
    for o in dst.objects:
        if o in keep: sc.collection.objects.link(o)
        else: bpy.data.objects.remove(o)
    return rig

def ground_offset(rig, frames):
    """How far to raise the rig so its lowest foot touches the ground on these frames."""
    lows = []
    rest_ankle = min((rig.matrix_world @ rig.data.bones[n].head_local).z for n in ("mixamorig:LeftFoot", "mixamorig:RightFoot"))
    for f in frames:
        sc.frame_set(f)
        z = min((rig.matrix_world @ rig.pose.bones[n].head).z for n in ("mixamorig:LeftFoot", "mixamorig:RightFoot"))
        lows.append(z)
    return rest_ankle - min(lows)

def clip(name):
    src, a, b = L.load_bvh(name)
    S = L.sample(src, list(range(a, b + 1)))
    Y = L.facing_yaw(S[0])
    S = L.align(S, Y)
    return S

# ------------------------------------------------------------------ politician
pol = append_character(POL_FILE, POL_RIG)
pol.name = "Politician"
walk = clip("07_04")
_, ca, cb = L.find_cycle(walk, 10, len(walk) - 1)
d = walk[cb]["Hips"][1] - walk[ca]["Hips"][1]; d.z = 0
yaw2 = Matrix.Rotation(-math.atan2(d.y, d.x) - math.pi / 2, 3, 'Z')
wave = clip("143_25")
mid = len(wave) // 2
wave_side = "Left" if wave[mid]["LeftHand"][1].z > wave[mid]["RightHand"][1].z else "Right"
print("WAVE SIDE", wave_side)
wave_bones = [wave_side + n for n in ("Shoulder", "Arm", "ForeArm", "Hand")]
ref = walk[0]
R = L.Retargeter(pol)
R.build_ref(ref)
Dw = L.deltas(walk, ref)
Dv = L.deltas(wave, wave[0])
t_hips = R.ref["mixamorig:Hips"].translation.copy()
k = t_hips.z / ref["Hips"][1].z
seg = cb - ca
step = walk[cb]["Hips"][1] - walk[ca]["Hips"][1]; step.z = 0
wave_lo, wave_hi = 18, len(wave) - 8
wave_seq = list(range(wave_lo, wave_hi)) + list(range(wave_hi - 2, wave_lo, -1))

F_RISE0, F_RISE1, F_WALK = 104, 132, 133
F_WAVE = 150
frames = []
for f in range(1, F_END + 1):
    if f < F_WALK:
        s = ca; loop = 0
        W = {kk: yaw2 @ v for kk, v in Dw[s].items()}
        p = Vector((0, 0, 0))
        t = max(0.0, min(1.0, (f - F_RISE0) / (F_RISE1 - F_RISE0)))
        t = t * t * (3 - 2 * t)
        hp = t_hips + Vector((0, 0.25 * (1 - t), -0.62 * (1 - t)))
        # lean forward while rising
        lean = Matrix.Rotation(math.radians(35 * (1 - t)), 3, 'X')
        W = {kk: (lean @ v if kk in ("LowerBack", "Spine", "Spine1") else v) for kk, v in W.items()}
        frames.append((W, hp, None)); continue
    i = f - F_WALK
    loop, j = divmod(i, seg)
    s = ca + j
    W = {kk: yaw2 @ v for kk, v in Dw[s].items()}
    p = yaw2 @ (walk[s]["Hips"][1] - walk[ca]["Hips"][1] + step * loop)
    hp = t_hips + Vector((p.x * k, p.y * k, (walk[s]["Hips"][1].z - walk[ca]["Hips"][1].z) * k))
    extra = {}
    if f >= F_WAVE:
        bl = min(1.0, (f - F_WAVE) / 14.0); bl = bl * bl * (3 - 2 * bl)
        wv = Dv[wave_seq[(f - F_WAVE) % len(wave_seq)]]
        chest = W["Spine1"]
        for bn in wave_bones:
            target = chest @ wv["Spine1"].inverted() @ wv[bn]
            q = W[bn].to_quaternion().slerp(target.to_quaternion(), bl)
            W[bn] = q.to_matrix()
        # head turns side to side, greeting both sides of the crowd
        yaw = math.radians(28) * math.sin((f - F_WAVE) / FPS * 2 * math.pi / 3.2) * bl
        extra["mixamorig:Head"] = Matrix.Rotation(yaw, 3, 'Z')
    frames.append((W, hp, extra or None))
R.bake(frames, 1, "politician")
pol.location = (1.75, 0.05, 0.0); pol.rotation_euler = (0, 0, math.radians(90))
dz = ground_offset(pol, range(F_WALK, F_END, 3))
pol.location.z = dz + 0.13   # stand on the carpet
print("POL ground offset", dz)
# hidden until he starts getting out
pol_meshes = [o for o in pol.children_recursive if o.type == 'MESH']
for o in pol_meshes:
    o.hide_render = True; o.keyframe_insert("hide_render", frame=F_RISE0 - 1)
    o.hide_render = False; o.keyframe_insert("hide_render", frame=F_RISE0)

def pol_pos(f):
    sc.frame_set(f)
    return pol.matrix_world @ pol.pose.bones["mixamorig:Hips"].head

# ------------------------------------------------------------------ crowd
CROWD_CLIPS = ["143_25", "111_37", "113_27", "141_16"]
clips = {c: clip(c) for c in CROWD_CLIPS}
with bpy.data.libraries.load(f"{OUT}/assets/crowd.blend", link=False) as (src, dst):
    dst.objects = list(src.objects)
bases = {}
for o in dst.objects:
    if o and o.type == 'ARMATURE': bases[o.name.replace(".rig", "")] = o
for o in dst.objects:
    if o: sc.collection.objects.link(o)
for o in bases.values(): o.location = (0, -60, 0)   # templates parked off-screen
# give every crowd template its own clothing colours
random.seed(11)
done = set()
for rig in bases.values():
    hue = random.random(); sat = random.uniform(0.6, 1.2); val = random.uniform(0.7, 1.15)
    for o in rig.children_recursive:
        if o.type != 'MESH' or not any(k in o.name.lower() for k in ("suit", "casual", "sport")): continue
        for s in o.material_slots:
            m = s.material
            if not m or not m.node_tree or m.name in done: continue
            done.add(m.name)
            nt = m.node_tree; b = nt.nodes.get("Principled BSDF")
            if not b or not b.inputs["Base Color"].links: continue
            l = b.inputs["Base Color"].links[0]
            hs = nt.nodes.new("ShaderNodeHueSaturation")
            hs.inputs["Hue"].default_value = hue; hs.inputs["Saturation"].default_value = sat; hs.inputs["Value"].default_value = val
            nt.links.new(l.from_socket, hs.inputs["Color"]); nt.links.remove(l)
            nt.links.new(hs.outputs["Color"], b.inputs["Base Color"])

def bake_crowd_action(rig, cname, tag):
    S = clips[cname]; ref = S[0]
    Rr = L.Retargeter(rig); Rr.build_ref(ref)
    Dd = L.deltas(S, ref)
    th = Rr.ref["mixamorig:Hips"].translation.copy(); kk = th.z / ref["Hips"][1].z
    lo, hi = 10, len(S) - 4
    seq = list(range(lo, hi)) + list(range(hi - 2, lo, -1))
    # turn the whole clip so the person's AVERAGE facing during the clip is -Y (toward the carpet)
    side = Vector((0, 0, 0))
    for s in seq:
        v = S[s]["LeftUpLeg"][1] - S[s]["RightUpLeg"][1]; v.z = 0; side += v.normalized()
    Yc = Matrix.Rotation(-math.atan2(side.y, side.x), 3, 'Z')
    fr = []
    for s in seq:
        hp = th + Vector((0, 0, (S[s]["Hips"][1].z - S[lo]["Hips"][1].z) * kk))
        fr.append(({b: Yc @ m for b, m in Dd[s].items()}, hp, None))
    act = Rr.bake(fr, 1, f"{tag}_{cname}")
    return act, len(seq)

actions = {}
for nm, rig in bases.items():
    for cname in random.sample(CROWD_CLIPS, 2):
        act, n = bake_crowd_action(rig, cname, nm)
        rig.location = (0, 0, 0)
        dz = ground_offset(rig, range(1, n, 4))
        rig.location = (0, -60, 0)
        actions.setdefault(nm, []).append((act, n, dz))
        print("CROWD ACTION", nm, cname, n, round(dz, 3))
    rig.animation_data.action = None

def clone(rig):
    new = rig.copy(); sc.collection.objects.link(new)
    for ch in rig.children:
        c = ch.copy(); sc.collection.objects.link(c); c.parent = new
        for m in c.modifiers:
            if m.type == 'ARMATURE': m.object = new
        for gch in ch.children:
            g = gch.copy(); sc.collection.objects.link(g); g.parent = c
            for m in g.modifiers:
                if m.type == 'ARMATURE': m.object = new
    return new

spots = []
for side in (-1, 1):
    for i in range(13):
        spots.append((2.7 + i * 0.85 + random.uniform(-0.12, 0.12), side * (2.45 + random.uniform(0, 0.15))))
    for i in range(9):
        spots.append((3.1 + i * 1.15 + random.uniform(-0.2, 0.2), side * (3.25 + random.uniform(0, 0.25))))
names = list(bases.keys())
pol_track = {f: pol_pos(f) for f in range(1, F_END + 1, 6)}
crowd = []
for idx, (x, y) in enumerate(spots):
    nm = names[idx % len(names)]
    rig = clone(bases[nm])
    act, n, dz = random.choice(actions[nm])
    rig.animation_data_create()
    tr = rig.animation_data.nla_tracks.new()
    off = random.randint(0, n - 1)
    st = tr.strips.new(act.name, -off, act)
    st.repeat = math.ceil((F_END + off) / n) + 1
    rig.location = (x, y, 0.07 + dz)
    base_yaw = 0.0 if y > 0 else math.pi      # face the carpet (rig faces -Y by default)
    for f, p in pol_track.items():
        want = math.atan2(-(p.x - x), (p.y - y)) + math.pi  # yaw that makes -Y point at the politician
        d = (want - base_yaw + math.pi) % (2 * math.pi) - math.pi
        d = max(-math.radians(55), min(math.radians(55), d))
        rig.rotation_euler = (0, 0, base_yaw + d)
        rig.keyframe_insert("rotation_euler", frame=f)
    crowd.append(rig)
print("CROWD COUNT", len(crowd))

# ------------------------------------------------------------------ lighting
world = bpy.data.worlds.new("Sky"); sc.world = world; world.use_nodes = True
nt = world.node_tree
sky = nt.nodes.new("ShaderNodeTexSky"); sky.sky_type = 'NISHITA'
sky.sun_elevation = math.radians(38); sky.sun_rotation = math.radians(210); sky.sun_intensity = 0.5
nt.links.new(sky.outputs["Color"], nt.nodes["Background"].inputs["Color"])
nt.nodes["Background"].inputs["Strength"].default_value = 0.35
bpy.ops.object.light_add(type='SUN'); sun = bpy.context.object; sun.name = "Sun"
sun.data.energy = 4.0; sun.data.angle = math.radians(1.5); sun.data.color = (1.0, 0.95, 0.88)
sun.rotation_euler = (math.radians(52), 0, math.radians(210 - 180 + 90))

ee = sc.eevee
ee.taa_render_samples = 32
ee.use_shadows = True
ee.use_raytracing = True
ee.ray_tracing_options.resolution_scale = '2'
ee.use_fast_gi = True
sc.render.use_motion_blur = True
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass

# ------------------------------------------------------------------ cameras
def camera(name, lens=35):
    cd = bpy.data.cameras.new(name); cd.lens = lens
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c); return c

def aim(cam, loc, target, f):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)

c1 = camera("Cam_Arrive", 32)
aim(c1, (10.5, -10.0, 4.2), (0.5, 5.0, 0.6), 1)
aim(c1, (9.0, -8.6, 3.6), (0.5, 0.5, 0.7), 84)

c2 = camera("Cam_Door", 35)
aim(c2, (3.9, -1.65, 1.0), (1.6, 0.0, 1.0), 85)
aim(c2, (3.75, -1.6, 1.05), (1.7, 0.05, 1.3), 132)
c2.data.dof.use_dof = True; c2.data.dof.focus_distance = 2.8; c2.data.dof.aperture_fstop = 2.8

c3 = camera("Cam_Track", 45)
c3.data.dof.use_dof = True; c3.data.dof.aperture_fstop = 2.2
for f in range(F_WALK, F_END + 1, 4):
    p = pol_pos(f)
    t = (f - F_WALK) / (F_END - F_WALK)
    loc = (p.x + 4.2 - 0.6 * t, p.y - 1.6 + 1.2 * t, 1.25 + 0.25 * t)
    aim(c3, loc, (p.x, p.y, p.z + 0.45), f)
    c3.data.dof.focus_distance = (Vector(loc) - p).length
    c3.data.dof.keyframe_insert("focus_distance", frame=f)

for f, c in ((1, c1), (85, c2), (F_WALK, c3)):
    mk = sc.timeline_markers.new(c.name, frame=f); mk.camera = c
sc.camera = c1

# ------------------------------------------------------------------ output
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = f"{OUT}/renders/test1/frame_"
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/scenes/test1_politician.blend")
print("SCENE SAVED")
