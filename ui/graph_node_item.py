"""
ui/graph_node_item.py  (v2 — Light Mode)
=========================================
QGraphicsEllipseItem đại diện cho một đỉnh trong đồ thị.

Tính năng:
  - Hiển thị nhãn đỉnh ở giữa hình tròn
  - Kéo thả di chuyển (ItemIsMovable)
  - Thay đổi màu sắc theo trạng thái animation
  - Hover effect + drop shadow
  - Phát callback khi click / di chuyển
"""

from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush, QColor, QFont, QPainter, QPen,
    QRadialGradient,
)
from PyQt6.QtWidgets import (
    QGraphicsDropShadowEffect,
    QGraphicsEllipseItem,
    QGraphicsItem,
    QGraphicsSceneHoverEvent,
    QGraphicsSceneMouseEvent,
    QStyleOptionGraphicsItem,
    QWidget,
)


# ---------------------------------------------------------------------------
# Màu sắc Light Mode theo trạng thái
# ---------------------------------------------------------------------------

NODE_COLORS: dict[str, dict] = {
    "default":   {"fill": "#4A90D9", "border": "#2171C7", "text": "#FFFFFF", "shadow": "#4A90D9"},
    "visited":   {"fill": "#27AE60", "border": "#1E8449", "text": "#FFFFFF", "shadow": "#27AE60"},
    "current":   {"fill": "#F39C12", "border": "#D68910", "text": "#FFFFFF", "shadow": "#F39C12"},
    "path":      {"fill": "#E74C3C", "border": "#C0392B", "text": "#FFFFFF", "shadow": "#E74C3C"},
    "settled":   {"fill": "#8E44AD", "border": "#6C3483", "text": "#FFFFFF", "shadow": "#8E44AD"},
    "set_a":     {"fill": "#E74C3C", "border": "#C0392B", "text": "#FFFFFF", "shadow": "#E74C3C"},
    "set_b":     {"fill": "#16A085", "border": "#0E6655", "text": "#FFFFFF", "shadow": "#16A085"},
    "mst":       {"fill": "#1ABC9C", "border": "#148F77", "text": "#FFFFFF", "shadow": "#1ABC9C"},
    "highlight": {"fill": "#E67E22", "border": "#CA6F1E", "text": "#FFFFFF", "shadow": "#E67E22"},
    "source":    {"fill": "#2980B9", "border": "#1A5276", "text": "#FFFFFF", "shadow": "#2980B9"},
    "sink":      {"fill": "#C0392B", "border": "#922B21", "text": "#FFFFFF", "shadow": "#C0392B"},
    "selected":  {"fill": "#F1C40F", "border": "#D4AC0D", "text": "#2C3E50", "shadow": "#F1C40F"},
}

NODE_RADIUS = 22


class GraphNodeItem(QGraphicsEllipseItem):
    """
    QGraphicsEllipseItem cho một đỉnh đồ thị — Light Mode.
    """

    def __init__(self, label: str, x: float, y: float,
                 canvas=None) -> None:
        r = NODE_RADIUS
        super().__init__(-r, -r, 2 * r, 2 * r)

        self.label = label
        self._canvas = canvas
        self._state = "default"
        self._hovered = False

        self.setPos(x, y)

        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)
        self.setAcceptHoverEvents(True)
        self.setZValue(10)  # Nodes trên edges

        self.setToolTip(f"Đỉnh: {label}\nKéo để di chuyển\nChuột phải để thêm cạnh / xóa")

        # Shadow effect
        self._shadow = QGraphicsDropShadowEffect()
        self._shadow.setBlurRadius(12)
        self._shadow.setOffset(0, 2)
        self._shadow.setColor(QColor(0, 0, 0, 60))
        self.setGraphicsEffect(self._shadow)

        self._apply_colors()

    # ------------------------------------------------------------------
    # Màu sắc
    # ------------------------------------------------------------------

    def set_state(self, state: str) -> None:
        if state not in NODE_COLORS:
            state = "default"
        self._state = state
        self._apply_colors()
        self.update()

    def get_state(self) -> str:
        return self._state

    def _apply_colors(self) -> None:
        colors = NODE_COLORS.get(self._state, NODE_COLORS["default"])
        fill = QColor(colors["fill"])
        border = QColor(colors["border"])

        if self._hovered:
            fill = fill.lighter(115)

        pen_width = 3 if (self.isSelected() or self._state == "selected") else 2
        self.setPen(QPen(border, pen_width))
        self.setBrush(QBrush(fill))

        # Update shadow color
        if self._shadow:
            shadow_c = QColor(colors["shadow"])
            shadow_c.setAlpha(80 if self._hovered else 50)
            self._shadow.setColor(shadow_c)
            self._shadow.setBlurRadius(18 if self._hovered else 12)

    # ------------------------------------------------------------------
    # Paint — vẽ label
    # ------------------------------------------------------------------

    def paint(self, painter: QPainter, option: QStyleOptionGraphicsItem,
              widget: QWidget | None = None) -> None:
        super().paint(painter, option, widget)

        colors = NODE_COLORS.get(self._state, NODE_COLORS["default"])
        text_color = QColor(colors["text"])

        font = QFont("Segoe UI", 9, QFont.Weight.Bold)
        painter.setFont(font)
        painter.setPen(QPen(text_color))
        painter.drawText(self.boundingRect(), Qt.AlignmentFlag.AlignCenter, self.label)

    # ------------------------------------------------------------------
    # Hover
    # ------------------------------------------------------------------

    def hoverEnterEvent(self, event: QGraphicsSceneHoverEvent) -> None:
        self._hovered = True
        self._apply_colors()
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event: QGraphicsSceneHoverEvent) -> None:
        self._hovered = False
        self._apply_colors()
        self.setCursor(Qt.CursorShape.ArrowCursor)
        super().hoverLeaveEvent(event)

    # ------------------------------------------------------------------
    # Item change — cập nhật cạnh khi kéo
    # ------------------------------------------------------------------

    def itemChange(self, change: QGraphicsItem.GraphicsItemChange,
                   value: object) -> object:
        if (change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged
                and self._canvas is not None):
            self._canvas.on_node_moved(self.label)
        return super().itemChange(change, value)

    # ------------------------------------------------------------------
    # Mouse
    # ------------------------------------------------------------------

    def mousePressEvent(self, event: QGraphicsSceneMouseEvent) -> None:
        if self._canvas is not None:
            self._canvas.on_node_pressed(self.label, event)
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event: QGraphicsSceneMouseEvent) -> None:
        if self._canvas is not None:
            self._canvas.on_node_released(self.label, event)
        super().mouseReleaseEvent(event)

    # ------------------------------------------------------------------
    # Utilities
    # ------------------------------------------------------------------

    def center_pos(self) -> QPointF:
        return self.scenePos()

    def __repr__(self) -> str:
        return f"GraphNodeItem({self.label!r}, state={self._state!r})"
