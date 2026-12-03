# Compose measured compare sheets: python3 compare_iou_solarflare.py <round> <mockup.png>
# Crop boxes below are for one specific mockup; measure your own.
# side: mockup crop (x 310..2305, rows 54..735, 1 px = 1 render px) | render (mirrored, -X view) |
#       50% overlay | edge overlay (red = mockup, cyan = render) + per-section silhouette numbers.
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

R = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
CMP = os.path.join(HERE, "compare")
MOCK = sys.argv[2]
mock = Image.open(MOCK).convert("RGB")

def mask_mock(a):
    mx, mn = a.max(2), a.min(2)
    return (mx < 165) | ((mx.astype(int) - mn) > 60)
def mask_render(a, bg):
    return np.abs(a.astype(int) - bg).sum(2) > 30
def edges(m):
    im = Image.fromarray((m * 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.FIND_EDGES)) > 0

def sheet(rows, path, width=1600):
    w = max(r.width for r in rows); h = sum(r.height for r in rows)
    out = Image.new("RGB", (w, h), (255, 255, 255)); y = 0
    for r in rows: out.paste(r, (0, y)); y += r.height
    out = out.resize((width, int(h * width / w)), Image.LANCZOS); out.save(path)

def compose(m_img, r_img, m_mask, r_mask, path, label):
    W, H = m_img.size
    ov = Image.blend(m_img, r_img, 0.5)
    e = np.full((H, W, 3), 245, np.uint8)
    e[edges(m_mask)] = (230, 30, 30); e[edges(r_mask)] = (0, 170, 230)
    both = np.zeros((H, W, 3), np.uint8) + 255
    both[m_mask & r_mask] = (150, 150, 150); both[m_mask & ~r_mask] = (230, 60, 60); both[r_mask & ~m_mask] = (40, 150, 230)
    iou = (m_mask & r_mask).sum() / max(1, (m_mask | r_mask).sum())
    rows = []
    for name, im in (("mockup", m_img), ("render", r_img), ("50% overlay", ov),
                     ("edges red=mockup cyan=render", Image.fromarray(e)),
                     ("silhouette diff red=mockup only blue=render only  IoU %.3f" % iou, Image.fromarray(both))):
        im = im.copy(); ImageDraw.Draw(im).text((8, 6), "%s  [%s]" % (name, label), fill=(0, 0, 0))
        rows.append(im)
    sheet(rows, path)
    return iou

# ---------------- side
m = mock.crop((310, 54, 2305, 735))
r = ImageOps.mirror(Image.open(os.path.join(CMP, "r%s_side_raw.png" % R)).convert("RGB"))
r_lit = ImageOps.mirror(Image.open(os.path.join(CMP, "r%s_side_lit_raw.png" % R)).convert("RGB"))
ma = np.asarray(m); ra = np.asarray(r)
mm = mask_mock(ma)
bg = ra[2, 2].astype(int); rm = mask_render(ra, bg)
iou = compose(m, r_lit, mm, rm, os.path.join(CMP, "round%s_side.png" % R), "side, round %s" % R)

# per-section numbers: silhouette top/bottom (mockup rows) at sample columns
print("side IoU %.3f" % iou)
print("col(mockup x): mock top-bot | render top-bot")
for x in (350, 440, 500, 650, 820, 880, 950, 1015, 1100, 1200, 1300, 1350, 1430, 1470, 1560, 1700,
          1850, 1885, 2000, 2177, 2250, 2290):
    c = x - 310
    a = np.nonzero(mm[:, c])[0]; b = np.nonzero(rm[:, c])[0]
    f = lambda v: "%d-%d" % (v.min() + 54, v.max() + 54) if len(v) else "-"
    print("  %4d: %9s | %9s" % (x, f(a), f(b)))
for v in (100, 200, 300, 450, 560, 650, 700):
    rr = v - 54
    a = np.nonzero(mm[rr])[0]; b = np.nonzero(rm[rr])[0]
    def runs(ix):
        if not len(ix): return "-"
        out, s = [], ix[0]
        for i, j in zip(ix, ix[1:]):
            if j != i + 1: out.append((s, i)); s = j
        out.append((s, ix[-1]))
        return " ".join("%d-%d" % (p + 310, q + 310) for p, q in out if q - p > 4)
    print("  row %d: mock %s\n          rend %s" % (v, runs(a), runs(b)))

# ---------------- 3/4 view: crop both to the gun bbox, scale render bbox onto mockup bbox
x0, y0, x1, y1 = 594, 740, 2488, 1376          # gun bbox in the bottom (3/4) view, measured by hand
mc = mock.crop((x0, y0, x1, y1))
r34 = Image.open(os.path.join(CMP, "r%s_34_raw.png" % R)).convert("RGB")
ra = np.asarray(r34); bg = ra[2, 2].astype(int); rmk = mask_render(ra, bg)
ys, xs_ = np.nonzero(rmk)
rc = r34.crop((xs_.min(), ys.min(), xs_.max(), ys.max())).resize(mc.size, Image.LANCZOS)
ma2 = np.asarray(mc).astype(int)
mm2 = mask_mock(ma2) & ~((ma2.max(2) > 125) & ((ma2.max(2) - ma2.min(2)) < 15))
rm2 = mask_render(np.asarray(rc), bg)
iou2 = compose(mc, rc, mm2, rm2, os.path.join(CMP, "round%s_34.png" % R), "3/4, round %s" % R)
print("3/4 IoU %.3f  mock bbox %s  aspect mock %.3f render %.3f" % (
    iou2, (x0, y0, x1, y1), (x1 - x0) / (y1 - y0), (xs_.max() - xs_.min()) / (ys.max() - ys.min())))
