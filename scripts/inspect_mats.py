import bpy
bpy.ops.wm.open_mainfile(filepath="C:/Users/disha/movie/characters/div_suit.blend")
for name in ("Div", "Div.toigo_male_suit_3", "Div.shoes01"):
    o = bpy.data.objects.get(name)
    if not o: print("NO OBJ", name); continue
    for slot in o.material_slots[:2]:
        m = slot.material
        if not m or not m.node_tree: continue
        print("==", name, "|", m.name)
        for n in m.node_tree.nodes:
            extra = ""
            if n.type == 'TEX_IMAGE': extra = f" img={n.image.name if n.image else None} size={tuple(n.image.size) if n.image else None} path={n.image.filepath if n.image else None}"
            if n.type == 'GROUP': extra = f" group={n.node_tree.name if n.node_tree else None}"
            print("  node", n.type, n.name, extra)
        for l in m.node_tree.links:
            print("  link", l.from_node.name, l.from_socket.name, "->", l.to_node.name, l.to_socket.name)
