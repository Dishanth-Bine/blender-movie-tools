import bpy, os, glob, traceback, random
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
from bl_ext.user_default.mpfb.services.locationservice import LocationService
from bl_ext.user_default.mpfb.services.materialservice import MaterialService
from bl_ext.user_default.mpfb.services.nodeservice import NodeService

D = LocationService.get_user_data()
bpy.ops.wm.read_homefile(use_empty=True)

PEOPLE = [
    # name, gender, age, weight, race(as,ca,af), skin, hair, clothes, shoes
    ("P1", 1.0, 0.45, 0.6, (0.8, 0.1, 0.1), "middleage_asian_male", "short02", "male_casualsuit01", "shoes02"),
    ("P2", 0.0, 0.35, 0.5, (0.7, 0.2, 0.1), "young_asian_female", "long01", "female_casualsuit01", "shoes04"),
    ("P3", 1.0, 0.3, 0.55, (0.1, 0.1, 0.8), "young_african_male", "afro01", "male_casualsuit04", "shoes06"),
    ("P4", 0.0, 0.5, 0.65, (0.2, 0.7, 0.1), "middleage_caucasian_female", "bob01", "female_casualsuit02", "shoes04"),
    ("P5", 1.0, 0.6, 0.75, (0.6, 0.3, 0.1), "middleage_asian_male", "short03", "male_casualsuit05", "shoes01"),
    ("P6", 0.0, 0.3, 0.45, (0.6, 0.1, 0.3), "young_african_female", "ponytail01", "female_sportsuit01", "shoes06"),
    ("P7", 1.0, 0.35, 0.5, (0.3, 0.6, 0.1), "young_caucasian_male", "short04", "male_casualsuit03", "shoes03"),
    ("P8", 0.0, 0.4, 0.55, (0.8, 0.1, 0.1), "young_asian_female", "braid01", "female_casualsuit01", "shoes04"),
]

def mhclo(sub, name):
    d = f"{D}/{sub}/{name}"
    fs = [f for f in os.listdir(d) if f.endswith(".mhclo")]
    return f"{d}/{fs[0]}"

def mhmat_skin(name):
    fs = glob.glob(f"{D}/skins/{name}/*.mhmat")
    return fs[0]

for i, (nm, g, age, wt, race, skin, hair, clothes, shoes) in enumerate(PEOPLE):
    try:
        macro = {"gender": g, "age": age, "muscle": 0.5, "weight": wt, "proportions": 0.5,
                 "height": random.uniform(0.35, 0.65), "cupsize": 0.5, "firmness": 0.5,
                 "race": {"asian": race[0], "caucasian": race[1], "african": race[2]}}
        h = HumanService.create_human(macro_detail_dict=macro)
        h.name = nm
        HumanService.set_character_skin(mhmat_skin(skin), h, skin_type="ENHANCED_SSS")
        rig = HumanService.add_builtin_rig(h, "mixamo"); rig.name = nm + ".rig"
        HumanService.add_mhclo_asset(mhclo("eyes", "low-poly"), h, asset_type="Eyes", material_type="PROCEDURAL_EYES", subdiv_levels=0)
        HumanService.add_mhclo_asset(mhclo("eyebrows", "eyebrow002"), h, asset_type="Eyebrows", subdiv_levels=0)
        HumanService.add_mhclo_asset(mhclo("hair", hair), h, asset_type="Hair", subdiv_levels=0)
        HumanService.add_mhclo_asset(mhclo("clothes", clothes), h, asset_type="Clothes", subdiv_levels=0)
        HumanService.add_mhclo_asset(mhclo("clothes", shoes), h, asset_type="Clothes", subdiv_levels=0)
        # lighter for the crowd: no subdivision on the body
        for o in [h] + list(h.children) + list(rig.children):
            for m in getattr(o, "modifiers", []):
                if m.type == 'SUBSURF':
                    m.levels = 0; m.render_levels = 0
        col = bpy.data.collections.new(nm); bpy.context.scene.collection.children.link(col)
        objs = {rig, h} | set(rig.children_recursive)
        for o in objs:
            for c in list(o.users_collection): c.objects.unlink(o)
            col.objects.link(o)
        rig.location.x = i * 1.0
        print("PERSON OK", nm, len(objs))
    except Exception:
        print("PERSON FAIL", nm); traceback.print_exc()

bpy.ops.wm.save_as_mainfile(filepath="C:/Users/disha/movie/assets/crowd.blend")
print("CROWD SAVED")
