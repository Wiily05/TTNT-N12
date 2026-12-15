
import os
import streamlit as st
import osmnx as ox

from geopy.geocoders import Nominatim
from geopy.exc import (
    GeocoderTimedOut,
    GeocoderUnavailable,
    GeocoderServiceError
)

from config import GRAPH_FILE


# ==========================================
# 1. KHOI TAO NOMINATIM
# ==========================================

@st.cache_resource
def get_geolocator():

    return Nominatim(
        user_agent="astar_hanoi_route_finder_v2",
        timeout=20
    )


# ==========================================
# 2. TIM TOA DO DIA CHI
# ==========================================

@st.cache_data(ttl=86400, show_spinner=False)
def get_coordinates(address):

    if not address or not address.strip():
        return None

    address = " ".join(address.strip().split())

    # Them Ha Noi neu nguoi dung chua nhap
    lower_address = address.lower()

    if "hà nội" not in lower_address and "hanoi" not in lower_address:
        query = address + ", Hà Nội, Việt Nam"
    else:
        query = address

    geolocator = get_geolocator()

    try:

        location = geolocator.geocode(
            query,
            country_codes="vn",
            exactly_one=True,
            language="vi",
            addressdetails=True
        )

        if location is None:
            return None

        return {
            "lat": location.latitude,
            "lon": location.longitude,
            "name": location.address
        }

    except GeocoderUnavailable as e:

        raise RuntimeError(
            "Không thể kết nối đến dịch vụ tìm kiếm địa chỉ. "
            "Vui lòng kiểm tra Internet."
        ) from e

    except GeocoderTimedOut as e:

        raise RuntimeError(
            "Dịch vụ tìm kiếm địa chỉ phản hồi quá lâu. "
            "Vui lòng thử lại sau."
        ) from e

    except GeocoderServiceError as e:

        error_text = str(e)

        if "629" in error_text:

            raise RuntimeError(
                "Dịch vụ tìm kiếm địa chỉ trả về lỗi 629. "
                "Máy chủ có thể đang giới hạn yêu cầu. "
                "Vui lòng đợi một lúc rồi thử lại."
            ) from e

        raise RuntimeError(
            "Lỗi dịch vụ tìm kiếm địa chỉ: " + error_text
        ) from e


# ==========================================
# 3. TAI DU LIEU DUONG GIAO THONG HA NOI
# ==========================================

@st.cache_resource(show_spinner=False)
def load_graph():

    # Doc du lieu da luu neu ton tai
    if os.path.exists(GRAPH_FILE):

        try:

            G = ox.load_graphml(GRAPH_FILE)

            if len(G.nodes) > 0:
                return G

        except Exception:

            try:
                os.remove(GRAPH_FILE)
            except OSError:
                pass

    # Tai du lieu theo ranh gioi hanh chinh Ha Noi
    G = ox.graph_from_place(
        "Hanoi, Vietnam",
        network_type="drive",
        simplify=True,
        retain_all=True
    )

    if len(G.nodes) == 0:
        raise RuntimeError(
            "Dữ liệu bản đồ Hà Nội không có nút giao thông."
        )

    # Luu du lieu
    ox.save_graphml(
        G,
        filepath=GRAPH_FILE
    )

    return G
