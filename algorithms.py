
import math
import networkx as nx


# ==========================================
# 1. HAM HAVERSINE
# ==========================================

def haversine(lat1, lon1, lat2, lon2):

    R = 6371000

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)

    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    return 2 * R * math.asin(
        math.sqrt(a)
    )


# ==========================================
# 2. HAM HEURISTIC
# ==========================================

def heuristic(G, node1, node2):

    lat1 = G.nodes[node1]["y"]
    lon1 = G.nodes[node1]["x"]

    lat2 = G.nodes[node2]["y"]
    lon2 = G.nodes[node2]["x"]

    return haversine(
        lat1,
        lon1,
        lat2,
        lon2
    )


# ==========================================
# 3. THUAT TOAN A*
# ==========================================

def astar_search(G, start_node, end_node):

    return nx.astar_path(
        G,
        start_node,
        end_node,
        heuristic=lambda u, v: heuristic(
            G,
            u,
            end_node
        ),
        weight="length"
    )
