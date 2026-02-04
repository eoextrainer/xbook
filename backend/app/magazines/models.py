from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..core.database import Base


class Magazine(Base):
    __tablename__ = "magazines"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    workspace_id = Column(Integer, ForeignKey("workspaces.id"), nullable=True)
    template_id = Column(String, nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String, default="draft")
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    pages = relationship("MagazinePage", back_populates="magazine", cascade="all, delete-orphan")


class MagazinePage(Base):
    __tablename__ = "magazine_pages"

    id = Column(Integer, primary_key=True)
    magazine_id = Column(Integer, ForeignKey("magazines.id", ondelete="CASCADE"), nullable=False)
    template_id = Column(String, nullable=False)
    page_index = Column(Integer, nullable=False)
    field_values = Column(JSON, nullable=False, default=list)

    magazine = relationship("Magazine", back_populates="pages")
