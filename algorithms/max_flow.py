"""
algorithms/max_flow.py
=======================
Thuật toán Ford-Fulkerson tìm luồng cực đại (Maximum Flow).

Triển khai: Edmonds-Karp (Ford-Fulkerson + BFS tìm augmenting path)
  - Phức tạp: O(VE²) — hiệu quả hơn DFS
  - Tìm đường tăng luồng bằng BFS (shortest augmenting path)
  - Cập nhật đồ thị dư (Residual Graph) sau mỗi lần tìm được đường

Chỉ hoạt động với đồ thị có hướng, trọng số ≥ 0 (công suất).

Cấu trúc step dict:
  {
    "action"   : "find_path" | "augment" | "update_residual" | "done",
    "path"     : list[str],        # Đường tăng luồng hiện tại
    "flow"     : float,            # Lưu lượng tăng thêm lần này
    "total_flow": float,           # Tổng luồng tích lũy
    "residual" : dict[(str,str), float],  # Đồ thị dư hiện tại
    "message"  : str,
  }
"""

from __future__ import annotations

from collections import deque
from typing import Generator, Optional

from core.graph import Graph


Step = dict


# ---------------------------------------------------------------------------
# Đồ thị dư (Residual Graph)
# ---------------------------------------------------------------------------

def _build_residual(graph: Graph) -> dict[tuple[str, str], float]:
    """
    Xây dựng đồ thị dư từ đồ thị gốc.
    capacity[(u, v)] = công suất còn lại của cạnh u→v
    """
    residual: dict[tuple[str, str], float] = {}
    for edge in graph.edges:
        u, v, cap = edge.source, edge.target, edge.weight
        residual[(u, v)] = residual.get((u, v), 0.0) + cap
        # Thêm cạnh ngược với công suất 0 (nếu chưa có)
        if (v, u) not in residual:
            residual[(v, u)] = 0.0
    return residual


def _bfs_find_path(residual: dict[tuple[str, str], float],
                   source: str, sink: str,
                   all_nodes: list[str]) -> Optional[list[str]]:
    """
    Tìm đường tăng luồng từ source đến sink trong đồ thị dư bằng BFS.
    Trả về đường đi (list các đỉnh), hoặc None nếu không tìm thấy.
    """
    parent: dict[str, Optional[str]] = {source: None}
    queue: deque[str] = deque([source])

    while queue:
        u = queue.popleft()
        if u == sink:
            break
        # Duyệt các cạnh u→v trong residual có công suất > 0
        for v in sorted(all_nodes):
            if v not in parent and residual.get((u, v), 0.0) > 0:
                parent[v] = u
                queue.append(v)

    if sink not in parent:
        return None

    # Truy vết đường đi
    path: list[str] = []
    cur: Optional[str] = sink
    while cur is not None:
        path.append(cur)
        cur = parent.get(cur)
    path.reverse()
    return path


def ford_fulkerson(graph: Graph, source: str, sink: str) -> Generator[Step, None, dict]:
    """
    Thuật toán Ford-Fulkerson (Edmonds-Karp) tìm luồng cực đại.

    Yield mỗi bước.
    Trả về dict: {"max_flow": float, "flow_edges": dict[(str,str), float]}
    """
    all_nodes = [n.label for n in graph.nodes]

    if not graph.has_node(source):
        raise ValueError(f"Đỉnh nguồn '{source}' không tồn tại!")
    if not graph.has_node(sink):
        raise ValueError(f"Đỉnh đích '{sink}' không tồn tại!")

    residual = _build_residual(graph)
    total_flow = 0.0
    iteration = 0

    yield {
        "action": "init",
        "path": [],
        "flow": 0.0,
        "total_flow": 0.0,
        "residual": dict(residual),
        "message": (
            f"Khởi tạo tìm luồng cực đại từ {source} tới {sink}. "
            f"Bắt đầu với tổng luồng bằng 0 và dựng đồ thị dư với {len(residual)} hướng đi khả dụng."
        ),
        "iteration": 0,
    }

    while True:
        # Tìm đường tăng luồng bằng BFS
        path = _bfs_find_path(residual, source, sink, all_nodes)

        if path is None:
            break

        iteration += 1

        yield {
            "action": "find_path",
            "path": list(path),
            "flow": 0.0,
            "total_flow": total_flow,
            "residual": dict(residual),
            "message": (
                f"Vòng {iteration}: Tìm thấy một đường tăng luồng bằng BFS: "
                f"{' → '.join(path)}"
            ),
            "iteration": iteration,
        }

        # Tính luồng có thể tăng = min công suất dọc theo đường
        path_flow = float("inf")
        for i in range(len(path) - 1):
            u, v = path[i], path[i + 1]
            path_flow = min(path_flow, residual.get((u, v), 0.0))

        yield {
            "action": "calc_flow",
            "path": list(path),
            "flow": path_flow,
            "total_flow": total_flow,
            "residual": dict(residual),
            "message": (
                f"Lượng luồng truyền thêm tối đa bị giới hạn bởi công suất nhỏ nhất trên đường đi, bằng {path_flow:g}."
            ),
            "iteration": iteration,
        }

        # Cập nhật đồ thị dư
        for i in range(len(path) - 1):
            u, v = path[i], path[i + 1]
            residual[(u, v)] -= path_flow
            residual[(v, u)] = residual.get((v, u), 0.0) + path_flow

        total_flow += path_flow

        yield {
            "action": "augment",
            "path": list(path),
            "flow": path_flow,
            "total_flow": total_flow,
            "residual": dict(residual),
            "message": (
                f"Tăng thêm {path_flow:g} đơn vị luồng dọc theo đường đi. "
                f"Cập nhật lại công suất dư trên các cạnh. Tổng luồng hiện tại: {total_flow:g}."
            ),
            "iteration": iteration,
        }

    # Tính luồng thực tế trên từng cạnh gốc
    flow_edges: dict[tuple[str, str], float] = {}
    for edge in graph.edges:
        u, v = edge.source, edge.target
        original_cap = edge.weight
        remaining = residual.get((u, v), 0.0)
        actual_flow = original_cap - remaining
        if actual_flow > 0:
            flow_edges[(u, v)] = actual_flow

    yield {
        "action": "done",
        "path": [],
        "flow": 0.0,
        "total_flow": total_flow,
        "residual": dict(residual),
        "message": (
            f"Thuật toán Ford-Fulkerson hoàn tất!\n"
            f"Luồng cực đại truyền tải từ {source} tới {sink} đạt tối đa là: {total_flow:g} (qua {iteration} lần tăng luồng)."
        ),
        "iteration": iteration,
        "flow_edges": flow_edges,
    }

    return {"max_flow": total_flow, "flow_edges": flow_edges}
