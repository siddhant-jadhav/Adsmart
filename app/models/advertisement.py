"""
Advertisement ORM Model

Represents advertisements with targeting information and budget.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from app.database import Base


class Advertisement(Base):
    """
    Advertisement table storing ad content, targeting, and budget data.

    Targeting is done via `target_interest` which is matched against
    user interests by the recommendation engine.
    """

    __tablename__ = "advertisements"

    id: int = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title: str = Column(String(200), nullable=False, index=True)
    description: str = Column(Text, nullable=True)
    category: str = Column(String(50), nullable=False, index=True)
    target_interest: str = Column(Text, nullable=False)  # Comma-separated target interests
    budget: float = Column(Float, nullable=False, default=0.0)
    cost_per_click: float = Column(Float, nullable=False, default=0.10)
    image_url: str = Column(String(500), nullable=True)
    landing_url: str = Column(String(500), nullable=True)
    is_active: bool = Column(Integer, nullable=False, default=1)
    created_at: datetime = Column(DateTime, default=datetime.utcnow)
    updated_at: datetime = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<Advertisement(id={self.id}, title='{self.title}', category='{self.category}')>"

    @property
    def target_interests_list(self) -> list[str]:
        """Returns target interests as a list of strings."""
        if not self.target_interest:
            return []
        return [i.strip().lower() for i in self.target_interest.split(",") if i.strip()]
