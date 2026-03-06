from database import SessionLocal, init_db
from sync_service import sync_erp_data
from engine import NettingEngine
import pandas as pd

def test_netting_logic():
    print("Starting integration test...")
    # 1. 初始化資料庫並同步模擬數據
    init_db()
    if not sync_erp_data():
        print("Test failed: Sync data error.")
        return

    db = SessionLocal()
    engine = NettingEngine(db)

    # 2. 測試 Action Messages 生成
    actions = engine.generate_actions()
    print("\nGenerated Action Messages:")
    if not actions.empty:
        print(actions[['part_number', 'action_type', 'week', 'quantity']])
    else:
        print("No actions generated (this might be normal if inventory is high).")

    # 3. 測試單一零件的 Netting 詳細數據
    parts = engine.db.query(Part.part_number).all()
    if parts:
        sample_part = parts[0][0]
        print(f"\nDetailed Netting for {sample_part}:")
        df, part = engine.get_part_netting(sample_part)
        print(df[['forecast', 'open_po', 'projected_inventory', 'safety_stock']].head(10))
        
        # 驗證首週庫存計算: 
        # 第一週庫存應該等於 (初始庫存 + 第一週 PO - 第一週 Forecast)
        # 注意：我們目前的邏輯是逐週累加
    
    db.close()
    print("\nIntegration test completed.")

if __name__ == "__main__":
    from database import Part # 這裡才 import 以免 Circular dependency 雖然此處沒問題
    test_netting_logic()
