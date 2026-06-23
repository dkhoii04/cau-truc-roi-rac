"""
algorithms/shortest_path.py
============================
Thuật toán tìm đường đi ngắn nhất:
  - Dijkstra    — Đồ thị trọng số không âm
  - Bellman-Ford — Đồ thị có thể có trọng số âm, phát hiện chu trình âm

Mỗi hàm là một generator yield từng bước.

Cấu trúc step dict:
  {
    "action"  : "relax" | "settle" | "visit" | "negative_cycle" | "done",
    "node"    : str,
    "edge"    : (str, str),
    "message" : str,
    "dist"    : dict[str, float],   # Bảng khoảng cách hiện tại
    "prev"    : dict[str, str|None],# Bảng đỉnh trước
    "settled" : list[str],          # Các đỉnh đã xác định (Dijkstra)
  }
"""

from __future__ import annotations

import heapq
from typing import Generator, Optional

from core.graph import Graph


Step = dict


# ---------------------------------------------------------------------------
# Tiện ích: truy vết đường đi
# ---------------------------------------------------------------------------

def reconstruct_path(prev: dict[str, Optional[str]],
                     source: str, target: str) -> list[str]:
    """
    Truy vết đường đi từ bảng `prev`.
    Trả về danh sách đỉnh từ source → target,
    hoặc [] nếu không có đường đi.
    """
    path: list[str] = []
    cur: Optional[str] = target
    while cur is not None:
        path.append(cur)
        if cur == source:
            break
        cur = prev.get(cur)
    path.reverse()
    if not path or path[0] != source:
        return []
    return path


# ---------------------------------------------------------------------------
# Dijkstra
# ---------------------------------------------------------------------------

def dijkstra(graph: Graph, source: str,
             target: Optional[str] = None) -> Generator[Step, None, dict]:
    """
    Thuật toán Dijkstra tìm đường đi ngắn nhất từ đỉnh `source`.

    Tham số:
        source — Đỉnh xuất phát
        target — Đỉnh đích (nếu None: tìm đến tất cả đỉnh)

    Yield mỗi bước.
    Trả về dict kết quả: {"dist": {...}, "prev": {...}, "path": [...]}

    Thuật toán:
      - Dùng min-heap (priority queue)
      - dist[v] = khoảng cách ngắn nhất từ source đến v
      - prev[v] = đỉnh trước v trên đường đi ngắn nhất
    """
    INF = float("inf")
    labels = [n.label for n in graph.nodes]

    # Khởi tạo
    dist: dict[str, float] = {lbl: INF for lbl in labels}
    prev: dict[str, Optional[str]] = {lbl: None for lbl in labels}
    settled: set[str] = set()
    dist[source] = 0.0

    heap: list[tuple[float, str]] = [(0.0, source)]

    yield {
        "action": "init",
        "node": source,
        "edge": None,
        "message": f"Khởi tạo: Đặt khoảng cách tới đỉnh nguồn {source} là 0. Tất cả các đỉnh khác chưa xét tạm thời đặt bằng vô cùng (∞).",
        "dist": dict(dist),
        "prev": dict(prev),
        "settled": [],
    }

    while heap:
        d_u, u = heapq.heappop(heap)

        if u in settled:
            continue

        settled.add(u)

        yield {
            "action": "settle",
            "node": u,
            "edge": None,
            "message": f"Chọn đỉnh {u} có khoảng cách tạm tính nhỏ nhất là {d_u:g}. Đánh dấu {u} là đã tối ưu hoàn toàn (đường đi tới đây chắc chắn là ngắn nhất).",
            "dist": dict(dist),
            "prev": dict(prev),
            "settled": list(settled),
        }

        # Nếu đã đến đích → dừng sớm
        if target and u == target:
            break

        # Thư giãn (relax) các cạnh kề
        for v, w in sorted(graph.neighbors_with_weights(u)):
            if v in settled:
                continue
            new_dist = dist[u] + w
            edge = (u, v)

            if new_dist < dist[v]:
                dist[v] = new_dist
                prev[v] = u
                heapq.heappush(heap, (new_dist, v))

                yield {
                    "action": "relax",
                    "node": v,
                    "edge": edge,
                    "message": (
                        f"Thư giãn cạnh ({u}→{v}): Đi qua {u} (độ dài mới: {d_u:g} + {w:g} = {new_dist:g}) "
                        f"ngắn hơn khoảng cách cũ của {v} (là {dist[v]:g}). Cập nhật khoảng cách của {v} = {new_dist:g} và đặt đỉnh trước của {v} là {u}."
                    ),
                    "dist": dict(dist),
                    "prev": dict(prev),
                    "settled": list(settled),
                }
            else:
                yield {
                    "action": "no_relax",
                    "node": v,
                    "edge": edge,
                    "message": (
                        f"Cạnh ({u}→{v}): Đi qua {u} (độ dài {d_u:g} + {w:g} = {new_dist:g}) "
                        f"không tốt hơn khoảng cách cũ của {v} ({dist[v]:g}). Giữ nguyên đường đi cũ."
                    ),
                    "dist": dict(dist),
                    "prev": dict(prev),
                    "settled": list(settled),
                }

    # Kết quả cuối
    path = reconstruct_path(prev, source, target) if target else []
    path_str = " → ".join(path) if path else "Không có đường đi"
    dist_str = target if target else "tất cả đỉnh"

    yield {
        "action": "done",
        "node": target,
        "edge": None,
        "message": (
            f"Thuật toán Dijkstra hoàn tất. "
            + (f"Đường ngắn nhất từ {source} tới {target}: {path_str} với tổng trọng số là {dist.get(target, INF):g}."
               if target else f"Đã tính xong khoảng cách ngắn nhất từ {source} đến tất cả các đỉnh khác.")
        ),
        "dist": dict(dist),
        "prev": dict(prev),
        "settled": list(settled),
        "path": path,
    }

    return {"dist": dist, "prev": prev, "path": path}


# ---------------------------------------------------------------------------
# Bellman-Ford
# ---------------------------------------------------------------------------

def bellman_ford(graph: Graph, source: str,
                 target: Optional[str] = None) -> Generator[Step, None, dict]:
    """
    Thuật toán Bellman-Ford.
    Hỗ trợ trọng số âm, phát hiện chu trình âm.

    Yield mỗi bước.
    Trả về dict kết quả: {"dist": {...}, "prev": {...}, "path": [...],
                           "negative_cycle": bool}

    Thuật toán:
      - Lặp |V|-1 lần: thư giãn tất cả cạnh
      - Lần thứ |V|: nếu vẫn relax được → có chu trình âm
    """
    INF = float("inf")
    labels = [n.label for n in graph.nodes]
    n = len(labels)

    dist: dict[str, float] = {lbl: INF for lbl in labels}
    prev: dict[str, Optional[str]] = {lbl: None for lbl in labels}
    dist[source] = 0.0

    yield {
        "action": "init",
        "node": source,
        "edge": None,
        "message": f"Khởi tạo: Đặt khoảng cách tới đỉnh nguồn {source} là 0. Tất cả các đỉnh khác chưa xét tạm thời đặt bằng vô cùng (∞).",
        "dist": dict(dist),
        "prev": dict(prev),
        "iteration": 0,
        "negative_cycle": False,
    }

    edges_list = []
    for edge in graph.edges:
        edges_list.append((edge.source, edge.target, edge.weight))
        if not graph.directed:
            edges_list.append((edge.target, edge.source, edge.weight))

    # Lặp |V|-1 lần
    for iteration in range(1, n):
        updated = False
        yield {
            "action": "iteration_start",
            "node": None,
            "edge": None,
            "message": f"Vòng lặp {iteration}/{n - 1}: Kiểm tra và tối ưu khoảng cách qua tất cả {len(edges_list)} cạnh.",
            "dist": dict(dist),
            "prev": dict(prev),
            "iteration": iteration,
            "negative_cycle": False,
        }

        for src, tgt, w in edges_list:
            if dist[src] == INF:
                continue
            new_dist = dist[src] + w
            edge = (src, tgt)

            if new_dist < dist[tgt]:
                dist[tgt] = new_dist
                prev[tgt] = src
                updated = True
                yield {
                    "action": "relax",
                    "node": tgt,
                    "edge": edge,
                    "message": (
                        f"Vòng {iteration} - Cạnh ({src}→{tgt}): Rút ngắn khoảng cách của {tgt} "
                        f"thành {new_dist:g} (đường đi mới ngắn hơn khoảng cách cũ {dist[tgt]:g}). Đỉnh trước của {tgt} là {src}."
                    ),
                    "dist": dict(dist),
                    "prev": dict(prev),
                    "iteration": iteration,
                    "negative_cycle": False,
                }
            else:
                yield {
                    "action": "no_relax",
                    "node": tgt,
                    "edge": edge,
                    "message": (
                        f"Vòng {iteration} - Cạnh ({src}→{tgt}): Đi qua {src} có khoảng cách mới là {new_dist:g} "
                        f"không tốt hơn khoảng cách hiện tại {dist[tgt]:g} của {tgt}. Giữ nguyên."
                    ),
                    "dist": dict(dist),
                    "prev": dict(prev),
                    "iteration": iteration,
                    "negative_cycle": False,
                }

        if not updated:
            yield {
                "action": "early_stop",
                "node": None,
                "edge": None,
                "message": f"Vòng {iteration}: Không có cạnh nào giúp rút ngắn thêm đường đi → Kết thúc thuật toán sớm vì đường đi đã tối ưu.",
                "dist": dict(dist),
                "prev": dict(prev),
                "iteration": iteration,
                "negative_cycle": False,
            }
            break

    # Kiểm tra chu trình âm: vòng lặp thứ |V|
    negative_cycle = False
    for src, tgt, w in edges_list:
        if dist[src] != INF and dist[src] + w < dist[tgt]:
            negative_cycle = True
            yield {
                "action": "negative_cycle",
                "node": tgt,
                "edge": (src, tgt),
                "message": f"Cảnh báo! Cạnh ({src}→{tgt}) vẫn tiếp tục cải thiện được khoảng cách ở vòng lặp thứ {n} → Đồ thị chứa chu trình âm!",
                "dist": dict(dist),
                "prev": dict(prev),
                "iteration": n,
                "negative_cycle": True,
            }
            break

    path = reconstruct_path(prev, source, target) if (target and not negative_cycle) else []
    path_str = " → ".join(path) if path else "Không có đường đi"

    yield {
        "action": "done",
        "node": target,
        "edge": None,
        "message": (
            "Đồ thị chứa chu trình âm nên không thể xác định đường đi ngắn nhất!" if negative_cycle
            else (
                f"Thuật toán Bellman-Ford hoàn tất. "
                + (f"Đường ngắn nhất từ {source} tới {target}: {path_str} với tổng trọng số là {dist.get(target, INF):g}."
                   if target else f"Đã tính xong khoảng cách từ {source} đến tất cả các đỉnh.")
            )
        ),
        "dist": dict(dist),
        "prev": dict(prev),
        "iteration": n,
        "negative_cycle": negative_cycle,
        "path": path,
    }

    return {"dist": dist, "prev": prev, "path": path, "negative_cycle": negative_cycle}
