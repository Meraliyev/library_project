from __future__ import annotations

import datetime as dt
from typing import Any, Dict, List, Optional

from sqlalchemy import JSON, CheckConstraint, Column, DateTime, Float, ForeignKey, Integer, Text, create_engine
from sqlalchemy.orm import declarative_base, relationship, sessionmaker, Session


Base = declarative_base()


class Item(Base):
    __tablename__ = "item"

    id = Column(Text, primary_key=True)
    state = Column(Text, nullable=False)
    format = Column(Text, nullable=False)
    language = Column(Text, nullable=False)
    stem = Column(Text, nullable=False)
    options = Column(JSON, nullable=False, default=list)
    answer = Column(JSON, nullable=False, default=dict)
    evidence = Column(JSON, nullable=False, default=list)
    meta = Column(JSON, nullable=False, default=dict)
    created_ts = Column(DateTime, nullable=False, default=dt.datetime.utcnow)
    updated_ts = Column(DateTime, nullable=False, default=dt.datetime.utcnow)

    outcomes = relationship("ItemOutcome", back_populates="item", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("state IN ('draft','needs_review','approved','archived')", name="ck_item_state"),
    )


class ItemOutcome(Base):
    __tablename__ = "item_outcome"

    item_id = Column(Text, ForeignKey("item.id", ondelete="CASCADE"), primary_key=True)
    outcome_id = Column(Text, primary_key=True)
    alignment = Column(Float, nullable=False, default=0.0)

    item = relationship("Item", back_populates="outcomes")


class LearnerState(Base):
    __tablename__ = "learner_state"

    learner_id = Column(Text, primary_key=True)
    theta = Column(Float, nullable=False, default=0.0)
    updated_ts = Column(DateTime, nullable=False, default=dt.datetime.utcnow)


class ResponseLog(Base):
    __tablename__ = "response_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    learner_id = Column(Text, nullable=False)
    item_id = Column(Text, nullable=False)
    correct = Column(Integer, nullable=False)
    theta_before = Column(Float, nullable=False)
    theta_after = Column(Float, nullable=False)
    created_ts = Column(DateTime, nullable=False, default=dt.datetime.utcnow)


class Database:
    def __init__(self, db_url: str):
        self.engine = create_engine(db_url, pool_pre_ping=True)
        self.SessionLocal = sessionmaker(bind=self.engine, autocommit=False, autoflush=False)

    def create_tables(self) -> None:
        Base.metadata.create_all(self.engine)

    def session(self) -> Session:
        return self.SessionLocal()

    def upsert_item(self, payload: Dict[str, Any], outcomes: List[str]) -> None:
        with self.session() as s:
            row = s.get(Item, payload["id"])
            now = dt.datetime.utcnow()
            if row is None:
                row = Item(
                    id=payload["id"],
                    state=payload["state"],
                    format=payload["format"],
                    language=payload["language"],
                    stem=payload["stem"],
                    options=payload["options"],
                    answer=payload["answer"],
                    evidence=payload["evidence"],
                    meta=payload["meta"],
                    created_ts=now,
                    updated_ts=now,
                )
                s.add(row)
            else:
                row.state = payload["state"]
                row.format = payload["format"]
                row.language = payload["language"]
                row.stem = payload["stem"]
                row.options = payload["options"]
                row.answer = payload["answer"]
                row.evidence = payload["evidence"]
                row.meta = payload["meta"]
                row.updated_ts = now
                row.outcomes.clear()

            for outcome_id in outcomes:
                row.outcomes.append(
                    ItemOutcome(
                        item_id=payload["id"],
                        outcome_id=outcome_id,
                        alignment=payload["meta"].get("alignments", {}).get(outcome_id, 0.8),
                    )
                )
            s.commit()

    def get_item(self, item_id: str) -> Optional[Dict[str, Any]]:
        with self.session() as s:
            row = s.get(Item, item_id)
            if row is None:
                return None
            return {
                "id": row.id,
                "state": row.state,
                "format": row.format,
                "language": row.language,
                "stem": row.stem,
                "options": row.options,
                "answer": row.answer,
                "evidence": row.evidence,
                "meta": row.meta,
                "outcomes": [x.outcome_id for x in row.outcomes],
            }

    def list_items(self, language: str, formats: List[str], avoid_items: List[str]) -> List[Dict[str, Any]]:
        with self.session() as s:
            q = s.query(Item).filter(Item.language == language, Item.state.in_(["draft", "approved", "needs_review"]))
            if formats:
                q = q.filter(Item.format.in_(formats))
            rows = q.all()
            out = []
            for row in rows:
                if row.id in avoid_items:
                    continue
                out.append({
                    "id": row.id,
                    "state": row.state,
                    "format": row.format,
                    "language": row.language,
                    "stem": row.stem,
                    "options": row.options,
                    "answer": row.answer,
                    "evidence": row.evidence,
                    "meta": row.meta,
                    "outcomes": [x.outcome_id for x in row.outcomes],
                })
            return out

    def get_theta(self, learner_id: str) -> float:
        with self.session() as s:
            row = s.get(LearnerState, learner_id)
            return 0.0 if row is None else float(row.theta)

    def update_theta(self, learner_id: str, theta_before: float, theta_after: float, item_id: str, correct: bool) -> None:
        with self.session() as s:
            row = s.get(LearnerState, learner_id)
            now = dt.datetime.utcnow()
            if row is None:
                row = LearnerState(learner_id=learner_id, theta=theta_after, updated_ts=now)
                s.add(row)
            else:
                row.theta = theta_after
                row.updated_ts = now

            s.add(
                ResponseLog(
                    learner_id=learner_id,
                    item_id=item_id,
                    correct=1 if correct else 0,
                    theta_before=theta_before,
                    theta_after=theta_after,
                    created_ts=now,
                )
            )
            s.commit()
