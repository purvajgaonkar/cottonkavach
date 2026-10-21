"""
CottonKavach two-model cotton image inference service.

Models:
    - ResNet-50
    - ResNet-101

Both models:
    - Binary classification
    - Class 0 = Healthy
    - Class 1 = Unhealthy
    - Input = 224x224
    - ImageNet normalization
"""

import io
import os
from pathlib import Path

import torch
import torch.nn as nn
from PIL import Image, UnidentifiedImageError
from torchvision import models, transforms


CLASS_NAMES = {
    0: "healthy",
    1: "unhealthy",
}


def _get_device():
    configured = os.getenv("MODEL_DEVICE", "auto").lower()

    if configured == "cpu":
        return torch.device("cpu")

    if configured == "cuda":
        if not torch.cuda.is_available():
            raise RuntimeError(
                "MODEL_DEVICE=cuda was requested, but CUDA is not available."
            )
        return torch.device("cuda")

    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


DEVICE = _get_device()

RESNET50_PATH = os.getenv("RESNET50_MODEL_PATH", "")
RESNET101_PATH = os.getenv("RESNET101_MODEL_PATH", "")

USE_MOCK_MODEL = os.getenv("USE_MOCK_MODEL", "false").lower() == "true"


# This matches the evaluation transform used in your training notebook.
EVAL_TRANSFORM = transforms.Compose(
    [
        transforms.Resize(256),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225],
        ),
    ]
)


_resnet50 = None
_resnet101 = None


def _build_resnet50():
    model = models.resnet50(weights=None)

    model.fc = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(2048, 2),
    )

    return model


def _build_resnet101():
    model = models.resnet101(weights=None)

    model.fc = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(2048, 2),
    )

    return model


BACKEND_DIR = Path(__file__).resolve().parent.parent


def _load_checkpoint(model, model_path):
    path = Path(model_path)

    # Relative paths in .env are relative to backend/, wherever the server is
    # started from — so moving the project folder doesn't break them.
    if not path.is_absolute():
        path = BACKEND_DIR / path

    if not path.exists():
        raise FileNotFoundError(
            f"Model checkpoint not found: {path}"
        )

    checkpoint = torch.load(
        path,
        map_location=DEVICE,
    )

    if isinstance(checkpoint, dict) and "model_state_dict" in checkpoint:
        state_dict = checkpoint["model_state_dict"]
    else:
        # Fallback in case the checkpoint itself is a state_dict.
        state_dict = checkpoint

    model.load_state_dict(state_dict)

    model.to(DEVICE)
    model.eval()

    return model


def load_models():
    """
    Load both trained models once.
    """

    global _resnet50, _resnet101

    if USE_MOCK_MODEL:
        print("WARNING: USE_MOCK_MODEL=true. Real models are disabled.")
        return

    if not RESNET50_PATH:
        raise RuntimeError(
            "RESNET50_MODEL_PATH is not configured."
        )

    if not RESNET101_PATH:
        raise RuntimeError(
            "RESNET101_MODEL_PATH is not configured."
        )

    print(f"Loading ResNet-50 from: {RESNET50_PATH}")
    _resnet50 = _load_checkpoint(
        _build_resnet50(),
        RESNET50_PATH,
    )

    print(f"Loading ResNet-101 from: {RESNET101_PATH}")
    _resnet101 = _load_checkpoint(
        _build_resnet101(),
        RESNET101_PATH,
    )

    print(f"Models loaded successfully on {DEVICE}.")


def _predict_single(model, image_tensor, model_name):
    with torch.inference_mode():
        outputs = model(image_tensor)
        probabilities = torch.softmax(outputs, dim=1)[0]

        predicted_index = torch.argmax(probabilities).item()
        confidence = probabilities[predicted_index].item()

    return {
        "name": model_name,
        "prediction": CLASS_NAMES[predicted_index],
        "confidence": confidence,
    }


def _mock_predict():
    """
    Temporary fallback only if explicitly enabled.

    This should NOT be used for the real demo.
    """
    return {
        "model1": {
            "name": "ResNet-50",
            "prediction": "unhealthy",
            "confidence": 0.96,
        },
        "model2": {
            "name": "ResNet-101",
            "prediction": "unhealthy",
            "confidence": 0.94,
        },
        "comparison": {
            "agreement": True,
            "final_prediction": "unhealthy",
        },
        "status": "success",
        "is_demo": True,
    }


def predict(image_bytes: bytes):
    """
    Run both real models and compare their predictions.
    """

    if USE_MOCK_MODEL:
        return _mock_predict()

    if _resnet50 is None or _resnet101 is None:
        raise RuntimeError(
            "Models are not loaded. Start the backend and verify the "
            "model paths in .env."
        )

    try:
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("The uploaded file is not a valid image.") from exc

    image_tensor = EVAL_TRANSFORM(image).unsqueeze(0).to(DEVICE)

    model1 = _predict_single(
        _resnet50,
        image_tensor,
        "ResNet-50",
    )

    model2 = _predict_single(
        _resnet101,
        image_tensor,
        "ResNet-101",
    )

    agreement = model1["prediction"] == model2["prediction"]

    if agreement:
        final_prediction = model1["prediction"]
    else:
        final_prediction = "uncertain"

    return {
        "model1": model1,
        "model2": model2,
        "comparison": {
            "agreement": agreement,
            "final_prediction": final_prediction,
        },
        "status": "success",
        "is_demo": False,
    }