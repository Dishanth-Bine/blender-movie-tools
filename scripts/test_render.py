import bpy, math
bpy.ops.wm.open_mainfile(filepath="C:/Users/disha/movie/characters/div_suit.blend")
sc = bpy.context.scene
suit = bpy.data.objects["Div.toigo_male_suit_3"]
print("SUIT visible:", suit.visible_get(), "hide_render:", suit.hide_render, "mods:", [(m.type, m.name) for m in suit.modifiers])
print("OBJECTS:", [o.name for o in bpy.data.objects if o.type == 'MESH'])
grp = bpy.data.objects["Div"].material_slots[0].material.node_tree.nodes["Div.body"]
grp.inputs["Brightness"].default_value = 0.1
grp.inputs["Contrast"].default_value = 0.0
cam = bpy.data.objects["Camera"]; cam.parent = None; cam.location = (0, -1.6, 1.25); cam.rotation_euler = (math.radians(90), 0, 0); cam.data.lens = 60
sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 720, 900
sc.render.filepath = "C:/Users/disha/movie/renders/test_suit_chest.png"
bpy.ops.render.render(write_still=True)
print("TEST OK")
