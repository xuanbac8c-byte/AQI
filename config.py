# config.py
import os
import sys

# Định vị thư mục gốc của dự án (AQI)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

# HÀM TỰ ĐỌC FILE .ENV KHÔNG PHỤ THUỘC THƯ VIỆN ĐỂ LẤY API KEY
def load_env_key():
    env_path = os.path.join(BASE_DIR, '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip().startswith('API_KEY='):
                    # Lấy chuỗi đằng sau dấu = và loại bỏ khoảng trắng, dấu nháy nếu có
                    return line.strip().split('=', 1)[1].strip().strip('"').strip("'")
    return None

API_KEY = load_env_key()

# Nếu vẫn không tìm thấy key, thông báo lỗi rõ ràng vị trí file cần kiểm tra
if not API_KEY:
    raise ValueError(f"Không tìm thấy API_KEY! Vui lòng kiểm tra lại file .env tại đường dẫn: {os.path.join(BASE_DIR, '.env')}")

# DANH SÁCH MÃ ĐỊA PHƯƠNG TRÊN API (Đã xóa khoảng trắng thừa ở '@13672')
PROVINCES_LIST = [
    'hanoi', '@-541225', 'thai-nguyen', 'bac-ninh', '@14641', 
    '@13672', '@5499', '@13028', '@13662', '@13687', 
    '@13659', '@13417', '@-476626', '@-476317', '@13658', 
    '@-476188', 'hung-yen', '@-476170', 'viet-tri', '@-476272','hoa-binh'
]

# BẢNG ÁNH XẠ TÊN MÃ THÀNH TÊN TIẾNG VIỆT CHUẨN ĐỂ ĐỒNG BỘ HIỂN THỊ VÀ TRẠM ĐO
PROVINCE_MAPPING = {
    'hanoi': 'Hà Nội', '@-541225': 'Hồ Chí Minh', 'thai-nguyen': 'Thái Nguyên',
    'bac-ninh': 'Bắc Ninh', '@14641': 'Thái Bình', '@13672': 'Ninh Bình',
    '@5499': 'Quảng Ninh', '@13028': 'Quảng Bình', '@13662' : 'Trà Vinh',
    '@13687' : 'Cần Thơ', '@13659' : 'Tây Ninh', '@13417' : 'Gia Lai',
    '@-476626' : 'Bình Định', '@-476317' : 'Quảng Ngãi', '@13658' : 'Đà Nẵng',
    '@-476188' : 'Hà Nam', 'hung-yen' : 'Hưng Yên', '@-476170' : 'Hải Dương',
    'viet-tri' : 'Phú Thọ', '@-476272' : 'Long An','hoa-binh' : 'Hòa Bình',
}

# ====================================================================
# ĐƯỜNG DẪN LƯU TRỮ VÀ ĐỒNG BỘ DỮ LIỆU ĐẦU RA 
# ====================================================================
DOWNLOAD_DIR = r"E:\DoAn\download"

# Đảm bảo thư mục tồn tại, nếu chưa có hệ thống sẽ tự động tạo ra cho bạn
if not os.path.exists(DOWNLOAD_DIR):
    os.makedirs(DOWNLOAD_DIR)

# Ép cả backend và frontend đồng bộ đọc/ghi chung tại thư mục cố định này
DATA_PATH = os.path.join(DOWNLOAD_DIR, 'vn_pollution.geojson')
DB_PATH = os.path.join(DOWNLOAD_DIR, 'aqi_history.db')