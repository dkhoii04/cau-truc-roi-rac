"""
Algorithms package — Các thuật toán đồ thị

Mỗi thuật toán trả về một generator (yield từng bước)
để hỗ trợ animation step-by-step trong UI.

Cấu trúc mỗi bước (step):
    dict với các key tùy thuộc thuật toán, nhưng thường có:
      - "action"  : str  — tên hành động ("visit_node", "visit_edge", ...)
      - "node"    : str  — label đỉnh liên quan (nếu có)
      - "edge"    : tuple(str, str) — (source, target) (nếu có)
      - "message" : str  — thông báo mô tả bước hiện tại
      - "state"   : dict — trạng thái bảng tính toán (tùy thuật toán)
"""
