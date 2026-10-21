import sys, shutil, os
sys.path.insert(0, "C:/Users/disha/movie/tools/pylib")
from gradio_client import Client, handle_file
src, dst, prompt = sys.argv[1], sys.argv[2], sys.argv[3]
space = sys.argv[4] if len(sys.argv) > 4 else "black-forest-labs/FLUX.1-Kontext-Dev"
c = Client(space, verbose=False)
if "Kontext" in space:
    res = c.predict(input_image=handle_file(src), prompt=prompt, seed=42, randomize_seed=False, guidance_scale=2.5, steps=28, api_name="/infer")
else:
    res = c.predict(image=handle_file(src), prompt=prompt, seed=42, randomize_seed=False, true_guidance_scale=4.0, num_inference_steps=40, rewrite_prompt=False, api_name="/infer")
r = res[0]; p = r if isinstance(r, str) else r.get("path")
shutil.copy(p, dst); print("SAVED", dst)
