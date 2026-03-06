from database import SessionLocal, Part, Forecast, OpenPO, Inventory, init_db
from sync_service import get_next_year_weeks
import datetime

def load_fixed_data():
    """載入固定測試資料以利驗證功能"""
    init_db()
    db = SessionLocal()
    try:
        # 清除舊數據
        db.query(Forecast).delete()
        db.query(OpenPO).delete()
        db.query(Inventory).delete()
        db.query(Part).delete()
        db.commit()

        weeks = get_next_year_weeks(26)

        # 情境 1: 正常下單 (TEST-ORDER-001)
        # LT: 4, SS: 10, OH: 50, 週需求: 15
        # 計算: 50 - (15*4) = -10 (第 4 週即出現缺口，回推 LT 4 週後正是本週需下單)
        p1 = Part(part_number="TEST-ORDER-001", description="Part for New Order Test", lead_time=4, safety_stock=10)
        db.add(p1)
        db.add(Inventory(part_number="TEST-ORDER-001", on_hand_qty=50.0))
        for w in weeks:
            db.add(Forecast(part_number="TEST-ORDER-001", year_week=w, quantity=15.0))

        # 情境 2: 緊急預警 (TEST-URGENT-002)
        # LT: 10, SS: 20, OH: 10, 週需求: 50
        # 庫存不足且缺口發生在 LT (10週) 內
        p2 = Part(part_number="TEST-URGENT-002", description="Part for LT Conflict Test", lead_time=10, safety_stock=20)
        db.add(p2)
        db.add(Inventory(part_number="TEST-URGENT-002", on_hand_qty=10.0))
        for w in weeks:
            db.add(Forecast(part_number="TEST-URGENT-002", year_week=w, quantity=50.0))

        # 情境 3: 淨需求精確度 (TEST-CALC-003)
        # 單純觀察庫存如何隨週次遞減
        p3 = Part(part_number="TEST-CALC-003", description="Calculation Integrity Test", lead_time=20, safety_stock=0)
        db.add(p3)
        db.add(Inventory(part_number="TEST-CALC-003", on_hand_qty=100.0))
        for w in weeks:
            db.add(Forecast(part_number="TEST-CALC-003", year_week=w, quantity=30.0))

        db.commit()
        print("Fixed test data loaded successfully.")
        return True
    except Exception as e:
        db.rollback()
        print(f"Error loading data: {e}")
        return False
    finally:
        db.close()

if __name__ == "__main__":
    load_fixed_data()
