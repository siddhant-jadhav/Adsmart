"""
User ORM Model

Represents platform users with demographics, interests, and authentication data.
Supports role-based access control (admin, advertiser, user).
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text
from app.database import Base


class User(Base):
    """
    User table storing profile, demographics, and auth information.

    Roles:
        - admin: Full platform access
        - advertiser: Can create/manage ads and campaigns
        - user: Can browse and receive ad recommendations
    """

    __tablename__ = "users"

    id: int = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name: str = Column(String(100), nullable=False, index=True)
    email: str = Column(String(150), unique=True, nullable=False, index=True)
    hashed_password: str = Column(String(255), nullable=False)
    age: int = Column(Integer, nullable=True)
    gender: str = Column(String(20), nullable=True)
    location: str = Column(String(100), nullable=True)
    interests: str = Column(Text, nullable=True)  # Comma-separated: "tech,sports,music"
    role: str = Column(String(20), nullable=False, default="user")  # admin | advertiser | user
    is_active: bool = Column(Integer, nullable=False, default=1)  # SQLite-friendly boolean
    created_at: datetime = Column(DateTime, default=datetime.utcnow)
    updated_at: datetime = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<User(id={self.id}, name='{self.name}', role='{self.role}')>"

    @property
    def interests_list(self) -> list[str]:
        """Returns interests as a list of strings."""
        if not self.interests:
            return []
        return [i.strip().lower() for i in self.interests.split(",") if i.strip()]
