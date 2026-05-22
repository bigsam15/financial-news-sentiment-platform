from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from app.models.analysis_record import AnalysisRecord


def create_analysis_record(db: Session, analysis: dict) -> AnalysisRecord:
    keyword_signals = analysis.get("keyword_signals", {})

    record = AnalysisRecord(
        input_text=analysis["text"],
        prediction=analysis["prediction"],
        confidence=analysis["confidence"],
        positive_score=analysis["scores"]["positive"],
        neutral_score=analysis["scores"]["neutral"],
        negative_score=analysis["scores"]["negative"],
        risk_score=analysis["risk"]["risk_score"],
        risk_level=analysis["risk"]["risk_level"],
        model_used=analysis["model"],
        positive_terms=", ".join(keyword_signals.get("positive_terms", [])),
        negative_terms=", ".join(keyword_signals.get("negative_terms", [])),
        market_terms=", ".join(keyword_signals.get("market_terms", [])),
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return record


def record_to_dict(record: AnalysisRecord) -> dict:
    return {
        "id": record.id,
        "text": record.input_text,
        "prediction": record.prediction,
        "confidence": record.confidence,
        "scores": {
            "positive": record.positive_score,
            "neutral": record.neutral_score,
            "negative": record.negative_score,
        },
        "risk": {
            "risk_score": record.risk_score,
            "risk_level": record.risk_level,
        },
        "model": record.model_used,
        "keyword_signals": {
            "positive_terms": split_terms(record.positive_terms),
            "negative_terms": split_terms(record.negative_terms),
            "market_terms": split_terms(record.market_terms),
        },
        "created_at": record.created_at.isoformat(),
    }


def split_terms(value: str | None) -> list[str]:
    if not value:
        return []

    return [term.strip() for term in value.split(",") if term.strip()]


def get_analysis_history(db: Session, limit: int = 25) -> list[dict]:
    records = (
        db.query(AnalysisRecord)
        .order_by(desc(AnalysisRecord.created_at))
        .limit(limit)
        .all()
    )

    return [record_to_dict(record) for record in records]


def delete_analysis_record(db: Session, record_id: int) -> bool:
    record = db.query(AnalysisRecord).filter(AnalysisRecord.id == record_id).first()

    if not record:
        return False

    db.delete(record)
    db.commit()

    return True


def clear_analysis_history(db: Session) -> int:
    deleted_count = db.query(AnalysisRecord).delete()
    db.commit()

    return deleted_count


def get_analytics_summary(db: Session) -> dict:
    total = db.query(AnalysisRecord).count()

    if total == 0:
        return {
            "total_analyses": 0,
            "positive_count": 0,
            "neutral_count": 0,
            "negative_count": 0,
            "average_confidence": 0,
            "average_risk_score": 0,
            "high_risk_count": 0,
            "medium_risk_count": 0,
            "low_risk_count": 0,
        }

    positive_count = (
        db.query(AnalysisRecord)
        .filter(AnalysisRecord.prediction == "Positive")
        .count()
    )

    neutral_count = (
        db.query(AnalysisRecord)
        .filter(AnalysisRecord.prediction == "Neutral")
        .count()
    )

    negative_count = (
        db.query(AnalysisRecord)
        .filter(AnalysisRecord.prediction == "Negative")
        .count()
    )

    high_risk_count = (
        db.query(AnalysisRecord)
        .filter(AnalysisRecord.risk_level == "High")
        .count()
    )

    medium_risk_count = (
        db.query(AnalysisRecord)
        .filter(AnalysisRecord.risk_level == "Medium")
        .count()
    )

    low_risk_count = (
        db.query(AnalysisRecord)
        .filter(AnalysisRecord.risk_level == "Low")
        .count()
    )

    average_confidence = db.query(func.avg(AnalysisRecord.confidence)).scalar() or 0
    average_risk_score = db.query(func.avg(AnalysisRecord.risk_score)).scalar() or 0

    return {
        "total_analyses": total,
        "positive_count": positive_count,
        "neutral_count": neutral_count,
        "negative_count": negative_count,
        "average_confidence": round(float(average_confidence), 4),
        "average_risk_score": round(float(average_risk_score), 2),
        "high_risk_count": high_risk_count,
        "medium_risk_count": medium_risk_count,
        "low_risk_count": low_risk_count,
    }