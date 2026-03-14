from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import relationship

from .db import Base


class Index(Base):
    __tablename__ = "indices"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    code = Column(String, unique=True, index=True)
    is_active = Column(Boolean, default=True)

    tickers = relationship("Ticker", back_populates="index")


class Ticker(Base):
    __tablename__ = "tickers"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, unique=True, index=True)
    name = Column(String)
    index_id = Column(Integer, ForeignKey("indices.id"))
    is_active = Column(Boolean, default=True)
    rank_in_index = Column(Integer, index=True)

    index = relationship("Index", back_populates="tickers")
    snapshots = relationship("DailySnapshot", back_populates="ticker")


class DailySnapshot(Base):
    __tablename__ = "daily_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    ticker_id = Column(Integer, ForeignKey("tickers.id"))
    date = Column(Date, index=True)

    close_price = Column(Float)
    previous_close = Column(Float)
    high_52w = Column(Float)
    low_52w = Column(Float)
    price_6m_ago = Column(Float)
    pct_change_vs_prev_close = Column(Float)
    pct_change_vs_6m = Column(Float)

    ticker = relationship("Ticker", back_populates="snapshots")
    alerts = relationship("Alert", back_populates="snapshot")


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    snapshot_id = Column(Integer, ForeignKey("daily_snapshots.id"))
    type = Column(String)
    threshold = Column(Float)
    actual_value = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

    snapshot = relationship("DailySnapshot", back_populates="alerts")

