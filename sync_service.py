import random
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database import SessionLocal, Part, Forecast, OpenPO, Inventory, init_db

def get_current_year_week():
    """取得當前年週"""
    now = datetime.now()
    year = now.year
    week = now.isocalendar()[1]
    return f"{year}W{week:02d}"

def get_next_year_weeks(n=26):
    """取得未來 n 週的年週清單"""
    weeks = []
    now = datetime.now()
    for i in range(n):
        target_date = now + timedelta(weeks=i)
        year = target_date.year
        week = target_date.isocalendar()[1]
        weeks.append(f"{year}W{week:02d}")
    return weeks

def sync_erp_data():
    """模擬從 ERP 同步數據"""
    init_db()  # 確保資料表已建立
    db = SessionLocal()
    try:
        # 1. 清除舊數據
        db.query(Forecast).delete()
        db.query(OpenPO).delete()
        db.query(Inventory).delete()
        db.query(Part).delete()
        db.commit()

        # 2. 建立模擬零件
        sample_parts = [
            {"part_number": "CPU-1001", "description": "High Performance CPU", "lt": 20, "ss": 50},
            {"part_number": "GPU-2002", "description": "Graphics Card V2", "lt": 15, "ss": 30},
            {"part_number": "RAM-3003", "description": "DDR5 16GB RAM", "lt": 10, "ss": 100},
            {"part_number": "SSD-4004", "description": "1TB NVMe SSD", "lt": 12, "ss": 40},
        ]

        weeks = get_next_year_weeks(26) # 預測未來 26 週

        for p_data in sample_parts:
            # 建立零件
            part = Part(
                part_number=p_data["part_number"],
                description=p_data["description"],
                lead_time=p_data["lt"],
                safety_stock=p_data["ss"]
            )
            db.add(part)

            # 建立庫存
            inventory = Inventory(
                part_number=p_data["part_number"],
                on_hand_qty=random.randint(100, 500)
            )
            db.add(inventory)

            # 建立 Forecast (週需求 50-150)
            for w in weeks:
                forecast = Forecast(
                    part_number=p_data["part_number"],
                    year_week=w,
                    quantity=float(random.randint(50, 150))
                )
                db.add(forecast)

            # 建立 Open POs (隨機在未來前 10 週到貨)
            for i in range(2):
                eta_week = weeks[random.randint(0, 10)]
                open_po = OpenPO(
                    part_number=p_data["part_number"],
                    eta_week=eta_week,
                    quantity=float(random.randint(200, 500))
                )
                db.add(open_po)

        db.commit()
        return True
    except Exception as e:
        db.rollback()
        print(f"Sync failed: {e}")
        return False
    finally:
        db.close()

if __name__ == "__main__":
    if sync_erp_data():
        print("Data synchronized successfully!")
    else:
        print("Data synchronization failed.")
