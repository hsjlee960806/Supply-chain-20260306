import pandas as pd
import io

def export_to_excel(df):
    """將 DataFrame 轉換為 Excel 二進制流供下載"""
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='ActionMessages')
        # 取得 xlsxwriter 物件以進行樣式設定
        workbook  = writer.book
        worksheet = writer.sheets['ActionMessages']
        
        # 設定欄寬
        header_format = workbook.add_format({'bold': True, 'bg_color': '#D7E4BC', 'border': 1})
        for col_num, value in enumerate(df.columns.values):
            worksheet.write(0, col_num, value, header_format)
            worksheet.set_column(col_num, col_num, 20)
            
    return output.getvalue()
