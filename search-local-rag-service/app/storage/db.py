from __future__ import annotations

import datetime as dt
from typing import Any, Dict, List, Optional

from sqlalchemy import JSON, Column, DateTime, Float, ForeignKey, Integer, Text, create_engine
from sqlalchemy.orm import declarative_base, relationship, sessionmaker, Session


Base = declarative_base()


class Content(Base):
    __tablename__ = "content"
    id = Column(Text, primary_key=True)
    source_uri = Column(Text, nullable=True)
    media = Column(Text, nullable=False, default="text")
    license = Column(Text, nullable=False, default="campus")
    language = Column(Text, nullable=False, default="kk")
    version = Column(Text, nullable=False, default="v1")


class Unit(Base):
    __tablename__ = "unit"
    id = Column(Text, primary_key=True)
    content_id = Column(Text, ForeignKey("content.id", ondelete="CASCADE"), nullable=False)
    title = Column(Text, nullable=False)
    unit_type = Column(Text, nullable=False, default="fragment")
    canonical_path = Column(Text, nullable=True)
    start_char = Column(Integer, nullable=False, default=0)
    end_char = Column(Integer, nullable=False, default=0)
    language = Column(Text, nullable=False, default="kk")
    text = Column(Text, nullable=False)

    content = relationship("Content")
    meta = relationship("UnitMeta", uselist=False, back_populates="unit", cascade="all, delete-orphan")
    outcomes = relationship("OutcomeMap", back_populates="unit", cascade="all, delete-orphan")


class UnitMeta(Base):
    __tablename__ = "unit_meta"
    unit_id = Column(Text, ForeignKey("unit.id", ondelete="CASCADE"), primary_key=True)
    subject_tags = Column(JSON, nullable=False, default=list)
    authors = Column(JSON, nullable=False, default=list)
    year = Column(Integer, nullable=True)
    difficulty = Column(Text, nullable=True)
    audience_age = Column(Integer, nullable=False, default=18)
    license = Column(Text, nullable=False, default="campus")

    unit = relationship("Unit", back_populates="meta")


class Outcome(Base):
    __tablename__ = "outcome"
    id = Column(Text, primary_key=True)
    code = Column(Text, nullable=False)
    description = Column(Text, nullable=False)
    taxonomy_level = Column(Text, nullable=True)
    language = Column(Text, nullable=False, default="kk")


class OutcomeMap(Base):
    __tablename__ = "outcome_map"
    unit_id = Column(Text, ForeignKey("unit.id", ondelete="CASCADE"), primary_key=True)
    outcome_id = Column(Text, primary_key=True)
    oas = Column(Float, nullable=False, default=0.0)
    evidence_spans = Column(JSON, nullable=False, default=list)
    method = Column(Text, nullable=False, default="precomputed")
    model_ver = Column(Text, nullable=False, default="v1")
    updated_ts = Column(DateTime, nullable=False, default=dt.datetime.utcnow)

    unit = relationship("Unit", back_populates="outcomes")


class Interaction(Base):
    __tablename__ = "interaction"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Text, nullable=False)
    unit_id = Column(Text, nullable=False)
    type = Column(Text, nullable=False)
    value = Column(Float, nullable=False, default=1.0)
    ts = Column(DateTime, nullable=False, default=dt.datetime.utcnow)
    context = Column(JSON, nullable=False, default=dict)


class Database:
    def __init__(self, db_url: str):
        self.engine = create_engine(db_url, pool_pre_ping=True)
        self.SessionLocal = sessionmaker(bind=self.engine, autocommit=False, autoflush=False)

    def create_tables(self) -> None:
        Base.metadata.create_all(self.engine)

    def session(self) -> Session:
        return self.SessionLocal()

    def upsert_unit(self, payload: Dict[str, Any]) -> None:
        with self.session() as s:
            content = s.get(Content, payload["content_id"])
            if content is None:
                content = Content(
                    id=payload["content_id"],
                    source_uri=payload.get("source_uri"),
                    media="text",
                    license=payload["license"],
                    language=payload["language"],
                    version="v1",
                )
                s.add(content)

            unit = s.get(Unit, payload["unit_id"])
            if unit is None:
                unit = Unit(
                    id=payload["unit_id"],
                    content_id=payload["content_id"],
                    title=payload["title"],
                    language=payload["language"],
                    text=payload["text"],
                    end_char=len(payload["text"]),
                )
                s.add(unit)
            else:
                unit.title = payload["title"]
                unit.language = payload["language"]
                unit.text = payload["text"]
                unit.end_char = len(payload["text"])

            meta = s.get(UnitMeta, payload["unit_id"])
            if meta is None:
                meta = UnitMeta(
                    unit_id=payload["unit_id"],
                    subject_tags=payload.get("subject_tags", []),
                    difficulty=payload.get("difficulty"),
                    audience_age=payload.get("audience_age", 18),
                    license=payload["license"],
                )
                s.add(meta)
            else:
                meta.subject_tags = payload.get("subject_tags", [])
                meta.difficulty = payload.get("difficulty")
                meta.audience_age = payload.get("audience_age", 18)
                meta.license = payload["license"]
            s.commit()

    def upsert_outcome(self, outcome_id: str, description: str = "", code: str | None = None, taxonomy_level: str | None = None, language: str = "kk") -> None:
        with self.session() as s:
            row = s.get(Outcome, outcome_id)
            if row is None:
                row = Outcome(id=outcome_id, code=code or outcome_id, description=description or outcome_id, taxonomy_level=taxonomy_level, language=language)
                s.add(row)
            else:
                row.code = code or row.code
                row.description = description or row.description
                row.taxonomy_level = taxonomy_level or row.taxonomy_level
                row.language = language or row.language
            s.commit()

    def upsert_outcome_map(self, payload: Dict[str, Any]) -> None:
        with self.session() as s:
            row = s.get(OutcomeMap, {"unit_id": payload["unit_id"], "outcome_id": payload["outcome_id"]})
            now = dt.datetime.utcnow()
            if row is None:
                row = OutcomeMap(
                    unit_id=payload["unit_id"],
                    outcome_id=payload["outcome_id"],
                    oas=payload["oas"],
                    evidence_spans=payload.get("evidence_spans", []),
                    method=payload.get("method", "precomputed"),
                    model_ver=payload.get("model_ver", "v1"),
                    updated_ts=now,
                )
                s.add(row)
            else:
                row.oas = payload["oas"]
                row.evidence_spans = payload.get("evidence_spans", [])
                row.method = payload.get("method", "precomputed")
                row.model_ver = payload.get("model_ver", "v1")
                row.updated_ts = now
            s.commit()

    def get_unit(self, unit_id: str) -> Optional[Dict[str, Any]]:
        with self.session() as s:
            row = s.get(Unit, unit_id)
            if row is None:
                return None
            return {
                "unit_id": row.id,
                "title": row.title,
                "language": row.language,
                "text": row.text,
                "license": row.meta.license if row.meta else "campus",
                "audience_age": row.meta.audience_age if row.meta else 18,
                "subject_tags": row.meta.subject_tags if row.meta else [],
                "difficulty": row.meta.difficulty if row.meta else None,
            }

    def get_outcome_maps(self, unit_ids: List[str], outcomes: List[str] | None = None) -> Dict[str, List[Dict[str, Any]]]:
        with self.session() as s:
            q = s.query(OutcomeMap).filter(OutcomeMap.unit_id.in_(unit_ids))
            if outcomes:
                q = q.filter(OutcomeMap.outcome_id.in_(outcomes))
            rows = q.all()
            data: Dict[str, List[Dict[str, Any]]] = {}
            for row in rows:
                data.setdefault(row.unit_id, []).append({
                    "outcome_id": row.outcome_id,
                    "oas": float(row.oas),
                    "evidence_spans": row.evidence_spans,
                    "method": row.method,
                    "model_ver": row.model_ver,
                })
            return data

    def list_all_units(self) -> List[Dict[str, Any]]:
        with self.session() as s:
            rows = s.query(Unit).all()
            out = []
            for row in rows:
                out.append({
                    "unit_id": row.id,
                    "title": row.title,
                    "language": row.language,
                    "text": row.text,
                    "license": row.meta.license if row.meta else "campus",
                    "audience_age": row.meta.audience_age if row.meta else 18,
                    "subject_tags": row.meta.subject_tags if row.meta else [],
                    "difficulty": row.meta.difficulty if row.meta else None,
                })
            return out

    def add_interaction(self, user_id: str, unit_id: str, event_type: str, value: float = 1.0, context: Dict[str, Any] | None = None) -> None:
        with self.session() as s:
            s.add(Interaction(user_id=user_id, unit_id=unit_id, type=event_type, value=value, context=context or {}))
            s.commit()

    def get_user_interactions(self, user_id: str) -> List[Dict[str, Any]]:
        with self.session() as s:
            rows = s.query(Interaction).filter(Interaction.user_id == user_id).all()
            return [{"user_id": r.user_id, "unit_id": r.unit_id, "type": r.type, "value": float(r.value)} for r in rows]
