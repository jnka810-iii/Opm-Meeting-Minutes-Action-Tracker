import json
from datetime import datetime
from typing import Any, Dict, List, Optional
from datetime import timezone
from app.extensions import db

TH_MONTHS = ["ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."]
# Human-in-the-loop: AI output stays a draft until a person accepts or discards it
STATUS_TH = {"DRAFT_AI": ("ร่าง AI ยังไม่ตรวจ", "badge-lavender"), "ACCEPTED": ("ยอมรับแล้ว", "badge-success"), "REJECTED": ("ทิ้งร่าง", "badge-outline")}
SENTIMENT_TH = {"Positive": "เชิงบวก", "Neutral": "เป็นกลาง", "Negative": "เชิงลบ", "Tense": "ตึงเครียด", "Productive": "สร้างสรรค์"}


def thai_date(dt):
    """UTC datetime from the DB -> server local time, Thai format, Buddhist year: 9 ธ.ค. 2569 14:31 น."""
    dt = dt.replace(tzinfo=timezone.utc).astimezone()
    return f"{dt.day} {TH_MONTHS[dt.month - 1]} {dt.year + 543} {dt:%H:%M} น."


def sentiment_th(value):
    return SENTIMENT_TH.get(value or "Neutral", value)


class Meeting(db.Model):
    """
    Meeting model to store meeting minutes, action items, and decisions.
    """

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)

    # Content
    summary = db.Column(db.Text, nullable=True)  # JSON
    action_items = db.Column(db.Text, nullable=True)  # JSON
    decisions = db.Column(db.Text, nullable=True)  # JSON

    # Analysis
    sentiment = db.Column(db.String(50), nullable=True)
    keywords = db.Column(db.Text, nullable=True)  # JSON

    original_transcript = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="DRAFT_AI")

    def __init__(
        self,
        title,
        summary,
        action_items,
        decisions,
        original_transcript,
        sentiment="Neutral",
        keywords=None,
    ):
        self.title = title
        self.summary = json.dumps(summary) if isinstance(summary, list) else summary
        self.action_items = (
            json.dumps(action_items) if isinstance(action_items, list) else action_items
        )
        self.decisions = (
            json.dumps(decisions) if isinstance(decisions, list) else decisions
        )
        self.original_transcript = original_transcript
        self.sentiment = sentiment
        self.keywords = json.dumps(keywords if keywords else [])

    def get_summary(self):
        try:
            return json.loads(self.summary) if self.summary else []
        except:
            return []

    def get_action_items(self):
        try:
            return json.loads(self.action_items) if self.action_items else []
        except:
            return []

    def get_decisions(self):
        try:
            return json.loads(self.decisions) if self.decisions else []
        except:
            return []

    def get_keywords(self):
        try:
            return json.loads(self.keywords) if self.keywords else []
        except:
            return []
