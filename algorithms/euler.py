"""
algorithms/euler.py
====================
Thuật toán tìm đường/chu trình Euler:
  - Fleury     — Duyệt từng cạnh, ưu tiên không đi qua cạnh cầu
  - Hierholzer — Hiệu quả hơn, dùng ngăn xếp, ghép các chu trình con

Định nghĩa:
  - Đường Euler: Đường đi qua tất cả cạnh đúng một lần (không cần về điểm đầu)
  - Chu trình Euler: Đường Euler bắt đầu và kết thúc cùng đỉnh

Điều kiện tồn tại:
  Đồ thị vô hướng:
    - Chu trình Euler: Tất cả đỉnh có bậc chẵn (đồ thị liên thông)
    - Đường Euler: Đúng 2 đỉnh có bậc lẻ (đồ thị liên thông)
  Đồ thị có hướng:
    - Chu trình Euler: Mọi đỉnh: bậc_vào = bậc_ra
    - Đường Euler: Đúng 1 đỉnh có bậc_ra - bậc_vào = 1 (điểm đầu),
                   đúng 1 đỉnh có bậc_vào - bậc_ra = 1 (điểm cuối)

Cấu trúc step dict:
  {
    "action"   : "choose_edge" | "traverse" | "backtrack" | "merge" | "done",
    "node"     : str,
    "edge"     : (str, str),
    "path"     : list[str],   # Đường đi hiện tại
    "message"  : str,
  }
"""

from __future__ import annotations

from typing import Generator, Optional

from core.graph import Graph


Step = dict


# ---------------------------------------------------------------------------
# Kiểm tra điều kiện Euler
# ---------------------------------------------------------------------------

def check_euler_conditions(graph: Graph) -> dict:
    """
    Kiểm tra điều kiện tồn tại đường/chu trình Euler.

    Trả về dict:
    {
        "has_euler_circuit": bool,
        "has_euler_path": bool,
        "start_node": str | None,   # Đỉnh bắt đầu đề xuất
        "reason": str               # Giải thích
    }
    """
    if graph.node_count == 0:
        return {"has_euler_circuit": False, "has_euler_path": False,
                "start_node": None, "reason": "Đồ thị rỗng"}

    if not graph.directed:
        # Đồ thị vô hướng
        odd_degree_nodes = [n.label for n in graph.nodes
                            if graph.degree(n.label) % 2 == 1]
        n_odd = len(odd_degree_nodes)

        if n_odd == 0:
            return {
                "has_euler_circuit": True,
                "has_euler_path": True,
                "start_node": graph.nodes[0].label,
                "reason": "Tất cả đỉnh có bậc chẵn → có chu trình Euler",
            }
        elif n_odd == 2:
            return {
                "has_euler_circuit": False,
                "has_euler_path": True,
                "start_node": odd_degree_nodes[0],
                "reason": f"Đúng 2 đỉnh bậc lẻ ({odd_degree_nodes[0]}, {odd_degree_nodes[1]}) → có đường Euler",
            }
        else:
            return {
                "has_euler_circuit": False,
                "has_euler_path": False,
                "start_node": None,
                "reason": f"Có {n_odd} đỉnh bậc lẻ → không có đường/chu trình Euler",
            }
    else:
        # Đồ thị có hướng
        unbalanced_out: list[str] = []  # out - in = 1
        unbalanced_in: list[str] = []   # in - out = 1
        invalid: bool = False

        for n in graph.nodes:
            lbl = n.label
            diff = graph.out_degree(lbl) - graph.in_degree(lbl)
            if diff == 1:
                unbalanced_out.append(lbl)
            elif diff == -1:
                unbalanced_in.append(lbl)
            elif diff != 0:
                invalid = True
                break

        if not invalid and len(unbalanced_out) == 0 and len(unbalanced_in) == 0:
            return {
                "has_euler_circuit": True,
                "has_euler_path": True,
                "start_node": graph.nodes[0].label,
                "reason": "Mọi đỉnh: bậc_ra = bậc_vào → có chu trình Euler",
            }
        elif (not invalid and
              len(unbalanced_out) == 1 and len(unbalanced_in) == 1):
            return {
                "has_euler_circuit": False,
                "has_euler_path": True,
                "start_node": unbalanced_out[0],
                "reason": (
                    f"Đỉnh {unbalanced_out[0]}: bậc_ra - bậc_vào = 1 → điểm đầu; "
                    f"Đỉnh {unbalanced_in[0]}: bậc_vào - bậc_ra = 1 → điểm cuối"
                ),
            }
        else:
            return {
                "has_euler_circuit": False,
                "has_euler_path": False,
                "start_node": None,
                "reason": "Không thỏa điều kiện Euler (bậc không cân bằng)",
            }


# ---------------------------------------------------------------------------
# Phát hiện cầu (Bridge) — Dùng cho Fleury
# ---------------------------------------------------------------------------

def _is_bridge(graph: Graph, u: str, v: str,
                remaining_edges: set[tuple[str, str]]) -> bool:
    """
    Kiểm tra xem cạnh (u, v) có phải là cầu trong đồ thị con
    được tạo bởi `remaining_edges` không.
    Dùng BFS/DFS đếm số đỉnh có thể đến từ u.
    """
    # Đếm số đỉnh có thể đến từ u (trước khi xóa cạnh)
    def count_reachable(start: str, edges: set[tuple[str, str]]) -> int:
        visited = {start}
        stack = [start]
        while stack:
            cur = stack.pop()
            for a, b in edges:
                if a == cur and b not in visited:
                    visited.add(b)
                    stack.append(b)
                if not graph.directed and b == cur and a not in visited:
                    visited.add(a)
                    stack.append(a)
        return len(visited)

    before = count_reachable(u, remaining_edges)
    reduced = remaining_edges - {(u, v)}
    if not graph.directed:
        reduced = reduced - {(v, u)}
    after = count_reachable(u, reduced)

    return after < before


# ---------------------------------------------------------------------------
# Fleury
# ---------------------------------------------------------------------------

def fleury(graph: Graph, start: str | None = None) -> Generator[Step, None, dict]:
    """
    Thuật toán Fleury tìm đường/chu trình Euler.

    Tại mỗi bước:
    - Chọn cạnh kề không phải cầu (trừ khi bắt buộc).
    - Duyệt cạnh đó, xóa khỏi đồ thị đang xét.

    Yield mỗi bước.
    Trả về dict: {"path": list[str], "is_circuit": bool}
    """
    conditions = check_euler_conditions(graph)

    if not conditions["has_euler_path"]:
        yield {
            "action": "error",
            "node": None,
            "edge": None,
            "path": [],
            "message": f"❌ Fleury: {conditions['reason']}",
        }
        return {"path": [], "is_circuit": False}

    if start is None:
        start = conditions["start_node"] or graph.nodes[0].label

    # Tập cạnh còn lại (có thể duyệt)
    remaining: set[tuple[str, str]] = set()
    for e in graph.edges:
        remaining.add((e.source, e.target))
        if not graph.directed:
            remaining.add((e.target, e.source))

    path: list[str] = [start]
    current = start

    yield {
        "action": "init",
        "node": start,
        "edge": None,
        "path": list(path),
        "message": (
            f"Bắt đầu Fleury từ đỉnh {start}. Nguyên tắc: Lần lượt chọn các cạnh chưa đi để duyệt, "
            f"ưu tiên chọn cạnh không phải cầu (cầu là cạnh duy nhất nối giữa các thành phần liên thông, "
            f"nếu cắt đi sẽ làm đồ thị bị phân mảnh)."
        ),
    }

    while True:
        # Tìm các cạnh kề còn lại từ đỉnh hiện tại
        available = [(current, v) for (u, v) in remaining if u == current]
        if not available:
            break

        # Ưu tiên chọn cạnh không phải cầu
        chosen: Optional[tuple[str, str]] = None

        if len(available) == 1:
            chosen = available[0]
            is_bridge_choice = True
        else:
            for edge_candidate in available:
                u, v = edge_candidate
                if not _is_bridge(graph, u, v, remaining):
                    chosen = edge_candidate
                    is_bridge_choice = False
                    break
            if chosen is None:
                chosen = available[0]
                is_bridge_choice = True

        u, v = chosen
        bridge_note = " (cầu — bắt buộc đi)" if is_bridge_choice else ""

        yield {
            "action": "choose_edge",
            "node": current,
            "edge": chosen,
            "path": list(path),
            "message": (
                f"Tại đỉnh {current}: Chọn đi qua cạnh ({u}→{v}){bridge_note}."
            ),
        }

        # Đi theo cạnh
        remaining.discard((u, v))
        if not graph.directed:
            remaining.discard((v, u))
        path.append(v)
        current = v

        yield {
            "action": "traverse",
            "node": v,
            "edge": (u, v),
            "path": list(path),
            "message": (
                f"Đi dọc theo cạnh ({u}→{v}). Loại bỏ cạnh này khỏi danh sách cạnh chưa đi. "
                f"Đỉnh hiện tại chuyển sang {v}. Đường đi Euler hiện tại: {' → '.join(path)}."
            ),
        }

    is_circuit = path[0] == path[-1] if len(path) > 1 else False
    path_str = " → ".join(path)
    yield {
        "action": "done",
        "node": path[-1] if path else None,
        "edge": None,
        "path": list(path),
        "message": (
            f"Thuật toán Fleury hoàn tất!\n"
            f"Tìm được {'chu trình Euler' if is_circuit else 'đường đi Euler'} là: {path_str}"
        ),
    }

    return {"path": path, "is_circuit": is_circuit}


# ---------------------------------------------------------------------------
# Hierholzer
# ---------------------------------------------------------------------------

def hierholzer(graph: Graph, start: str | None = None) -> Generator[Step, None, dict]:
    """
    Thuật toán Hierholzer tìm chu trình/đường đi Euler hiệu quả.

    Thuật toán:
    1. Dùng ngăn xếp, bắt đầu từ đỉnh start
    2. Duyệt các cạnh đến khi kẹt (không còn cạnh kề)
    3. Đỉnh kẹt được đưa vào kết quả
    4. Lùi lại (pop stack) tìm đỉnh còn cạnh chưa duyệt → lặp lại

    Yield mỗi bước.
    Trả về dict: {"path": list[str], "is_circuit": bool}
    """
    conditions = check_euler_conditions(graph)

    if not conditions["has_euler_path"]:
        yield {
            "action": "error",
            "node": None,
            "edge": None,
            "path": [],
            "stack": [],
            "circuit": [],
            "message": f"❌ Hierholzer: {conditions['reason']}",
        }
        return {"path": [], "is_circuit": False}

    if start is None:
        start = conditions["start_node"] or graph.nodes[0].label

    # Danh sách cạnh kề còn lại (mutable)
    adj: dict[str, list[str]] = {}
    for node in graph.nodes:
        adj[node.label] = sorted(graph.neighbors(node.label))

    stack: list[str] = [start]
    circuit: list[str] = []

    yield {
        "action": "init",
        "node": start,
        "edge": None,
        "path": [],
        "stack": list(stack),
        "circuit": list(circuit),
        "message": (
            f"Bắt đầu Hierholzer từ đỉnh {start}. Ý tưởng: Sử dụng ngăn xếp (Stack) để duyệt tìm chu trình, "
            f"khi bị kẹt (không còn đường đi tiếp) sẽ lùi lại và ghép các chu trình con lại với nhau."
        ),
    }

    while stack:
        v = stack[-1]  # Xem đỉnh đầu ngăn xếp (không pop)

        if adj[v]:
            # Còn cạnh → đi theo cạnh đó
            u = v
            w = adj[v].pop(0)  # Lấy cạnh đầu tiên
            if not graph.directed:
                # Xóa cạnh ngược
                if u in adj.get(w, []):
                    adj[w].remove(u)

            stack.append(w)

            yield {
                "action": "traverse",
                "node": w,
                "edge": (u, w),
                "path": [],
                "stack": list(stack),
                "circuit": list(circuit),
                "message": (
                    f"Từ đỉnh {u}, đi tiếp sang đỉnh {w} theo cạnh chưa duyệt. Đẩy {w} vào ngăn xếp (Stack)."
                ),
            }
        else:
            # Kẹt → đỉnh này là phần của chu trình → đưa vào kết quả
            stuck = stack.pop()
            circuit.append(stuck)

            yield {
                "action": "backtrack",
                "node": stuck,
                "edge": None,
                "path": [],
                "stack": list(stack),
                "circuit": list(circuit),
                "message": (
                    f"Đỉnh {stuck} không còn cạnh kề nào chưa duyệt (bị kẹt). "
                    f"Lấy {stuck} ra khỏi ngăn xếp và ghi nhận vào kết quả."
                ),
            }

    # Đảo ngược để có thứ tự đúng
    circuit.reverse()
    is_circuit = circuit[0] == circuit[-1] if len(circuit) > 1 else False
    path_str = " → ".join(circuit)

    yield {
        "action": "done",
        "node": circuit[-1] if circuit else None,
        "edge": None,
        "path": list(circuit),
        "stack": [],
        "circuit": list(circuit),
        "message": (
            f"Thuật toán Hierholzer hoàn tất!\n"
            f"Tìm được {'chu trình Euler' if is_circuit else 'đường đi Euler'} là: {path_str}"
        ),
    }

    return {"path": circuit, "is_circuit": is_circuit}
