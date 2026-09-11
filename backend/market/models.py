from datetime import datetime

from sqlalchemy import (
    Column,
    Date,
    DateTime,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)

from database.db import Base


class MandiPrice(Base):
    __tablename__ = "mandi_prices"

    id = Column(Integer, primary_key=True, index=True)

    arrival_date = Column(Date, nullable=False, index=True)

    state = Column(
        String(100),
        nullable=False,
        index=True,
    )

    district = Column(
        String(100),
        nullable=False,
    )

    market = Column(
        String(150),
        nullable=False,
        index=True,
    )

    commodity = Column(
        String(100),
        nullable=False,
        index=True,
    )

    variety = Column(
        String(100),
        nullable=True,
    )

    grade = Column(
        String(50),
        nullable=True,
    )

    min_price = Column(
        Numeric(10, 2),
        nullable=True,
    )

    max_price = Column(
        Numeric(10, 2),
        nullable=True,
    )

    modal_price = Column(
        Numeric(10, 2),
        nullable=False,
    )

    fetched_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    __table_args__ = (
        UniqueConstraint(
            "arrival_date",
            "state",
            "market",
            "commodity",
            "variety",
            name="uq_mandi_price_key",
        ),
        Index(
            "ix_mandi_market_commodity_date",
            "market",
            "commodity",
            "arrival_date",
        ),
    )

    def __repr__(self):
        return (
            f"<MandiPrice "
            f"{self.state}/{self.market} "
            f"{self.commodity} "
            f"{self.arrival_date} "
            f"₹{self.modal_price}>"
        )


class SyncRun(Base):
    __tablename__ = "market_sync_runs"

    id = Column(Integer, primary_key=True, index=True)

    started_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    finished_at = Column(
        DateTime,
        nullable=True,
    )

    commodity = Column(
        String(200),
        nullable=False,
    )

    states_attempted = Column(
        Text,
        nullable=False,
    )

    records_fetched = Column(
        Integer,
        nullable=False,
        default=0,
    )

    records_inserted = Column(
        Integer,
        nullable=False,
        default=0,
    )

    records_skipped = Column(
        Integer,
        nullable=False,
        default=0,
    )

    status = Column(
        String(20),
        nullable=False,
        default="running",
    )

    error_message = Column(
        Text,
        nullable=True,
    )