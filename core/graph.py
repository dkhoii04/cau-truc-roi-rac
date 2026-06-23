"""
core/graph.py
=============
Định nghĩa các cấu trúc dữ liệu cốt lõi:
  - Node: Một đỉnh trong đồ thị
  - Edge: Một cạnh trong đồ thị
  - Graph: Đồ thị tổng quát (vô hướng/có hướng, có/không trọng số)

Hỗ trợ chuyển đổi giữa 3 dạng biểu diễn:
  - Ma trận kề (Adjacency Matrix)
  - Danh sách kề (Adjacency List)
  - Danh sách cạnh (Edge List)
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


# ---------------------------------------------------------------------------
# Node
# ---------------------------------------------------------------------------

@dataclass
class Node:
    """Một đỉnh trong đồ thị."""
    label: str                  # Tên/nhãn đỉnh (ví dụ: "A", "1")
    x: float = 0.0              # Tọa độ X trên canvas (pixel)
    y: float = 0.0              # Tọa độ Y trên canvas (pixel)

    # Thuộc tính dùng cho animation/tô màu
    color: str = "default"      # "default" | "visited" | "current" | "path" | "set_a" | "set_b"

    def __hash__(self) -> int:
        return hash(self.label)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Node):
            return self.label == other.label
        return NotImplemented

    def __repr__(self) -> str:
        return f"Node({self.label!r})"


# ---------------------------------------------------------------------------
# Edge
# ---------------------------------------------------------------------------

@dataclass
class Edge:
    """Một cạnh trong đồ thị."""
    source: str                 # Label đỉnh đầu
    target: str                 # Label đỉnh cuối
    weight: float = 1.0         # Trọng số (mặc định 1 nếu không có trọng số)

    # Thuộc tính dùng cho animation/tô màu
    color: str = "default"      # "default" | "visited" | "path" | "tree"

    def __hash__(self) -> int:
        return hash((self.source, self.target))

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Edge):
            return self.source == other.source and self.target == other.target
        return NotImplemented

    def reversed(self) -> "Edge":
        """Trả về cạnh ngược chiều (dùng cho đồ thị vô hướng)."""
        return Edge(self.target, self.source, self.weight, self.color)

    def __repr__(self) -> str:
        return f"Edge({self.source!r} → {self.target!r}, w={self.weight})"


# ---------------------------------------------------------------------------
# Graph
# ---------------------------------------------------------------------------

class Graph:
    """
    Đồ thị tổng quát.

    Tham số:
        directed  (bool): True = có hướng, False = vô hướng
        weighted  (bool): True = có trọng số, False = không trọng số
    """

    def __init__(self, directed: bool = False, weighted: bool = False) -> None:
        self.directed: bool = directed
        self.weighted: bool = weighted

        # Lưu trữ chính
        self._nodes: dict[str, Node] = {}           # label → Node
        self._adj: dict[str, dict[str, Edge]] = {}  # label → {neighbor_label → Edge}

    # ------------------------------------------------------------------
    # Thuộc tính tiện ích
    # ------------------------------------------------------------------

    @property
    def nodes(self) -> list[Node]:
        """Danh sách tất cả đỉnh (sắp xếp theo label)."""
        return sorted(self._nodes.values(), key=lambda n: n.label)

    @property
    def edges(self) -> list[Edge]:
        """
        Danh sách tất cả cạnh.
        - Đồ thị có hướng: mỗi cạnh có hướng một lần.
        - Đồ thị vô hướng: mỗi cạnh xuất hiện một lần (source < target).
        """
        seen: set[tuple[str, str]] = set()
        result: list[Edge] = []
        for src, neighbors in self._adj.items():
            for tgt, edge in neighbors.items():
                if self.directed:
                    result.append(edge)
                else:
                    key = (min(src, tgt), max(src, tgt))
                    if key not in seen:
                        seen.add(key)
                        result.append(edge)
        return result

    @property
    def node_count(self) -> int:
        return len(self._nodes)

    @property
    def edge_count(self) -> int:
        return len(self.edges)

    # ------------------------------------------------------------------
    # Thêm / Xóa đỉnh
    # ------------------------------------------------------------------

    def add_node(self, label: str, x: float = 0.0, y: float = 0.0) -> Node:
        """Thêm đỉnh mới. Nếu đã tồn tại thì trả về đỉnh cũ."""
        if label not in self._nodes:
            node = Node(label=label, x=x, y=y)
            self._nodes[label] = node
            self._adj[label] = {}
        return self._nodes[label]

    def remove_node(self, label: str) -> None:
        """Xóa đỉnh và tất cả cạnh liên quan."""
        if label not in self._nodes:
            return
        del self._nodes[label]
        del self._adj[label]
        # Xóa các cạnh từ đỉnh khác trỏ vào đỉnh này
        for adj in self._adj.values():
            adj.pop(label, None)

    def has_node(self, label: str) -> bool:
        return label in self._nodes

    def get_node(self, label: str) -> Optional[Node]:
        return self._nodes.get(label)

    # ------------------------------------------------------------------
    # Thêm / Xóa cạnh
    # ------------------------------------------------------------------

    def add_edge(self, source: str, target: str, weight: float = 1.0) -> Edge:
        """
        Thêm cạnh. Tự động tạo đỉnh nếu chưa tồn tại.
        Đồ thị vô hướng: thêm cả 2 chiều.
        """
        # Đảm bảo đỉnh tồn tại
        self.add_node(source)
        self.add_node(target)

        edge = Edge(source=source, target=target, weight=weight)
        self._adj[source][target] = edge

        if not self.directed:
            rev = edge.reversed()
            self._adj[target][source] = rev

        return edge

    def remove_edge(self, source: str, target: str) -> None:
        """Xóa cạnh (source → target). Đồ thị vô hướng: xóa cả 2 chiều."""
        if source in self._adj:
            self._adj[source].pop(target, None)
        if not self.directed and target in self._adj:
            self._adj[target].pop(source, None)

    def has_edge(self, source: str, target: str) -> bool:
        return source in self._adj and target in self._adj[source]

    def get_edge(self, source: str, target: str) -> Optional[Edge]:
        return self._adj.get(source, {}).get(target)

    def get_weight(self, source: str, target: str) -> float:
        edge = self.get_edge(source, target)
        return edge.weight if edge else float("inf")

    # ------------------------------------------------------------------
    # Láng giềng
    # ------------------------------------------------------------------

    def neighbors(self, label: str) -> list[str]:
        """Danh sách label các đỉnh kề của đỉnh `label`."""
        return list(self._adj.get(label, {}).keys())

    def neighbors_with_weights(self, label: str) -> list[tuple[str, float]]:
        """Danh sách (neighbor_label, weight) của đỉnh `label`."""
        return [(tgt, e.weight) for tgt, e in self._adj.get(label, {}).items()]

    # ------------------------------------------------------------------
    # Chuyển đổi biểu diễn
    # ------------------------------------------------------------------

    def to_adjacency_matrix(self) -> tuple[list[str], list[list[float]]]:
        """
        Trả về (labels, matrix) trong đó:
          - labels: danh sách label đỉnh theo thứ tự
          - matrix: ma trận kề (float), 0 = không có cạnh, w = trọng số
        """
        labels = [n.label for n in self.nodes]
        n = len(labels)
        idx = {lbl: i for i, lbl in enumerate(labels)}
        matrix = [[0.0] * n for _ in range(n)]
        for edge in self.edges:
            i, j = idx[edge.source], idx[edge.target]
            matrix[i][j] = edge.weight
            if not self.directed:
                matrix[j][i] = edge.weight
        return labels, matrix

    def to_adjacency_list(self) -> dict[str, list[tuple[str, float]]]:
        """
        Trả về dict: label → [(neighbor_label, weight), ...]
        """
        return {
            lbl: [(tgt, e.weight) for tgt, e in neighbors.items()]
            for lbl, neighbors in self._adj.items()
        }

    def to_edge_list(self) -> list[tuple[str, str, float]]:
        """
        Trả về list[(source, target, weight)]
        Đồ thị vô hướng: mỗi cạnh chỉ xuất hiện một lần.
        """
        return [(e.source, e.target, e.weight) for e in self.edges]

    # ------------------------------------------------------------------
    # Reset màu sắc (dùng sau mỗi lần animation)
    # ------------------------------------------------------------------

    def reset_colors(self) -> None:
        """Đặt lại màu tất cả đỉnh và cạnh về mặc định."""
        for node in self._nodes.values():
            node.color = "default"
        for adj in self._adj.values():
            for edge in adj.values():
                edge.color = "default"

    # ------------------------------------------------------------------
    # Xóa toàn bộ
    # ------------------------------------------------------------------

    def clear(self) -> None:
        """Xóa toàn bộ đồ thị."""
        self._nodes.clear()
        self._adj.clear()

    # ------------------------------------------------------------------
    # Tiện ích kiểm tra
    # ------------------------------------------------------------------

    def is_connected(self) -> bool:
        """
        Kiểm tra đồ thị có liên thông không (dùng BFS).
        Với đồ thị có hướng: kiểm tra liên thông yếu.
        """
        if not self._nodes:
            return True
        start = next(iter(self._nodes))
        visited: set[str] = set()
        queue = [start]
        visited.add(start)
        while queue:
            cur = queue.pop(0)
            for nxt in self._adj.get(cur, {}):
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)
            if not self.directed:
                continue
            # Với đồ thị có hướng: cũng kiểm tra cạnh ngược
            for src, adj in self._adj.items():
                if cur in adj and src not in visited:
                    visited.add(src)
                    queue.append(src)
        return len(visited) == len(self._nodes)

    def degree(self, label: str) -> int:
        """Bậc của đỉnh (số cạnh liên thuộc)."""
        if not self.directed:
            return len(self._adj.get(label, {}))
        # Đồ thị có hướng: bậc ra
        out_deg = len(self._adj.get(label, {}))
        return out_deg

    def in_degree(self, label: str) -> int:
        """Bậc vào (chỉ có nghĩa với đồ thị có hướng)."""
        return sum(1 for adj in self._adj.values() if label in adj)

    def out_degree(self, label: str) -> int:
        """Bậc ra."""
        return len(self._adj.get(label, {}))

    # ------------------------------------------------------------------
    # Sao chép
    # ------------------------------------------------------------------

    def copy(self) -> "Graph":
        """Trả về bản sao của đồ thị (deep copy cấu trúc)."""
        g = Graph(directed=self.directed, weighted=self.weighted)
        for node in self._nodes.values():
            g.add_node(node.label, node.x, node.y)
        for edge in self.edges:
            g.add_edge(edge.source, edge.target, edge.weight)
        return g

    # ------------------------------------------------------------------
    # Dunder
    # ------------------------------------------------------------------

    def __repr__(self) -> str:
        kind = ("Directed" if self.directed else "Undirected")
        wt = ("Weighted" if self.weighted else "Unweighted")
        return (f"Graph({kind}, {wt}, "
                f"nodes={self.node_count}, edges={self.edge_count})")

    def __contains__(self, label: str) -> bool:
        return label in self._nodes
