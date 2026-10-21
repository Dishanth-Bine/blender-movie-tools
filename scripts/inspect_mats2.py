import bpy
bpy.ops.wm.open_mainfile(filepath="C:/Users/disha/movie/characters/div_suit.blend")
m = bpy.data.objects["Div.toigo_male_suit_3"].material_slots[0].material
mix = m.node_tree.nodes["Mix (Legacy)"]
print("SUIT MIX fac=", mix.inputs["Fac"].default_value, "c2=", tuple(mix.inputs["Color2"].default_value), "links_to_fac=", mix.inputs["Fac"].is_linked)
print("SUIT SLOTS", [s.material.name if s.material else None for s in bpy.data.objects["Div.toigo_male_suit_3"].material_slots])
g = bpy.data.node_groups["Div.body"]
for n in g.nodes:
    if n.type == 'TEX_IMAGE':
        print("GROUP IMG", n.name, n.image.name if n.image else None, tuple(n.image.size) if n.image else None, n.image.filepath if n.image else None, "has_data=", n.image.has_data if n.image else None)
grp = bpy.data.objects["Div"].material_slots[0].material.node_tree.nodes["Div.body"]
for i in grp.inputs:
    if i.name in ("Brightness", "Contrast", "colorMixIn", "colorMixInStrength"):
        print("GROUP IN", i.name, i.default_value if not hasattr(i.default_value, '__len__') else tuple(i.default_value))
