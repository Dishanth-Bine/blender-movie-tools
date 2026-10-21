import bpy, math, sys, numpy as np
from mathutils import Matrix
name = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f"C:/Users/disha/movie/characters/ai/{name}_shape.glb")
objs = [o for o in bpy.context.selected_objects if o.type == 'MESH']
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.select_all(action='DESELECT')
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
o = objs[0]
co = np.array([v.co[:] for v in o.data.vertices])
c = co.mean(0); X = co - c
w, V = np.linalg.eigh(np.cov(X.T)); ax = V[:, np.argmax(w)]
if ax[2] < 0: ax = -ax
ang = math.atan2(ax[1], ax[2])           # tilt within the Y-Z plane
print("AXIS", np.round(ax, 3), "TILT_DEG", round(math.degrees(ang), 1))
o.data.transform(Matrix.Rotation(ang, 4, 'X'))
co = np.array([v.co[:] for v in o.data.vertices])
print("NEW DIMS", np.round(co.max(0) - co.min(0), 3))
bpy.ops.export_scene.gltf(filepath=f"C:/Users/disha/movie/characters/ai/{name}_shape.glb", use_selection=True)
print("UPRIGHT OK")
