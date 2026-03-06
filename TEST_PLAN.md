# 測試計畫文件 (TEST_PLAN.md)

本文件旨在指導用戶如何驗證「動態零件下單與建議系統 (MVP)」的核心功能。

## 1. 測試環境準備
1. 確保已安裝依賴：`pip install -r requirements.txt`
2. 執行固定資料載入腳本（見下文）：`python load_fixed_test_data.py`
3. 啟動系統：`streamlit run app.py`

---

## 2. 核心功能測試情境 (Test Scenarios)

### 情境 A：正常下單建議 (New Order)
*   **測試目標**：驗證系統是否能在 Lead Time 前正確提示下單。
*   **零件編號**：`TEST-ORDER-001` (LT: 4週, SS: 10)
*   **操作步驟**：
    1. 進入 **Action Board**。
    2. 查看 `TEST-ORDER-001` 的建議。
*   **預期結果**：系統應在第 5 週顯示缺口，並提示「本週需下單 (New Order)」，因為下單後剛好 4 週後到貨。

### 情境 B：前置時間衝突預警 (LT Conflict)
*   **測試目標**：驗證當需求變動發生在 Lead Time 內時，系統是否發出緊急警示。
*   **零件編號**：`TEST-URGENT-002` (LT: 10週, SS: 20)
*   **操作步驟**：
    1. 進入 **Dashboard**。
    2. 檢查 "LT Conflicts" 統計數量是否增加。
*   **預期結果**：系統應顯示「LT Conflict / Urgent」，提示需求發生在 10 週內，無法透過常規採購滿足。

### 情境 C：數據同步功能
*   **測試目標**：驗證 UI 是否能觸發後端數據更新。
*   **操作步驟**：
    1. 進入 **Data Sync** 頁面。
    2. 點擊 **Start Sync Now** 按鈕。
*   **預期結果**：顯示「Sync completed successfully!」與彩色氣球特效。

### 情境 D：報表導出 (Excel Export)
*   **測試目標**：驗證產出的 Excel 報表格式與內容。
*   **操作步驟**：
    1. 進入 **Action Board**。
    2. 點擊 **📥 Download Action Messages as Excel**。
    3. 開啟下載的 `Action_Messages.xlsx`。
*   **預期結果**：Excel 檔案應包含所有建議內容，且標題欄位有底色填充，欄寬已自動調整。

---

## 3. 淨需求運算邏輯驗證 (Netting Engine)
*   **測試零件**：`TEST-CALC-003` (初始庫存: 100, 週需求: 30)
*   **計算邏輯核對**：
    *   第 1 週：100 - 30 = 70
    *   第 2 週：70 - 30 = 40
    *   第 3 週：40 - 30 = 10 (觸及安全庫存)
    *   第 4 週：10 - 30 = -20 (產生缺口)
*   **預期 UI 呈現**：在 **Detailed Part Analysis** 選擇此零件，趨勢圖應呈現穩定下降。
