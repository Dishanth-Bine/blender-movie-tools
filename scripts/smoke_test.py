import bpy, math

# fresh scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.resolution_percentage = 100
sc.frame_start, sc.frame_end = 1, 48
sc.render.fps = 24

def mat(name, rgb):
    m = bpy.data.materials.new(name); m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb, 1)
    return m

# ground
bpy.ops.mesh.primitive_plane_add(size=30); ground = bpy.context.object
ground.data.materials.append(mat("Ground", (0.15, 0.35, 0.15)))

# placeholder character: body + head + eyes
bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=1.6, location=(0,0,0.8)); body = bpy.context.object
body.data.materials.append(mat("Shirt", (0.85, 0.2, 0.2)))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(0,0,2.0)); head = bpy.context.object
head.data.materials.append(mat("Skin", (0.9, 0.7, 0.55)))
for x in (-0.18, 0.18):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(x,-0.45,2.1)); e = bpy.context.object
    e.data.materials.append(mat("Eye", (0.02,0.02,0.02))); e.parent = head
head.parent = body; head.matrix_parent_inverse = body.matrix_world.inverted()
bpy.ops.object.shade_smooth()

# simple walk-forward + bob animation
for f, y, z in ((1, 4, 0.8), (24, 0, 1.0), (48, -4, 0.8)):
    body.location = (0, y, z); body.keyframe_insert("location", frame=f)

# light + camera
bpy.ops.object.light_add(type="SUN", location=(5,-5,10), rotation=(math.radians(50),0,math.radians(40))); bpy.context.object.data.energy = 4
bpy.ops.object.camera_add(location=(8,-10,3.5), rotation=(math.radians(80),0,math.radians(38)))
sc.camera = bpy.context.object

sc.frame_set(24)
bpy.ops.wm.save_as_mainfile(filepath="C:/Users/disha/movie/smoke_test.blend")
sc.render.filepath = "C:/Users/disha/movie/renders/smoke_test.png"
bpy.ops.render.render(write_still=True)
print("SMOKE TEST OK")
