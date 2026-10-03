
import io, math, random
import numpy as np
from PIL import Image, ImageFilter
from torch.utils.data import Dataset
from torchvision import transforms as T

MEAN, STD = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)


# ------------------------------------------------------------------ leaf segmentation (GrabCut, needs opencv)
def leaf_mask(rgb, work=256):
    # rgb: uint8 HxWx3 -> bool HxW mask of the main leaf, or None when the segmentation looks unreliable
    import cv2
    h, w = rgb.shape[:2]; s = work / min(h, w)
    sm = cv2.resize(rgb, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
    H, W = sm.shape[:2]; m = np.zeros((H, W), np.uint8); rect = (int(.06 * W), int(.06 * H), int(.88 * W), int(.88 * H))
    bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    try: cv2.grabCut(sm, m, rect, bg, fg, 4, cv2.GC_INIT_WITH_RECT)
    except cv2.error: return None
    f = ((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)).astype(np.uint8)
    f = cv2.morphologyEx(f, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); f = cv2.morphologyEx(f, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(f)
    if n < 2: return None
    f = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    cnts, _ = cv2.findContours(f, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); f = cv2.drawContours(np.zeros_like(f), cnts, -1, 1, -1)   # fill holes
    if not (0.12 <= f.mean() <= 0.92): return None
    return cv2.resize(f, (w, h), interpolation=cv2.INTER_NEAREST).astype(bool)


# ------------------------------------------------------------------ background bank
def _rand_color(rng):
    if rng.random() < 0.4:                                   # neutral / paper-like
        v = rng.randint(150, 255); return tuple(int(np.clip(v + rng.randint(-12, 12), 0, 255)) for _ in range(3))
    return tuple(rng.randint(0, 255) for _ in range(3))

def make_background(size, rng, pool=None, heldout=False):
    # a random background of the given (w, h). TRAINING families: blurred natural crop / paper / solid colour / gradient / smooth noise.
    # heldout=True draws from families that are NEVER used in training (stripes, colour mosaic, sharp zoomed photo texture) -> fair robustness test
    w, h = size; nr = np.random.default_rng(rng.getrandbits(32))
    if heldout: kind = rng.choice(["stripes", "mosaic", "sharp"] if pool else ["stripes", "mosaic"])
    else:
        kinds, wts = ["natural", "paper", "solid", "gradient", "noise"], [.35, .15, .15, .15, .20]
        if not pool: kinds, wts = kinds[1:], wts[1:]
        kind = rng.choices(kinds, wts)[0]
    if kind == "sharp":
        im = Image.open(rng.choice(pool)).convert("RGB"); W, H = im.size; s = rng.uniform(0.10, 0.35)
        cw, ch = max(16, int(W * s)), max(16, int(H * s)); x0, y0 = rng.randint(0, W - cw), rng.randint(0, H - ch)
        return im.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.BILINEAR)
    if kind == "natural":
        im = Image.open(rng.choice(pool)).convert("RGB"); W, H = im.size; s = rng.uniform(0.3, 1.0)
        cw, ch = max(16, int(W * s)), max(16, int(H * s)); x0, y0 = rng.randint(0, W - cw), rng.randint(0, H - ch)
        return im.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.BILINEAR).filter(ImageFilter.GaussianBlur(rng.uniform(6, 20)))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); th = rng.uniform(0, 2 * math.pi)
    t = ((xx / max(w, 1)) * math.cos(th) + (yy / max(h, 1)) * math.sin(th)); t = (t - t.min()) / (t.max() - t.min() + 1e-6)
    if kind == "stripes":
        per = rng.randint(16, 64); c1, c2 = np.array(_rand_color(rng), np.float32), np.array(_rand_color(rng), np.float32)
        idx = ((xx if rng.random() < .5 else yy) // per) % 2; arr = np.where(idx[..., None] == 0, c1, c2)
    elif kind == "mosaic":
        b = rng.randint(24, 80); small = nr.integers(0, 255, (h // b + 2, w // b + 2, 3)).astype(np.float32); arr = np.kron(small, np.ones((b, b, 1), np.float32))[:h, :w]
    elif kind == "paper":
        v = rng.uniform(165, 252); a = v + (t - .5) * rng.uniform(0, 40) + nr.normal(0, 3, (h, w)); arr = np.stack([a + rng.randint(-8, 8) for _ in range(3)], -1)
    elif kind == "solid":
        arr = np.ones((h, w, 3), np.float32) * np.array(_rand_color(rng), np.float32) + nr.normal(0, 2, (h, w, 1))
    elif kind == "gradient":
        c1, c2 = np.array(_rand_color(rng), np.float32), np.array(_rand_color(rng), np.float32); arr = c1 * (1 - t[..., None]) + c2 * t[..., None]
    else:
        g = rng.randint(4, 24); low = nr.normal(0, 1, (g, g, 3)).astype(np.float32)
        low = np.asarray(Image.fromarray(((low - low.min()) / (np.ptp(low) + 1e-6) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32)
        arr = np.array(_rand_color(rng), np.float32) * .6 + low * rng.uniform(.3, .7) + nr.normal(0, 8, (h, w, 1))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

def composite(img, mask, bg, feather=2.0):
    a = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(feather)); a = np.asarray(a, np.float32)[..., None] / 255
    out = np.asarray(img, np.float32) * a + np.asarray(bg, np.float32) * (1 - a)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def leaf_crop(img, mask, rng):
    # crop to the leaf's bounding box plus a random margin, so the leaf fills ~60-100 % of the frame
    ys, xs = np.where(mask)
    if len(ys) == 0: return img, mask
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; m = rng.uniform(0.03, 0.30) * max(x1 - x0, y1 - y0)
    box = (int(max(0, x0 - m)), int(max(0, y0 - m)), int(min(img.width, x1 + m)), int(min(img.height, y1 + m)))
    return img.crop(box), mask[box[1]:box[3], box[0]:box[2]]


# ------------------------------------------------------------------ transforms & dataset
class RandomDegrade:
    # randomly lower resolution / sharpness and re-compress as JPEG (applied to ALL classes)
    def __init__(self, p=0.5): self.p = p
    def __call__(self, img):
        if random.random() < self.p:
            w, h = img.size; s = random.uniform(0.35, 1.0)
            img = img.resize((max(32, int(w * s)), max(32, int(h * s))), Image.BILINEAR).resize((w, h), Image.BILINEAR)
        if random.random() < self.p:
            buf = io.BytesIO(); img.save(buf, "JPEG", quality=random.randint(35, 95)); buf.seek(0); img = Image.open(buf).convert("RGB")
        return img

def build_transforms(S):
    train_tf = T.Compose([RandomDegrade(0.5), T.RandomResizedCrop(S, scale=(0.4, 1.0), ratio=(0.75, 1.33)),
                          T.RandomHorizontalFlip(), T.RandomVerticalFlip(), T.RandomRotation(30),
                          T.ColorJitter(0.4, 0.4, 0.3, 0.05), T.RandomGrayscale(0.1),
                          T.ToTensor(), T.Normalize(MEAN, STD), T.RandomErasing(p=0.25, scale=(0.02, 0.12))])
    eval_tf = T.Compose([T.Resize(S), T.CenterCrop(S), T.ToTensor(), T.Normalize(MEAN, STD)])
    return train_tf, eval_tf

class LeafDS(Dataset):
    # p_bg / p_crop > 0  -> training-time leaf-aware augmentation (random background, leaf-centred crop) for images that have a mask
    # swap_seed not None -> deterministic background replacement (used to MEASURE background reliance on val/test images)
    def __init__(self, df, tf, bg_pool=None, p_bg=0.0, p_crop=0.0, swap_seed=None, swap_heldout=False):
        df = df.reset_index(drop=True); self.tf, self.bg_pool, self.p_bg, self.p_crop, self.swap_seed = tf, (list(bg_pool) if bg_pool is not None else None), p_bg, p_crop, swap_seed
        self.swap_heldout = swap_heldout
        self.cpath, self.y = df.cpath.tolist(), df.cls_class_id.astype(int).tolist()
        self.mpath = df.mpath.fillna("").tolist() if "mpath" in df.columns else [""] * len(df)
    def __len__(self): return len(self.cpath)
    def __getitem__(self, i):
        img = Image.open(self.cpath[i]).convert("RGB"); mk = None
        if self.mpath[i] and (self.p_bg > 0 or self.p_crop > 0 or self.swap_seed is not None):
            mk = np.asarray(Image.open(self.mpath[i]).convert("L")) > 127
            if mk.shape != (img.height, img.width): mk = np.asarray(Image.fromarray(mk.astype(np.uint8) * 255).resize(img.size, Image.NEAREST)) > 127
        if mk is not None:
            if self.swap_seed is not None:
                rng = random.Random(self.swap_seed * 100003 + i); img = composite(img, mk, make_background(img.size, rng, self.bg_pool, self.swap_heldout))
            else:
                if random.random() < self.p_crop: img, mk = leaf_crop(img, mk, random)
                if random.random() < self.p_bg: img = composite(img, mk, make_background(img.size, random, self.bg_pool))
        return self.tf(img), self.y[i]

