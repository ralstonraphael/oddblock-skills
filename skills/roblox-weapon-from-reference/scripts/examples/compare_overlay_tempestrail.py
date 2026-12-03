# python3 compare_overlay_tempestrail.py ROUND <mockup.png>  -> compare/round<N>_side.png, compare/round<N>_34.png
# Crop boxes below are for one specific mockup; measure your own.
# rows: mockup | render | 50% overlay | edge overlay (mockup edges red, render edges cyan).
import sys, os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
ROOT = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(ROOT, "compare")
MOCK = sys.argv[2]
R = sys.argv[1]
src = Image.open(MOCK).convert("RGB")
CROPS = {"side": (97 - 10, 145 - 10, 97 - 10 + 2575, 145 - 10 + 614),    # same crop the build's side camera is framed on
         "34": (176, 735, 176 + 2313, 735 + 663)}

def edges(im):
    g = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(1.2)).filter(ImageFilter.FIND_EDGES), float)
    return g > 18

for view, box in CROPS.items():
    m = src.crop(box)
    r = Image.open(os.path.join(C, "raw_%s.png" % view)).convert("RGB").resize(m.size)
    blend = Image.blend(m, r, 0.5)
    em, er = edges(m), edges(r)
    e = np.full(em.shape + (3,), 30, np.uint8)
    e[em] = (255, 70, 70); e[er] = (60, 220, 255); e[em & er] = (255, 255, 255)
    rows = [m, r, blend, Image.fromarray(e)]
    W = 1800; sc = W / m.size[0]; h = int(m.size[1] * sc)
    out = Image.new("RGB", (W, (h + 26) * 4), (20, 20, 20)); d = ImageDraw.Draw(out)
    for i, (im, lab) in enumerate(zip(rows, ("mockup", "render round " + R, "50% overlay", "edges: red mockup / cyan render / white agree"))):
        out.paste(im.resize((W, h)), (0, i * (h + 26) + 26)); d.text((6, i * (h + 26) + 6), lab, fill=(255, 255, 255))
    out.save(os.path.join(C, "round%s_%s.png" % (R, view)))
    agree = (em & er).sum() / max(1, em.sum())
    print(view, "edge agreement %.3f" % agree)
