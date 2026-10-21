import bpy, math, os, sys, traceback
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.objectservice import ObjectService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
from bl_ext.user_default.mpfb.services.materialservice import MaterialService
from bl_ext.user_default.mpfb.services.nodeservice import NodeService
from bl_ext.user_default.mpfb.services.locationservice import LocationService

D = LocationService.get_user_data()
OUT = "C:/Users/disha/movie"
OUTFIT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "suit"

bpy.ops.wm.read_homefile(use_empty=True)
sc = bpy.context.scene

# ---------- body ----------
macro = {"gender": 1.0, "age": 0.42, "muscle": 0.6, "weight": 0.78, "proportions": 0.45,
         "height": 0.45, "cupsize": 0.5, "firmness": 0.5,
         "race": {"asian": 0.5, "caucasian": 0.3, "african": 0.2}}
human = HumanService.create_human(macro_detail_dict=macro)
human.name = "Div"

# face / body shaping toward the reference (round full face, broad chest, strong neck)
targets = {
    "head-round": 0.5, "head-fat-incr": 0.35, "head-scale-horiz-incr": 0.15,
    "l-cheek-volume-incr": 0.5, "r-cheek-volume-incr": 0.5,
    "chin-width-incr": 0.3, "chin-prominent-decr": 0.15,
    "neck-scale-horiz-incr": 0.4, "neck-scale-depth-incr": 0.3,
    "torso-scale-horiz-incr": 0.25, "torso-scale-depth-incr": 0.2,
    "stomach-pregnant-incr": 0.15,
    "nose-scale-horiz-incr": 0.25, "nose-flaring-incr": 0.2,
    "mouth-scale-horiz-incr": 0.1, "l-upperarm-fat-incr": 0.3, "r-upperarm-fat-incr": 0.3,
    "l-upperleg-fat-incr": 0.25, "r-upperleg-fat-incr": 0.25,
    "eyebrows-trans-down": 0.2,
}
for t, v in targets.items():
    try:
        TargetService.set_target_value(human, t, v)
    except Exception as e:
        print("TARGET FAIL", t, repr(e)[:80])

# ---------- skin ----------
HumanService.set_character_skin(D + "/skins/young_african_male/young_african_male.mhmat", human, skin_type="ENHANCED_SSS")
for slot in human.material_slots:
    if not slot.material or not slot.material.node_tree:
        continue
    grp = NodeService.find_first_node_by_type_name(slot.material.node_tree, "ShaderNodeGroup")
    if grp:
        NodeService.set_socket_default_values(grp, {"Brightness": 0.1, "Contrast": 0.0, "colorMixIn": (0.42, 0.22, 0.12, 1.0), "colorMixInStrength": 0.35})

def flatten(obj, color, factor=0.85, lum_threshold=None, roughness=None):
    """Push a MAKESKIN material's textured base colour toward a flat colour.
    With lum_threshold, only pixels brighter than the threshold are flattened.
    With roughness, the specular map is disconnected and a constant roughness used."""
    for slot in obj.material_slots:
        m = slot.material
        if not m or not m.node_tree:
            continue
        nt = m.node_tree
        principled = NodeService.find_first_node_by_type_name(nt, "ShaderNodeBsdfPrincipled")
        if not principled:
            continue
        if roughness is not None:
            for l in [l for l in nt.links if l.to_node == principled and l.to_socket.name == "Roughness"]:
                nt.links.remove(l)
            principled.inputs["Roughness"].default_value = roughness
        link = next((l for l in nt.links if l.to_node == principled and l.to_socket.name == "Base Color"), None)
        if not link:
            continue
        src_node, src_sock = link.from_node, link.from_socket
        mix = nt.nodes.new("ShaderNodeMixRGB"); mix.blend_type = 'MIX'
        mix.inputs["Color2"].default_value = (*color, 1)
        nt.links.new(src_sock, mix.inputs["Color1"])
        if lum_threshold is None:
            mix.inputs["Fac"].default_value = factor
        else:
            bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(src_sock, bw.inputs["Color"])
            ramp = nt.nodes.new("ShaderNodeMath"); ramp.operation = 'GREATER_THAN'
            ramp.inputs[1].default_value = lum_threshold
            nt.links.new(bw.outputs[0], ramp.inputs[0])
            sc_ = nt.nodes.new("ShaderNodeMath"); sc_.operation = 'MULTIPLY'; sc_.inputs[1].default_value = factor
            nt.links.new(ramp.outputs[0], sc_.inputs[0]); nt.links.new(sc_.outputs[0], mix.inputs["Fac"])
        nt.links.remove(link)
        nt.links.new(mix.outputs["Color"], principled.inputs["Base Color"])

# ---------- rig (Mixamo-compatible) ----------
rig = HumanService.add_builtin_rig(human, "mixamo")
rig.name = "Div.rig"

# ---------- body parts ----------
def part(sub, name, atype, mtype="MAKESKIN"):
    p = f"{D}/{sub}/{name}/{name}.mhclo"
    if not os.path.exists(p):
        p = f"{D}/{sub}/{name}/" + [f for f in os.listdir(f"{D}/{sub}/{name}") if f.endswith(".mhclo")][0]
    try:
        o = HumanService.add_mhclo_asset(p, human, asset_type=atype, material_type=mtype)
        print("ADDED", atype, name, o.name if o else None)
        return o
    except Exception:
        print("ASSET FAIL", name); traceback.print_exc()

eyes = part("eyes", "high-poly", "Eyes", "PROCEDURAL_EYES")
if eyes:
    m = MaterialService.get_material(eyes)
    g = NodeService.find_first_node_by_type_name(m.node_tree, "ShaderNodeGroup")
    if g:
        NodeService.set_socket_default_values(g, {
            "IrisMajorColor": (0.16, 0.08, 0.03, 1.0), "IrisMinorColor": (0.05, 0.025, 0.01, 1.0)})
part("eyebrows", "eyebrow001", "Eyebrows")
part("eyelashes", "eyelashes01", "Eyelashes")
part("teeth", "teeth_base", "Teeth")
part("tongue", "tongue01", "Tongue")
hair = part("hair", "short01", "Hair")

# ---------- outfit ----------
if OUTFIT == "suit":
    suit = part("clothes", "male_elegantsuit01", "Clothes")
    shoes = part("clothes", "shoes01", "Clothes")
    pass
    if shoes: flatten(shoes, (0.015, 0.012, 0.01), 1.0, roughness=0.35)  # black dress shoes
else:
    outfit = part("clothes", "male_casualsuit06", "Clothes")
    shoes = part("clothes", "shoes06", "Clothes")
    if outfit: flatten(outfit, (0.80, 0.80, 0.82), 1.0, lum_threshold=0.42, roughness=0.8)  # plain tee, keep jeans texture
    # turn the jeans into shorts: remove everything below the knee
    if outfit:
        bpy.ops.object.select_all(action='DESELECT')
        outfit.select_set(True); bpy.context.view_layer.objects.active = outfit
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
        mw = outfit.matrix_world
        for v in outfit.data.vertices:
            v.select = (mw @ v.co).z < 0.47
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='VERT'); bpy.ops.object.mode_set(mode='OBJECT')
        # un-hide the body's lower legs (MPFB masks skin under the full-length jeans)
        hmw = human.matrix_world
        for mod in human.modifiers:
            if mod.type == 'MASK':
                print("MASK MOD", mod.name, mod.vertex_group, mod.invert_vertex_group)
                vg = human.vertex_groups.get(mod.vertex_group)
                if vg and "casualsuit" in (mod.vertex_group + mod.name).lower():
                    low = [v.index for v in human.data.vertices if (hmw @ v.co).z < 0.49]
                    vg.remove(low)

# ---------- stage ----------
def mat(name, rgb, rough=0.8):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    return m
bpy.ops.mesh.primitive_plane_add(size=30); floor = bpy.context.object; floor.name = "Floor"
floor.data.materials.append(mat("Floor", (0.18, 0.18, 0.2)))
def light(loc, energy, size, rot):
    bpy.ops.object.light_add(type='AREA', location=loc); o = bpy.context.object
    o.data.energy = energy; o.data.size = size; o.rotation_euler = rot; return o
light((2.5, -3, 3), 500, 2.5, (math.radians(50), 0, math.radians(35)))
light((-3, -2.5, 2.5), 200, 3, (math.radians(55), 0, math.radians(-50)))
light((0, 3.5, 3), 250, 2, (math.radians(-45), 0, 0))
w = bpy.data.worlds.new("World"); w.use_nodes = True; sc.world = w
w.node_tree.nodes["Background"].inputs[0].default_value = (0.12, 0.12, 0.14, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.8

sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x, sc.render.resolution_y = 720, 1080
sc.render.fps = 24
bpy.ops.object.empty_add(location=(0, 0, 0.9)); pivot = bpy.context.object; pivot.name = "CamPivot"
bpy.ops.object.camera_add(location=(0, -4.2, 0.0), rotation=(math.radians(90), 0, 0)); cam = bpy.context.object
cam.data.lens = 50; cam.parent = pivot; sc.camera = cam

bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/characters/div_{OUTFIT}.blend")
for name, ang in (("front", 0), ("threequarter", -35), ("back", 180)):
    pivot.rotation_euler = (0, 0, math.radians(ang))
    sc.render.filepath = f"{OUT}/renders/div_{OUTFIT}_{name}.png"
    bpy.ops.render.render(write_still=True)
cam2 = cam.copy(); cam2.data = cam.data.copy(); sc.collection.objects.link(cam2)
cam2.parent = None; cam2.location = (0.0, -1.1, 1.55); cam2.rotation_euler = (math.radians(90), 0, 0); cam2.data.lens = 85
sc.camera = cam2; sc.render.filepath = f"{OUT}/renders/div_{OUTFIT}_face.png"
bpy.ops.render.render(write_still=True)
print("BUILD", OUTFIT, "OK")
