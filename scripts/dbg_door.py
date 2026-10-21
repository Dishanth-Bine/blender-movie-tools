import bpy
from mathutils import Vector
sc = bpy.context.scene
d = bpy.data.objects["BodyDoorLColor1"]; h = bpy.data.objects["DoorHinge"]; u = bpy.data.objects["BodyUnderside"]
print("UNDERSIDE local", u.matrix_local.to_euler(), u.location, u.scale[:])
for f in (80, 100, 112):
    sc.frame_set(f)
    bb = [d.matrix_world @ Vector(c) for c in d.bound_box]
    print("F", f, "hinge world", tuple(round(v, 2) for v in h.matrix_world.translation), "door min", [round(min(p[i] for p in bb), 2) for i in range(3)], "max", [round(max(p[i] for p in bb), 2) for i in range(3)])
