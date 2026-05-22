# Portfolio Case Study: Financial News Sentiment Analysis Platform

## Summary

This project is a full-stack financial NLP platform that analyses financial news sentiment using transformer-based language models. It combines FinBERT-based inference, a fine-tuning pipeline, a FastAPI backend, a React dashboard, SQLAlchemy database logging, and Docker-based deployment preparation.

The project was built to demonstrate practical AI/ML engineering beyond a notebook environment.

---

## Problem

Financial news influences investor sentiment, market behaviour, and business decision-making. However, large volumes of headlines and announcements can be difficult to interpret manually.

The goal of this project was to build a system that can classify financial news sentiment and provide structured outputs such as confidence, risk level, keyword signals, and stored historical analytics.

---

## Solution

The system uses a transformer-based financial sentiment model to classify news text as:

- Positive
- Neutral
- Negative

The backend provides REST API endpoints for single and batch sentiment analysis. Each analysis can be saved to a database, allowing the dashboard to display historical trends and analytics.

The frontend presents the output as a financial intelligence dashboard with:

- sentiment result
- confidence distribution
- risk score
- keyword signal tags
- batch sentiment summary
- database history
- stored risk trend
- sentiment distribution

---

## Technical Architecture

```text
React Dashboard
      ↓
FastAPI Backend
      ↓
FinBERT / Fine-Tuned Transformer Model
      ↓
SQLAlchemy ORM
      ↓
SQLite locally / PostgreSQL in Docker