"""Role model (PostgreSQL)."""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON, Table, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    short_code = Column(String(50), unique=True, nullable=True, index=True)
    description = Column(String(500), nullable=True)
    permissions = Column(JSON, default=list)  # [{"code": "user_create", "name": "Create User"}]
    is_active = Column(Boolean, default=True)
    redirect_after_login = Column(String(255), default="/admin/dashboard")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)
