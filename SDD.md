這是一份根據您的 PRD 內容，專為初學者與 AI 輔助開發優化的**精簡版系統設計文件 (SDD)**。

---

# 系統設計文件 (SDD)：動態零件下單與建議系統 (MVP)

## 1. 簡介

### 1.1 專案概述
本專案旨在開發一個採購決策支援系統，解決供應鏈中「前置時間 (20週) 長於需求穩定窗口 (13週)」的核心痛點。系統將自動整合庫存、預測與訂單數據，透過動態淨需求演算法生成採購建議，取代傳統低效且易出錯的 Excel 手動計算。

### 1.2 系統目標
*   **自動化淨需求計算**：自動執行 `需求 - 庫存 - 在途訂單` 的時序抵扣。
*   **動態 Action Messages**：主動提示新下單、提前、延後或取消建議。
*   **異常預警**：識別 Lead Time 內的需求變動（不可滿足之缺口）。
*   **數據可視化**：提供直觀的週度需求供應平衡表 (Supply-Demand View)。
*   **一鍵導出執行**：支援將採購建議導出為 Excel 以便回傳 ERP。

### 1.3 技術選型
*   **程式語言**：Python 3.9+
*   **Web UI 框架**：**Streamlit** (適合快速建構數據儀表板)
*   **資料處理**：Pandas (處理矩陣運算與時間序列數據)
*   **資料庫**：SQLite (單一檔案，無需安裝環境)
*   **資料庫 ORM**：SQLAlchemy (簡化資料表操作與查詢)

---

## 2. 系統架構與運作流程

### 2.1 整體架構
```
[使用者瀏覽器] <--> [Streamlit Web UI] <--> [Python 業務邏輯層 (Netting Engine)]
                                                |
                                        [SQLAlchemy ORM]
                                                |
                                        [SQLite 資料庫 (.db 檔案)]
```

### 2.2 運作流程詳解
1.  **資料導入**：系統定時或由用戶點擊「同步」，從模擬接口讀取 Forecast、Inventory、Open PO 寫入 SQLite。
2.  **引擎運算**：Netting Engine 讀取資料庫，按零件編號 (Part Number) 逐週計算剩餘庫存。
3.  **邏輯判定**：當剩餘庫存為負數，回推 Lead Time 生成 "New Order"；當需求消失則生成 "Cancel"。
4.  **界面呈現**：Streamlit 渲染 Action Message 列表與各零件的詳細週報表。
5.  **執行導出**：採購人員勾選建議，導出 Excel 進行 ERP 操作。

---

## 3. 核心模組設計

| 模組名稱 | 職責 | 核心功能 |
|----------|------|----------|
| `database.py` | 資料庫連接與模型定義 | 定義資料表結構、初始化 SQLite 連線。 |
| `sync_service.py` | 資料同步與模擬 | 模擬從 ERP 抓取數據並寫入資料庫，包含數據驗證。 |
| `engine.py` | 淨需求運算核心 | 執行時間軸抵扣演算，生成 Action Messages。 |
| `app.py` | 使用者介面 | Streamlit 主程式，負責頁面佈局、導航與互動。 |
| `exporter.py` | 報表導出 | 將計算結果轉化為 Excel 格式。 |

---

## 4. 資料庫設計

### 4.1 資料庫選型
選用 **SQLite**。原因：MVP 階段數據量約在萬級，SQLite 具備零配置、易遷移、單一檔案特性，且完全符合 ACID 事務要求。

### 4.2 資料表設計

#### 4.2.1 Parts (零件主檔)
| 欄位名稱 | 資料型態 | 說明 | 備註 |
|----------|----------|------|------|
| id | INTEGER | 唯一識別碼 | 主鍵 |
| part_number | STRING | 零件料號 | 唯一索引 |
| description | STRING | 零件描述 | |
| lead_time | INTEGER | 前置時間 (週) | 預設 20 |
| safety_stock| INTEGER | 安全庫存量 | |

#### 4.2.2 Forecasts (需求預測)
| 欄位名稱 | 資料型態 | 說明 | 備註 |
|----------|----------|------|------|
| id | INTEGER | 識別碼 | 主鍵 |
| part_number | STRING | 零件料號 | 外鍵 |
| year_week | STRING | 年週 (如 2023W45) | |
| quantity | FLOAT | 預測數量 | |

#### 4.2.3 Open_POs (在途訂單)
| 欄位名稱 | 資料型態 | 說明 | 備註 |
|----------|----------|------|------|
| id | INTEGER | PO 號碼 | 主鍵 |
| part_number | STRING | 零件料號 | 外鍵 |
| eta_week | STRING | 預計到貨年週 | |
| quantity | FLOAT | 訂單數量 | |

#### 4.2.4 Inventory (庫存現況)
| 欄位名稱 | 資料型態 | 說明 | 備註 |
|----------|----------|------|------|
| part_number | STRING | 零件料號 | 主鍵 |
| on_hand_qty | FLOAT | 現有可用庫存 | |
| last_updated| DATETIME | 最後同步時間 | |

---

## 5. 使用者介面與互動規劃

### 5.1 頁面結構
*   **側邊欄 (Sidebar)**：功能切換（儀表板、採購建議表、數據同步設定）。
*   **儀表板 (Dashboard)**：顯示異常統計（如：LT 內需求變動數、本週建議下單總額）。
*   **採購建議表 (Action Board)**：分頁顯示 "New Order", "Reschedule", "Cancel"。
*   **零件詳情 (Part Detail)**：點擊料號彈出 Modal 或下方顯示 26 週的供應需求平衡矩陣。

### 5.2 核心互動流程
1.  用戶進入系統，儀表板提示「最後同步時間：20 小時前」。
2.  用戶點擊「同步數據」，系統更新 SQLite 內容。
3.  用戶切換至「Action Board」，篩選「New Order」，檢視本週必須發出的 PO。
4.  用戶點擊特定零件，查看未來 20 週庫存如何由正轉負。
5.  用戶點擊「導出建議」，取得 Excel。

---

## 6. API 設計 / 功能函數

### 6.1 `calculate_netting(part_id)`
*   **輸入**：零件料號。
*   **邏輯**：
    1.  獲取當前 `on_hand_qty`。
    2.  按 `year_week` 排序，逐週執行：`新庫存 = 舊庫存 + 當週 PO - 當週 Forecast`。
    3.  若 `新庫存 < safety_stock`，標記缺口數量與週別。
*   **輸出**：包含每週剩餘庫存的 DataFrame 與缺口清單。

### 6.2 `generate_action_messages(netting_results)`
*   **輸入**：淨需求計算結果。
*   **邏輯**：
    *   若有缺口，且 `缺口週 - Lead Time = 當前週` -> 建議 **New Order**。
    *   若有缺口，且 `缺口週 - Lead Time < 當前週` -> 建議 **LT Alert** (緊急空運)。
    *   若有現存 PO 但該週已無需求 -> 建議 **Reschedule Out** 或 **Cancel**。

---

## 7. 錯誤處理策略

| 錯誤情境 | 處理策略 | UI 呈現 |
|----------|----------|----------|
| 數據同步失敗 (API/ERP 斷線) | 保留上次成功數據，記錄錯誤 Log。 | 頂部顯示紅色警告訊息。 |
| 零件缺少 Lead Time 資料 | 計算時跳過該零件，列入異常清單。 | 儀表板顯示「資料殘缺零件數」。 |
| 淨需求計算溢出 (無窮迴圈) | 設置計算上限週次 (如 52 週)。 | 自動終止並跳出提示。 |

---

## 8. 實作路徑 (Implementation Roadmap)

### 8.1 環境建置與依賴安裝
```bash
mkdir smart_procure_mvp
cd smart_procure_mvp
python -m venv venv
# Windows: .\venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
```

**requirements.txt**:
```text
streamlit==1.28.0
pandas==2.1.0
sqlalchemy==2.0.0
openpyxl==3.1.2
sqlite3
```

### 8.2 資料庫模組開發 (`database.py`)
*   實作 `Base` 模型。
*   實作 `get_db_session()` 函式。
*   定義 `Part`, `Forecast`, `OpenPO`, `Inventory` 類別。

### 8.3 核心業務邏輯開發 (`engine.py`)
*   實作 `NettingEngine` 類別。
*   撰寫 `run_netting_for_all()` 函式，將結果儲存於記憶體 DataFrame 中供 UI 調用。

### 8.4 使用者介面開發 (`app.py`)
*   使用 `st.sidebar` 建立導航。
*   使用 `st.dataframe` 顯示 Action Messages。
*   使用 `st.line_chart` 顯示庫存趨勢預測。

### 8.5 測試與驗證
*   **單元測試**：驗證 `20 - 5 - 10 = 5` 的庫存抵扣邏輯是否正確。
*   **邊界測試**：若 Lead Time 為 0 或 Forecast 為 0 的情況。
*   **整合測試**：從同步數據到產生 Action Message 的全流程。

### 8.6 部署與運行說明
```bash
# 啟動應用程式
streamlit run app.py
```
*   **存取位址**：`http://localhost:8501`
*   **預設帳密**：(MVP 階段不設權限，直接進入)

---

## 9. 關鍵程式碼片段預覽 (AI 輔助開發起點)

### 資料庫定義 (SQLAlchemy)
```python
class Part(Base):
    __tablename__ = 'parts'
    part_number = Column(String, primary_key=True)
    lead_time = Column(Integer, default=20)
    safety_stock = Column(Float, default=0)
```

### 核心計算邏輯 (Pandas)
```python
def calculate_projected_inventory(df_forecast, df_po, initial_stock):
    # 合併預測與 PO 到時間軸
    # 使用 cumsum() 計算累計需求與供應
    # 剩餘庫存 = initial_stock + cumulative_supply - cumulative_demand
    pass
```

這份 SDD 提供了明確的架構與導引，適合直接貼給 AI (如 ChatGPT 或 Claude) 並下令：「請根據這份 SDD 的 `database.py` 結構撰寫實作程式碼」來開始您的開發。