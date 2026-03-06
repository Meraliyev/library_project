from __future__ import annotations

import datetime as dt
from typing import Any, Dict, List, Optional

from sqlalchemy import JSON, CheckConstraint, Column, DateTime, Float, ForeignKey, Text, create_engine
from sqlalchemy.orm import declarative_base, relationship, Session, sessionmaker


Base = declarative_base()


class LOCoverage(Base):
    __tablename__ = "lo_coverage"

    outcome_id = Column(Text, primary_key=True)
    lang = Column(Text, primary_key=True)
    cover = Column(Float, nullable=False)
    target = Column(Float, nullable=False)
    gap = Column(Float, nullable=False)
    updated_ts = Column(DateTime, nullable=False, default=dt.datetime.utcnow)


class ContentOpportunity(Base):
    __tablename__ = "content_opportunity"

    id = Column(Text, primary_key=True)
    type = Column(Text, nullable=False)
    topic = Column(Text, nullable=False)
    outcome_id = Column(Text, nullable=True)
    lang = Column(Text, nullable=False)
    score = Column(Float, nullable=False)
    factors = Column(JSON, nullable=False, default=dict)
    evidence = Column(JSON, nullable=False, default=list)
    created_ts = Column(DateTime, nullable=False, default=dt.datetime.utcnow)

    __table_args__ = (
        CheckConstraint("type IN ('create','enhance','localize')", name="ck_opportunity_type"),
    )


class Exposure(Base):
    __tablename__ = "exposures"

    exposure_id = Column(Text, primary_key=True)
    context = Column(JSON, nullable=False)
    items = Column(JSON, nullable=False)
    propensity = Column(Float, nullable=False)
    ts = Column(DateTime, nullable=False, default=dt.datetime.utcnow)

    feedback = relationship("Feedback", back_populates="exposure", cascade="all, delete-orphan")


class Feedback(Base):
    __tablename__ = "feedback"

    exposure_id = Column(Text, ForeignKey("exposures.exposure_id", ondelete="CASCADE"), primary_key=True)
    item_id = Column(Text, primary_key=True)
    action = Column(Text, nullable=False)
    ts = Column(DateTime, nullable=False, default=dt.datetime.utcnow)
    meta = Column(JSON, nullable=False, default=dict)

    exposure = relationship("Exposure", back_populates="feedback")

    __table_args__ = (
        CheckConstraint("action IN ('accepted','ignored','dismissed')", name="ck_feedback_action"),
    )


class PostgresStore:
    def __init__(self, db_url: str):
        self.engine = create_engine(db_url, pool_pre_ping=True)
        self.SessionLocal = sessionmaker(bind=self.engine, autocommit=False, autoflush=False)

    def create_tables(self) -> None:
        Base.metadata.create_all(self.engine)

    def session(self) -> Session:
        return self.SessionLocal()

    def upsert_lo_coverage(self, outcome_id: str, lang: str, cover: float, target: float) -> None:
        gap = max(0.0, target - cover)
        with self.session() as s:
            row = s.get(LOCoverage, {"outcome_id": outcome_id, "lang": lang})
            now = dt.datetime.utcnow()
            if row is None:
                row = LOCoverage(outcome_id=outcome_id, lang=lang, cover=cover, target=target, gap=gap, updated_ts=now)
                s.add(row)
            else:
                row.cover = cover
                row.target = target
                row.gap = gap
                row.updated_ts = now
            s.commit()

    def get_lo_gap(self, outcome_id: str, lang: str) -> Optional[float]:
        with self.session() as s:
            row = s.get(LOCoverage, {"outcome_id": outcome_id, "lang": lang})
            return None if row is None else float(row.gap)

    def insert_exposure(self, exposure_id: str, context: Dict[str, Any], items: List[Dict[str, Any]], propensity: float) -> None:
        with self.session() as s:
            s.add(Exposure(exposure_id=exposure_id, context=context, items=items, propensity=propensity))
            s.commit()

    def insert_feedback(self, exposure_id: str, item_id: str, action: str, meta: Dict[str, Any]) -> None:
        with self.session() as s:
            s.add(Feedback(exposure_id=exposure_id, item_id=item_id, action=action, meta=meta))
            s.commit()
