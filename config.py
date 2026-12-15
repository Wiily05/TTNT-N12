
import os
import osmnx as ox

# Thư mục chứa dữ liệu bản đồ
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE_DIR, "data")

# Đường dẫn file dữ liệu giao thông Hà Nội
GRAPH_FILE = os.path.join(
    DATA_DIR,
    "hanoi_graph.graphml"
)

# Khoảng cách tối đa từ địa chỉ đến nút giao thông gần nhất
MAX_ROAD_DISTANCE = 1500

# Tạo thư mục data nếu chưa tồn tại
os.makedirs(DATA_DIR, exist_ok=True)

# Cấu hình OSMnx
ox.settings.use_cache = True
ox.settings.log_console = False
ox.settings.requests_timeout = 180
