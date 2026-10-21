import bpy
bpy.ops.wm.open_mainfile(filepath="C:/Users/disha/movie/characters/div_suit.blend")
a = bpy.data.objects["Div.rig"]
print("RIGBONES", [b.name for b in a.data.bones])
