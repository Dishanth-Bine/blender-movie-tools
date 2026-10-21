import bpy, math, sys, traceback
bpy.ops.wm.read_homefile(use_empty=True)
try:
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    from bl_ext.user_default.mpfb.services.objectservice import ObjectService
    from bl_ext.user_default.mpfb.services.targetservice import TargetService
    from bl_ext.user_default.mpfb.services.materialservice import MaterialService
    from bl_ext.user_default.mpfb.services.locationservice import LocationService
except Exception:
    import importlib
    mods = [m for m in sys.modules if "mpfb" in m]
    print("MPFB MODULES:", mods[:10])
    traceback.print_exc(); raise

macro = {"gender": 1.0, "age": 0.4, "muscle": 0.6, "weight": 0.75, "proportions": 0.5,
         "height": 0.45, "cupsize": 0.5, "firmness": 0.5,
         "race": {"asian": 0.5, "caucasian": 0.3, "african": 0.2}}
human = HumanService.create_human(macro_detail_dict=macro)
print("HUMAN:", human.name, len(human.data.vertices))
print("VGROUPS:", sorted(vg.name for vg in human.vertex_groups))
print("USER DATA:", LocationService.get_user_data())
print("SHAPEKEYS:", [k.name for k in human.data.shape_keys.key_blocks][:20])

# a few shape targets
for tname, val in (("head-round", 0.6), ("chin-width-incr", 0.3), ("l-cheek-volume-incr", 0.4), ("r-cheek-volume-incr", 0.4)):
    try:
        TargetService.set_target_value(human, tname, val)
    except Exception as e:
        print("TARGET FAIL", tname, e)

# skin material
try:
    mat = MaterialService.create_v2_skin_material("Skin", human)
    print("SKIN MAT OK", mat.name)
except Exception:
    traceback.print_exc()

# rig
try:
    rig = HumanService.add_builtin_rig(human, "mixamo")
    print("RIG OK", rig.name, len(rig.data.bones))
except Exception:
    traceback.print_exc()

sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x, sc.render.resolution_y = 720, 1080
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(50), 0, math.radians(30)))
bpy.context.object.data.energy = 3
w = bpy.data.worlds.new("W"); w.use_nodes = True; sc.world = w
w.node_tree.nodes["Background"].inputs[0].default_value = (0.3, 0.3, 0.35, 1)
bpy.ops.object.camera_add(location=(0, -4.5, 0.95), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.lens = 50; sc.camera = bpy.context.object
sc.render.filepath = "C:/Users/disha/movie/renders/mpfb_test.png"
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath="C:/Users/disha/movie/characters/mpfb_test.blend")
print("MPFB TEST OK")
