from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.history_service import create_analysis_record, record_to_dict
from app.services.sentiment_service import (
    analyse_batch_sentiment,
    analyse_financial_sentiment,
    get_model_metadata,
)

router = APIRouter(
    prefix="/api",
    tags=["Financial NLP"],
)


class SentimentRequest(BaseModel):
    text: str = Field(
        ...,
        min_length=3,
        examples=["Apple shares rise after stronger than expected quarterly earnings."],
    )
    save_to_history: bool = True


class BatchSentimentRequest(BaseModel):
    texts: list[str] = Field(
        ...,
        examples=[
            [
                "Tesla stock falls after weaker delivery numbers.",
                "Microsoft reports strong cloud revenue growth.",
                "Banking stocks remain flat as investors await the next interest rate decision.",
            ]
        ],
    )
    save_to_history: bool = True


@router.get("/model-info")
def model_info():
    try:
        return get_model_metadata()

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.post("/analyse")
def analyse_sentiment(
    request: SentimentRequest,
    db: Session = Depends(get_db),
):
    try:
        analysis = analyse_financial_sentiment(request.text)

        if request.save_to_history:
            record = create_analysis_record(db=db, analysis=analysis)
            analysis["record"] = record_to_dict(record)

        return analysis

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.post("/analyse-batch")
def analyse_batch(
    request: BatchSentimentRequest,
    db: Session = Depends(get_db),
):
    try:
        batch_analysis = analyse_batch_sentiment(request.texts)

        if request.save_to_history:
            saved_records = []

            for item in batch_analysis["results"]:
                record = create_analysis_record(db=db, analysis=item)
                saved_records.append(record_to_dict(record))

            batch_analysis["saved_records"] = saved_records

        return batch_analysis

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))