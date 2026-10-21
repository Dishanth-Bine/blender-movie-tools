import bpy, math, sys
from mathutils import Vector
name = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=f"C:/Users/disha/movie/characters/ai/{name}_shape.glb")
objs = [o for o in bpy.context.selected_objects if o.type == 'MESH']
# normalise: 1.75 m tall, feet on floor, centred
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
s = 1.75 / (mx.z - mn.z)
root = bpy.data.objects.new("root", None); sc.collection.objects.link(root)
for o in bpy.context.selected_objects:
    if o.parent is None: o.parent = root
root.scale = (s, s, s)
root.location = (-(mn.x + mx.x) / 2 * s, -(mn.y + mx.y) / 2 * s, -mn.z * s)
clay = bpy.data.materials.new("Clay"); clay.use_nodes = True
b = clay.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.75, 0.72, 0.68, 1); b.inputs["Roughness"].default_value = 0.55
for o in objs:
    o.data.materials.clear(); o.data.materials.append(clay)
    for p in o.data.polygons: p.use_smooth = True
print("VERTS", sum(len(o.data.vertices) for o in objs), "DIMS", tuple(round(v, 3) for v in (mx - mn)))
bpy.ops.mesh.primitive_plane_add(size=20)
def light(loc, e, sz, rot):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object
    l.data.energy = e; l.data.size = sz; l.rotation_euler = rot
light((2.5, -3, 3), 450, 2.5, (math.radians(50), 0, math.radians(35)))
light((-3, -2.5, 2.5), 180, 3, (math.radians(55), 0, math.radians(-50)))
light((0, 3.5, 3), 250, 2, (math.radians(-45), 0, 0))
w = bpy.data.worlds.new("W"); w.use_nodes = True; sc.world = w
w.node_tree.nodes["Background"].inputs[0].default_value = (0.1, 0.1, 0.12, 1)
sc.render.engine = 'BLENDER_EEVEE_NEXT'; sc.render.resolution_x, sc.render.resolution_y = 600, 900
piv = bpy.data.objects.new("piv", None); sc.collection.objects.link(piv); piv.location = (0, 0, 0.9)
bpy.ops.object.camera_add(location=(0, -4.3, 0), rotation=(math.radians(90), 0, 0)); cam = bpy.context.object
cam.data.lens = 50; cam.parent = piv; sc.camera = cam
for v, a in (("front", 0), ("side", -60), ("back", 180)):
    piv.rotation_euler = (0, 0, math.radians(a))
    sc.render.filepath = f"C:/Users/disha/movie/renders/ai_{name}_{v}.png"; bpy.ops.render.render(write_still=True)
cam.parent = None; cam.location = (0, -1.0, 1.58); cam.data.lens = 70
sc.render.filepath = f"C:/Users/disha/movie/renders/ai_{name}_face.png"; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=f"C:/Users/disha/movie/characters/ai/{name}.blend")
print("PREVIEW OK")
