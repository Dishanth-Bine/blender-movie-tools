import bpy, glob, os
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="C:/Users/disha/movie/assets/car/CarConcept.glb")
for o in bpy.data.objects:
    if o.type == 'MESH':
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = [round(min(p[i] for p in bb), 2) for i in range(3)]; mx = [round(max(p[i] for p in bb), 2) for i in range(3)]
        print("CAR", o.name, "parent=", o.parent.name if o.parent else None, len(o.data.vertices), mn, mx, [m.name for m in o.data.materials][:3])
    else:
        print("CAROBJ", o.type, o.name, o.parent.name if o.parent else None)
for f in sorted(glob.glob("C:/Users/disha/movie/assets/mocap/*.bvh")):
    bpy.ops.import_anim.bvh(filepath=f, global_scale=0.056444, rotate_mode='NATIVE', axis_forward='-Z', axis_up='Y')
    a = bpy.context.object; act = a.animation_data.action
    fr = act.frame_range
    print("BVH", os.path.basename(f), "frames", fr[:], "bones", len(a.data.bones), "fps?", bpy.context.scene.render.fps)
print("BONES", [b.name for b in a.data.bones])
