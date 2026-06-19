"""
Impression ORM Model

Tracks every time an ad is shown (impressed) to a user.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, DateTime, ForeignKey
from app.database import Base


class Impression(Base):
    """
    Impression table recording each time an advertisement is displayed to a user.

    Used for analytics, CTR calculation, and ad popularity scoring.
    """

    __tablename__ = "impressions"

    id: int = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id: int = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    ad_id: int = Column(Integer, ForeignKey("advertisements.id"), nullable=False, index=True)
    timestamp: datetime = Column(DateTime, default=datetime.utcnow, index=True)

    def __repr__(self) -> str:
        return f"<Impression(id={self.id}, user={self.user_id}, ad={self.ad_id})>"
