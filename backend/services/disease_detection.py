"""
Cotton leaf disease detection with CottonNet (module 2).

CottonNet is the project's own model: a residual network with squeeze-and-
excitation attention (7.92 M parameters), trained from scratch on 1,470
cotton-leaf photos in five classes (research branch `new-dataset`,
CottonNet_FINAL.ipynb; test accuracy 95.0 %, macro-F1 0.948). It replaces the
earlier ResNet-50 + ResNet-101 healthy/unhealthy pair.

Inference follows CottonNet_Test_v2.ipynb exactly:
  1. the photo is EXIF-rotated, shrunk so its short side is at most 448 px,
     resized to 320 px, centre-cropped to 320 x 320 and ImageNet-normalised;
  2. predictions are averaged over 4 views (original and three flips);
  3. the reject option answers only if the photo passes a quality gate (not
     too dark/bright, has structure, has leaf-coloured area) and the
     temperature-calibrated confidence reaches the threshold fitted on the
     validation set. Otherwise the farmer is asked to retake the photo.
     The feature-distance (Mahalanobis) test is off by default, as in the
     checkpoint (COTTONNET_FEATURE_DISTANCE=true switches it on).

The model was tested on one dataset: on photos from other sources it was
right 8 times out of 17 (47 %). Results are therefore advisory, and the app
offers a KVK expert review for every scan.

Settings (backend/.env):
  COTTONNET_MODEL_PATH        default ml/final_cottonnet.pt (relative to backend/)
  MODEL_DEVICE                auto | cpu | cuda
  USE_MOCK_MODEL              true = a fixed demo result, labelled "demo"
  COTTONNET_FEATURE_DISTANCE  true = also refuse photos unlike the training photos
"""
import io
import os
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image, ImageOps, UnidentifiedImageError
from torchvision import transforms

BACKEND_DIR = Path(__file__).resolve().parents[1]
MODEL_NAME = "CottonNet"

# Checkpoint class names -> the keys the app and translations use.
CLASS_KEYS = {
    "Bacterial_Blight": "bacterial_blight",
    "Curl_Virus": "curl_virus",
    "Fusarium_Wilt": "fusarium_wilt",
    "Healthy_Leaf": "healthy",
    "Verticillium_Wilt": "verticillium_wilt",
}
RETAKE = "retake"

CACHE_SHORT = 448
MEAN, STD = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)
DEFAULT_GATE = dict(min_mean=25, max_mean=242, min_std=8, min_leaf_frac=0.08, min_lowfreq=0.06)
TOP_K = 3


# ------------------------------------------------------------------ model
# Same definition as CottonNet_FINAL.ipynb / CottonNet_Test_v2.ipynb.

class SE(nn.Module):
    def __init__(self, c, r=8):
        super().__init__()
        self.f1 = nn.Conv2d(c, max(c // r, 8), 1)
        self.f2 = nn.Conv2d(max(c // r, 8), c, 1)

    def forward(self, x):
        return x * torch.sigmoid(self.f2(F.silu(self.f1(x.mean((2, 3), keepdim=True)))))


class DropPath(nn.Module):
    def __init__(self, p):
        super().__init__()
        self.p = p

    def forward(self, x):
        if not self.training or self.p == 0:
            return x
        keep = (torch.rand(x.shape[0], 1, 1, 1, device=x.device) > self.p).to(x.dtype)
        return x * keep / (1 - self.p)


class Block(nn.Module):
    def __init__(self, cin, cout, stride, dp):
        super().__init__()
        self.c1 = nn.Conv2d(cin, cout, 3, stride, 1, bias=False)
        self.b1 = nn.BatchNorm2d(cout)
        self.c2 = nn.Conv2d(cout, cout, 3, 1, 1, bias=False)
        self.b2 = nn.BatchNorm2d(cout)
        nn.init.zeros_(self.b2.weight)
        self.se, self.dp = SE(cout), DropPath(dp)
        self.skip = nn.Identity() if (stride == 1 and cin == cout) else nn.Sequential(
            nn.AvgPool2d(stride) if stride > 1 else nn.Identity(),
            nn.Conv2d(cin, cout, 1, bias=False),
            nn.BatchNorm2d(cout),
        )

    def forward(self, x):
        return F.silu(self.dp(self.se(self.b2(self.c2(F.silu(self.b1(self.c1(x))))))) + self.skip(x))


class CottonNet(nn.Module):
    def __init__(self, n_classes=5, widths=(48, 96, 192, 384), depths=(2, 3, 4, 2), drop=0.3, drop_path=0.15):
        super().__init__()
        self.stem = nn.Sequential(
            nn.Conv2d(3, 32, 3, 2, 1, bias=False), nn.BatchNorm2d(32), nn.SiLU(),
            nn.Conv2d(32, widths[0], 3, 1, 1, bias=False), nn.BatchNorm2d(widths[0]), nn.SiLU(),
        )
        total, k, cin, stages = sum(depths), 0, widths[0], []
        for w, d in zip(widths, depths):
            blocks = []
            for j in range(d):
                blocks.append(Block(cin, w, 2 if j == 0 else 1, drop_path * k / total))
                cin = w
                k += 1
            stages.append(nn.Sequential(*blocks))
        self.stages = nn.ModuleList(stages)
        self.head = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Dropout(drop), nn.Linear(widths[-1], n_classes))

    def features(self, x):
        x = self.stem(x)
        for stage in self.stages:
            x = stage(x)
        return x

    def forward(self, x):
        return self.head(self.features(x))


# ------------------------------------------------------------------ loading

def _device() -> torch.device:
    configured = os.getenv("MODEL_DEVICE", "auto").lower()
    if configured == "cuda":
        if not torch.cuda.is_available():
            raise RuntimeError("MODEL_DEVICE=cuda was requested, but CUDA is not available.")
        return torch.device("cuda")
    if configured == "cpu":
        return torch.device("cpu")
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def use_mock() -> bool:
    return os.getenv("USE_MOCK_MODEL", "false").lower() == "true"


def model_path() -> Path:
    path = Path(os.getenv("COTTONNET_MODEL_PATH", "") or "ml/final_cottonnet.pt")
    return path if path.is_absolute() else BACKEND_DIR / path


_state: dict = {}


def load_models():
    """Load CottonNet once at startup (skipped in demo mode)."""
    if use_mock():
        print("WARNING: USE_MOCK_MODEL=true. CottonNet is not loaded; scans return a demo result.")
        return
    path = model_path()
    if not path.exists():
        raise FileNotFoundError(f"CottonNet weights not found at {path}. Set COTTONNET_MODEL_PATH in backend/.env.")

    checkpoint = torch.load(path, map_location="cpu", weights_only=True)
    classes = list(checkpoint["classes"])
    model = CottonNet(len(classes))
    model.load_state_dict(checkpoint["model"])
    device = _device()
    model.to(device).eval()

    reject = {k: (v.numpy().astype(np.float64) if torch.is_tensor(v) else v) for k, v in (checkpoint.get("reject") or {}).items()}
    if os.getenv("COTTONNET_FEATURE_DISTANCE"):
        reject["use_maha"] = 1.0 if os.getenv("COTTONNET_FEATURE_DISTANCE").lower() == "true" else 0.0
    size = int(checkpoint["img_size"])

    _state.update(
        model=model,
        device=device,
        classes=classes,
        reject=reject or None,
        gate={**DEFAULT_GATE, **(checkpoint.get("gate") or {})},
        transform=transforms.Compose([
            transforms.Resize(size), transforms.CenterCrop(size), transforms.ToTensor(), transforms.Normalize(MEAN, STD),
        ]),
        version=f"{MODEL_NAME} ({checkpoint.get('variant', 'final')})",
    )
    params = sum(p.numel() for p in model.parameters()) / 1e6
    print(f"CottonNet loaded on {device}: {params:.2f} M parameters, {size} px, classes {classes}.")


def model_version() -> str:
    return _state.get("version", f"{MODEL_NAME} (demo)" if use_mock() else MODEL_NAME)


# ------------------------------------------------------------------ inference

def _prepare(image: Image.Image) -> Image.Image:
    image = ImageOps.exif_transpose(image).convert("RGB")
    scale = CACHE_SHORT / min(image.size)
    if scale < 1:
        image = image.resize((round(image.width * scale), round(image.height * scale)), Image.LANCZOS)
    return image


def quality_gate(image: Image.Image, gate: dict = DEFAULT_GATE) -> str | None:
    """None if the photo is usable, else the reason code."""
    small = image.convert("RGB").resize((128, 128), Image.BILINEAR)
    grey = np.asarray(small, np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    hsv = np.asarray(small.convert("HSV"), np.float32) / 255
    leaf = float(((hsv[..., 0] >= 0.04) & (hsv[..., 0] <= 0.46) & (hsv[..., 1] >= 0.18) & (hsv[..., 2] >= 0.12)).mean())
    blocks = np.asarray(
        Image.fromarray(grey.astype(np.uint8)).resize((8, 8), Image.BOX).resize((128, 128), Image.BILINEAR), np.float32
    )
    low_freq = float(blocks.var() / (grey.var() + 1e-6))

    if grey.mean() < gate["min_mean"]:
        return "too_dark"
    if grey.mean() > gate["max_mean"]:
        return "too_bright"
    if grey.std() < gate["min_std"]:
        return "no_structure"
    if low_freq < gate["min_lowfreq"]:
        return "noise"
    if leaf < gate["min_leaf_frac"]:
        return "no_leaf"
    return None


@torch.no_grad()
def _classify(image: Image.Image) -> tuple[np.ndarray, float | None]:
    """Calibrated class probabilities (4-view average) and the feature distance."""
    model, reject = _state["model"], _state["reject"]
    x = _state["transform"](image).unsqueeze(0).to(_state["device"])
    temperature = reject["temperature"] if reject else 1.0
    views = [x, x.flip(3), x.flip(2), x.flip(2).flip(3)]
    probs = sum(torch.softmax(model(v).float() / temperature, 1) for v in views) / len(views)

    distance = None
    if reject is not None and "mu" in reject:
        feats = model.features(x).mean((2, 3)).float().cpu().numpy().astype(np.float64)
        diff = feats[:, None, :] - reject["mu"][None]
        distance = float(np.einsum("nkd,de,nke->nk", diff, reject["prec"], diff).min(1)[0])
    return probs[0].cpu().numpy(), distance


def _result(prediction: str, confidence: float, top: list[dict], reason: str | None, is_demo: bool) -> dict:
    return {
        "model": {"name": MODEL_NAME, "version": model_version()},
        "prediction": prediction,
        "health": None if prediction == RETAKE else ("healthy" if prediction == "healthy" else "unhealthy"),
        "confidence": round(confidence, 4),
        "top": top,
        "reject_reason": reason,
        "status": "success",
        "is_demo": is_demo,
    }


def _mock_predict() -> dict:
    top = [
        {"label": "curl_virus", "probability": 0.81},
        {"label": "healthy", "probability": 0.12},
        {"label": "bacterial_blight", "probability": 0.04},
    ]
    return _result("curl_virus", 0.81, top, None, is_demo=True)


def predict(image_bytes: bytes) -> dict:
    """
    One leaf photo -> {prediction: disease key or "retake", confidence,
    top: [{label, probability}], reject_reason, health, model, is_demo}.
    """
    if use_mock():
        return _mock_predict()
    if "model" not in _state:
        raise RuntimeError("CottonNet is not loaded. Check COTTONNET_MODEL_PATH in backend/.env and restart.")

    try:
        image = _prepare(Image.open(io.BytesIO(image_bytes)))
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("The uploaded file is not a valid image.") from exc

    probs, distance = _classify(image)
    classes, reject = _state["classes"], _state["reject"]
    order = probs.argsort()[::-1]
    top = [{"label": CLASS_KEYS.get(classes[i], classes[i].lower()), "probability": round(float(probs[i]), 4)} for i in order[:TOP_K]]
    confidence = float(probs[order[0]])

    reason = quality_gate(image, _state["gate"])
    if reason is None and reject and reject.get("use_maha", 0) > 0.5 and distance is not None and distance > reject["thr_maha"]:
        reason = "unfamiliar"
    if reason is None and reject and confidence < reject["thr_conf"]:
        reason = "low_confidence"

    return _result(RETAKE if reason else top[0]["label"], confidence, top, reason, is_demo=False)
