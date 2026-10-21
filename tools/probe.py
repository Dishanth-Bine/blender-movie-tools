import sys; sys.path.insert(0, "C:/Users/disha/movie/tools/pylib")
from gradio_client import Client
for space in ["tencent/Hunyuan3D-2.1", "tencent/Hunyuan3D-2", "trellis-community/TRELLIS", "microsoft/TRELLIS.2"]:
    try:
        c = Client(space, verbose=False)
        print("=== OK", space)
        c.view_api(print_info=True)
    except Exception as e:
        print("=== FAIL", space, repr(e)[:200])
