
import osmnx as ox
import folium

from geopy.distance import geodesic

from config import MAX_ROAD_DISTANCE
from algorithms import astar_search


# ==========================================
# 1. TIM DUONG
# ==========================================

def find_route(G, start, end):

    # Tim nut giao thong gan diem bat dau
    start_node = ox.distance.nearest_nodes(
        G,
        X=start[1],
        Y=start[0]
    )

    # Tim nut giao thong gan diem ket thuc
    end_node = ox.distance.nearest_nodes(
        G,
        X=end[1],
        Y=end[0]
    )

    # Toa do nut gan nhat
    start_road = (
        G.nodes[start_node]["y"],
        G.nodes[start_node]["x"]
    )

    end_road = (
        G.nodes[end_node]["y"],
        G.nodes[end_node]["x"]
    )

    # Kiem tra khoang cach den mang luoi duong
    start_distance = geodesic(
        start,
        start_road
    ).meters

    end_distance = geodesic(
        end,
        end_road
    ).meters

    if start_distance > MAX_ROAD_DISTANCE:

        raise ValueError(
            f"Điểm bắt đầu cách đường gần nhất "
            f"{start_distance:.0f} mét. "
            "Có thể địa chỉ nằm ngoài phạm vi dữ liệu Hà Nội "
            "hoặc kết quả tìm địa chỉ chưa chính xác."
        )

    if end_distance > MAX_ROAD_DISTANCE:

        raise ValueError(
            f"Điểm kết thúc cách đường gần nhất "
            f"{end_distance:.0f} mét. "
            "Có thể địa chỉ nằm ngoài phạm vi dữ liệu Hà Nội "
            "hoặc kết quả tìm địa chỉ chưa chính xác."
        )

    if start_node == end_node:

        raise ValueError(
            "Hai địa điểm quá gần nhau hoặc cùng nằm trên "
            "một nút giao thông."
        )

    # Chay A*
    path = astar_search(
        G,
        start_node,
        end_node
    )

    # Lay du lieu cac canh tren tuyen duong
    route_gdf = ox.routing.route_to_gdf(
        G,
        path,
        weight="length"
    )

    # Tong chieu dai tuyen duong
    total_distance = route_gdf["length"].sum()

    return path, total_distance


# ==========================================
# 2. TAO BAN DO
# ==========================================

def create_map(G, path, start, end, distance):

    route_gdf = ox.routing.route_to_gdf(
        G,
        path,
        weight="length"
    )

    route_coordinates = []

    # Lay hinh hoc thuc te cua cac doan duong
    for geometry in route_gdf.geometry:

        if geometry is None:
            continue

        if geometry.geom_type == "LineString":

            for lon, lat in geometry.coords:
                route_coordinates.append((lat, lon))

        elif geometry.geom_type == "MultiLineString":

            for line in geometry.geoms:

                for lon, lat in line.coords:
                    route_coordinates.append((lat, lon))

    # Du phong neu khong co hinh hoc
    if not route_coordinates:

        for node in path:

            route_coordinates.append(
                (
                    G.nodes[node]["y"],
                    G.nodes[node]["x"]
                )
            )

    # Tao ban do
    center_lat = (start[0] + end[0]) / 2
    center_lon = (start[1] + end[1]) / 2

    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=13,
        tiles="OpenStreetMap",
        control_scale=True
    )

    # Diem bat dau
    folium.Marker(
        location=start,
        tooltip="Điểm bắt đầu",
        popup="Điểm bắt đầu",
        icon=folium.Icon(
            color="green",
            icon="play",
            prefix="fa"
        )
    ).add_to(m)

    # Diem ket thuc
    folium.Marker(
        location=end,
        tooltip="Điểm kết thúc",
        popup="Điểm kết thúc",
        icon=folium.Icon(
            color="red",
            icon="flag",
            prefix="fa"
        )
    ).add_to(m)

    # Ve tuyen duong
    folium.PolyLine(
        locations=route_coordinates,
        color="blue",
        weight=6,
        opacity=0.85,
        tooltip=f"Khoảng cách: {distance / 1000:.2f} km"
    ).add_to(m)

    # Can chinh khung nhin
    m.fit_bounds(
        route_coordinates + [start, end]
    )

    return m
