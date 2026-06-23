"""
core/graph_io.py
================
Các hàm lưu và đọc đồ thị từ nhiều nguồn:
  - Chuỗi văn bản (dạng "A B 5" mỗi dòng)
  - File JSON
  - File TXT (danh sách cạnh)
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Union

from .graph import Graph


# ---------------------------------------------------------------------------
# Hằng số
# ---------------------------------------------------------------------------

_SUPPORTED_EXTENSIONS = {".json", ".txt"}


# ---------------------------------------------------------------------------
# Nhập từ chuỗi văn bản
# ---------------------------------------------------------------------------

def parse_text_input(text: str, graph: Graph) -> list[str]:
    """
    Phân tích chuỗi văn bản nhập từ ô text box và thêm vào đồ thị.

    Mỗi dòng có thể theo một trong các định dạng:
      - "A B 5"       → cạnh A→B trọng số 5
      - "A B"         → cạnh A→B trọng số 1 (mặc định)
      - "A"           → chỉ thêm đỉnh A (không có cạnh)
      - "#..."        → dòng chú thích, bỏ qua
      - ""            → dòng trống, bỏ qua

    Trả về: danh sách các thông báo lỗi (nếu có).
    """
    errors: list[str] = []
    for lineno, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) == 1:
            # Chỉ thêm đỉnh
            graph.add_node(parts[0])
        elif len(parts) == 2:
            # Cạnh không trọng số
            graph.add_edge(parts[0], parts[1], weight=1.0)
        elif len(parts) == 3:
            # Cạnh có trọng số
            try:
                w = float(parts[2])
            except ValueError:
                errors.append(f"Dòng {lineno}: Trọng số không hợp lệ '{parts[2]}'")
                continue
            graph.add_edge(parts[0], parts[1], weight=w)
        else:
            errors.append(f"Dòng {lineno}: Định dạng không hợp lệ '{line}'")
    return errors


# ---------------------------------------------------------------------------
# Lưu đồ thị
# ---------------------------------------------------------------------------

def save_graph(graph: Graph, filepath: Union[str, Path]) -> None:
    """
    Lưu đồ thị xuống file.
    Định dạng tự động theo đuôi file:
      - .json → JSON đầy đủ (nodes + edges + metadata)
      - .txt  → danh sách cạnh dạng văn bản
    """
    path = Path(filepath)
    if path.suffix.lower() == ".json":
        _save_json(graph, path)
    elif path.suffix.lower() == ".txt":
        _save_txt(graph, path)
    else:
        raise ValueError(f"Định dạng file không được hỗ trợ: '{path.suffix}'. "
                         f"Chỉ hỗ trợ: {_SUPPORTED_EXTENSIONS}")


def _save_json(graph: Graph, path: Path) -> None:
    """Lưu đồ thị dưới dạng JSON đầy đủ, bảo toàn tọa độ đỉnh."""
    data = {
        "metadata": {
            "directed": graph.directed,
            "weighted": graph.weighted,
        },
        "nodes": [
            {"label": n.label, "x": n.x, "y": n.y}
            for n in graph.nodes
        ],
        "edges": [
            {"source": e.source, "target": e.target, "weight": e.weight}
            for e in graph.edges
        ],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _save_txt(graph: Graph, path: Path) -> None:
    """Lưu đồ thị dưới dạng danh sách cạnh văn bản."""
    lines: list[str] = []
    lines.append(f"# directed={graph.directed} weighted={graph.weighted}")
    lines.append(f"# nodes: {graph.node_count}  edges: {graph.edge_count}")
    lines.append("")

    # Đỉnh không có cạnh
    node_labels_in_edges: set[str] = set()
    for e in graph.edges:
        node_labels_in_edges.add(e.source)
        node_labels_in_edges.add(e.target)
    for node in graph.nodes:
        if node.label not in node_labels_in_edges:
            lines.append(node.label)

    # Danh sách cạnh
    if graph.weighted:
        for e in graph.edges:
            lines.append(f"{e.source} {e.target} {e.weight:g}")
    else:
        for e in graph.edges:
            lines.append(f"{e.source} {e.target}")

    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


# ---------------------------------------------------------------------------
# Đọc đồ thị
# ---------------------------------------------------------------------------

def load_graph(filepath: Union[str, Path]) -> Graph:
    """
    Đọc đồ thị từ file.
    Tự động nhận diện định dạng theo đuôi file.
    """
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Không tìm thấy file: '{path}'")
    if path.suffix.lower() == ".json":
        return _load_json(path)
    elif path.suffix.lower() == ".txt":
        return _load_txt(path)
    else:
        raise ValueError(f"Định dạng file không được hỗ trợ: '{path.suffix}'")


def _load_json(path: Path) -> Graph:
    """Đọc đồ thị từ file JSON."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    meta = data.get("metadata", {})
    graph = Graph(
        directed=meta.get("directed", False),
        weighted=meta.get("weighted", False),
    )

    for node_data in data.get("nodes", []):
        graph.add_node(
            label=node_data["label"],
            x=node_data.get("x", 0.0),
            y=node_data.get("y", 0.0),
        )

    for edge_data in data.get("edges", []):
        graph.add_edge(
            source=edge_data["source"],
            target=edge_data["target"],
            weight=edge_data.get("weight", 1.0),
        )

    return graph


def _load_txt(path: Path) -> Graph:
    """
    Đọc đồ thị từ file TXT.
    Tự động nhận diện metadata từ dòng comment:
      # directed=True weighted=True
    """
    directed = False
    weighted = False

    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    # Tìm metadata từ dòng comment đầu tiên
    meta_match = re.search(
        r"#.*directed\s*=\s*(True|False).*weighted\s*=\s*(True|False)",
        content,
        re.IGNORECASE,
    )
    if meta_match:
        directed = meta_match.group(1).lower() == "true"
        weighted = meta_match.group(2).lower() == "true"

    graph = Graph(directed=directed, weighted=weighted)
    parse_text_input(content, graph)
    return graph


# ---------------------------------------------------------------------------
# Nhập từ ma trận kề (chuỗi văn bản)
# ---------------------------------------------------------------------------

def parse_adjacency_matrix(text: str, labels: list[str],
                            directed: bool = False,
                            weighted: bool = True) -> Graph:
    """
    Phân tích ma trận kề từ chuỗi văn bản (các số cách nhau bởi khoảng trắng).

    Ví dụ (ma trận 3x3):
        0 5 0
        5 0 3
        0 3 0

    Tham số:
        text    — chuỗi ma trận
        labels  — danh sách label đỉnh theo thứ tự hàng/cột
        directed, weighted — thuộc tính đồ thị
    """
    rows = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        rows.append([float(v) for v in parts])

    n = len(labels)
    if len(rows) != n:
        raise ValueError(f"Ma trận cần {n} hàng, nhận được {len(rows)}")
    for i, row in enumerate(rows):
        if len(row) != n:
            raise ValueError(f"Hàng {i+1}: cần {n} phần tử, nhận được {len(row)}")

    graph = Graph(directed=directed, weighted=weighted)
    for lbl in labels:
        graph.add_node(lbl)

    for i in range(n):
        for j in range(n):
            if rows[i][j] != 0:
                if not directed and j < i:
                    continue  # Tránh thêm cạnh 2 lần cho đồ thị vô hướng
                graph.add_edge(labels[i], labels[j], weight=rows[i][j])

    return graph
