"""
Campaign ORM Model

Represents advertising campaigns linking advertisers to ads with budgets and schedules.
"""

from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Float, DateTime, Date, ForeignKey
from app.database import Base


class Campaign(Base):
    """
    Campaign table linking advertisers to their ad campaigns.

    Each campaign has a budget, date range, and status.
    """

    __tablename__ = "campaigns"

    id: int = Column(Integer, primary_key=True, index=True, autoincrement=True)
    advertiser_name: str = Column(String(100), nullable=False, index=True)
    campaign_name: str = Column(String(200), nullable=False)
    budget: float = Column(Float, nullable=False, default=0.0)
    spent: float = Column(Float, nullable=False, default=0.0)
    ad_id: int = Column(Integer, ForeignKey("advertisements.id"), nullable=True)
    start_date: date = Column(Date, nullable=True)
    end_date: date = Column(Date, nullable=True)
    is_active: bool = Column(Integer, nullable=False, default=1)
    created_at: datetime = Column(DateTime, default=datetime.utcnow)
    updated_at: datetime = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<Campaign(id={self.id}, name='{self.campaign_name}', budget={self.budget})>"

    @property
    def remaining_budget(self) -> float:
        """Calculate remaining budget for this campaign."""
        return max(0.0, self.budget - self.spent)
