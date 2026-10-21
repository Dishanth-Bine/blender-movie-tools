import bpy, math, numpy as np

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
sc.render.fps = 24

# ---------- crop face from the photo ----------
src = bpy.data.images.load("C:/Users/disha/movie/photos/div_photo.jpg")
W, H = src.size
px = np.array(src.pixels[:], dtype=np.float32).reshape(H, W, 4)
# face box in top-down pixel coords
x0, x1, yt0, yt1 = 296, 376, 410, 524
y0, y1 = H - yt1, H - yt0
face = px[y0:y1, x0:x1, :]
fh, fw = face.shape[:2]
face_img = bpy.data.images.new("face", fw, fh, alpha=True)
face_img.pixels = face.ravel().tolist()
face_img.filepath_raw = "C:/Users/disha/movie/characters/div_face.png"
face_img.file_format = 'PNG'
face_img.save()

# ---------- materials ----------
def mat(name, rgb, rough=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    return m

SKIN = (0.30, 0.16, 0.09); SUIT = (0.02, 0.025, 0.06); SHIRT = (0.035, 0.035, 0.045)
PANTS = (0.03, 0.03, 0.035); HAIR = (0.02, 0.015, 0.01); SHOE = (0.02, 0.02, 0.02)
m_skin = mat("Skin", SKIN); m_suit = mat("Suit", SUIT, 0.7); m_shirt = mat("Shirt", SHIRT)
m_pants = mat("Pants", PANTS, 0.7); m_hair = mat("Hair", HAIR, 0.95)
m_hair.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.1; m_shoe = mat("Shoe", SHOE, 0.3)
m_lanyard = mat("Lanyard", (0.1, 0.3, 0.8)); m_mic = mat("Mic", (0.05, 0.05, 0.05), 0.4)

# head material: face photo projected on the front, skin elsewhere
m_head = bpy.data.materials.new("Head"); m_head.use_nodes = True
nt = m_head.node_tree; n = nt.nodes; l = nt.links
bsdf = n["Principled BSDF"]
tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); tex = n.new("ShaderNodeTexImage")
tex.image = face_img; tex.projection = 'FLAT'; tex.extension = 'CLIP'
R = 0.12  # head radius
sepc = n.new("ShaderNodeSeparateXYZ"); comb = n.new("ShaderNodeCombineXYZ")
l.new(tc.outputs["Object"], sepc.inputs["Vector"])
l.new(sepc.outputs["X"], comb.inputs["X"]); l.new(sepc.outputs["Z"], comb.inputs["Y"])
mp.inputs["Scale"].default_value = (0.6, 0.52, 1)
mp.inputs["Location"].default_value = (0.5, 0.5, 0)
geo = n.new("ShaderNodeNewGeometry"); sep = n.new("ShaderNodeSeparateXYZ")
mathn = n.new("ShaderNodeMath"); mathn.operation = 'LESS_THAN'; mathn.inputs[1].default_value = -0.35
mix = n.new("ShaderNodeMix"); mix.data_type = 'RGBA'
mix.inputs[6].default_value = (*SKIN, 1)
l.new(comb.outputs["Vector"], mp.inputs["Vector"]); l.new(mp.outputs["Vector"], tex.inputs["Vector"])
l.new(geo.outputs["Normal"], sep.inputs["Vector"]); l.new(sep.outputs["Y"], mathn.inputs[0])
m2 = n.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'
l.new(mathn.outputs[0], m2.inputs[0]); l.new(tex.outputs["Alpha"], m2.inputs[1])
l.new(m2.outputs[0], mix.inputs[0]); l.new(tex.outputs["Color"], mix.inputs[7])
l.new(mix.outputs[2], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 0.55

# ---------- body builder ----------
parts = []
def add(kind, name, loc, scale=(1, 1, 1), rot=(0, 0, 0), material=None, smooth=True, bevel=0.0, **kw):
    getattr(bpy.ops.mesh, "primitive_%s_add" % kind)(location=loc, rotation=rot, **kw)
    o = bpy.context.object; o.name = name; o.scale = scale
    if material:
        o.data.materials.append(material)
    if bevel:
        b = o.modifiers.new("Bevel", 'BEVEL'); b.width = bevel; b.segments = 4
    if smooth:
        bpy.ops.object.shade_smooth()
    parts.append(o)
    return o

bpy.ops.object.empty_add(location=(0, 0, 0)); root = bpy.context.object; root.name = "Div"

for sx in (-1, 1):
    add("cylinder", "Leg%d" % sx, (sx * 0.10, 0, 0.45), (0.085, 0.085, 0.45), material=m_pants, vertices=24)
    add("cube", "Shoe%d" % sx, (sx * 0.10, -0.04, 0.03), (0.075, 0.14, 0.03), material=m_shoe, bevel=0.02)
torso = add("cube", "Torso", (0, 0, 1.18), (0.20, 0.12, 0.30), material=m_suit, bevel=0.10)
torso.modifiers["Bevel"].segments = 8
add("uv_sphere", "ShoulderL", (-0.25, 0, 1.43), (0.08, 0.08, 0.07), material=m_suit)
add("uv_sphere", "ShoulderR", (0.25, 0, 1.43), (0.08, 0.08, 0.07), material=m_suit)
add("cube", "ShirtPanel", (0, -0.135, 1.25), (0.07, 0.01, 0.20), material=m_shirt, bevel=0.01)
add("cube", "Lanyard", (0, -0.145, 1.28), (0.012, 0.004, 0.17), material=m_lanyard, smooth=False)
add("cube", "Badge", (0, -0.15, 1.08), (0.045, 0.004, 0.06), material=mat("Badge", (0.9, 0.9, 0.9)), bevel=0.005)
add("cylinder", "ArmL", (-0.26, 0, 1.15), (0.06, 0.06, 0.28), material=m_suit, vertices=24)
add("uv_sphere", "HandL", (-0.26, 0, 0.85), (0.055, 0.055, 0.065), material=m_skin)
add("cube", "Papers", (-0.26, -0.06, 0.84), (0.11, 0.002, 0.14), rot=(0.3, 0, 0.2), material=mat("Paper", (0.95, 0.95, 0.97)), smooth=False)
add("cylinder", "ArmR_upper", (0.26, 0, 1.28), (0.06, 0.06, 0.17), rot=(0, 0.2, 0), material=m_suit, vertices=24)
add("cylinder", "ArmR_fore", (0.22, -0.17, 1.26), (0.06, 0.06, 0.17), rot=(math.radians(100), 0, 0), material=m_suit, vertices=24)
add("uv_sphere", "HandR", (0.20, -0.30, 1.30), (0.06, 0.06, 0.06), material=m_skin)
add("cylinder", "Mic", (0.19, -0.33, 1.38), (0.022, 0.022, 0.11), rot=(0.3, 0, 0), material=m_mic, vertices=16)
add("uv_sphere", "MicHead", (0.19, -0.36, 1.49), (0.035, 0.035, 0.035), material=mat("MicHead", (0.25, 0.25, 0.25), 0.9))
add("cylinder", "Neck", (0, 0, 1.52), (0.05, 0.05, 0.06), material=m_skin, vertices=24)
head = add("uv_sphere", "Head", (0, 0, 1.66), (R, R * 0.95, R * 1.12), material=m_head, segments=64, ring_count=32)
hair = add("uv_sphere", "Hair", (0, 0.025, 1.70), (R * 1.07, R * 1.03, R * 1.14), material=m_hair, segments=48, ring_count=24)
# cut hair to top/back only
bpy.context.view_layer.objects.active = hair
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
for v in hair.data.vertices:
    v.select = (v.co.z < -0.05) or (v.co.y < -0.3 and v.co.z < 0.45)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='VERT'); bpy.ops.object.mode_set(mode='OBJECT')
add("uv_sphere", "Quiff", (0.02, -0.07, 1.79), (0.05, 0.035, 0.022), rot=(0.5, 0, -0.2), material=m_hair)
add("uv_sphere", "EarL", (-0.115, 0.01, 1.66), (0.015, 0.03, 0.035), material=m_skin)
add("uv_sphere", "EarR", (0.115, 0.01, 1.66), (0.015, 0.03, 0.035), material=m_skin)

for o in parts:
    o.parent = root; o.matrix_parent_inverse = root.matrix_world.inverted()

# ---------- stage ----------
bpy.ops.mesh.primitive_plane_add(size=20); floor = bpy.context.object
floor.data.materials.append(mat("Carpet", (0.45, 0.08, 0.08), 0.9))
bpy.ops.object.light_add(type='AREA', location=(2, -3, 3)); k = bpy.context.object
k.data.energy = 220; k.data.size = 2; k.rotation_euler = (math.radians(55), 0, math.radians(30))
bpy.ops.object.light_add(type='AREA', location=(-3, -2, 2.5)); f = bpy.context.object
f.data.energy = 150; f.data.size = 3; f.rotation_euler = (math.radians(60), 0, math.radians(-50))
bpy.ops.object.light_add(type='AREA', location=(0, 3, 3)); r = bpy.context.object
r.data.energy = 90; r.data.size = 2; r.rotation_euler = (math.radians(-45), 0, 0)
sc.world = bpy.data.worlds.new("World"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.35, 0.4, 1)
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.6

bpy.ops.object.empty_add(location=(0, 0, 1.0)); pivot = bpy.context.object; pivot.name = "CamPivot"
bpy.ops.object.camera_add(location=(0, -4.6, 0.0), rotation=(math.radians(90), 0, 0)); cam = bpy.context.object
cam.data.lens = 40; cam.parent = pivot; sc.camera = cam

bpy.ops.wm.save_as_mainfile(filepath="C:/Users/disha/movie/characters/div.blend")

for name, ang in (("front", 0), ("threequarter", -40), ("side", -90)):
    pivot.rotation_euler = (0, 0, math.radians(ang))
    sc.render.filepath = "C:/Users/disha/movie/renders/div_%s.png" % name
    bpy.ops.render.render(write_still=True)

cam2 = cam.copy(); cam2.data = cam.data.copy(); sc.collection.objects.link(cam2)
cam2.parent = None; cam2.location = (0, -1.3, 1.68); cam2.rotation_euler = (math.radians(90), 0, 0); cam2.data.lens = 85
sc.camera = cam2; sc.render.filepath = "C:/Users/disha/movie/renders/div_face_closeup.png"
bpy.ops.render.render(write_still=True)
# turntable video
sc.camera = cam
sc.frame_start, sc.frame_end = 1, 48
pivot.rotation_euler = (0, 0, 0); pivot.keyframe_insert("rotation_euler", frame=1)
pivot.rotation_euler = (0, 0, math.radians(360)); pivot.keyframe_insert("rotation_euler", frame=49)
for fc in pivot.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR'
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.render.image_settings.file_format = 'FFMPEG'
sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'; sc.render.ffmpeg.constant_rate_factor = 'MEDIUM'
sc.render.filepath = "C:/Users/disha/movie/renders/div_turntable.mp4"
bpy.ops.render.render(animation=True)
print("BUILD OK", fw, fh)
