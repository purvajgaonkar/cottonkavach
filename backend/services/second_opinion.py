"""
Combine the photo result (CottonNet) with the farmer's symptom description
(services/symptom_check.py) into one honest verdict.

Two weak, independent opinions agreeing is more convincing than either
alone, but it is not proof: only a KVK expert's label is. So the rule is:
agreement raises confidence, anything else goes to the expert, and neither
opinion silently overrides the other.

Verdicts:
  agree          both name the same condition
  partial        the description matches the photo's second choice
  disagree       both name a condition the photo model knows, but different ones
                 (or the photo says healthy and the description finds a problem)
  photo_blind    the description points to something the photo model cannot
                 recognise (grey mildew, root rot, insect damage, leaf reddening …)
  photo_only     the description gave no clear match; only the photo result stands
  symptoms_only  the photo was refused (retake); only the description stands
"""
from services import disease_detection

# CottonNet classes that are also symptom-check conditions.
SHARED = {"bacterial_blight", "curl_virus", "fusarium_wilt", "verticillium_wilt"}
LOW_PHOTO_CONFIDENCE = 0.7


def combine(photo: dict, symptoms: dict) -> dict:
    """
    photo: {"prediction", "confidence", "top": [{"label", "probability"}]} from a scan.
    symptoms: the symptom_check.assess() result (finished).
    """
    photo_label = photo["prediction"]
    photo_top = [t["label"] for t in photo.get("top") or []]
    leading = symptoms["ranking"][0] if symptoms["ranking"] else None
    sym_label = leading["condition"] if leading and leading["level"] != "unlikely" else None
    sym_level = leading["level"] if sym_label else None

    if photo_label == disease_detection.RETAKE:
        verdict = "symptoms_only"
    elif sym_label is None:
        verdict = "photo_only"
    elif sym_label == photo_label:
        verdict = "agree"
    elif sym_label not in SHARED:
        verdict = "photo_blind"
    elif len(photo_top) > 1 and photo_top[1] == sym_label:
        verdict = "partial"
    else:
        verdict = "disagree"

    sure_photo = photo["confidence"] >= LOW_PHOTO_CONFIDENCE
    if verdict == "agree" and sure_photo and sym_level == "strong":
        confidence = "high"
    elif verdict == "agree" or verdict == "partial":
        confidence = "medium"
    else:
        confidence = "low"
    return {
        "verdict": verdict,
        # The answer both sides support, if any; never a guess between them.
        "condition": photo_label if verdict == "agree" else None,
        "confidence": confidence,
        "photo": {"label": photo_label, "confidence": photo["confidence"]},
        "symptoms": {"condition": sym_label, "level": sym_level, "name": leading["name"] if sym_label else None},
        # Only an agreement with a reasonably sure photo can skip the expert.
        "needs_expert": not (verdict == "agree" and sure_photo),
    }
