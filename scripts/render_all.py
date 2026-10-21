import bpy
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1280, 720, 100
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = "C:/Users/disha/movie/renders/test1/frame_"
sc.render.use_overwrite = False      # rerunning skips frames already rendered
sc.render.use_placeholder = True
bpy.ops.render.render(animation=True)
print("RENDER DONE")
