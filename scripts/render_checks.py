import bpy, sys, time
frames = [int(x) for x in sys.argv[sys.argv.index("--") + 1].split(",")]
pct = int(sys.argv[sys.argv.index("--") + 2]) if len(sys.argv) > sys.argv.index("--") + 2 else 50
sc = bpy.context.scene; sc.render.resolution_percentage = pct
for f in frames:
    sc.frame_set(f)
    t = time.time()
    sc.render.filepath = f"C:/Users/disha/movie/renders/check/f{f:04d}.png"
    bpy.ops.render.render(write_still=True)
    print("FRAME", f, "secs", round(time.time() - t, 1), "cam", sc.camera.name)
