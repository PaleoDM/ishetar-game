"""Portrait pixelation (D-205): the user's painting, cut 3:4 and scaled to 288x384, frame -> 48x64 by each block's dominant colour, then 15 distinct Genesis-grid
colours by weighted k-means in Lab, weighting rare, saturated, high-contrast pixels up so small features (eyes) keep a colour."""
import sys, os
import numpy as np
from PIL import Image

def to_lab(rgb):
    c = rgb / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)

INK_DROP = 40      # Lab lightness below the block's main colour that counts as a drawn line
INK_SHARE = 0.2    # the share of the block a line must fill to be kept (a 2 px line across a 6 px block is a third)


def dominant(a, n, ink=True):
    """Each n x n block -> its most common colour, after merging near-identical shades (the source is anti-aliased).
    A thin dark line (a mouth, a brow, an outline) fills only part of its blocks and would lose to the colour around it,
    so a block where at least INK_SHARE of the pixels are INK_DROP darker than its main colour takes the line's colour."""
    H, W = a.shape[0] // n, a.shape[1] // n
    out = np.zeros((H, W, 3))
    for y in range(H):
        for x in range(W):
            b = a[y*n:(y+1)*n, x*n:(x+1)*n].reshape(-1, 3)
            lab = to_lab(b)
            # pick the pixel with the most neighbours within a small Lab distance (the block's mode)
            d = np.linalg.norm(lab[:, None] - lab[None], axis=-1)
            score = (d < 8).sum(1)
            main = (d < 8)[score.argmax()]
            out[y, x] = b[main].mean(0)
            if ink:
                dark = lab[:, 0] < lab[main, 0].mean() - INK_DROP
                if dark.mean() >= INK_SHARE:
                    out[y, x] = b[dark].mean(0)
    return out

def kmeans(px, w, k, iters=40, seed=7):
    rng = np.random.default_rng(seed)
    lab = to_lab(px)
    # k-means++ init on weighted points
    c = [lab[rng.choice(len(lab), p=w / w.sum())]]
    for _ in range(1, k):
        d = np.min([np.sum((lab - ci) ** 2, 1) for ci in c], 0) * w
        c.append(lab[rng.choice(len(lab), p=d / d.sum())])
    c = np.array(c)
    for _ in range(iters):
        lbl = np.argmin(((lab[:, None] - c[None]) ** 2).sum(-1), 1)
        for j in range(k):
            m = lbl == j
            if m.any(): c[j] = np.average(lab[m], axis=0, weights=w[m])
    lbl = np.argmin(((lab[:, None] - c[None]) ** 2).sum(-1), 1)
    pal = np.array([np.average(px[lbl == j], axis=0, weights=w[lbl == j]) if (lbl == j).any() else px[0] for j in range(k)])
    return pal[lbl]

def weights(img):
    lab = to_lab(img)
    L = lab[..., 0]; chroma = np.hypot(lab[..., 1], lab[..., 2])
    # local contrast: difference from the 4-neighbour mean
    p = np.pad(L, 1, mode='edge')
    contrast = np.abs(L - (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4)
    # rarity: how few pixels share a similar colour
    flat = lab.reshape(-1, 3)
    d = np.linalg.norm(flat[:, None] - flat[None], axis=-1)
    rarity = 1.0 / (d < 10).sum(1)
    w = 1 + chroma.reshape(-1) / 40 + contrast.reshape(-1) / 10 + rarity * 200
    return w

LEVELS = np.array([0x00, 0x24, 0x48, 0x6C, 0x90, 0xB4, 0xD8, 0xFC])


def snap(c):
    return tuple(int(LEVELS[np.abs(LEVELS - v).argmin()]) for v in c)


def genesis(img, k=15):
    """Cut to k colours that are k distinct Genesis-grid colours: cluster with more and more centres until the snapped
    centres give k distinct grid colours, then give every pixel its nearest of those (in Lab)."""
    px = img.reshape(-1, 3); w = weights(img)
    for kk in range(k, k + 12):
        q = kmeans(px, w, kk)
        cols = sorted({snap(c) for c in q})
        if len(cols) >= k:
            break
    # keep the k most used snapped colours
    lab_cols = to_lab(np.array(cols, float))
    lbl = np.argmin(((to_lab(px)[:, None] - lab_cols[None]) ** 2).sum(-1), 1)
    order = np.argsort(-np.bincount(lbl, minlength=len(cols)))[:k]
    cols = [cols[i] for i in order]
    lab_cols = to_lab(np.array(cols, float))
    lbl = np.argmin(((to_lab(px)[:, None] - lab_cols[None]) ** 2).sum(-1), 1)
    return np.array(cols)[lbl].reshape(img.shape)


def painterly(a, n):
    """For painted (not pixel-styled) sources: smooth the brush texture away first (median, then a light blur), then
    average each block, so texture doesn't become noise."""
    from PIL import ImageFilter
    im = Image.fromarray(a.round().astype('uint8')).filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.GaussianBlur(1.2))
    b = np.asarray(im).astype(float)
    H, W = b.shape[0] // n, b.shape[1] // n
    return b[:H * n, :W * n].reshape(H, n, W, n, 3).mean(axis=(1, 3))


if __name__ == '__main__':
    src, n, k, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    mode = sys.argv[5] if len(sys.argv) > 5 else 'pixel'
    a = np.asarray(Image.open(src).convert('RGB')).astype(float)
    dom = painterly(a, n) if mode == 'paint' else dominant(a, n)
    Image.fromarray(dom.round().astype('uint8')).save(out.replace('.png', '-full.png'))
    q = genesis(dom, k)
    Image.fromarray(q.round().astype('uint8')).save(out)
    print('wrote', out, 'colours', len({tuple(c) for c in q.round().reshape(-1, 3)}))
