import bpy, sys, math
sys.path.insert(0, "C:/Users/disha/movie/scripts")
import importlib, lib_retarget as L
importlib.reload(L)
from mathutils import Vector, Matrix

bpy.ops.wm.open_mainfile(filepath="C:/Users/disha/movie/characters/div_suit.blend")
sc = bpy.context.scene; sc.render.fps = 24
tgt = bpy.data.objects["Div.rig"]
print("TGT xform", tgt.matrix_world.to_translation(), tgt.scale[:], tgt.rotation_euler[:])

src, a, b = L.load_bvh("07_04")
frames = list(range(a, b + 1))
S = L.sample(src, frames)
Y = L.facing_yaw(S[0])
S = L.align(S, Y)
cyc = L.find_cycle(S, 10, len(S) - 1)
print("CYCLE", cyc)
_, ca, cb = cyc
# walking direction -> make it -Y
d = S[cb]["Hips"][1] - S[ca]["Hips"][1]; d.z = 0
yaw2 = Matrix.Rotation(-math.atan2(d.y, d.x) - math.pi / 2, 3, 'Z')   # map d to -Y
print("WALKDIR", d, "len", d.length)
ref = S[0]
R = L.Retargeter(tgt)
R.build_ref(ref)
D = L.deltas(S, ref)
t_hips = R.ref["mixamorig:Hips"].translation
s_hips_h = ref["Hips"][1].z
k = t_hips.z / s_hips_h
print("SCALE k", k, "t_hips", t_hips, "s_hips_h", s_hips_h)
out = []
n = 120
seg = cb - ca
step = (S[cb]["Hips"][1] - S[ca]["Hips"][1]); step.z = 0
for i in range(n):
    loop, j = divmod(i, seg)
    s = ca + j
    W = {kk: yaw2 @ v for kk, v in D[s].items()}
    p = S[s]["Hips"][1] - ref["Hips"][1] + step * loop
    p = yaw2 @ p
    hp = t_hips + Vector((p.x * k, p.y * k, p.z * k))
    out.append((W, hp, None))
R.bake(out, 1, "walk_test")
sc.frame_start, sc.frame_end = 1, n
cam = bpy.data.objects["Camera"]; cam.parent = None
sc.render.resolution_x, sc.render.resolution_y = 640, 640
for f in (1, 15, 30, 60, 100):
    sc.frame_set(f)
    hp = tgt.matrix_world @ tgt.pose.bones["mixamorig:Hips"].head
    cam.location = (hp.x + 4.0, hp.y - 1.0, 1.0); cam.rotation_euler = (math.radians(90), 0, math.radians(76))
    sc.render.filepath = f"C:/Users/disha/AppData/Local/Temp/claude/C--Users-disha/aac1c333-351d-46cf-875e-51ea5365f4de/scratchpad/rt/walk_{f}.png"
    bpy.ops.render.render(write_still=True)
print("RT OK")
