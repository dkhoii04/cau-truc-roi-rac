"""
ui/graph_edge_item.py  (v2 — Light Mode)
==========================================
QGraphicsItem cho một cạnh trong đồ thị.
- Đồ thị có hướng: mũi tên ở đầu cuối
- Label trọng số ở giữa cạnh
- Màu sắc theo trạng thái animation (light mode)
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from PyQt6.QtCore import QLineF, QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush, QColor, QFont, QPainter, QPen, QPolygonF,
)
from PyQt6.QtWidgets import (
    QGraphicsItem,
    QStyleOptionGraphicsItem,
    QWidget,
)

if TYPE_CHECKING:
    from ui.graph_node_item import GraphNodeItem


# ---------------------------------------------------------------------------
# Màu sắc Light Mode
# ---------------------------------------------------------------------------

EDGE_COLORS: dict[str, dict] = {
    "default":   {"color": "#95A5A6", "width": 2.0},
    "visited":   {"color": "#27AE60", "width": 2.5},
    "path":      {"color": "#E74C3C", "width": 3.5},
    "tree":      {"color": "#1ABC9C", "width": 3.5},
    "flow":      {"color": "#8E44AD", "width": 3.0},
    "augment":   {"color": "#F39C12", "width": 3.0},
    "bridge":    {"color": "#C0392B", "width": 3.0},
    "highlight": {"color": "#E67E22", "width": 3.0},
    "rejected":  {"color": "#BDC3C7", "width": 1.5},
}

ARROW_SIZE = 13
NODE_RADIUS = 22


class GraphEdgeItem(QGraphicsItem):
    """QGraphicsItem vẽ một cạnh đồ thị — Light Mode."""

    def __init__(self, source_item: "GraphNodeItem",
                 target_item: "GraphNodeItem",
                 weight: float = 1.0,
                 directed: bool = False,
                 weighted: bool = False) -> None:
        super().__init__()
        self.source_item = source_item
        self.target_item = target_item
        self.weight = weight
        self.directed = directed
        self.weighted = weighted
        self._state = "default"
        self._hovered = False

        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, False)
        self.setZValue(1)
        self.setAcceptHoverEvents(True)

    # ------------------------------------------------------------------
    # State
    # ------------------------------------------------------------------

    def set_state(self, state: str) -> None:
        self._state = state if state in EDGE_COLORS else "default"
        self.update()

    def get_state(self) -> str:
        return self._state

    def _get_pen(self) -> QPen:
        style = EDGE_COLORS.get(self._state, EDGE_COLORS["default"])
        color = QColor(style["color"])
        width = style["width"]
        if self._hovered:
            color = color.darker(120)
            width += 1
        pen = QPen(color, width)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        return pen

    # ------------------------------------------------------------------
    # Geometry
    # ------------------------------------------------------------------

    def update_position(self) -> None:
        self.prepareGeometryChange()
        self.update()

    def _get_endpoints(self) -> tuple[QPointF, QPointF]:
        """Tính điểm đầu/cuối cạnh (offset ra khỏi mép node)."""
        src = self.source_item.center_pos()
        tgt = self.target_item.center_pos()
        line = QLineF(src, tgt)
        length = line.length()
        if length < 1e-6:
            return src, tgt
        dx, dy = line.dx() / length, line.dy() / length
        r = NODE_RADIUS + 2
        p1 = QPointF(src.x() + dx * r, src.y() + dy * r)
        p2 = QPointF(tgt.x() - dx * r, tgt.y() - dy * r)
        return p1, p2

    def boundingRect(self) -> QRectF:
        p1, p2 = self._get_endpoints()
        extra = ARROW_SIZE + 20
        return QRectF(p1, p2).normalized().adjusted(-extra, -extra, extra, extra)

    # ------------------------------------------------------------------
    # Paint
    # ------------------------------------------------------------------

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem,
              widget: QWidget | None = None) -> None:
        if self.source_item is self.target_item:
            return
        p1, p2 = self._get_endpoints()
        line = QLineF(p1, p2)
        if line.length() < 1e-6:
            return

        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = self._get_pen()
        painter.setPen(pen)
        painter.drawLine(line)

        if self.directed:
            self._draw_arrow(painter, line, pen)
        if self.weighted:
            self._draw_weight_label(painter, p1, p2)

    def _draw_arrow(self, painter: QPainter, line: QLineF, pen: QPen) -> None:
        angle = math.atan2(-line.dy(), line.dx())
        tip = line.p2()
        sz = ARROW_SIZE
        # Đảo ngược dấu cộng thành trừ để mũi tên hướng về phía sau mép đỉnh
        p1 = tip - QPointF(math.cos(angle - math.pi / 6) * sz,
                            -math.sin(angle - math.pi / 6) * sz)
        p2 = tip - QPointF(math.cos(angle + math.pi / 6) * sz,
                            -math.sin(angle + math.pi / 6) * sz)
        style = EDGE_COLORS.get(self._state, EDGE_COLORS["default"])
        color = QColor(style["color"])
        painter.setBrush(QBrush(color))
        painter.setPen(QPen(color, 1))
        painter.drawPolygon(QPolygonF([tip, p1, p2]))

    def _draw_weight_label(self, painter: QPainter,
                            p1: QPointF, p2: QPointF) -> None:
        mid_x = (p1.x() + p2.x()) / 2
        mid_y = (p1.y() + p2.y()) / 2

        weight_str = f"{self.weight:g}"
        font = QFont("Segoe UI", 8, QFont.Weight.Bold)
        painter.setFont(font)
        fm = painter.fontMetrics()

        tw = fm.horizontalAdvance(weight_str) + 8
        th = fm.height() + 4
        rect = QRectF(mid_x - tw / 2, mid_y - th / 2, tw, th)

        # Nền trắng với border màu cạnh
        style = EDGE_COLORS.get(self._state, EDGE_COLORS["default"])
        border_color = QColor(style["color"])
        painter.setBrush(QBrush(QColor(255, 255, 255, 230)))
        painter.setPen(QPen(border_color, 1))
        painter.drawRoundedRect(rect, 4, 4)

        painter.setPen(QPen(border_color.darker(130)))
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, weight_str)

    # ------------------------------------------------------------------
    # Hover
    # ------------------------------------------------------------------

    def hoverEnterEvent(self, event) -> None:
        self._hovered = True
        self.update()
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event) -> None:
        self._hovered = False
        self.update()
        super().hoverLeaveEvent(event)

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def source_label(self) -> str:
        return self.source_item.label

    @property
    def target_label(self) -> str:
        return self.target_item.label

    def __repr__(self) -> str:
        return f"GraphEdgeItem({self.source_label}→{self.target_label}, w={self.weight})"
