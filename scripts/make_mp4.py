import bpy, os, glob, sys
SRC = "C:/Users/disha/movie/renders/test1"
OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "C:/Users/disha/movie/renders/politician_test.mp4"
files = sorted(glob.glob(SRC + "/frame_*.png"))
files = [f for f in files if os.path.getsize(f) > 1000]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 24; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1280, 720, 100
ed = sc.sequence_editor_create()
coll = ed.strips if hasattr(ed, "strips") else ed.sequences
s = coll.new_image("frames", files[0], 1, 1)
for f in files[1:]:
    s.elements.append(os.path.basename(f))
sc.frame_start, sc.frame_end = 1, len(files)
sc.render.image_settings.file_format = 'FFMPEG'
sc.render.ffmpeg.format = 'MPEG4'; sc.render.ffmpeg.codec = 'H264'; sc.render.ffmpeg.constant_rate_factor = 'HIGH'
sc.render.filepath = OUT
bpy.ops.render.render(animation=True)
print("MP4 DONE", len(files), OUT)
