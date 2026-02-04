from sqlalchemy import Column, Integer, String, ForeignKey, JSON, DateTime, Text
from sqlalchemy.sql import func
from ..core.database import Base


class Flipbook(Base):
    __tablename__ = "flipbooks"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    magazine_id = Column(Integer, ForeignKey("magazines.id"), nullable=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    pdf_path = Column(String, nullable=False)
    manifest = Column(JSON, nullable=False)
    status = Column(String, default="ready")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
