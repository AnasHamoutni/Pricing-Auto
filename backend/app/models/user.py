"""User model for basic authentication."""

from sqlalchemy import Column, String, Boolean, Enum as SQLEnum
import enum
from ..database import Base
from .base import BaseModel


class UserRole(str, enum.Enum):
    """User role enum."""

    ADMIN = "admin"
    ACTUAIRE = "actuaire"
    VIEWER = "viewer"


class User(Base, BaseModel):
    """User table."""

    __tablename__ = "users"

    username = Column(String, unique=True, nullable=False, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    role = Column(SQLEnum(UserRole), default=UserRole.VIEWER)
    is_active = Column(Boolean, default=True)
