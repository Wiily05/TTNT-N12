
# Chay chuong trinh:
# python.exe -m streamlit run main.py

import time

import streamlit as st
import networkx as nx

from streamlit_folium import st_folium

from map_data import get_coordinates, load_graph
from route_service import find_route, create_map


# ==========================================
# 1. CAU HINH GIAO DIEN
# ==========================================

st.set_page_config(
    page_title="Hệ thống tìm đường A*",
    page_icon="🗺️",
    layout="wide"
)

st.title("🗺️ HỆ THỐNG TÌM ĐƯỜNG")

st.subheader(
    "Tìm đường bằng thuật toán A* trên địa bàn Hà Nội"
)

st.write(
    "Nhập địa chỉ điểm bắt đầu và điểm kết thúc "
    "để tìm tuyến đường ngắn nhất."
)


# ==========================================
# 2. KHOI TAO SESSION STATE
# ==========================================

default_values = {
    "route": None,
    "distance": None,
    "start_address": None,
    "end_address": None,
    "start_coords": None,
    "end_coords": None,
    "start_found": None,
    "end_found": None,
    "error": None
}

for key, value in default_values.items():

    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# 3. GIAO DIEN NHAP DIA CHI
# ==========================================

st.sidebar.header("📍 NHẬP ĐỊA ĐIỂM")

start_address = st.sidebar.text_input(
    "Địa chỉ điểm bắt đầu",
    placeholder="Ví dụ: Đại học Bách Khoa Hà Nội"
)

end_address = st.sidebar.text_input(
    "Địa chỉ điểm kết thúc",
    placeholder="Ví dụ: Hồ Hoàn Kiếm, Hà Nội"
)

search_button = st.sidebar.button(
    "TÌM ĐƯỜNG",
    type="primary",
    use_container_width=True
)

st.sidebar.divider()

st.sidebar.caption("Thuật toán: A*")

st.sidebar.caption("Dữ liệu bản đồ: OpenStreetMap")


# ==========================================
# 4. TAI DU LIEU BAN DO
# ==========================================

try:

    with st.spinner(
        "Đang tải dữ liệu đường giao thông Hà Nội..."
    ):

        G = load_graph()

    st.sidebar.success(
        "Đã tải dữ liệu bản đồ."
    )

except Exception as e:

    st.error(
        "Không thể tải dữ liệu đường giao thông Hà Nội."
    )

    st.code(str(e))

    st.warning(
        "Hãy kiểm tra Internet. Nếu đây là lần chạy đầu tiên, "
        "máy chủ tải dữ liệu bản đồ có thể đang bận hoặc giới hạn truy cập."
    )

    st.stop()


# ==========================================
# 5. XU LY TIM KIEM
# ==========================================

if search_button:

    # Xoa ket qua cu
    st.session_state.route = None
    st.session_state.distance = None
    st.session_state.error = None

    if not start_address.strip() or not end_address.strip():

        st.session_state.error = (
            "Vui lòng nhập đầy đủ địa chỉ điểm bắt đầu "
            "và điểm kết thúc."
        )

    else:

        try:

            # Tim toa do
            with st.spinner(
                "Đang tìm tọa độ hai địa điểm..."
            ):

                start_result = get_coordinates(
                    start_address.strip()
                )

                # Cach nhau mot khoang thoi gian truoc yeu cau tiep theo
                time.sleep(1.2)

                end_result = get_coordinates(
                    end_address.strip()
                )

            if start_result is None:

                raise ValueError(
                    "Không tìm thấy địa chỉ điểm bắt đầu. "
                    "Hãy nhập cụ thể hơn, bao gồm tên đường, "
                    "phường/xã hoặc quận/huyện."
                )

            if end_result is None:

                raise ValueError(
                    "Không tìm thấy địa chỉ điểm kết thúc. "
                    "Hãy nhập cụ thể hơn, bao gồm tên đường, "
                    "phường/xã hoặc quận/huyện."
                )

            # Chuyen sang toa do
            start = (
                start_result["lat"],
                start_result["lon"]
            )

            end = (
                end_result["lat"],
                end_result["lon"]
            )

            # Tim duong bang A*
            with st.spinner(
                "Đang tìm tuyến đường bằng thuật toán A*..."
            ):

                path, distance = find_route(
                    G,
                    start,
                    end
                )

            # Luu ket qua
            st.session_state.route = path

            st.session_state.distance = distance

            st.session_state.start_address = start_address.strip()

            st.session_state.end_address = end_address.strip()

            st.session_state.start_coords = start

            st.session_state.end_coords = end

            st.session_state.start_found = start_result["name"]

            st.session_state.end_found = end_result["name"]

        except nx.NetworkXNoPath:

            st.session_state.error = (
                "Không tìm thấy tuyến đường kết nối giữa hai địa điểm."
            )

        except Exception as e:

            st.session_state.error = str(e)


# ==========================================
# 6. HIEN THI LOI
# ==========================================

if st.session_state.error:

    st.error(
        st.session_state.error
    )


# ==========================================
# 7. HIEN THI KET QUA
# ==========================================

if st.session_state.route is not None:

    path = st.session_state.route

    distance = st.session_state.distance

    start = st.session_state.start_coords

    end = st.session_state.end_coords

    st.success(
        "Tìm đường thành công!"
    )

    # Thong tin tuyen duong
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "KHOẢNG CÁCH",
        f"{distance / 1000:.2f} km"
    )

    col2.metric(
        "SỐ NÚT GIAO THÔNG",
        len(path)
    )

    col3.metric(
        "THUẬT TOÁN",
        "A*"
    )

    st.subheader("THÔNG TIN ĐỊA ĐIỂM")

    st.write(
        "**Điểm bắt đầu:** "
        + st.session_state.start_address
    )

    st.caption(
        "Địa chỉ nhận diện: "
        + st.session_state.start_found
    )

    st.write(
        "**Điểm kết thúc:** "
        + st.session_state.end_address
    )

    st.caption(
        "Địa chỉ nhận diện: "
        + st.session_state.end_found
    )

    # Tao ban do
    route_map = create_map(
        G,
        path,
        start,
        end,
        distance
    )

    st.subheader("BẢN ĐỒ TUYẾN ĐƯỜNG")

    st_folium(
        route_map,
        width=1000,
        height=600,
        key="route_map"
    )

    st.info(
        "Thuật toán A* sử dụng chiều dài các đoạn đường "
        "làm trọng số để tìm tuyến đường ngắn nhất."
    )

else:

    if st.session_state.error is None:

        st.info(
            "Nhập địa chỉ điểm bắt đầu và điểm kết thúc "
            "ở thanh bên trái, sau đó nhấn TÌM ĐƯỜNG."
        )

        st.caption(
            "Phạm vi dữ liệu: khu vực hành chính Hà Nội "
            "theo dữ liệu OpenStreetMap."
        )
