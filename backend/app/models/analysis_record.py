from datetime import datetime

from sqlalchemy import Column, DateTime, Float, Integer, String, Text

from app.database import Base


class AnalysisRecord(Base):
    __tablename__ = "analysis_records"

    id = Column(Integer, primary_key=True, index=True)

    input_text = Column(Text, nullable=False)

    prediction = Column(String(50), nullable=False)
    confidence = Column(Float, nullable=False)

    positive_score = Column(Float, nullable=False)
    neutral_score = Column(Float, nullable=False)
    negative_score = Column(Float, nullable=False)

    risk_score = Column(Float, nullable=False)
    risk_level = Column(String(50), nullable=False)

    model_used = Column(String(255), nullable=False)

    positive_terms = Column(Text, nullable=True)
    negative_terms = Column(Text, nullable=True)
    market_terms = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)