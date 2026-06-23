"""
algorithms/traversal.py
=======================
Thuật toán duyệt đồ thị:
  - BFS (Breadth-First Search) — Duyệt theo chiều rộng
  - DFS (Depth-First Search)   — Duyệt theo chiều sâu

Mỗi hàm là một generator yield từng bước dưới dạng dict,
phục vụ animation step-by-step trong UI.

Cấu trúc mỗi step dict:
  {
    "action"  : "enqueue" | "dequeue" | "visit" | "push" | "pop" | "skip",
    "node"    : str,            # Đỉnh đang xét
    "edge"    : (str, str),     # Cạnh đang xét (source, target)
    "queue"   : list[str],      # Trạng thái hàng đợi/ngăn xếp hiện tại
    "visited" : list[str],      # Thứ tự các đỉnh đã duyệt
    "message" : str,            # Mô tả bước
  }
"""

from __future__ import annotations

from collections import deque
from typing import Generator, Optional

from core.graph import Graph


# ---------------------------------------------------------------------------
# Kiểu dữ liệu bước
# ---------------------------------------------------------------------------

Step = dict  # Alias dễ đọc


# ---------------------------------------------------------------------------
# BFS — Duyệt theo chiều rộng
# ---------------------------------------------------------------------------

def bfs(graph: Graph, start: str) -> Generator[Step, None, list[str]]:
    """
    Duyệt BFS từ đỉnh `start`.

    Yield mỗi bước xử lý.
    Trả về danh sách thứ tự duyệt khi kết thúc.

    Thuật toán:
      1. Enqueue(start), đánh dấu visited
      2. Lặp:
         a. Dequeue đỉnh u
         b. Yield thông báo "visit u"
         c. Với mỗi neighbor v chưa visited:
            - Yield "enqueue v"
            - Enqueue(v), đánh dấu visited
      3. Kết thúc khi queue rỗng
    """
    if not graph.has_node(start):
        return []

    visited: set[str] = set()
    order: list[str] = []
    queue: deque[str] = deque()

    # Bước khởi đầu
    visited.add(start)
    queue.append(start)

    yield {
        "action": "enqueue",
        "node": start,
        "edge": None,
        "queue": list(queue),
        "visited": list(order),
        "message": f"Bắt đầu duyệt từ {start}. Đưa {start} vào hàng đợi (Queue) để chuẩn bị xét.",
    }

    while queue:
        u = queue.popleft()
        order.append(u)

        yield {
            "action": "visit",
            "node": u,
            "edge": None,
            "queue": list(queue),
            "visited": list(order),
            "message": f"Lấy {u} ra khỏi hàng đợi. Duyệt đỉnh {u} và đưa vào danh sách kết quả.",
        }

        for v in sorted(graph.neighbors(u)):
            edge = (u, v)
            if v not in visited:
                visited.add(v)
                queue.append(v)
                yield {
                    "action": "enqueue",
                    "node": v,
                    "edge": edge,
                    "queue": list(queue),
                    "visited": list(order),
                    "message": f"Xét đỉnh kề {v} của {u} (chưa thăm): Đưa {v} vào hàng đợi.",
                }
            else:
                yield {
                    "action": "skip",
                    "node": v,
                    "edge": edge,
                    "queue": list(queue),
                    "visited": list(order),
                    "message": f"Xét đỉnh kề {v} của {u}: Đỉnh {v} đã được duyệt hoặc đang trong hàng đợi nên bỏ qua.",
                }

    yield {
        "action": "done",
        "node": None,
        "edge": None,
        "queue": [],
        "visited": list(order),
        "message": f"Hàng đợi rỗng. BFS hoàn tất. Thứ tự duyệt các đỉnh: {' → '.join(order)}",
    }

    return order


# ---------------------------------------------------------------------------
# DFS — Duyệt theo chiều sâu (iterative, dùng ngăn xếp)
# ---------------------------------------------------------------------------

def dfs(graph: Graph, start: str) -> Generator[Step, None, list[str]]:
    """
    Duyệt DFS từ đỉnh `start` (triển khai iterative với ngăn xếp).

    Yield mỗi bước xử lý.
    Trả về danh sách thứ tự duyệt.

    Thuật toán:
      1. Push(start)
      2. Lặp:
         a. Pop đỉnh u
         b. Nếu u chưa visited:
            - Đánh dấu visited, Yield "visit u"
            - Với mỗi neighbor v (theo thứ tự ngược để đảm bảo thứ tự tự nhiên):
              Push(v)
      3. Kết thúc khi stack rỗng
    """
    if not graph.has_node(start):
        return []

    visited: set[str] = set()
    order: list[str] = []
    stack: list[str] = [start]

    yield {
        "action": "push",
        "node": start,
        "edge": None,
        "queue": list(stack),
        "visited": list(order),
        "message": f"Bắt đầu duyệt từ {start}. Đẩy {start} vào ngăn xếp (Stack) để chuẩn bị xét.",
    }

    while stack:
        u = stack.pop()

        if u in visited:
            yield {
                "action": "skip",
                "node": u,
                "edge": None,
                "queue": list(stack),
                "visited": list(order),
                "message": f"Đỉnh {u} đã được duyệt qua trước đó. Bỏ qua.",
            }
            continue

        visited.add(u)
        order.append(u)

        yield {
            "action": "visit",
            "node": u,
            "edge": None,
            "queue": list(stack),
            "visited": list(order),
            "message": f"Lấy {u} ra từ ngăn xếp. Duyệt đỉnh {u} và đưa vào danh sách kết quả.",
        }

        # Đẩy theo thứ tự ngược để xử lý theo thứ tự tự nhiên
        for v in sorted(graph.neighbors(u), reverse=True):
            if v not in visited:
                stack.append(v)
                yield {
                    "action": "push",
                    "node": v,
                    "edge": (u, v),
                    "queue": list(stack),
                    "visited": list(order),
                    "message": f"Xét đỉnh kề {v} của {u} (chưa thăm): Đẩy {v} vào ngăn xếp để ưu tiên duyệt sâu tiếp theo.",
                }

    yield {
        "action": "done",
        "node": None,
        "edge": None,
        "queue": [],
        "visited": list(order),
        "message": f"Ngăn xếp rỗng. DFS hoàn tất. Thứ tự duyệt các đỉnh: {' → '.join(order)}",
    }

    return order


# ---------------------------------------------------------------------------
# DFS đệ quy (dùng nội bộ bởi một số thuật toán khác)
# ---------------------------------------------------------------------------

def dfs_recursive(graph: Graph, start: str,
                   visited: Optional[set[str]] = None) -> list[str]:
    """
    DFS đệ quy — không yield, dùng nội bộ.
    Trả về danh sách đỉnh được duyệt theo thứ tự DFS.
    """
    if visited is None:
        visited = set()
    visited.add(start)
    order = [start]
    for v in sorted(graph.neighbors(start)):
        if v not in visited:
            order.extend(dfs_recursive(graph, v, visited))
    return order


# ---------------------------------------------------------------------------
# BFS dùng nội bộ (không yield)
# ---------------------------------------------------------------------------

def bfs_plain(graph: Graph, start: str) -> list[str]:
    """
    BFS đơn giản — không yield, dùng nội bộ.
    Trả về danh sách đỉnh theo thứ tự BFS từ `start`.
    """
    if not graph.has_node(start):
        return []
    visited: set[str] = {start}
    queue: deque[str] = deque([start])
    order: list[str] = []
    while queue:
        u = queue.popleft()
        order.append(u)
        for v in sorted(graph.neighbors(u)):
            if v not in visited:
                visited.add(v)
                queue.append(v)
    return order
