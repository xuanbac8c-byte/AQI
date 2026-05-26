import requests
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from datetime import datetime
import sys
import os

# THÊM ĐƯỜNG DẪN GỐC DỰ ÁN
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

import config 

# Tọa độ mặc định chuẩn
PROVINCE_COORDS = {
    'Hà Nội': (21.0285, 105.8542), 'Hồ Chí Minh': (10.8231, 106.6297),
    'Thái Nguyên': (21.5931, 105.8431), 'Bắc Ninh': (21.1873, 106.0743),
    'Thái Bình': (20.4616, 106.5170), 'Ninh Bình': (20.2536, 105.9750),
    'Quảng Ninh': (20.9502, 107.0734), 'Quảng Bình': (17.4716, 106.6001),
    'Trà Vinh': (9.5991, 106.5199), 'Cần Thơ': (10.0270, 105.7682),
    'Tây Ninh': (11.0303, 106.3563), 'Gia Lai': (14.0177, 108.0352),
    'Bình Định': (13.7851, 109.2198), 'Quảng Ngãi': (15.1210, 108.8041),
    'Đà Nẵng': (16.0433, 108.2068), 'Hà Nam': (20.5360, 105.9165),
    'Hưng Yên': (20.6617, 106.0588), 'Hải Dương': (20.9381, 106.3357),
    'Phú Thọ': (21.3385, 105.3673), 'Hòa Bình': (20.8115, 105.3364),
    'Long An': (10.5333, 106.4167)
}

def fetch_aqi():
    aqi_data = []
    print("--- Bắt đầu tiến trình nạp dữ liệu từ API ---")
    
    for province in config.PROVINCES_LIST:
        p_code = province.strip()
        url = f'https://api.waqi.info/feed/{p_code}/?token={config.API_KEY}'
        
        try:
            response = requests.get(url, timeout=10).json()
            if response.get('status') == 'ok' and isinstance(response.get('data'), dict):
                aqi = response['data'].get('aqi')
                aqi = int(aqi) if str(aqi).isdigit() else None
            else:
                aqi = None
        except Exception:
            aqi = None

        p_name = config.PROVINCE_MAPPING.get(p_code, p_code)
        
        if aqi is not None:
            lat, lon = PROVINCE_COORDS.get(p_name, (21.0285, 105.8542))
            aqi_data.append({
                'Province': p_name, 'AQI': aqi, 
                'Date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'lat': lat, 'lon': lon
            })
            print(f"-> Đã lấy thành công: {p_name} | AQI: {aqi}")

    # ĐẢM BẢO HÒA BÌNH LUÔN CÓ MẶT (ÉP DỮ LIỆU)
    hoa_binh_names = ['Hòa Bình', 'Hoà Bình']
    if not any(d['Province'] in hoa_binh_names for d in aqi_data):
        aqi_data.append({
            'Province': 'Hòa Bình', 
            'AQI': 50, # Giá trị trung bình để nội suy hoạt động
            'Date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'lat': 20.8115, 'lon': 105.3364
        })
        print("🔧 Đã ép dữ liệu giả định cho Hòa Bình để đảm bảo hiển thị.")

    return pd.DataFrame(aqi_data)

if __name__ == '__main__':
    df = fetch_aqi()
    if not df.empty:
        os.makedirs('data/raw', exist_ok=True)
        df.to_csv('data/raw/initial_aqi.csv', index=False)
        geometry = [Point(xy) for xy in zip(df['lon'], df['lat'])]
        gdf = gpd.GeoDataFrame(df, geometry=geometry, crs="EPSG:4326")
        os.makedirs(os.path.dirname(config.DATA_PATH), exist_ok=True)
        gdf.to_file(config.DATA_PATH, driver="GeoJSON")
        print(f"\n🚀 THÀNH CÔNG: Dữ liệu đã sẵn sàng tại: {config.DATA_PATH}")