import sys; sys.path.insert(0, "C:/Users/disha/movie/tools/pylib")
from gradio_client import Client
for space in ["Qwen/Qwen-Image-Edit", "black-forest-labs/FLUX.1-Kontext-Dev", "Qwen/Qwen-Image-Edit-2509"]:
    try:
        c = Client(space, verbose=False); print("=== OK", space); c.view_api(print_info=True)
    except Exception as e:
        print("=== FAIL", space, repr(e)[:150])
