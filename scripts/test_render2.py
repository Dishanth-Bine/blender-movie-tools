import bpy, math
bpy.ops.wm.open_mainfile(filepath="C:/Users/disha/movie/characters/div_suit.blend")
sc = bpy.context.scene
suit = bpy.data.objects["Div.toigo_male_suit_3"]
print("SLOT LINK:", [s.link for s in suit.material_slots], "data mats:", [m.name for m in suit.data.materials])
m = suit.material_slots[0].material
nt = m.node_tree
p = nt.nodes["Principled BSDF"]
# Test A: fac 1.0 and also kill the normal/bump link
nt.nodes["Mix (Legacy)"].inputs["Fac"].default_value = 1.0
for l in list(nt.links):
    if l.to_node == p and l.to_socket.name == "Normal":
        nt.links.remove(l)
print("BASECOLOR LINKED FROM:", [ (l.from_node.name, l.from_socket.name) for l in nt.links if l.to_node == p and l.to_socket.name == "Base Color"])
print("BSDF->OUTPUT:", [ (l.from_node.name) for l in nt.links if l.to_node.type == 'OUTPUT_MATERIAL'])
print("OUTPUT NODES:", [(n.name, n.is_active_output, n.target) for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'])
cam = bpy.data.objects["Camera"]; cam.parent = None; cam.location = (0, -1.6, 1.25); cam.rotation_euler = (math.radians(90), 0, 0); cam.data.lens = 60
sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 480, 600
sc.render.filepath = "C:/Users/disha/movie/renders/test_suit_A.png"
bpy.ops.render.render(write_still=True)
# Test B: brand new material
nm = bpy.data.materials.new("PlainNavy"); nm.use_nodes = True
nm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.012, 0.014, 0.03, 1)
for s in suit.material_slots: s.material = nm
sc.render.filepath = "C:/Users/disha/movie/renders/test_suit_B.png"
bpy.ops.render.render(write_still=True)
print("TEST2 OK")
