# Financial News Sentiment Analysis Using Transformer-Based NLP Models

A full-stack financial NLP platform that analyses financial news sentiment using transformer-based models, FastAPI, React, SQLAlchemy, Docker, and persistent database logging.

The system allows users to analyse financial headlines, earnings updates, market summaries, and company announcements. It returns sentiment classification, confidence scores, financial risk signals, keyword indicators, and stores each analysis for historical monitoring.

---

## Project Overview

This project demonstrates an end-to-end AI/ML product for financial sentiment intelligence.

It includes:

- FinBERT-based financial sentiment inference
- Fine-tuning pipeline for transformer-based financial sentiment classification
- FastAPI backend
- React dashboard
- batch sentiment analysis
- confidence visualisation
- financial keyword signal extraction
- risk scoring
- persistent analysis history using SQLAlchemy
- local SQLite support
- Docker Compose PostgreSQL setup
- deployment-ready API structure

The model predicts:

- Positive
- Neutral
- Negative

---

## Technologies Used

### Machine Learning / NLP

- Python
- PyTorch
- Hugging Face Transformers
- FinBERT
- BERT-style sequence classification
- Hugging Face Datasets
- Evaluate
- Scikit-learn metrics
- Tokenisation
- Fine-tuning pipeline

### Backend

- FastAPI
- SQLAlchemy
- SQLite for local development
- PostgreSQL for Docker deployment
- Uvicorn
- Pydantic

### Frontend

- React
- Vite
- JavaScript
- Axios
- Recharts
- CSS

### DevOps / Deployment

- Docker
- Docker Compose
- PostgreSQL container
- Deployment-ready backend/frontend structure

---

## Key Features

- Analyse individual financial headlines or articles
- Batch analyse multiple financial news items
- Classify text as positive, neutral, or negative
- Display model confidence scores
- Show sentiment probability distribution
- Extract positive, negative, and market-related keyword signals
- Calculate financial risk score
- Save analysis results to a database
- View historical sentiment records
- Delete individual records
- Clear stored history
- View stored sentiment distribution
- View stored risk trend
- Fine-tune FinBERT on financial sentiment data
- Run locally or through Docker Compose

---

## Project Structure

```text
financial-news-sentiment-platform/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   │
│   │   ├── models/
│   │   │   └── analysis_record.py
│   │   │
│   │   ├── routes/
│   │   │   ├── sentiment_routes.py
│   │   │   └── history_routes.py
│   │   │
│   │   └── services/
│   │       ├── sentiment_service.py
│   │       └── history_service.py
│   │
│   ├── training/
│   │   └── fine_tune_finbert.py
│   │
│   ├── saved_models/
│   │   └── finbert-finetuned/
│   │
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── index.css
│   │
│   ├── package.json
│   └── Dockerfile
│
├── docker-compose.yml
├── README.md
├── portfolio-case-study.md
└── .gitignore