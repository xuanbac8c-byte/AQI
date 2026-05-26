# backend/data_processing.py
import geopandas as gpd
import pandas as pd
import sqlite3
import os
import sys
import re
from datetime import datetime

# Thiết lập đường dẫn hệ thống để nhận diện đúng thư mục cấu hình
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

import config
from backend.fetch_aqi import fetch_aqi
from backend.interpolation import calculate_missing_aqi

# Hàm xóa dấu Tiếng Việt thuần túy - KHÔNG CẦN CÀI UNIDECODE
def remove_vietnamese_sign(text):
    if not text or not isinstance(text, str):
        return ""
    
    # Từ điển chuyển đổi ký tự có dấu sang không dấu
    patterns = {
        '[àáảãạăằắẳẵặâầấẩẫậ]': 'a',
        '[èéẻẽẹêềếểễệ]': 'e',
        '[ìíỉĩị]': 'i',
        '[òóỏõọôồốổỗộơờớởỡợ]': 'o',
        '[ùúủũụưừứửữự]': 'u',
        '[ỳýỷỹỵ]': 'y',
        '[đ]': 'd',
        '[ÀÁẢÃẠĂẰẮẲẴẶÂẦẤẨẪẬ]': 'a',
        '[ÈÉẺẼẸÊỀẾỂễỆ]': 'e',
        '[ÌÍỈĨỊ]': 'i',
        '[ÒÓỎÕỌÔỒỐỔỖỘƠỜỚỞỠỢ]': 'o',
        '[ÙÚỦŨỤƯỪỨỬỮỰ]': 'u',
        '[ỲÝỶỸỴ]': 'y',
        '[Đ]': 'd',
        'Hoà': 'Hoa', 'hoà': 'hoa'
    }
    
    output = text
    for pattern, replace in patterns.items():
        output = re.sub(pattern, replace, output)
        
    # Chuyển về chữ thường, xóa khoảng trắng và ký tự gạch ngang
    return output.lower().replace(' ', '').replace('-', '').strip()

def process_data():
    print("🔄 --- BẮT ĐẦU TIẾN TRÌNH XỬ LÝ VÀ TÍCH HỢP DỮ LIỆU ---")
    
    shp_path = 'data/raw/gadm41_VNM_1.shp'
    if not os.path.exists(shp_path):
        print(f"❌ Lỗi: Không tìm thấy file Shapefile tại {shp_path}")
        return
        
    gdf = gpd.read_file(shp_path)
    
    print("📡 Đang gọi API lấy dữ liệu AQI thời gian thực...")
    aqi_df = fetch_aqi()
    if aqi_df.empty:
        print("❌ Lỗi: Dữ liệu lấy từ API trống rỗng!")
        return

    # Chuẩn hóa cột tên tỉnh từ dữ liệu API sang dạng không dấu, viết liền
    aqi_df['merge_key'] = aqi_df['Province'].apply(remove_vietnamese_sign)
    province_aqi = dict(zip(aqi_df['merge_key'], aqi_df['AQI']))
    print(f"DEBUG: Khóa Hòa Bình từ API là: {aqi_df[aqi_df['Province'].str.contains('Hòa Bình|Hoa Binh', na=False)]['merge_key'].values}")
    # Chuẩn hóa cột tên tỉnh NAME_1 từ file Shapefile nền (.shp)
    gdf = gdf.copy()
    gdf['merge_key'] = gdf['NAME_1'].apply(remove_vietnamese_sign)
    
    # Ánh xạ chỉ số AQI vào bản đồ qua khóa chung đã chuẩn hóa
    gdf['AQI'] = gdf['merge_key'].map(province_aqi)
    gdf['AQI'] = pd.to_numeric(gdf['AQI'], errors='coerce')
    
    # Xóa cột khóa tạm thời
    gdf = gdf.drop(columns=['merge_key'])
    
    # Cập nhật mốc thời gian hiển thị dữ liệu
    if 'Date' in aqi_df.columns and not aqi_df.empty:
        valid_dates = aqi_df['Date'].dropna()
        update_time = pd.to_datetime(valid_dates.iloc[0]).strftime('%Y-%m-%d %H:%M') if not valid_dates.empty else datetime.now().strftime('%Y-%m-%d %H:%M')
    else:
        update_time = datetime.now().strftime('%Y-%m-%d %H:%M')
    gdf['Date'] = update_time
    
    # TIẾN HÀNH NỘI SUY KHÔNG GIAN ĐỂ PHỦ KÍN 63 TỈNH THÀNH
    print("🧮 Bắt đầu nội suy không gian IDW cho các tỉnh chưa có dữ liệu...")
    try:
        final_gdf = calculate_missing_aqi(gdf)
    except Exception as e:
        print(f"⚠️ Lỗi khi chạy nội suy IDW: {e}. Hệ thống sẽ dùng dữ liệu gốc.")
        final_gdf = gdf
        final_gdf['AQI_source'] = 'Trạm đo'
    
    # Ép kiểu dữ liệu chắc chắn để Folium đọc được màu sắc
    final_gdf['AQI'] = pd.to_numeric(final_gdf['AQI'], errors='coerce')
    
    # Xuất file kết quả cuối cùng cho frontend
    os.makedirs(os.path.dirname(config.DATA_PATH), exist_ok=True)
    final_gdf.to_file(config.DATA_PATH, driver='GeoJSON')
    
    # Lưu lịch sử thô vào Database SQLite
    try:
        os.makedirs(os.path.dirname(config.DB_PATH), exist_ok=True)
        conn = sqlite3.connect(config.DB_PATH)
        db_df = aqi_df.copy()
        if 'merge_key' in db_df.columns:
            db_df = db_df.drop(columns=['merge_key'])
        db_df.to_sql('daily_aqi', conn, if_exists='append', index=False)
        conn.close()
    except Exception as e:
        print(f"⚠️ Không thể lưu lịch sử vào Database: {e}")
    
    # Đếm số lượng kiểm tra
    real_count = final_gdf[final_gdf['AQI_source'] == 'Trạm đo']['AQI'].notna().sum() if 'AQI_source' in final_gdf.columns else final_gdf['AQI'].notna().sum()
    interp_count = final_gdf[final_gdf['AQI_source'] == 'Nội suy (IDW)']['AQI'].notna().sum() if 'AQI_source' in final_gdf.columns else 0
    
    print(f"\n🎉 XỬ LÝ HOÀN TẤT VÀ ĐỒNG BỘ THÀNH CÔNG!")
    print(f"    👉 Tổng số tỉnh thành ranh giới: {len(final_gdf)}")
    print(f"    👉 Số tỉnh có trạm đo thực tế: {real_count}")
    print(f"    👉 Số tỉnh được phủ màu bằng nội suy: {interp_count}")
    print(f"    💾 Bản đồ GeoJSON lưu tại: {config.DATA_PATH}")

if __name__ == '__main__':
    process_data()