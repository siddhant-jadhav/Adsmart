"""
Click ORM Model

Tracks every time a user clicks on an advertisement.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, DateTime, ForeignKey
from app.database import Base


class Click(Base):
    """
    Click table recording each time a user clicks an advertisement.

    Used for CTR calculation, billing, and fraud detection.
    """

    __tablename__ = "clicks"

    id: int = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id: int = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    ad_id: int = Column(Integer, ForeignKey("advertisements.id"), nullable=False, index=True)
    timestamp: datetime = Column(DateTime, default=datetime.utcnow, index=True)

    def __repr__(self) -> str:
        return f"<Click(id={self.id}, user={self.user_id}, ad={self.ad_id})>"
