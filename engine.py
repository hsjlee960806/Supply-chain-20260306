import pandas as pd
from sqlalchemy.orm import Session
from database import SessionLocal, Part, Forecast, OpenPO, Inventory
from sync_service import get_next_year_weeks, get_current_year_week

class NettingEngine:
    def __init__(self, db: Session):
        self.db = db

    def get_part_netting(self, part_number: str):
        """針對單一零件執行淨需求計算"""
        part = self.db.query(Part).filter(Part.part_number == part_number).first()
        inventory = self.db.query(Inventory).filter(Inventory.part_number == part_number).first()
        forecasts = self.db.query(Forecast).filter(Forecast.part_number == part_number).all()
        open_pos = self.db.query(OpenPO).filter(OpenPO.part_number == part_number).all()

        if not part or not inventory:
            return None

        # 1. 準備時間軸 (未來 26 週)
        weeks = get_next_year_weeks(26)
        df = pd.DataFrame(index=weeks)
        df.index.name = 'year_week'

        # 2. 準備需求數據 (Forecast)
        f_data = {f.year_week: f.quantity for f in forecasts}
        df['forecast'] = df.index.map(lambda x: f_data.get(x, 0.0))

        # 3. 準備供應數據 (Open PO)
        p_data = {}
        for po in open_pos:
            p_data[po.eta_week] = p_data.get(po.eta_week, 0.0) + po.quantity
        df['open_po'] = df.index.map(lambda x: p_data.get(x, 0.0))

        # 4. 計算預計庫存 (Projected Inventory)
        # 淨變動 = 供應 - 需求
        df['net_change'] = df['open_po'] - df['forecast']
        
        # 逐週計算累計庫存
        projected_inv = []
        current_inv = inventory.on_hand_qty
        for change in df['net_change']:
            current_inv += change
            projected_inv.append(current_inv)
        
        df['projected_inventory'] = projected_inv
        df['safety_stock'] = part.safety_stock

        return df, part

    def generate_actions(self):
        """掃描所有零件並生成 Action Messages"""
        parts = self.db.query(Part).all()
        all_actions = []
        current_week = get_current_year_week()
        weeks_list = get_next_year_weeks(26)

        for part in parts:
            df, _ = self.get_part_netting(part.part_number)
            lt = part.lead_time
            
            # 找出所有低於安全庫存的週別 (Gap)
            gaps = df[df['projected_inventory'] < df['safety_stock']]
            
            for week, row in gaps.iterrows():
                # 判定建議日期 (需在 LT 週前下單)
                week_idx = weeks_list.index(week)
                order_trigger_week_idx = week_idx - lt
                
                if order_trigger_week_idx <= 0:
                    # 缺口發生在 LT 內 -> 緊急
                    action = {
                        "part_number": part.part_number,
                        "action_type": "LT Conflict / Urgent",
                        "week": week,
                        "quantity": abs(row['projected_inventory'] - part.safety_stock),
                        "message": f"Gap in LT ({lt}w). Needs urgent air shipment."
                    }
                elif order_trigger_week_idx == 1:
                    # 缺口剛好在下週觸發 LT 回推 -> 本週需下單
                    action = {
                        "part_number": part.part_number,
                        "action_type": "New Order",
                        "week": week,
                        "quantity": abs(row['projected_inventory'] - part.safety_stock),
                        "message": f"Place order now to meet delivery in {week}."
                    }
                else:
                    # 缺口在未來
                    continue
                
                all_actions.append(action)
                # 簡單邏輯：一個零件只報第一個最緊急的 Action (MVP 簡化)
                break
        
        return pd.DataFrame(all_actions)

def run_engine():
    db = SessionLocal()
    engine = NettingEngine(db)
    actions_df = engine.generate_actions()
    db.close()
    return actions_df
