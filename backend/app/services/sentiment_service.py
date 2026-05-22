from functools import lru_cache
from pathlib import Path
import re
from statistics import mean

from transformers import pipeline


BASE_DIR = Path(__file__).resolve().parents[2]
LOCAL_MODEL_PATH = BASE_DIR / "saved_models" / "finbert-finetuned"
FALLBACK_MODEL_NAME = "ProsusAI/finbert"

POSITIVE_TERMS = [
    "rise", "rises", "rose", "gain", "gains", "growth", "strong",
    "beat", "beats", "profit", "surge", "record", "upgrade",
    "outperform", "higher", "increase", "recovery"
]

NEGATIVE_TERMS = [
    "fall", "falls", "fell", "loss", "losses", "decline", "weak",
    "miss", "misses", "drop", "plunge", "downgrade", "lawsuit",
    "risk", "warning", "cuts", "lower", "debt", "inflation"
]

MARKET_TERMS = [
    "shares", "stock", "stocks", "earnings", "revenue", "profit",
    "market", "investors", "forecast", "guidance", "interest rate",
    "inflation", "bond", "dividend", "merger", "acquisition"
]


def get_model_source():
    if LOCAL_MODEL_PATH.exists():
        return str(LOCAL_MODEL_PATH)

    return FALLBACK_MODEL_NAME


@lru_cache(maxsize=1)
def load_sentiment_pipeline():
    model_source = get_model_source()

    return pipeline(
        task="text-classification",
        model=model_source,
        tokenizer=model_source,
        top_k=None,
    )


def clean_text(text: str) -> str:
    text = text.strip()
    text = re.sub(r"\s+", " ", text)
    return text


def extract_keyword_signals(text: str) -> dict:
    lowered_text = text.lower()

    positive_hits = [term for term in POSITIVE_TERMS if term in lowered_text]
    negative_hits = [term for term in NEGATIVE_TERMS if term in lowered_text]
    market_hits = [term for term in MARKET_TERMS if term in lowered_text]

    return {
        "positive_terms": positive_hits,
        "negative_terms": negative_hits,
        "market_terms": market_hits,
        "positive_term_count": len(positive_hits),
        "negative_term_count": len(negative_hits),
        "market_term_count": len(market_hits),
    }


def calculate_risk_score(scores: dict, keyword_signals: dict) -> dict:
    negative_score = scores.get("negative", 0)
    neutral_score = scores.get("neutral", 0)
    negative_term_count = keyword_signals["negative_term_count"]

    risk_score = (
        negative_score * 70
        + neutral_score * 15
        + min(negative_term_count * 5, 15)
    )

    risk_score = round(min(risk_score, 100), 2)

    if risk_score >= 70:
        risk_level = "High"
    elif risk_score >= 40:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return {
        "risk_score": risk_score,
        "risk_level": risk_level,
    }


def generate_interpretation(prediction: str, confidence: float, risk_level: str) -> str:
    if prediction == "Positive":
        return (
            f"The text is mainly positive with {confidence * 100:.1f}% confidence. "
            f"The financial risk signal is {risk_level.lower()}, suggesting the news may be favourable or supportive for market sentiment."
        )

    if prediction == "Negative":
        return (
            f"The text is mainly negative with {confidence * 100:.1f}% confidence. "
            f"The financial risk signal is {risk_level.lower()}, suggesting the news may contain downside pressure, uncertainty, or investor concern."
        )

    return (
        f"The text is mainly neutral with {confidence * 100:.1f}% confidence. "
        f"The financial risk signal is {risk_level.lower()}, suggesting the news may be factual, mixed, or not strongly directional."
    )


def analyse_financial_sentiment(text: str) -> dict:
    if not text or not text.strip():
        raise ValueError("Text cannot be empty.")

    cleaned_text = clean_text(text)

    sentiment_pipeline = load_sentiment_pipeline()
    results = sentiment_pipeline(cleaned_text)[0]

    scores = {
        item["label"].lower(): round(float(item["score"]), 4)
        for item in results
    }

    predicted_label = max(scores, key=scores.get)
    prediction = predicted_label.capitalize()
    confidence = scores[predicted_label]

    keyword_signals = extract_keyword_signals(cleaned_text)
    risk = calculate_risk_score(scores, keyword_signals)
    interpretation = generate_interpretation(
        prediction=prediction,
        confidence=confidence,
        risk_level=risk["risk_level"],
    )

    return {
        "text": cleaned_text,
        "prediction": prediction,
        "confidence": confidence,
        "scores": {
            "positive": scores.get("positive", 0.0),
            "neutral": scores.get("neutral", 0.0),
            "negative": scores.get("negative", 0.0),
        },
        "risk": risk,
        "keyword_signals": keyword_signals,
        "interpretation": interpretation,
        "model": get_model_source(),
    }


def analyse_batch_sentiment(texts: list[str]) -> dict:
    if not texts:
        raise ValueError("Texts list cannot be empty.")

    cleaned_texts = [text for text in texts if text and text.strip()]

    if not cleaned_texts:
        raise ValueError("Texts list must contain at least one valid text item.")

    results = [analyse_financial_sentiment(text) for text in cleaned_texts]

    positive_count = sum(1 for item in results if item["prediction"] == "Positive")
    neutral_count = sum(1 for item in results if item["prediction"] == "Neutral")
    negative_count = sum(1 for item in results if item["prediction"] == "Negative")

    average_risk_score = round(mean(item["risk"]["risk_score"] for item in results), 2)

    return {
        "total_items": len(results),
        "summary": {
            "positive_count": positive_count,
            "neutral_count": neutral_count,
            "negative_count": negative_count,
            "average_risk_score": average_risk_score,
        },
        "results": results,
    }


def get_model_metadata() -> dict:
    return {
        "active_model": get_model_source(),
        "fallback_model": FALLBACK_MODEL_NAME,
        "local_finetuned_model_available": LOCAL_MODEL_PATH.exists(),
        "task": "Financial sentiment classification",
        "labels": ["Positive", "Neutral", "Negative"],
        "features": [
            "Transformer sentiment inference",
            "Confidence scoring",
            "Financial keyword signal extraction",
            "Risk score calculation",
            "Single and batch analysis",
        ],
    }