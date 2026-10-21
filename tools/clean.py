import sys; sys.path.insert(0, "C:/Users/disha/movie/tools/pylib")
from PIL import Image
import glob, os
for p in glob.glob("C:/Users/disha/movie/input_pics/*.png"):
    im = Image.open(p).convert("RGB")
    bg = im.getpixel((im.width - 5, im.height // 2))
    # paint over the green tick badge in the top-left corner
    for x in range(0, 75):
        for y in range(0, 180):
            im.putpixel((x, y), bg)
    out = p.replace("input_pics", "input_pics/clean")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out); print("cleaned", out, im.size)
