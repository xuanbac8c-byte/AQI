import folium
import geopandas as gpd
import config
import pandas as pd

def get_color(aqi):
    if pd.isna(aqi): return "#999999"
    if aqi <= 50: return "#00e400"
    if aqi <= 100: return "#ffff00"
    if aqi <= 150: return "#ff7e00"
    if aqi <= 200: return "#ff0000"
    return "#99004c"

def create_map(selected_province=None):
    gdf = gpd.read_file(config.DATA_PATH)
    
    # Ép hệ tọa độ chuẩn để tính toán không bị sai lệch
    if gdf.crs != "EPSG:4326":
        gdf = gdf.to_crs(epsg=4326)
    
    # Khởi tạo bản đồ mặc định bao quát Việt Nam
    m = folium.Map(location=[16.0, 107.0], zoom_start=6, tiles='CartoDB positron')
    
    selected_bounds = None

    for _, row in gdf.iterrows():
        aqi = row['AQI']
        province = row.get('NAME_1') or row.get('Province')
        
        is_selected = (province == selected_province)
        
        if is_selected:
            selected_bounds = row['geometry'].bounds # (minx, miny, maxx, maxy)

        style = {
            'fillColor': get_color(aqi),
            'color': 'black' if is_selected else '#444',
            'weight': 3 if is_selected else 1,
            'fillOpacity': 0.8 if is_selected else 0.6
        }

        folium.GeoJson(
            row['geometry'],
            style_function=lambda x, s=style: s,
            tooltip=f"{province}: AQI {aqi}"
        ).add_to(m)

        # Label tên tỉnh
        centroid = row['geometry'].centroid
        folium.Marker(
            [centroid.y, centroid.x],
            icon=folium.DivIcon(html=f'<div style="font-size:9px; font-weight:bold;">{province}</div>')
        ).add_to(m)

    # NẾU CÓ TỈNH ĐƯỢC CHỌN -> ÉP BOUNDS CHÍNH XÁC
    if selected_province and selected_bounds:
        m.fit_bounds([[selected_bounds[1], selected_bounds[0]], [selected_bounds[3], selected_bounds[2]]])

    return m