import bpy, math, sys
clips = sys.argv[sys.argv.index("--") + 1].split(",")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 24
sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x, sc.render.resolution_y = 300, 420
bpy.ops.object.light_add(type='SUN')
for clip in clips:
    for o in list(bpy.data.objects):
        if o.type != 'LIGHT': bpy.data.objects.remove(o)
    bpy.ops.import_anim.bvh(filepath=f"C:/Users/disha/movie/assets/mocap/{clip}.bvh", global_scale=0.056444,
                            use_fps_scale=True, update_scene_fps=False, update_scene_duration=True, rotate_mode='NATIVE')
    arm = bpy.context.object
    for b in arm.data.bones:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.025 if 'Hand' not in b.name else 0.015, depth=max(b.length, 0.01), vertices=8)
        c = bpy.context.object; c.parent = arm; c.parent_type = 'BONE'; c.parent_bone = b.name
        c.location = (0, -b.length / 2, 0); c.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1); h = bpy.context.object
    h.parent = arm; h.parent_type = 'BONE'; h.parent_bone = 'Head'; h.location = (0, 0.0, 0)
    end = int(arm.animation_data.action.frame_range[1])
    cam_data = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("cam", cam_data); sc.collection.objects.link(cam)
    sc.camera = cam
    for i, f in enumerate([1, end // 5, 2 * end // 5, 3 * end // 5, 4 * end // 5, end]):
        sc.frame_set(f)
        hips = arm.matrix_world @ arm.pose.bones['Hips'].head
        cam.location = (hips.x, hips.y - 5, 1.0); cam.rotation_euler = (math.radians(90), 0, 0)
        sc.render.filepath = f"C:/Users/disha/AppData/Local/Temp/claude/C--Users-disha/aac1c333-351d-46cf-875e-51ea5365f4de/scratchpad/bvh/{clip}_{i}.png"
        bpy.ops.render.render(write_still=True)
    print("CLIP", clip, "frames@24", end)
