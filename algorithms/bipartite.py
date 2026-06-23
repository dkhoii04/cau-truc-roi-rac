"""
algorithms/bipartite.py
========================
Kiểm tra đồ thị hai phía (Bipartite Graph) bằng phương pháp tô 2 màu.

Một đồ thị là đồ thị hai phía khi và chỉ khi:
  - Có thể tô 2 màu cho các đỉnh sao cho không có 2 đỉnh kề nhau cùng màu.
  - Tương đương: đồ thị không chứa chu trình lẻ.

Thuật toán: BFS (hoặc DFS) tô màu.

Cấu trúc step dict:
  {
    "action"  : "color" | "conflict" | "skip" | "done",
    "node"    : str,
    "edge"    : (str, str) | None,
    "color"   : int,          # 0 = tập A (đỏ), 1 = tập B (xanh)
    "coloring": dict[str, int],  # Trạng thái tô màu hiện tại
    "set_a"   : list[str],    # Tập A hiện tại
    "set_b"   : list[str],    # Tập B hiện tại
    "message" : str,
    "is_bipartite": bool | None,  # None = chưa kết luận
  }
"""

from __future__ import annotations

from collections import deque
from typing import Generator, Optional

from core.graph import Graph


Step = dict

# Màu tô
COLOR_A = 0  # Tập A
COLOR_B = 1  # Tập B
COLOR_NAMES = {COLOR_A: "Tập A (đỏ)", COLOR_B: "Tập B (xanh)"}


def check_bipartite(graph: Graph) -> Generator[Step, None, dict]:
    """
    Kiểm tra đồ thị hai phía bằng BFS tô 2 màu.

    Xử lý đồ thị không liên thông bằng cách lặp qua tất cả component.

    Yield mỗi bước.
    Trả về dict: {
        "is_bipartite": bool,
        "coloring": dict[str, int],  # label → 0 hoặc 1
        "set_a": list[str],
        "set_b": list[str],
        "odd_cycle": list[str],      # Chu trình lẻ nếu tìm thấy
    }
    """
    coloring: dict[str, int] = {}  # label → 0 hoặc 1
    is_bipartite = True
    odd_cycle: list[str] = []

    labels = [n.label for n in graph.nodes]

    if not labels:
        yield {
            "action": "done",
            "node": None,
            "edge": None,
            "color": None,
            "coloring": {},
            "set_a": [],
            "set_b": [],
            "message": "Đồ thị rỗng — không có đỉnh nào.",
            "is_bipartite": True,
        }
        return {"is_bipartite": True, "coloring": {}, "set_a": [], "set_b": [], "odd_cycle": []}

    yield {
        "action": "init",
        "node": None,
        "edge": None,
        "color": None,
        "coloring": {},
        "set_a": [],
        "set_b": [],
        "message": "Bắt đầu kiểm tra đồ thị hai phía. Phương pháp: Sử dụng thuật toán tô màu xen kẽ Đỏ và Xanh cho các đỉnh kề nhau để kiểm tra xung đột.",
        "is_bipartite": None,
    }

    # Xử lý từng component
    for start in labels:
        if start in coloring:
            continue

        # Component mới
        queue: deque[str] = deque([start])
        coloring[start] = COLOR_A
        parent: dict[str, Optional[str]] = {start: None}

        yield {
            "action": "color",
            "node": start,
            "edge": None,
            "color": COLOR_A,
            "coloring": dict(coloring),
            "set_a": [l for l, c in coloring.items() if c == COLOR_A],
            "set_b": [l for l, c in coloring.items() if c == COLOR_B],
            "message": f"Tô màu đỉnh {start} thành màu Đỏ (đỉnh bắt đầu nhánh liên thông mới).",
            "is_bipartite": None,
        }

        while queue and is_bipartite:
            u = queue.popleft()
            u_color = coloring[u]
            v_color = 1 - u_color  # Màu đối lập

            for v in sorted(graph.neighbors(u)):
                edge = (u, v)
                if v not in coloring:
                    # Chưa tô màu → tô màu đối lập
                    coloring[v] = v_color
                    parent[v] = u
                    queue.append(v)
                    yield {
                        "action": "color",
                        "node": v,
                        "edge": edge,
                        "color": v_color,
                        "coloring": dict(coloring),
                        "set_a": [l for l, c in coloring.items() if c == COLOR_A],
                        "set_b": [l for l, c in coloring.items() if c == COLOR_B],
                        "message": (
                            f"Xét cạnh ({u}→{v}): Đỉnh {v} chưa tô màu → "
                            f"Tô màu {COLOR_NAMES[v_color]} (ngược với {u} đang có màu {COLOR_NAMES[u_color]})."
                        ),
                        "is_bipartite": None,
                    }
                elif coloring[v] == u_color:
                    # Conflict! Hai đỉnh kề có cùng màu → không phải 2 phía
                    is_bipartite = False
                    yield {
                        "action": "conflict",
                        "node": v,
                        "edge": edge,
                        "color": coloring[v],
                        "coloring": dict(coloring),
                        "set_a": [l for l, c in coloring.items() if c == COLOR_A],
                        "set_b": [l for l, c in coloring.items() if c == COLOR_B],
                        "message": (
                            f"Xung đột! Phát hiện cạnh ({u}→{v}) nối 2 đỉnh kề nhau có cùng màu {COLOR_NAMES[u_color]} "
                            f"→ Kết luận đồ thị không phải đồ thị hai phía."
                        ),
                        "is_bipartite": False,
                    }
                    break
                else:
                    yield {
                        "action": "skip",
                        "node": v,
                        "edge": edge,
                        "color": coloring[v],
                        "coloring": dict(coloring),
                        "set_a": [l for l, c in coloring.items() if c == COLOR_A],
                        "set_b": [l for l, c in coloring.items() if c == COLOR_B],
                        "message": (
                            f"Xét cạnh ({u}→{v}): Đỉnh {v} đã được tô màu {COLOR_NAMES[coloring[v]]} từ trước và không bị xung đột màu."
                        ),
                        "is_bipartite": None,
                    }

        if not is_bipartite:
            break

    set_a = [l for l, c in coloring.items() if c == COLOR_A]
    set_b = [l for l, c in coloring.items() if c == COLOR_B]

    if is_bipartite:
        yield {
            "action": "done",
            "node": None,
            "edge": None,
            "color": None,
            "coloring": dict(coloring),
            "set_a": set_a,
            "set_b": set_b,
            "message": (
                f"Đồ thị LÀ đồ thị hai phía! Ta có thể phân chia các đỉnh thành 2 tập độc lập:\n"
                f"- Tập Đỏ: {{{', '.join(sorted(set_a))}}}\n"
                f"- Tập Xanh: {{{', '.join(sorted(set_b))}}}"
            ),
            "is_bipartite": True,
        }
    else:
        yield {
            "action": "done",
            "node": None,
            "edge": None,
            "color": None,
            "coloring": dict(coloring),
            "set_a": set_a,
            "set_b": set_b,
            "message": "Đồ thị KHÔNG phải đồ thị hai phía do tồn tại chu trình có độ dài lẻ (khiến việc tô màu kề nhau bị xung đột).",
            "is_bipartite": False,
        }

    return {
        "is_bipartite": is_bipartite,
        "coloring": coloring,
        "set_a": set_a,
        "set_b": set_b,
        "odd_cycle": odd_cycle,
    }
