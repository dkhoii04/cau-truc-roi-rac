"""
algorithms/spanning_tree.py
============================
Thuật toán tìm cây khung nhỏ nhất (Minimum Spanning Tree):
  - Prim    — Mở rộng từ một đỉnh, chọn cạnh nhỏ nhất kề
  - Kruskal — Sắp xếp cạnh theo trọng số, dùng Union-Find

Cả hai chỉ hoạt động với đồ thị vô hướng liên thông có trọng số.

Cấu trúc step dict:
  {
    "action"  : "add_edge" | "reject" | "visit" | "done",
    "node"    : str | None,
    "edge"    : (str, str),
    "weight"  : float,
    "message" : str,
    "mst_edges": list[(str, str, float)],  # Các cạnh trong MST hiện tại
    "total_weight": float,
  }
"""

from __future__ import annotations

import heapq
from typing import Generator

from core.graph import Graph


Step = dict


# ---------------------------------------------------------------------------
# Union-Find (Disjoint Set Union) — Dùng cho Kruskal
# ---------------------------------------------------------------------------

class UnionFind:
    """
    Cấu trúc Union-Find với Path Compression + Union by Rank.
    Dùng để kiểm tra xem hai đỉnh có cùng component không.
    """

    def __init__(self, elements: list[str]) -> None:
        self.parent: dict[str, str] = {e: e for e in elements}
        self.rank: dict[str, int] = {e: 0 for e in elements}

    def find(self, x: str) -> str:
        """Tìm đại diện (root) của tập chứa x, với path compression."""
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, x: str, y: str) -> bool:
        """
        Hợp nhất tập chứa x và tập chứa y.
        Trả về True nếu hợp nhất thành công (x và y ở tập khác nhau),
        False nếu x và y đã cùng tập (sẽ tạo chu trình).
        """
        rx, ry = self.find(x), self.find(y)
        if rx == ry:
            return False
        if self.rank[rx] < self.rank[ry]:
            rx, ry = ry, rx
        self.parent[ry] = rx
        if self.rank[rx] == self.rank[ry]:
            self.rank[rx] += 1
        return True

    def connected(self, x: str, y: str) -> bool:
        return self.find(x) == self.find(y)


# ---------------------------------------------------------------------------
# Prim
# ---------------------------------------------------------------------------

def prim(graph: Graph, start: str | None = None) -> Generator[Step, None, dict]:
    """
    Thuật toán Prim tìm cây khung nhỏ nhất.

    Bắt đầu từ đỉnh `start` (mặc định là đỉnh đầu tiên).
    Dùng min-heap để chọn cạnh nhỏ nhất kề với các đỉnh đã trong cây.

    Yield mỗi bước.
    Trả về dict: {"mst_edges": [...], "total_weight": float}
    """
    labels = [n.label for n in graph.nodes]
    if not labels:
        return {"mst_edges": [], "total_weight": 0.0}

    if start is None:
        start = labels[0]

    in_mst: set[str] = set()
    mst_edges: list[tuple[str, str, float]] = []
    total_weight = 0.0

    # Heap: (weight, source, target)
    heap: list[tuple[float, str, str]] = []

    def _push_edges(u: str) -> None:
        for v, w in graph.neighbors_with_weights(u):
            if v not in in_mst:
                heapq.heappush(heap, (w, u, v))

    in_mst.add(start)
    _push_edges(start)

    yield {
        "action": "visit",
        "node": start,
        "edge": None,
        "weight": 0.0,
        "message": f"Khởi đầu cây khung với đỉnh {start}. Ta sẽ chọn các cạnh nhỏ nhất nối từ các đỉnh đã có trong cây khung ra ngoài.",
        "mst_edges": [],
        "total_weight": 0.0,
        "in_mst": list(in_mst),
    }

    while heap and len(in_mst) < len(labels):
        w, u, v = heapq.heappop(heap)

        if v in in_mst:
            yield {
                "action": "reject",
                "node": v,
                "edge": (u, v),
                "weight": w,
                "message": f"Bỏ qua cạnh ({u}→{v}, w={w:g}): Đỉnh {v} đã nằm trong cây khung từ trước. Lấy cạnh này sẽ tạo chu trình kín.",
                "mst_edges": list(mst_edges),
                "total_weight": total_weight,
                "in_mst": list(in_mst),
            }
            continue

        # Thêm cạnh vào MST
        in_mst.add(v)
        mst_edges.append((u, v, w))
        total_weight += w
        _push_edges(v)

        yield {
            "action": "add_edge",
            "node": v,
            "edge": (u, v),
            "weight": w,
            "message": (
                f"Chọn cạnh ({u}→{v}, w={w:g}) nối từ cây khung ra ngoài có trọng số nhỏ nhất. "
                f"Đưa đỉnh {v} vào cây khung. Tổng trọng số hiện tại: {total_weight:g}."
            ),
            "mst_edges": list(mst_edges),
            "total_weight": total_weight,
            "in_mst": list(in_mst),
        }

    if len(in_mst) < len(labels):
        yield {
            "action": "done",
            "node": None,
            "edge": None,
            "weight": 0.0,
            "message": "Đồ thị không liên thông (các đỉnh bị chia cắt) nên không thể tìm cây khung hoàn chỉnh đi qua mọi đỉnh!",
            "mst_edges": list(mst_edges),
            "total_weight": total_weight,
            "in_mst": list(in_mst),
        }
    else:
        edges_str = ", ".join(f"({u}–{v}, w={w:g})" for u, v, w in mst_edges)
        yield {
            "action": "done",
            "node": None,
            "edge": None,
            "weight": total_weight,
            "message": (
                f"Thuật toán Prim hoàn tất! Cây khung nhỏ nhất tìm được gồm các cạnh:\n"
                f"{edges_str}\n"
                f"Tổng trọng số: {total_weight:g}"
            ),
            "mst_edges": list(mst_edges),
            "total_weight": total_weight,
            "in_mst": list(in_mst),
        }

    return {"mst_edges": mst_edges, "total_weight": total_weight}


# ---------------------------------------------------------------------------
# Kruskal
# ---------------------------------------------------------------------------

def kruskal(graph: Graph) -> Generator[Step, None, dict]:
    """
    Thuật toán Kruskal tìm cây khung nhỏ nhất.

    Sắp xếp tất cả cạnh theo trọng số tăng dần.
    Dùng Union-Find để kiểm tra chu trình.

    Yield mỗi bước.
    Trả về dict: {"mst_edges": [...], "total_weight": float}
    """
    labels = [n.label for n in graph.nodes]
    if not labels:
        return {"mst_edges": [], "total_weight": 0.0}

    # Sắp xếp tất cả cạnh theo trọng số
    all_edges = sorted(graph.edges, key=lambda e: e.weight)
    uf = UnionFind(labels)
    mst_edges: list[tuple[str, str, float]] = []
    total_weight = 0.0

    edges_display = [f"({e.source}–{e.target}, w={e.weight:g})" for e in all_edges]
    yield {
        "action": "init",
        "node": None,
        "edge": None,
        "weight": 0.0,
        "message": (
            f"Khởi tạo Kruskal: Liệt kê và sắp xếp tất cả các cạnh theo thứ tự trọng số tăng dần. Ta sẽ xét lần lượt các cạnh từ nhỏ đến lớn:\n"
            f"{', '.join(edges_display)}"
        ),
        "mst_edges": [],
        "total_weight": 0.0,
        "sorted_edges": [(e.source, e.target, e.weight) for e in all_edges],
    }

    for edge in all_edges:
        u, v, w = edge.source, edge.target, edge.weight

        if uf.connected(u, v):
            # Thêm cạnh này sẽ tạo chu trình → bỏ qua
            yield {
                "action": "reject",
                "node": None,
                "edge": (u, v),
                "weight": w,
                "message": (
                    f"Bỏ qua cạnh ({u}–{v}, w={w:g}): Hai đỉnh {u} và {v} đã cùng nằm trong một nhóm liên thông trong cây khung rồi. "
                    f"Nếu lấy thêm cạnh này sẽ tạo thành chu trình kín."
                ),
                "mst_edges": list(mst_edges),
                "total_weight": total_weight,
                "sorted_edges": [(e.source, e.target, e.weight) for e in all_edges],
            }
        else:
            # Thêm cạnh vào MST
            uf.union(u, v)
            mst_edges.append((u, v, w))
            total_weight += w
            yield {
                "action": "add_edge",
                "node": None,
                "edge": (u, v),
                "weight": w,
                "message": (
                    f"Chọn cạnh ({u}–{v}, w={w:g}): Hai đỉnh thuộc hai nhóm khác nhau. "
                    f"Thêm cạnh này vào cây khung và gộp hai nhóm lại. Tổng trọng số hiện tại: {total_weight:g}."
                ),
                "mst_edges": list(mst_edges),
                "total_weight": total_weight,
                "sorted_edges": [(e.source, e.target, e.weight) for e in all_edges],
            }

        # Kết thúc sớm khi đủ |V|-1 cạnh
        if len(mst_edges) == len(labels) - 1:
            break

    edges_str = ", ".join(f"({u}–{v}, w={w:g})" for u, v, w in mst_edges)
    yield {
        "action": "done",
        "node": None,
        "edge": None,
        "weight": total_weight,
        "message": (
            f"Thuật toán Kruskal hoàn tất! Cây khung nhỏ nhất tìm được gồm các cạnh:\n"
            f"{edges_str}\n"
            f"Tổng trọng số: {total_weight:g}"
        ),
        "mst_edges": list(mst_edges),
        "total_weight": total_weight,
        "sorted_edges": [(e.source, e.target, e.weight) for e in all_edges],
    }

    return {"mst_edges": mst_edges, "total_weight": total_weight}
