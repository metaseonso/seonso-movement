import numpy as np, json, base64, sys
from PIL import Image
from scipy import ndimage as ndi
from skimage import measure, morphology, filters
"""Trace a top-down dragon image (head up, plain or checkerboard background) into the page's dragon:
outline, corner stars and stardust.  python trace_dragon.py image.png [chest_y_px] > writes dragon_outline.json here.
Then copy it over ../assets/dragon_outline.json. chest_y_px is the image row where the wings meet the body (where the chart sits)."""
SRC = sys.argv[1]
a = np.asarray(Image.open(SRC).convert("RGB")).astype(float)
r, g, b = a[..., 0], a[..., 1], a[..., 2]; v = a.mean(-1)
grey = (np.abs(r - g) < 7) & (np.abs(g - b) < 7)
bg = grey & (v >= 212)
mask = ~bg
mask = morphology.opening(mask, morphology.disk(1))
lab, n = ndi.label(mask); sizes = ndi.sum(mask, lab, range(1, n + 1)); mask = lab == (1 + int(np.argmax(sizes)))
mask = ndi.binary_fill_holes(mask)
mask = morphology.closing(mask, morphology.disk(2))
mask = ndi.binary_fill_holes(mask)
Image.fromarray((mask * 255).astype(np.uint8)).save("mask.png")
ys, xs = np.nonzero(mask); print("bbox x", xs.min(), xs.max(), "y", ys.min(), ys.max())
# axis: body center column = median x of mask rows near the chest
mid = (xs.min() + xs.max()) / 2; cx = float(np.median(xs[(np.abs(xs - mid) < 0.03 * (xs.max() - xs.min()))]))
# chest (origin): the row where the wings meet the body, at the leading-edge shoulders
CHEST_Y = float(sys.argv[2]) if len(sys.argv) > 2 else 250.0
S = 96.0 / (xs.max() - xs.min())   # wingspan maps to 96 units, as before
toL = lambda px, py: ((CHEST_Y - py) * S, (px - cx) * S)   # local x forward (head), z sideways
cs = measure.find_contours(np.pad(mask, 2).astype(float), 0.5); c = max(cs, key=len) - 2
pts = [toL(p[1], p[0]) for p in c]
# simplify to about 600 points, evenly by arc length
P = np.array(pts); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = np.linspace(0, d[-1], 640, endpoint=False)
O = np.c_[np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])]
# stars: sharp corners (wing tips, claws, horns, tail tip)
def corners(Q, k=6, thr=0.9):
    out = []
    for i in range(len(Q)):
        p0, p1, p2 = Q[i - k], Q[i], Q[(i + k) % len(Q)]
        u, w = p0 - p1, p2 - p1; cosv = (u @ w) / (np.linalg.norm(u) * np.linalg.norm(w) + 1e-9)
        out.append(cosv)
    out = np.array(out); idx = [i for i in range(len(Q)) if out[i] > -thr and out[i] == max(out[max(0, i - 8):i + 9].max(), out[i])]
    return [i for i in idx if out[i] > -0.55]
ci = corners(O); stars = O[ci]
print("outline", len(O), "stars", len(stars))
# dust: grains inside the body, denser where the image is darker or busier (wing veins, spine)
gray = v / 255.0; edge = filters.sobel(gray)
w = np.where(mask, 0.25 + 1.6 * (1 - gray) + 6 * edge, 0); w /= w.sum()
rng = np.random.default_rng(20261129); flat = rng.choice(w.size, 9000, p=w.ravel(), replace=False)
dy, dx = np.unravel_index(flat, w.shape); dx = dx + rng.random(len(dx)) - 0.5; dy = dy + rng.random(len(dy)) - 0.5
br = np.clip(0.35 + 1.4 * (1 - gray[dy.astype(int), dx.astype(int)]) * 0.6 + 4 * edge[dy.astype(int), dx.astype(int)], 0.2, 1.0)
D = [(*toL(x, y), bb) for x, y, bb in zip(dx, dy, br)]
enc = lambda arr: base64.b64encode(np.array(arr, dtype="<i2").tobytes()).decode()
out = dict(outline=enc([round(c * 100) for p in O for c in p]), stars=enc([round(c * 100) for p in stars for c in p]), dust=enc([q for x, z, bb in D for q in (round(x * 100), round(z * 100), round(bb * 1000))]),
           headx=float(O[:, 0].max()), tailx=float(O[:, 0].min()))
json.dump(out, open("dragon_outline.json", "w")); print("head", out["headx"], "tail", out["tailx"], "z", O[:, 1].min(), O[:, 1].max(), "cx", cx)
