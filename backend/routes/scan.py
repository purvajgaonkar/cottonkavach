from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session

from database.db import get_db
from models.models import User, Scan
from models.schemas import PredictResponse
from services import disease_detection, regions


router = APIRouter(prefix="/api", tags=["scan"])

ALLOWED_CONTENT_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/jpg",
}


@router.post("/predict", response_model=PredictResponse)
async def predict(
    image: UploadFile = File(...),
    user_id: str = Form(...),
    db: Session = Depends(get_db),
):
    """
    Analyze one cotton-leaf image using both ResNet-50 and ResNet-101.
    """

    if image.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Please upload a JPEG, PNG, or WebP image.",
        )

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Farmer not found. Verify OTP first.",
        )

    state = user.profile.state if user.profile else None
    if not regions.features_for_state(state)["disease_detection"]:
        raise HTTPException(
            status_code=403,
            detail=(
                "Disease detection is available only for farms in Maharashtra, "
                "where the model was trained and tested."
            ),
        )

    image_bytes = await image.read()

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty.",
        )

    try:
        result = disease_detection.predict(image_bytes)
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc),
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc),
        ) from exc

    final_prediction = result["comparison"]["final_prediction"]

    # Keep the existing database schema compatible.
    # History stores the final comparison result.
    if final_prediction == "uncertain":
        stored_confidence = 0.0
    else:
        stored_confidence = (
            result["model1"]["confidence"]
            + result["model2"]["confidence"]
        ) / 2

    scan = Scan(
        user_id=user_id,
        image_filename=image.filename,
        prediction=final_prediction,
        confidence=stored_confidence,
        model_version="ResNet-50 + ResNet-101",
        is_demo=result["is_demo"],
        model1_name=result["model1"]["name"],
        model1_prediction=result["model1"]["prediction"],
        model1_confidence=result["model1"]["confidence"],
        model2_name=result["model2"]["name"],
        model2_prediction=result["model2"]["prediction"],
        model2_confidence=result["model2"]["confidence"],
    )

    db.add(scan)
    db.commit()

    # The scan id lets the farmer send this exact scan to an expert.
    return {**result, "scan_id": scan.id}