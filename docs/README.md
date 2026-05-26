# AirWatch – Giám sát chất lượng không khí Việt Nam (Real-time GIS)

Ứng dụng webgis giám sát chỉ số chất lượng không khí (AQI) thời gian thực tại các tỉnh thành Việt Nam, kết hợp thuật toán nội suy không gian (IDW) hiển thị trực quan dữ liệu lên bản đồ.

---

## 💻 Yêu cầu hệ thống trước khi cài đặt
* **Hệ điều hành:** Windows 10 / 11.
* **Ngôn ngữ:** Python phiên bản **3.10** hoặc **3.11** (Lưu ý tích chọn *“Add Python to PATH”* khi cài đặt).
* **Công cụ Terminal:** PowerShell hoặc Command Prompt (Khuyến khích chạy bằng quyền Administrator).

---

## 🚀 Các bước cài đặt và khởi chạy dự án trên máy mới

### Bước 1: Mở thư mục dự án và khởi tạo môi trường ảo
Mở PowerShell tại thư mục gốc của dự án (`D:\Do an\AQI`) và chạy lệnh tạo môi trường ảo độc lập `env`:
```powershell
python -m venv env

### Bước 2: Kích hoạt môi trường ảo (Virtual Environment)
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\env\Scripts\Activate.ps1

### Bước 3: Cài đặt toàn bộ các thư viện phụ thuộc
```powershell
pip install streamlit streamlit-folium geopandas pandas folium plotly requests python-decouple unidecode pyogrio shapely pyproj

### Bước 4: Chạy tiến trình thu thập và xử lý nội suy dữ liệu (Backend)
```powershell
python -m backend.data_processing

### Bước 5: Khởi chạy giao diện ứng dụng Webgis (Frontend)