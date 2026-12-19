"""
ui.py - Toàn bộ phần GIAO DIỆN (CSS, bản đồ, danh sách đường đi).
File này KHÔNG chứa thuật toán. A* vẫn nằm ở algorithms.py / route_service.py.
"""

import re
import html

import folium
import osmnx as ox


HANOI_CENTER = (21.0285, 105.8542)

COORD_RE = re.compile(
    r"^\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*$"
)


# ==========================================
# 1. HAM HO TRO
# ==========================================

def parse_coords(text):
    """'21.0045, 105.8434' -> (21.0045, 105.8434); sai định dạng -> None"""

    if not text:
        return None

    m = COORD_RE.match(text)

    if not m:
        return None

    lat, lon = float(m.group(1)), float(m.group(2))

    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return None

    return lat, lon


def get_street_names(G, path):
    """Danh sách tên đường theo thứ tự đi qua (bỏ trùng liên tiếp)."""

    gdf = ox.routing.route_to_gdf(G, path, weight="length")

    if "name" not in gdf.columns:
        return []

    names = []

    for value in gdf["name"]:

        if isinstance(value, (list, tuple)):
            value = value[0] if value else None

        if not isinstance(value, str) or not value.strip():
            continue

        value = value.strip()

        if not names or names[-1] != value:
            names.append(value)

    return names


# ==========================================
# 2. HTML CHO BANG KET QUA
# ==========================================

def result_card_html(distance_m, num_nodes):

    return (
        '<div class="result-card">'
        '<span class="badge">A* Ngắn nhất</span>'
        '<div class="stats">'
        f'<div><b>{distance_m / 1000:.2f} km</b><span>Khoảng cách</span></div>'
        f'<div><b>{num_nodes} nút</b><span>Số nút A*</span></div>'
        '</div></div>'
    )


def steps_html(names):

    if not names:
        return ""

    items = "".join(
        f'<div class="step"><span class="dot"></span>{html.escape(n)}</div>'
        for n in names
    )

    return f'<div class="steps">{items}</div>'


def info_card_html(start_text, end_text, distance_m, num_nodes, names):
    """Thẻ thông tin nổi trên bản đồ (giống mockup)."""

    return (
        '<div class="fc-title">Tìm đường A* Hà Nội</div>'
        '<div class="fc-row"><span class="fc-dot" style="background:#2e9d57"></span>'
        + html.escape(start_text) + '</div>'
        '<div class="fc-row"><span class="fc-dot" style="background:#d9413c"></span>'
        + html.escape(end_text) + '</div>'
        + result_card_html(distance_m, num_nodes)
        + steps_html(names)
    )


# ==========================================
# 3. BAN DO
# ==========================================

def build_map(G, path, start, end):
    """
    Dựng bản đồ folium.
    - path = None  -> bản đồ trống (chỉ có marker nếu đã chọn điểm)
    - path != None -> vẽ tuyến đường (kết quả của A*)
    """


    route_coordinates = []

    if path is not None:

        route_gdf = ox.routing.route_to_gdf(G, path, weight="length")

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

        if not route_coordinates:
            for node in path:
                route_coordinates.append(
                    (G.nodes[node]["y"], G.nodes[node]["x"])
                )

    if start and end:
        center = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
    elif start or end:
        center = start or end
    else:
        center = HANOI_CENTER

    m = folium.Map(
        location=list(center),
        zoom_start=13 if (start or end) else 12,
        tiles="OpenStreetMap",
        control_scale=True,
        zoom_control=True
    )

    # Làm nhạt màu nền bản đồ một chút để tuyến đường nổi bật
    m.get_root().header.add_child(
        folium.Element(
            "<style>.leaflet-tile-pane{filter:saturate(0.6) brightness(1.04);}</style>"
        )
    )

    if route_coordinates:

        # Viền trắng bên dưới cho nổi bật
        folium.PolyLine(
            locations=route_coordinates,
            color="#ffffff",
            weight=10,
            opacity=0.9
        ).add_to(m)

        folium.PolyLine(
            locations=route_coordinates,
            color="#3b6ff0",
            weight=6,
            opacity=0.95
        ).add_to(m)

    # Các nút giao thông trên tuyến đường: chấm tròn trắng nhỏ
    if path is not None:

        for node in path:

            folium.CircleMarker(
                location=(G.nodes[node]["y"], G.nodes[node]["x"]),
                radius=3,
                color="#3b6ff0",
                weight=1.5,
                fill=True,
                fill_color="#ffffff",
                fill_opacity=1,
                opacity=1
            ).add_to(m)

    # Điểm bắt đầu: vòng tròn trắng, viền xám đậm
    if start:

        # Khi đã có tuyến đường: đặt điểm bắt đầu tại nút đầu tiên của tuyến
        if path is not None:
            first = G.nodes[path[0]]
            start_pos = (first["y"], first["x"])
        else:
            start_pos = start

        folium.CircleMarker(
            location=start_pos,
            radius=6,
            color="#3c4043",
            weight=2,
            fill=True,
            fill_color="#ffffff",
            fill_opacity=1,
            opacity=1,
            tooltip="Điểm bắt đầu"
        ).add_to(m)

    # Điểm kết thúc: ghim đỏ
    if end:
        pin_svg = (
            '<svg width="21" height="30" viewBox="0 0 24 34" '
            'xmlns="http://www.w3.org/2000/svg">'
            '<path d="M12 0C5.4 0 0 5.4 0 12c0 9 12 22 12 22s12-13 12-22'
            'C24 5.4 18.6 0 12 0z" fill="#ea4335" stroke="#b31412" '
            'stroke-width="1"/>'
            '<circle cx="12" cy="12" r="4.5" fill="#7b1713"/></svg>'
        )

        folium.Marker(
            location=end,
            tooltip="Điểm kết thúc",
            icon=folium.DivIcon(
                html=pin_svg,
                icon_size=(21, 30),
                icon_anchor=(10, 30),
                class_name="end-pin"
            )
        ).add_to(m)

    if route_coordinates:
        m.fit_bounds(route_coordinates + [start, end])

    return m


# ==========================================
# 4. CSS
# ==========================================

def get_css():

    bg = "#eef1f6"
    card = "#ffffff"
    text = "#0f1b3d"
    sub = "#6b7280"
    border = "#e2e5ec"
    result_bg = "#eaf2ff"
    input_bg = "#ffffff"

    return f"""
    <style>
    header[data-testid="stHeader"], footer, #MainMenu {{ display: none; }}

    .stApp {{ background: {bg}; color: {text}; }}

    .block-container {{
        padding-top: 1.2rem;
        padding-bottom: 1rem;
        max-width: 100%;
    }}

    /* ----- Bảng điều khiển bên trái ----- */
    .st-key-panel {{
        background: {card};
        border: 1px solid {border};
        border-radius: 18px;
        padding: 1.2rem 1.2rem 1.4rem 1.2rem;
        box-shadow: 0 8px 28px rgba(15, 27, 61, 0.10);
    }}

    .st-key-panel, .st-key-panel p, .st-key-panel label,
    .st-key-panel span, .st-key-panel div {{ color: {text}; }}

    .panel-title {{
        font-size: 1.35rem;
        font-weight: 700;
        margin: 0 0 0.9rem 0;
        color: {text};
    }}

    .hint {{ color: {sub} !important; font-size: 0.82rem; }}

    .st-key-panel input {{
        background: {input_bg} !important;
        color: {text} !important;
        border-radius: 10px;
    }}

    .st-key-panel div[data-baseweb="input"] {{
        background: {input_bg};
        border: 1px solid {border};
        border-radius: 10px;
    }}

    /* ----- Nút Tìm đường ----- */
    .st-key-panel button[kind="primary"] {{
        background: #3b6ff0;
        border: none;
        border-radius: 10px;
        height: 2.8rem;
        font-weight: 600;
        color: #fff !important;
    }}
    .st-key-panel button[kind="primary"]:hover {{ background: #2f5fd9; }}
    .st-key-panel button[kind="primary"] p {{ color: #fff !important; }}

    .st-key-panel button[kind="secondary"] {{
        border-radius: 10px;
        border: 1px solid {border};
        background: {card};
    }}

    /* ----- Thẻ kết quả ----- */
    .result-card {{
        background: {result_bg};
        border: 1px solid #bcd3fb;
        border-radius: 12px;
        padding: 0.9rem 1rem;
        margin: 0.8rem 0;
    }}
    .badge {{
        display: inline-block;
        background: #3b6ff0;
        color: #fff !important;
        font-size: 0.78rem;
        font-weight: 600;
        padding: 3px 12px;
        border-radius: 999px;
    }}
    .stats {{
        display: flex;
        gap: 32px;
        margin-top: 0.7rem;
    }}
    .stats div {{ display: flex; flex-direction: column; }}
    .stats b {{ font-size: 1.05rem; color: {text}; }}
    .stats span {{ font-size: 0.78rem; color: {sub}; }}

    /* ----- Danh sách đường đi ----- */
    .steps {{ margin-top: 0.6rem; }}
    .step {{
        position: relative;
        padding: 6px 0 6px 26px;
        font-size: 0.95rem;
        color: {text};
    }}
    .dot {{
        position: absolute;
        left: 3px;
        top: 13px;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        background: #3b6ff0;
        border: 2px solid {card};
        box-shadow: 0 0 0 2px #3b6ff0;
        z-index: 1;
    }}
    .step:not(:last-child)::before {{
        content: "";
        position: absolute;
        left: 8px;
        top: 22px;
        bottom: -12px;
        width: 2px;
        background: #bcd3fb;
    }}


    /* ----- Khung bản đồ + thẻ nổi ----- */
    .st-key-mapframe {{ position: relative; }}

    .st-key-floatcard {{
        position: absolute;
        top: 14px;
        left: 14px;
        width: 330px;
        max-height: calc(100% - 28px);
        overflow-y: auto;
        z-index: 999;
        background: {card};
        border: 1px solid {border};
        border-radius: 16px;
        padding: 16px;
        box-shadow: 0 8px 28px rgba(15, 27, 61, 0.18);
    }}
    .fc-title {{
        font-size: 1.25rem;
        font-weight: 700;
        margin-bottom: 0.7rem;
        color: {text};
    }}
    .fc-row {{
        display: flex;
        align-items: center;
        gap: 10px;
        border: 1px solid {border};
        border-radius: 10px;
        padding: 9px 12px;
        margin-bottom: 8px;
        font-size: 0.92rem;
        color: {text};
        background: {input_bg};
    }}
    .fc-dot {{
        width: 10px; height: 10px;
        border-radius: 50%;
        flex: none;
    }}

    /* ----- Bản đồ ----- */
    iframe {{ border-radius: 18px; }}
    </style>
    """