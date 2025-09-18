
from __future__ import annotations
from pydantic import BaseModel, Field, AwareDatetime, field_validator
from typing import List, Optional
import hashlib

class Tweet(BaseModel):
    id: str
    username: str
    display_name: Optional[str] = None
    timestamp: AwareDatetime
    content: str
    mentions: List[str] = Field(default_factory=list)
    hashtags: List[str] = Field(default_factory=list)
    like_count: int = 0
    retweet_count: int = 0
    reply_count: int = 0
    quote_count: int = 0
    lang: Optional[str] = None
    source: str = "snscrape"  # or 'nitter'/'playwright'

    @field_validator("id")
    @classmethod
    def nonempty(cls, v):
        assert str(v), "id must be non-empty"
        return str(v)

    def dedup_key(self) -> str:
        # robust dedup using tweet id + normalized content
        raw = f"{self.id}|{self.username}|{self.content.strip()}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

class FeatureRow(BaseModel):
    id: str
    timestamp: AwareDatetime
    features: dict  # keep compact; values must be JSON-serializable

class SignalRow(BaseModel):
    id: str
    timestamp: AwareDatetime
    signal: float
    confidence: float
