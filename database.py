from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime

# 定義 SQLite 資料庫檔案位址
SQLALCHEMY_DATABASE_URL = "sqlite:///./procurement_system.db"

# 建立資料庫引擎
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# 建立 SessionLocal 類別，用於後續資料庫操作
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 宣告基底類別
Base = declarative_base()

class Part(Base):
    """零件主檔"""
    __tablename__ = "parts"

    part_number = Column(String, primary_key=True, index=True)
    description = Column(String)
    lead_time = Column(Integer, default=20)  # 前置時間 (週)
    safety_stock = Column(Float, default=0.0)

class Forecast(Base):
    """需求預測"""
    __tablename__ = "forecasts"

    id = Column(Integer, primary_key=True, index=True)
    part_number = Column(String, ForeignKey("parts.part_number"))
    year_week = Column(String, index=True)  # 格式如: 2023W45
    quantity = Column(Float)

class OpenPO(Base):
    """在途訂單"""
    __tablename__ = "open_pos"

    id = Column(Integer, primary_key=True, index=True)
    part_number = Column(String, ForeignKey("parts.part_number"))
    eta_week = Column(String, index=True)  # 預計到貨年週
    quantity = Column(Float)

class Inventory(Base):
    """庫存現況"""
    __tablename__ = "inventory"

    part_number = Column(String, ForeignKey("parts.part_number"), primary_key=True)
    on_hand_qty = Column(Float)
    last_updated = Column(DateTime, default=datetime.datetime.utcnow)

def init_db():
    """初始化資料庫與建立資料表"""
    Base.metadata.create_all(bind=engine)

def get_db():
    """取得資料庫 Session 的產生器"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
