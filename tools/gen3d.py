import sys, shutil, json, os
sys.path.insert(0, "C:/Users/disha/movie/tools/pylib")
from gradio_client import Client, handle_file
name = sys.argv[1]
src = f"C:/Users/disha/movie/input_pics/clean/{name}_front.png"
c = Client("tencent/Hunyuan3D-2.1", verbose=False)
res = c.predict(
    image=handle_file(src),
    mv_image_front=None, mv_image_back=None, mv_image_left=None, mv_image_right=None,
    steps=30, guidance_scale=5.0, seed=1234, octree_resolution=384,
    check_box_rembg=True, num_chunks=8000, randomize_seed=False,
    api_name="/shape_generation")
print("RESULT", json.dumps([str(r)[:200] for r in res]))
os.makedirs("C:/Users/disha/movie/characters/ai", exist_ok=True)
for i, r in enumerate(res[:1]):
    p = r if isinstance(r, str) else (r.get("value") or r.get("path") if isinstance(r, dict) else None)
    if p and os.path.exists(p):
        ext = os.path.splitext(p)[1]
        dst = f"C:/Users/disha/movie/characters/ai/{name}_{'shape' if i == 0 else 'textured'}{ext}"
        shutil.copy(p, dst); print("SAVED", dst, os.path.getsize(dst))
