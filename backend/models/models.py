"""
Database schema for the CottonKavach Review 1 prototype.

Only the entities needed for the core journey (mobile auth -> profile ->
scan -> result -> history) are fully implemented. Farm and Crop details are
kept as columns on FarmerProfile for now since each farmer currently has
exactly one farm and one crop; splitting them into separate `Farm` and
`Crop` tables is a straightforward follow-up once a farmer can register
multiple farms/fields, and the FarmActivity table is stubbed out ahead of
that module being built.
"""
import datetime
import uuid

from sqlalchemy import Column, String, Integer, Float, Date, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship

from database.db import Base


def gen_id():
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=gen_id)
    mobile = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Mobile + PIN sign-in (no SMS needed). Only a salted hash is stored.
    pin_hash = Column(String, nullable=True)
    pin_failed_attempts = Column(Integer, default=0)
    pin_locked_until = Column(DateTime, nullable=True)

    profile = relationship("FarmerProfile", back_populates="user", uselist=False)
    scans = relationship("Scan", back_populates="user")


class FarmerProfile(Base):
    __tablename__ = "farmer_profiles"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), unique=True, nullable=False)

    # About the farmer
    name = Column(String, nullable=True)
    state = Column(String, nullable=True)
    district = Column(String, nullable=True)
    taluka = Column(String, nullable=True)
    village = Column(String, nullable=True)
    farming_experience_years = Column(Integer, nullable=True)

    # About the farm (future: split into a separate Farm table for
    # multi-farm support)
    farm_size_acres = Column(Float, nullable=True)
    soil_type = Column(String, nullable=True)
    irrigation_method = Column(String, nullable=True)

    # About the crop (future: split into a separate Crop table for
    # multi-crop / multi-season support)
    cotton_variety = Column(String, nullable=True)
    previous_crop = Column(String, nullable=True)
    sowing_date = Column(String, nullable=True)

    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    user = relationship("User", back_populates="profile")


class Scan(Base):
    """
    A single crop-image scan and its prediction. Prediction fields are
    embedded directly on the scan since today's model returns exactly one
    result per image. If a future model version returns multiple candidate
    predictions per scan, split this into Scan + Prediction (1:N) tables.
    """
    __tablename__ = "scans"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)

    image_filename = Column(String, nullable=True)

    # CottonNet: bacterial_blight | curl_virus | fusarium_wilt | healthy |
    # verticillium_wilt, or "retake" when the photo was refused. Scans from
    # the earlier ResNet pair hold healthy | unhealthy | uncertain.
    prediction = Column(String, nullable=False)
    confidence = Column(Float, nullable=False)
    model_version = Column(String, nullable=False)
    is_demo = Column(Boolean, default=True)
    top_json = Column(Text, nullable=True)  # [{"label", "probability"}], most likely first
    reject_reason = Column(String, nullable=True)  # why the photo was refused

    # Earlier ResNet-50 + ResNet-101 scans only: each model's own output.
    model1_name = Column(String, nullable=True)
    model1_prediction = Column(String, nullable=True)
    model1_confidence = Column(Float, nullable=True)
    model2_name = Column(String, nullable=True)
    model2_prediction = Column(String, nullable=True)
    model2_confidence = Column(Float, nullable=True)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="scans")


class FarmActivity(Base):
    """
    One farm diary entry (module 13): work done on the farm and the money
    spent on it, or a cotton sale. The per-acre profit and loss (module 14)
    is computed from these rows.

    `amount` is rupees spent, except for activity_type "sale", where it is
    rupees received.
    """
    __tablename__ = "farm_activities"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    activity_type = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    activity_date = Column(Date, nullable=True)
    amount = Column(Float, nullable=True)
    quantity = Column(Float, nullable=True)
    unit = Column(String, nullable=True)


class PestObservation(Base):
    """
    A farmer's field count for one pest (module 6): pheromone-trap moths
    for pink bollworm, or insects per leaf for sucking pests. Compared with
    the economic threshold level (ETL) to raise pest warnings.
    """
    __tablename__ = "pest_observations"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    pest = Column(String, nullable=False)
    count = Column(Float, nullable=False)
    observed_on = Column(Date, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class CropClaim(Base):
    """
    A crop-damage report for a PMFBY claim (USP 5). PMFBY needs field-level
    losses reported within 72 hours of noticing them; `noticed_at` drives
    the countdown, and the attached ClaimPhotos form the evidence pack.
    """
    __tablename__ = "crop_claims"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    cause = Column(String, nullable=False)
    noticed_at = Column(DateTime, nullable=False)
    affected_acres = Column(Float, nullable=True)
    notes = Column(String, nullable=True)
    reported = Column(Boolean, default=False)
    report_reference = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    photos = relationship("ClaimPhoto", back_populates="claim", cascade="all, delete-orphan")


class ClaimPhoto(Base):
    """A damage photo, stamped with where and when it was taken."""
    __tablename__ = "claim_photos"

    id = Column(String, primary_key=True, default=gen_id)
    claim_id = Column(String, ForeignKey("crop_claims.id"), nullable=False, index=True)
    filename = Column(String, nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    accuracy_m = Column(Float, nullable=True)
    taken_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    claim = relationship("CropClaim", back_populates="photos")


class ExpertQuery(Base):
    """
    A scan the AI was unsure about, sent to a KVK expert (USP 3). The
    expert's label turns it into a verified test case for the research
    evaluation (see the export endpoint in routes/expert.py).
    """
    __tablename__ = "expert_queries"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    scan_id = Column(String, ForeignKey("scans.id"), nullable=False, index=True)
    # The farmer's symptom description for the same problem, if they gave one.
    symptom_check_id = Column(String, ForeignKey("symptom_checks.id"), nullable=True)
    image_filename = Column(String, nullable=False)
    note = Column(String, nullable=True)
    status = Column(String, nullable=False, default="pending")  # pending | answered

    expert_label = Column(String, nullable=True)  # healthy | unhealthy | not_cotton | unclear
    expert_disease = Column(String, nullable=True)
    expert_reply = Column(String, nullable=True)
    expert_name = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    answered_at = Column(DateTime, nullable=True)

    scan = relationship("Scan")


class PriceAlert(Base):
    """
    Price alert (USP 9): tell the farmer when a mandi price reaches MSP or
    their own target. `market` is None for "any mandi in the state".
    """
    __tablename__ = "price_alerts"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    state = Column(String, nullable=False)
    market = Column(String, nullable=True)
    kind = Column(String, nullable=False)  # above_msp | above_target
    target_price = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class OtpCode(Base):
    """
    A one-time sign-in code we generated (any OTP_PROVIDER except Twilio,
    which keeps its own codes). Only a salted hash is stored.
    """
    __tablename__ = "otp_codes"

    id = Column(String, primary_key=True, default=gen_id)
    mobile = Column(String, nullable=False, index=True)
    code_hash = Column(String, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    attempts = Column(Integer, default=0)
    used = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class CalendarTask(Base):
    """
    A farmer's own reminder or to-do on the farm calendar (e.g. "Labour for
    weeding, 7 am", "Collect fertilizer from the dealer"). The calendar also
    shows crop-stage dates and diary entries, which are read from their own
    tables rather than copied here.
    """
    __tablename__ = "calendar_tasks"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String, nullable=False)
    category = Column(String, nullable=False, default="other")
    task_date = Column(Date, nullable=False, index=True)
    task_time = Column(String, nullable=True)  # "07:30", phone local time
    notes = Column(String, nullable=True)
    done = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class CommunityPost(Base):
    """
    A question or update in the farmer community. Posts carry the author's
    district and state at the time of posting, so the feed can show "near
    me" first. Posts reported by several farmers are hidden automatically.
    """
    __tablename__ = "community_posts"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    topic = Column(String, nullable=False, default="general")
    body = Column(String, nullable=False)
    image_filename = Column(String, nullable=True)
    state = Column(String, nullable=True, index=True)
    district = Column(String, nullable=True, index=True)
    hidden = Column(Boolean, default=False)
    moderation = Column(String, nullable=True)  # keep | hide, set by a moderator
    moderated_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)

    replies = relationship("CommunityReply", back_populates="post", cascade="all, delete-orphan")
    likes = relationship("CommunityLike", cascade="all, delete-orphan")
    reports = relationship("CommunityReport", cascade="all, delete-orphan")


class CommunityReply(Base):
    __tablename__ = "community_replies"

    id = Column(String, primary_key=True, default=gen_id)
    post_id = Column(String, ForeignKey("community_posts.id"), nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    body = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    post = relationship("CommunityPost", back_populates="replies")


class CommunityLike(Base):
    """One farmer finding a post useful; at most one per farmer per post."""
    __tablename__ = "community_likes"

    id = Column(String, primary_key=True, default=gen_id)
    post_id = Column(String, ForeignKey("community_posts.id"), nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class CommunityReport(Base):
    """A farmer flagging a post as wrong, rude or selling something."""
    __tablename__ = "community_reports"

    id = Column(String, primary_key=True, default=gen_id)
    post_id = Column(String, ForeignKey("community_posts.id"), nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    reason = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class Complaint(Base):
    """
    A farmer's complaint (fake seed, overcharged fertilizer, unpaid insurance
    claim ...), dictated by voice and turned into a written complaint with
    photo proof. CottonKavach cannot file it with the government itself (no
    public API); the farmer sends it by WhatsApp, the official portal or on
    paper, then records the reference number here to keep track.
    """
    __tablename__ = "complaints"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    category = Column(String, nullable=False)
    description = Column(String, nullable=False)
    against_name = Column(String, nullable=True)  # shop, company, office or person
    against_place = Column(String, nullable=True)
    incident_date = Column(Date, nullable=True)
    amount = Column(Float, nullable=True)  # rupees involved, if any
    status = Column(String, nullable=False, default="draft")  # draft | sent | resolved
    sent_via = Column(String, nullable=True)
    reference = Column(String, nullable=True)
    sent_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    photos = relationship("ComplaintPhoto", back_populates="complaint", cascade="all, delete-orphan")


class ComplaintPhoto(Base):
    """Proof for a complaint (bill, product label, seed packet, field), stamped with time and place."""
    __tablename__ = "complaint_photos"

    id = Column(String, primary_key=True, default=gen_id)
    complaint_id = Column(String, ForeignKey("complaints.id"), nullable=False, index=True)
    filename = Column(String, nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    accuracy_m = Column(Float, nullable=True)
    taken_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    complaint = relationship("Complaint", back_populates="photos")


class SahayakMessage(Base):
    """
    One turn with Kapas Sahayak, the cotton assistant: the farmer's question
    or the assistant's answer. Answers keep their cited sources and which
    tools were used, so answers can be reviewed and evaluated later.
    """
    __tablename__ = "sahayak_messages"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    role = Column(String, nullable=False)  # user | assistant
    text = Column(Text, nullable=False)
    lang = Column(String, nullable=False)
    mode = Column(String, nullable=True)  # full | search (answers only)
    sources_json = Column(Text, nullable=True)
    tools_used = Column(String, nullable=True)  # comma-separated tool names
    needs_expert = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class YieldEstimate(Base):
    """A seed-cotton yield estimate from the farmer's boll counts (module 7)."""
    __tablename__ = "yield_estimates"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    row_spacing_cm = Column(Float, nullable=False)
    plant_spacing_cm = Column(Float, nullable=False)
    gap_percent = Column(Float, nullable=False, default=0)
    bolls_per_plant = Column(Float, nullable=False)
    boll_weight_g = Column(Float, nullable=True)  # measured by the farmer; empty = 4-5 g range
    acres = Column(Float, nullable=True)
    crop_stage = Column(String, nullable=True)
    quintals_per_acre_low = Column(Float, nullable=False)
    quintals_per_acre_high = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class NotificationSeen(Base):
    """A notification the farmer has seen (keys come from services/notifications.py)."""
    __tablename__ = "notifications_seen"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    key = Column(String, nullable=False)
    seen_at = Column(DateTime, default=datetime.datetime.utcnow)


class UserSession(Base):
    """A signed-in device. Only a hash of the session token is stored (services/sessions.py)."""
    __tablename__ = "user_sessions"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    token_hash = Column(String, nullable=False, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    last_used_at = Column(DateTime, nullable=True)


class SymptomCheck(Base):
    """
    A farmer's symptom check: their own description, the symptoms found in it
    and their yes/no answers, and the resulting ranking. Kept with the scan it
    came from (if any) so photo, description and any expert answer can be
    compared later (the evaluation of photo vs. description vs. both).
    """
    __tablename__ = "symptom_checks"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    scan_id = Column(String, ForeignKey("scans.id"), nullable=True, index=True)
    lang = Column(String, nullable=False)
    group = Column(String, nullable=True)  # what the farmer said they see most
    description = Column(Text, nullable=True)
    extracted_by = Column(String, nullable=True)  # ai | keywords | none
    answers_json = Column(Text, nullable=False, default="{}")
    ranking_json = Column(Text, nullable=False, default="[]")
    top_condition = Column(String, nullable=True)
    top_level = Column(String, nullable=True)
    done = Column(Boolean, default=False)
    # Photo + description together (services/second_opinion.py), when the check came from a scan.
    verdict = Column(String, nullable=True)
    combined_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

