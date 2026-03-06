import streamlit as st
import pandas as pd
from database import SessionLocal, Part, init_db
from sync_service import sync_erp_data
from engine import NettingEngine
from exporter import export_to_excel

# 初始化資料庫架構 (確保資料表存在)
init_db()

st.set_page_config(page_title="Dynamic Part Ordering System", layout="wide")

def main():
    st.sidebar.title("Procurement Center")
    menu = st.sidebar.radio("Navigation", ["Dashboard", "Action Board", "Data Sync"])

    db = SessionLocal()
    engine = NettingEngine(db)

    if menu == "Dashboard":
        render_dashboard(engine)
    elif menu == "Action Board":
        render_action_board(engine)
    elif menu == "Data Sync":
        render_sync_page()

    db.close()

def render_dashboard(engine):
    st.title("Supply Chain Dashboard")
    actions_df = engine.generate_actions()
    
    if actions_df.empty:
        st.success("No urgent actions found. All stocks are healthy!")
    else:
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Actions", len(actions_df))
        col2.metric("New Orders", len(actions_df[actions_df['action_type'] == "New Order"]))
        col3.metric("LT Conflicts", len(actions_df[actions_df['action_type'] == "LT Conflict / Urgent"]))

        st.subheader("Action Priority Summary")
        st.dataframe(actions_df, use_container_width=True)

def render_action_board(engine):
    st.title("Purchase Action Board")
    actions_df = engine.generate_actions()

    if actions_df.empty:
        st.info("No actions to display.")
        return

    st.write("Review the suggested procurement actions below:")
    st.dataframe(actions_df, use_container_width=True)

    # 匯出按鈕
    excel_data = export_to_excel(actions_df)
    st.download_button(
        label="📥 Download Action Messages as Excel",
        data=excel_data,
        file_name='Action_Messages.xlsx',
        mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    st.divider()
    st.subheader("Detailed Part Analysis")
    part_list = [p[0] for p in engine.db.query(Part.part_number).all()]
    selected_part = st.selectbox("Select a Part Number to view Supply-Demand details", part_list)

    if selected_part:
        df, part = engine.get_part_netting(selected_part)
        st.write(f"**Part Number:** {part.part_number} | **Description:** {part.description}")
        st.write(f"**Lead Time:** {part.lead_time} weeks | **Safety Stock:** {part.safety_stock}")
        
        # 繪製庫存趨勢
        st.line_chart(df[['projected_inventory', 'safety_stock']])
        
        # 顯示詳細表格
        st.dataframe(df.style.highlight_min(subset=['projected_inventory'], color='pink'), use_container_width=True)

def render_sync_page():
    st.title("Data Synchronization Hub")
    st.write("Synchronize latest Forecast, Inventory, and PO data from ERP.")
    
    if st.button("Start Sync Now"):
        with st.spinner("Fetching data from ERP (Mock)..."):
            if sync_erp_data():
                st.success("Sync completed successfully!")
                st.balloons()
            else:
                st.error("Sync failed. Please check system logs.")

if __name__ == "__main__":
    main()
