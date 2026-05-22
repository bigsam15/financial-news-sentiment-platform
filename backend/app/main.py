from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.models.analysis_record import AnalysisRecord
from app.routes.history_routes import router as history_router
from app.routes.sentiment_routes import router as sentiment_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Financial News Sentiment Analysis API",
    description="Transformer-based sentiment analysis API for financial news using FinBERT, FastAPI, SQLAlchemy, and persistent analysis logging.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(sentiment_router)
app.include_router(history_router)


@app.get("/")
def home():
    return {
        "message": "Financial News Sentiment Analysis API is running",
        "status": "success",
        "version": "2.0.0",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "database": "connected",
    }