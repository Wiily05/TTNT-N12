
# Chay chuong trinh:
# python.exe -m streamlit run main.py
import time

import streamlit as st
import networkx as nx

from streamlit_folium import st_folium

from map_data import get_coordinates, load_graph
from route_service import find_route          # <- A* giu nguyen
from ui import (
    get_css,
    parse_coords,
    build_map,
    get_street_names,
    result_card_html,
    steps_html,
)


# ==========================================
# 1. CAU HINH GIAO DIEN
# ==========================================

st.set_page_config(
    page_title="Hệ thống tìm đường A*",
    page_icon="🗺️",
    layout="wide"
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
    "steps": [],
    "error": None,
    "start_input": "",
    "end_input": "",
}

for key, value in default_values.items():

    if key not in st.session_state:
        st.session_state[key] = value

st.markdown(
    get_css(),
    unsafe_allow_html=True
)


def swap_inputs():

    a = st.session_state.start_input
    b = st.session_state.end_input

    st.session_state.start_input = b
    st.session_state.end_input = a


def resolve(address):
    """Trả về (kết quả, có_gọi_geocoder). Cho phép nhập 'lat, lon'."""

    coords = parse_coords(address)

    if coords:
        return {
            "lat": coords[0],
            "lon": coords[1],
            "name": f"Tọa độ {coords[0]:.5f}, {coords[1]:.5f}"
        }, False

    return get_coordinates(address), True


# ==========================================
# 4. THANH BEN TRAI: NHAP DIA CHI
# ==========================================

with st.sidebar:

    with st.container(key="panel"):

        st.markdown(
            '<div class="panel-title">📍 NHẬP ĐỊA ĐIỂM</div>',
            unsafe_allow_html=True
        )

        start_address = st.text_input(
            "Địa chỉ điểm bắt đầu",
            key="start_input",
            placeholder="Ví dụ: Đại học Bách Khoa Hà Nội"
        )

        end_address = st.text_input(
            "Địa chỉ điểm kết thúc",
            key="end_input",
            placeholder="Ví dụ: Hồ Hoàn Kiếm, Hà Nội"
        )

        st.button("⇅ Đổi chỗ", on_click=swap_inputs)

        search_button = st.button(
            "Tìm đường",
            type="primary",
            use_container_width=True
        )

        # Noi dung ket qua se hien o day, ngay duoi nut Tim duong
        result_area = st.container()

        st.caption("Thuật toán: A*")
        st.caption("Dữ liệu bản đồ: OpenStreetMap")


# ==========================================
# 5. TAI DU LIEU BAN DO
# ==========================================

try:

    with st.spinner(
        "Đang tải dữ liệu đường giao thông Hà Nội..."
    ):

        G = load_graph()

    st.sidebar.success("Đã tải dữ liệu bản đồ.")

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
# 6. XU LY TIM KIEM (logic giu nguyen)
# ==========================================

if search_button:

    st.session_state.route = None
    st.session_state.distance = None
    st.session_state.steps = []
    st.session_state.error = None

    if not start_address.strip() or not end_address.strip():

        st.session_state.error = (
            "Vui lòng nhập đầy đủ địa chỉ điểm bắt đầu "
            "và điểm kết thúc."
        )

    else:

        try:

            with st.spinner(
                "Đang tìm tọa độ hai địa điểm..."
            ):

                start_result, used_geo = resolve(start_address.strip())

                # Cach nhau mot khoang thoi gian truoc yeu cau tiep theo
                if used_geo:
                    time.sleep(1.2)

                end_result, _ = resolve(end_address.strip())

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

            start = (start_result["lat"], start_result["lon"])
            end = (end_result["lat"], end_result["lon"])

            with st.spinner(
                "Đang tìm tuyến đường bằng thuật toán A*..."
            ):

                path, distance = find_route(G, start, end)

            st.session_state.route = path
            st.session_state.distance = distance
            st.session_state.start_address = start_address.strip()
            st.session_state.end_address = end_address.strip()
            st.session_state.start_coords = start
            st.session_state.end_coords = end
            st.session_state.start_found = start_result["name"]
            st.session_state.end_found = end_result["name"]
            st.session_state.steps = get_street_names(G, path)

        except nx.NetworkXNoPath:

            st.session_state.error = (
                "Không tìm thấy tuyến đường kết nối giữa hai địa điểm."
            )

        except Exception as e:

            st.session_state.error = str(e)


# ==========================================
# 7. TIEU DE + LOI
# ==========================================

st.title("🗺️ HỆ THỐNG TÌM ĐƯỜNG")

st.caption(
    "Tìm đường bằng thuật toán A* trên địa bàn Hà Nội. "
    "Nhập địa chỉ ở thanh bên trái rồi nhấn Tìm đường."
)

if st.session_state.error:

    st.error(st.session_state.error)


# ==========================================
# 8. BAN DO (LUON HIEN THI) + TUYEN DUONG (SAU KHI TIM)
# ==========================================

route_found = st.session_state.route is not None

if route_found:

    path = st.session_state.route
    distance = st.session_state.distance

    route_map = build_map(
        G,
        path,
        st.session_state.start_coords,
        st.session_state.end_coords
    )

    # Ket qua hien trong khung nhap, duoi nut Tim duong
    with result_area:

        st.markdown(
            result_card_html(distance, len(path)),
            unsafe_allow_html=True
        )

        names = st.session_state.steps

        if names:

            st.markdown(
                steps_html(names),
                unsafe_allow_html=True
            )

else:

    # Chua tim duong: chi hien ban do Ha Noi
    route_map = build_map(G, None, None, None)

st_folium(
    route_map,
    height=640,
    use_container_width=True,
    key="route_map",
    returned_objects=[]
)

st.caption(
    "Thuật toán A* sử dụng chiều dài các đoạn đường "
    "làm trọng số để tìm tuyến đường ngắn nhất. "
    "Dữ liệu bản đồ: OpenStreetMap."
)