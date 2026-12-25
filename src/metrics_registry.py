"""Structured registry for the 12 official business questions."""

from __future__ import annotations

import json
import pandas as pd

from src.config import AWAITING_DATA_LABEL, REPORTS_DIR

BUSINESS_QUESTIONS: list[dict[str, str | int]] = [
    {
        "id": 1,
        "question": "How many delivered orders are there after cleaning (all 16 weeks)?",
        "verified_answer": AWAITING_DATA_LABEL,
        "sql_query": "-- Pending verified cleaning pipeline",
        "interpretation": AWAITING_DATA_LABEL,
    },
    {
        "id": 2,
        "question": "What is the net GMV (GMV minus refunds) by city since launch? Rank the cities.",
        "verified_answer": AWAITING_DATA_LABEL,
        "sql_query": "-- Pending verified cleaning pipeline",
        "interpretation": AWAITING_DATA_LABEL,
    },
    {
        "id": 3,
        "question": "What share of orders since launch are night orders (%)?",
        "verified_answer": AWAITING_DATA_LABEL,
        "sql_query": "-- Pending verified cleaning pipeline",
        "interpretation": AWAITING_DATA_LABEL,
    },
    {
        "id": 4,
        "question": "What is the average order value (GMV) of night orders and of day orders since launch?",
        "verified_answer": AWAITING_DATA_LABEL,
        "sql_query": "-- Pending verified cleaning pipeline",
        "interpretation": AWAITING_DATA_LABEL,
    },
    {
        "id": 5,
        "question": "What is the on-time % (delivered within the promised minutes) for night and for day orders since launch?",
        "verified_answer": AWAITING_DATA_LABEL,
        "sql_query": "-- Pending verified cleaning pipeline",
        "interpretation": AWAITING_DATA_LABEL,
    },
    {
        "id": 6,
        "question": "What is the contribution margin per order for night and for day orders since launch?",
        "verified_answer": AWAITING_DATA_LABEL,
        "sql_query": "-- Pending verified cleaning pipeline",
        "interpretation": AWAITING_DATA_LABEL,
    },
    {
        "id": 7,
        "question": "Which city has the most negative contribution margin per night order?",
        "verified_answer": AWAITING_DATA_LABEL,
        "sql_query": "-- Pending verified cleaning pipeline",
        "interpretation": AWAITING_DATA_LABEL,
    },
    {
        "id": 8,
        "question": "What is the night repeat rate: of customers with at least one night order since launch, what % placed 2 or more?",
        "verified_answer": AWAITING_DATA_LABEL,
        "sql_query": "-- Pending verified cleaning pipeline",
        "interpretation": AWAITING_DATA_LABEL,
    },
    {
        "id": 9,
        "question": "What is the refund rate (refunded GMV as % of GMV) for night and for day orders since launch?",
        "verified_answer": AWAITING_DATA_LABEL,
        "sql_query": "-- Pending verified cleaning pipeline",
        "interpretation": AWAITING_DATA_LABEL,
    },
    {
        "id": 10,
        "question": "How many duplicate order rows did you remove?",
        "verified_answer": AWAITING_DATA_LABEL,
        "sql_query": "-- Pending verified cleaning pipeline",
        "interpretation": AWAITING_DATA_LABEL,
    },
    {
        "id": 11,
        "question": "How many raw rows have timestamps stamped in UTC?",
        "verified_answer": AWAITING_DATA_LABEL,
        "sql_query": "-- Pending verified cleaning pipeline",
        "interpretation": AWAITING_DATA_LABEL,
    },
    {
        "id": 12,
        "question": "Experiment: how many night orders per assigned user did free-delivery vs control place since launch, and what is the % lift?",
        "verified_answer": AWAITING_DATA_LABEL,
        "sql_query": "-- Pending verified cleaning pipeline",
        "interpretation": AWAITING_DATA_LABEL,
    },
]


def get_questions_dataframe() -> pd.DataFrame:
    """Return the 12-question answer table from verified JSON if present, else placeholders."""
    json_path = REPORTS_DIR / "questions_answers.json"
    if json_path.exists():
        data = json.loads(json_path.read_text(encoding="utf-8"))
        return pd.DataFrame(data)
    return pd.DataFrame(BUSINESS_QUESTIONS)
