from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, BigInteger, Numeric, JSON
from sqlalchemy.sql import func
from ..core.database import Base


class PageView(Base):
    __tablename__ = "analytics_page_views"

    id = Column(BigInteger, primary_key=True)
    flipbook_id = Column(Integer, ForeignKey("flipbooks.id"), nullable=False)
    magazine_id = Column(Integer, ForeignKey("magazines.id"), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    page_index = Column(Integer, nullable=False)
    session_id = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    ip_hash = Column(String, nullable=True)
    viewed_at = Column(DateTime(timezone=True), server_default=func.now())
    dwell_ms = Column(Integer, nullable=True)


class ClickEvent(Base):
    __tablename__ = "analytics_clicks"

    id = Column(BigInteger, primary_key=True)
    flipbook_id = Column(Integer, ForeignKey("flipbooks.id"), nullable=False)
    magazine_id = Column(Integer, ForeignKey("magazines.id"), nullable=True)
    page_index = Column(Integer, nullable=False)
    target_type = Column(String, nullable=True)
    target_id = Column(String, nullable=True)
    session_id = Column(String, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    clicked_at = Column(DateTime(timezone=True), server_default=func.now())


class MediaEvent(Base):
    __tablename__ = "analytics_media_events"

    id = Column(BigInteger, primary_key=True)
    flipbook_id = Column(Integer, ForeignKey("flipbooks.id"), nullable=False)
    magazine_id = Column(Integer, ForeignKey("magazines.id"), nullable=True)
    page_index = Column(Integer, nullable=False)
    media_id = Column(String, nullable=False)
    event_type = Column(String, nullable=False)
    session_id = Column(String, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    occurred_at = Column(DateTime(timezone=True), server_default=func.now())
    extra = Column(JSON, nullable=True)


class PerformanceMetric(Base):
    __tablename__ = "analytics_performance"

    id = Column(BigInteger, primary_key=True)
    flipbook_id = Column(Integer, ForeignKey("flipbooks.id"), nullable=False)
    magazine_id = Column(Integer, ForeignKey("magazines.id"), nullable=True)
    session_id = Column(String, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    metric_name = Column(String, nullable=False)
    metric_value = Column(Numeric, nullable=False)
    recorded_at = Column(DateTime(timezone=True), server_default=func.now())
