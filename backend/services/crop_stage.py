"""
Cotton growth stage from days after sowing (DAS).

The ranges follow the usual stage calendar for rainfed kharif Bt cotton in
central India (ICAR-CICR Nagpur package of practices). They are approximate:
variety, sowing time and rainfall shift them by a week or two either way,
which the app tells the farmer.

Only stage keys and day ranges live here. The wording (stage names, what to
do this week) is translated in the frontend under `stage.<key>.*`.
"""
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Stage:
    key: str
    start_das: int  # first day of the stage
    end_das: int | None  # last day, or None for the open-ended final stage


STAGES = (
    Stage("emergence", 0, 15),
    Stage("vegetative", 16, 45),
    Stage("squaring", 46, 65),
    Stage("flowering", 66, 95),
    Stage("boll_development", 96, 130),
    Stage("boll_opening", 131, 180),
    Stage("season_end", 181, None),
)


def parse_sowing_date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return date.fromisoformat(value.strip()[:10])
    except ValueError:
        return None


def crop_stage(sowing: date, today: date | None = None) -> dict:
    today = today or date.today()
    das = (today - sowing).days

    if das < 0:
        return {
            "das": das,
            "stage": "not_sown",
            "stage_index": -1,
            "days_into_stage": 0,
            "stage_length": None,
            "next_stage": STAGES[0].key,
            "days_to_next_stage": -das,
        }

    index = next(
        i for i, stage in enumerate(STAGES)
        if stage.end_das is None or das <= stage.end_das
    )
    stage = STAGES[index]
    next_stage = STAGES[index + 1] if index + 1 < len(STAGES) else None

    return {
        "das": das,
        "stage": stage.key,
        "stage_index": index,
        "days_into_stage": das - stage.start_das,
        "stage_length": (
            stage.end_das - stage.start_das + 1 if stage.end_das is not None else None
        ),
        "next_stage": next_stage.key if next_stage else None,
        "days_to_next_stage": (
            next_stage.start_das - das if next_stage else None
        ),
    }
