"""
ui/canvas_widget.py  (v2)
==========================
Khu vực vẽ đồ thị tương tác — Light Mode, Tool-based interaction.

TOOL MODES (chọn qua toolbar):
  - MODE_SELECT  : Click chọn / kéo di chuyển đỉnh. Double-click vùng trống → tạo đỉnh
  - MODE_ADD_EDGE: Click đỉnh nguồn → Click đỉnh đích → tạo cạnh

Sửa lỗi so với v1:
  - Tách biệt rõ mode Select vs mode AddEdge
  - reload_from_graph: vẽ node TRƯỚC, edge SAU (fix bug edge không tìm được node)
  - Text input: auto-layout đỉnh theo vòng tròn thay vì chồng ở (0,0)
  - _finish_drawing_edge: lưu source trước khi cancel
"""

from __future__ import annotations

import math
from typing import Optional

from PyQt6.QtCore import QLineF, QPointF, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import (
    QBrush, QColor, QKeyEvent, QMouseEvent, QPainter, QPen, QWheelEvent,
)
from PyQt6.QtWidgets import (
    QGraphicsItem,
    QGraphicsLineItem,
    QGraphicsScene,
    QGraphicsView,
    QInputDialog,
    QMenu,
    QMessageBox,
)

from core.graph import Graph
from ui.graph_node_item import GraphNodeItem, NODE_RADIUS
from ui.graph_edge_item import GraphEdgeItem


# ---------------------------------------------------------------------------
# Tool Modes
# ---------------------------------------------------------------------------

MODE_SELECT   = "select"    # Di chuyển đỉnh, click chọn
MODE_ADD_EDGE = "add_edge"  # Click đỉnh nguồn → đỉnh đích


class CanvasWidget(QGraphicsView):
    """QGraphicsView tương tác — Light Mode, tool-based."""

    # Signals
    graph_changed  = pyqtSignal()
    node_selected  = pyqtSignal(str)
    status_message = pyqtSignal(str)

    def __init__(self, graph: Graph, parent=None) -> None:
        super().__init__(parent)
        self._graph = graph
        self._mode = MODE_SELECT

        # Scene — nền trắng
        self._scene = QGraphicsScene(self)
        self._scene.setBackgroundBrush(QBrush(QColor("#F8F9FA")))
        self.setScene(self._scene)

        # Maps
        self._node_items: dict[str, GraphNodeItem] = {}
        self._edge_items: dict[tuple[str, str], GraphEdgeItem] = {}

        # Edge drawing state
        self._edge_source: Optional[str] = None
        self._temp_line: Optional[QGraphicsLineItem] = None

        # Pan state
        self._panning = False
        self._pan_start: Optional[QPointF] = None

        # Node drag detection (phân biệt click vs drag)
        self._node_press_pos: Optional[QPointF] = None
        self._node_press_label: Optional[str] = None
        self._drag_threshold = 5  # pixels

        # View settings
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.SmartViewportUpdate)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self.setDragMode(QGraphicsView.DragMode.NoDrag)

        # Border
        self.setStyleSheet("""
            QGraphicsView {
                border: 2px solid #DEE2E6;
                border-radius: 8px;
                background: #F8F9FA;
            }
        """)

        self._scene.setSceneRect(-2000, -2000, 4000, 4000)
        self._auto_counter = 0

    # ------------------------------------------------------------------
    # Graph property
    # ------------------------------------------------------------------

    @property
    def graph(self) -> Graph:
        return self._graph

    @graph.setter
    def graph(self, g: Graph) -> None:
        self._graph = g
        self.reload_from_graph()

    # ------------------------------------------------------------------
    # Tool mode
    # ------------------------------------------------------------------

    def set_mode(self, mode: str) -> None:
        """Đặt tool mode: MODE_SELECT hoặc MODE_ADD_EDGE."""
        self._cancel_edge_drawing()
        self._mode = mode
        if mode == MODE_SELECT:
            self.setCursor(Qt.CursorShape.ArrowCursor)
            self.status_message.emit("Chế độ: Di chuyển / Chọn đỉnh. Double-click vào vùng trống để tạo đỉnh.")
        elif mode == MODE_ADD_EDGE:
            self.setCursor(Qt.CursorShape.CrossCursor)
            self.status_message.emit("Chế độ: Vẽ cạnh. Click đỉnh nguồn → Click đỉnh đích.")

    def get_mode(self) -> str:
        return self._mode

    # ------------------------------------------------------------------
    # Reload from graph (FIX: nodes first, then edges)
    # ------------------------------------------------------------------

    def reload_from_graph(self) -> None:
        """Xóa toàn bộ và vẽ lại — node TRƯỚC, edge SAU."""
        self._cancel_edge_drawing()
        self._scene.clear()
        self._node_items.clear()
        self._edge_items.clear()

        # 1. Vẽ đỉnh trước
        for node in self._graph.nodes:
            self._draw_node(node.label, node.x, node.y)

        # 2. Vẽ cạnh sau (cần node đã tồn tại)
        for edge in self._graph.edges:
            self._draw_edge(edge.source, edge.target, edge.weight)

        self.graph_changed.emit()

    # ------------------------------------------------------------------
    # Draw helpers
    # ------------------------------------------------------------------

    def _draw_node(self, label: str, x: float, y: float) -> GraphNodeItem:
        item = GraphNodeItem(label=label, x=x, y=y, canvas=self)
        self._scene.addItem(item)
        self._node_items[label] = item
        return item

    def _draw_edge(self, source: str, target: str,
                   weight: float) -> Optional[GraphEdgeItem]:
        src_item = self._node_items.get(source)
        tgt_item = self._node_items.get(target)
        if src_item is None or tgt_item is None:
            return None

        # Tránh vẽ trùng cho đồ thị vô hướng
        if not self._graph.directed:
            if (target, source) in self._edge_items:
                return self._edge_items[(target, source)]

        edge_item = GraphEdgeItem(
            source_item=src_item,
            target_item=tgt_item,
            weight=weight,
            directed=self._graph.directed,
            weighted=self._graph.weighted,
        )
        self._scene.addItem(edge_item)
        self._edge_items[(source, target)] = edge_item
        return edge_item

    def _remove_node_item(self, label: str) -> None:
        item = self._node_items.pop(label, None)
        if item and item.scene():
            self._scene.removeItem(item)

    def _remove_edge_item(self, source: str, target: str) -> None:
        for key in [(source, target), (target, source)]:
            item = self._edge_items.pop(key, None)
            if item and item.scene():
                self._scene.removeItem(item)

    # ------------------------------------------------------------------
    # Node callbacks (từ GraphNodeItem)
    # ------------------------------------------------------------------

    def on_node_moved(self, label: str) -> None:
        item = self._node_items.get(label)
        if not item:
            return
        pos = item.scenePos()
        node = self._graph.get_node(label)
        if node:
            node.x, node.y = pos.x(), pos.y()
        for (s, t), ei in self._edge_items.items():
            if s == label or t == label:
                ei.update_position()
        self.graph_changed.emit()

    def on_node_pressed(self, label: str, event) -> None:
        """Xử lý khi click xuống node."""
        self._node_press_label = label
        self._node_press_pos = event.scenePos()

        if self._mode == MODE_ADD_EDGE:
            if self._edge_source is None:
                # Chọn đỉnh nguồn
                self._edge_source = label
                self._node_items[label].set_state("selected")
                # Tạo đường tạm
                src_item = self._node_items[label]
                pen = QPen(QColor("#E67E22"), 2, Qt.PenStyle.DashLine)
                self._temp_line = QGraphicsLineItem(
                    QLineF(src_item.center_pos(), src_item.center_pos())
                )
                self._temp_line.setPen(pen)
                self._temp_line.setZValue(5)
                self._scene.addItem(self._temp_line)
                self.status_message.emit(
                    f"Đã chọn đỉnh nguồn: {label}. Click vào đỉnh đích để tạo cạnh. (Esc để hủy)"
                )
            elif self._edge_source != label:
                # Đỉnh đích
                source = self._edge_source
                self._cancel_edge_drawing()
                self._create_edge(source, label)

    def on_node_released(self, label: str, event) -> None:
        if self._mode == MODE_ADD_EDGE and self._edge_source == label:
            # Check if there is a target node at the release position
            release_pos = event.scenePos()
            items = self._scene.items(release_pos)
            target_node = None
            for item in items:
                if isinstance(item, GraphNodeItem) and item.label != label:
                    target_node = item.label
                    break
            if target_node:
                source = self._edge_source
                self._cancel_edge_drawing()
                self._create_edge(source, target_node)

        self._node_press_label = None
        self._node_press_pos = None

    # ------------------------------------------------------------------
    # Mouse Events
    # ------------------------------------------------------------------

    def mousePressEvent(self, event: QMouseEvent) -> None:
        scene_pos = self.mapToScene(event.pos())
        item_at = self._scene.itemAt(scene_pos, self.transform())

        if event.button() == Qt.MouseButton.LeftButton:
            if isinstance(item_at, GraphNodeItem):
                # Node handles it via on_node_pressed callback
                super().mousePressEvent(event)
            elif item_at is None:
                if self._mode == MODE_ADD_EDGE and self._edge_source:
                    # Click vào vùng trống trong mode add_edge → hủy
                    self._cancel_edge_drawing()
                elif self._mode == MODE_SELECT:
                    # Không làm gì, double-click sẽ tạo đỉnh
                    super().mousePressEvent(event)
                else:
                    super().mousePressEvent(event)
            else:
                super().mousePressEvent(event)

        elif event.button() == Qt.MouseButton.RightButton:
            self._show_context_menu(scene_pos, item_at, event)

        elif event.button() == Qt.MouseButton.MiddleButton:
            self._panning = True
            self._pan_start = event.pos()
            self.setCursor(Qt.CursorShape.ClosedHandCursor)

        else:
            super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:
        """Double-click vào vùng trống → tạo đỉnh mới."""
        scene_pos = self.mapToScene(event.pos())
        item_at = self._scene.itemAt(scene_pos, self.transform())

        if event.button() == Qt.MouseButton.LeftButton and item_at is None:
            self._create_node_at(scene_pos)
        else:
            super().mouseDoubleClickEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._panning and self._pan_start is not None:
            delta = event.pos() - self._pan_start
            self._pan_start = event.pos()
            self.horizontalScrollBar().setValue(
                self.horizontalScrollBar().value() - delta.x()
            )
            self.verticalScrollBar().setValue(
                self.verticalScrollBar().value() - delta.y()
            )
        elif self._mode == MODE_ADD_EDGE and self._temp_line and self._edge_source:
            scene_pos = self.mapToScene(event.pos())
            src_item = self._node_items.get(self._edge_source)
            if src_item:
                self._temp_line.setLine(QLineF(src_item.center_pos(), scene_pos))
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.MiddleButton:
            self._panning = False
            # Khôi phục cursor theo mode
            if self._mode == MODE_ADD_EDGE:
                self.setCursor(Qt.CursorShape.CrossCursor)
            else:
                self.setCursor(Qt.CursorShape.ArrowCursor)
        else:
            super().mouseReleaseEvent(event)

    def wheelEvent(self, event: QWheelEvent) -> None:
        factor = 1.15
        if event.angleDelta().y() > 0:
            self.scale(factor, factor)
        else:
            self.scale(1.0 / factor, 1.0 / factor)

    # ------------------------------------------------------------------
    # Tạo đỉnh
    # ------------------------------------------------------------------

    def _create_node_at(self, pos: QPointF) -> None:
        suggested = self._next_auto_label()
        label, ok = QInputDialog.getText(
            self, "Tạo đỉnh mới", "Nhập tên đỉnh:", text=suggested
        )
        if not ok or not label.strip():
            return
        label = label.strip()
        if self._graph.has_node(label):
            QMessageBox.warning(self, "Lỗi", f"Đỉnh '{label}' đã tồn tại!")
            return

        self._graph.add_node(label, x=pos.x(), y=pos.y())
        self._draw_node(label, pos.x(), pos.y())
        self.graph_changed.emit()
        self.status_message.emit(f"Đã thêm đỉnh: {label}")

    def add_node_auto_layout(self, label: str) -> None:
        """Thêm đỉnh với vị trí auto-layout theo vòng tròn."""
        n = self._graph.node_count
        cx, cy, r = 300.0, 250.0, 200.0
        angle = 2 * math.pi * n / max(n + 1, 6)
        x = cx + r * math.cos(angle)
        y = cy + r * math.sin(angle)
        self._graph.add_node(label, x=x, y=y)
        self._draw_node(label, x, y)
        self.graph_changed.emit()

    def _next_auto_label(self) -> str:
        in_use = set(self._graph._nodes.keys())
        for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            if c not in in_use:
                return c
        for i in range(1, 1000):
            if str(i) not in in_use:
                return str(i)
        return str(self._auto_counter)

    # ------------------------------------------------------------------
    # Tạo cạnh
    # ------------------------------------------------------------------

    def _create_edge(self, source: str, target: str) -> None:
        """Tạo cạnh giữa 2 đỉnh (có hỏi trọng số nếu cần)."""
        if self._graph.has_edge(source, target):
            self.status_message.emit(f"Cạnh ({source}→{target}) đã tồn tại!")
            return

        weight = 1.0
        if self._graph.weighted:
            val, ok = QInputDialog.getDouble(
                self, "Trọng số cạnh",
                f"Trọng số ({source} → {target}):",
                value=1.0, min=0.0, max=99999.0, decimals=2,
            )
            if not ok:
                return
            weight = val

        self._graph.add_edge(source, target, weight)
        self._draw_edge(source, target, weight)
        self.graph_changed.emit()
        self.status_message.emit(
            f"Đã thêm cạnh: {source} → {target}"
            + (f" (w={weight:g})" if self._graph.weighted else "")
        )

    def _cancel_edge_drawing(self) -> None:
        if self._temp_line and self._temp_line.scene():
            self._scene.removeItem(self._temp_line)
        self._temp_line = None
        if self._edge_source and self._edge_source in self._node_items:
            self._node_items[self._edge_source].set_state("default")
        self._edge_source = None

    # ------------------------------------------------------------------
    # Context Menu
    # ------------------------------------------------------------------

    def _show_context_menu(self, scene_pos: QPointF, item_at, event) -> None:
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background: white;
                color: #2C3E50;
                border: 1px solid #DEE2E6;
                border-radius: 8px;
                padding: 4px;
                font-size: 12px;
            }
            QMenu::item { padding: 7px 20px; border-radius: 4px; }
            QMenu::item:selected { background: #EBF3FB; color: #2980B9; }
            QMenu::separator { height: 1px; background: #E9ECEF; margin: 4px 8px; }
        """)

        if isinstance(item_at, GraphNodeItem):
            label = item_at.label
            act_edge = menu.addAction(f"➕  Vẽ cạnh từ  {label}")
            act_rename = menu.addAction(f"✏️  Đổi tên  {label}...")
            menu.addSeparator()
            act_delete = menu.addAction(f"🗑️  Xóa đỉnh  {label}")

            action = menu.exec(event.globalPosition().toPoint())
            if action == act_edge:
                self.set_mode(MODE_ADD_EDGE)
                # Giả lập click vào node đó để chọn nguồn
                self._edge_source = label
                src_item = self._node_items[label]
                src_item.set_state("selected")
                pen = QPen(QColor("#E67E22"), 2, Qt.PenStyle.DashLine)
                self._temp_line = QGraphicsLineItem(
                    QLineF(src_item.center_pos(), src_item.center_pos())
                )
                self._temp_line.setPen(pen)
                self._temp_line.setZValue(5)
                self._scene.addItem(self._temp_line)
                self.status_message.emit(
                    f"Vẽ cạnh từ {label}. Click vào đỉnh đích. (Esc để hủy)"
                )
            elif action == act_rename:
                self._rename_node(label)
            elif action == act_delete:
                self._delete_node(label)

        elif isinstance(item_at, GraphEdgeItem):
            src, tgt = item_at.source_label, item_at.target_label
            act_weight = None
            if self._graph.weighted:
                act_weight = menu.addAction(f"✏️  Sửa trọng số  ({src}→{tgt})")
            act_delete = menu.addAction(f"🗑️  Xóa cạnh  ({src}→{tgt})")

            action = menu.exec(event.globalPosition().toPoint())
            if act_weight and action == act_weight:
                self._edit_edge_weight(src, tgt)
            elif action == act_delete:
                self._delete_edge(src, tgt)

        else:
            act_fit = menu.addAction("🔍  Vừa màn hình")
            act_clear = menu.addAction("🗑️  Xóa toàn bộ đồ thị")
            action = menu.exec(event.globalPosition().toPoint())
            if action == act_fit:
                self.fit_in_view()
            elif action == act_clear:
                self._clear_graph()

    # ------------------------------------------------------------------
    # CRUD operations
    # ------------------------------------------------------------------

    def _rename_node(self, old_label: str) -> None:
        new_label, ok = QInputDialog.getText(
            self, "Đổi tên đỉnh", "Tên mới:", text=old_label
        )
        if not ok or not new_label.strip() or new_label.strip() == old_label:
            return
        new_label = new_label.strip()
        if self._graph.has_node(new_label):
            QMessageBox.warning(self, "Lỗi", f"Đỉnh '{new_label}' đã tồn tại!")
            return
        old_node = self._graph.get_node(old_label)
        self._graph.add_node(new_label, old_node.x, old_node.y)
        for src, tgt, w in self._graph.to_edge_list():
            ns = new_label if src == old_label else src
            nt = new_label if tgt == old_label else tgt
            if ns != src or nt != tgt:
                self._graph.add_edge(ns, nt, w)
        self._graph.remove_node(old_label)
        self.reload_from_graph()
        self.status_message.emit(f"Đổi tên: {old_label} → {new_label}")

    def _delete_node(self, label: str) -> None:
        self._graph.remove_node(label)
        self.reload_from_graph()
        self.status_message.emit(f"Đã xóa đỉnh: {label}")

    def _delete_edge(self, source: str, target: str) -> None:
        self._graph.remove_edge(source, target)
        self._remove_edge_item(source, target)
        self.graph_changed.emit()
        self.status_message.emit(f"Đã xóa cạnh: {source} → {target}")

    def _edit_edge_weight(self, source: str, target: str) -> None:
        edge = self._graph.get_edge(source, target)
        if not edge:
            return
        val, ok = QInputDialog.getDouble(
            self, "Sửa trọng số",
            f"Trọng số mới ({source}→{target}):",
            value=edge.weight, min=0.0, max=99999.0, decimals=2,
        )
        if not ok:
            return
        edge.weight = val
        if not self._graph.directed:
            rev = self._graph.get_edge(target, source)
            if rev:
                rev.weight = val
        for key in [(source, target), (target, source)]:
            if key in self._edge_items:
                self._edge_items[key].weight = val
                self._edge_items[key].update()
        self.graph_changed.emit()
        self.status_message.emit(f"Cạnh ({source}→{target}): w = {val:g}")

    def _clear_graph(self) -> None:
        if QMessageBox.question(
            self, "Xác nhận", "Xóa toàn bộ đồ thị?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        ) == QMessageBox.StandardButton.Yes:
            self._graph.clear()
            self.reload_from_graph()
            self.status_message.emit("Đã xóa toàn bộ đồ thị.")

    # ------------------------------------------------------------------
    # Animation
    # ------------------------------------------------------------------

    def apply_step(self, step: dict) -> None:
        action = step.get("action", "")
        node_lbl = step.get("node")
        edge_tpl = step.get("edge")

        state_map = {
            "visit":   "current",
            "settle":  "settled",
            "current": "current",
        }
        if action in state_map:
            if node_lbl and node_lbl in self._node_items:
                self._node_items[node_lbl].set_state(state_map[action])

        elif action in ("enqueue", "push"):
            if node_lbl and node_lbl in self._node_items:
                self._node_items[node_lbl].set_state("visited")
            if edge_tpl:
                self._set_edge_state(edge_tpl, "visited")

        elif action == "relax":
            if node_lbl and node_lbl in self._node_items:
                self._node_items[node_lbl].set_state("visited")
            if edge_tpl:
                self._set_edge_state(edge_tpl, "highlight")

        elif action == "add_edge":
            if edge_tpl:
                self._set_edge_state(edge_tpl, "tree")
            if node_lbl and node_lbl in self._node_items:
                self._node_items[node_lbl].set_state("mst")

        elif action == "reject":
            if edge_tpl:
                self._set_edge_state(edge_tpl, "rejected")

        elif action == "color":
            color_idx = step.get("color", 0)
            state = "set_a" if color_idx == 0 else "set_b"
            if node_lbl and node_lbl in self._node_items:
                self._node_items[node_lbl].set_state(state)

        elif action == "conflict":
            if edge_tpl:
                self._set_edge_state(edge_tpl, "bridge")
            if node_lbl and node_lbl in self._node_items:
                self._node_items[node_lbl].set_state("path")

        elif action in ("traverse", "augment", "backtrack"):
            if edge_tpl:
                self._set_edge_state(edge_tpl, "path")
            if node_lbl and node_lbl in self._node_items:
                self._node_items[node_lbl].set_state("path")

        elif action == "find_path":
            path = step.get("path", [])
            for i in range(len(path) - 1):
                self._set_edge_state((path[i], path[i + 1]), "flow")
            for lbl in path:
                if lbl in self._node_items:
                    self._node_items[lbl].set_state("highlight")

        elif action == "done":
            final_path = step.get("path", [])
            if final_path:
                for i in range(len(final_path) - 1):
                    self._set_edge_state((final_path[i], final_path[i + 1]), "path")
                for lbl in final_path:
                    if lbl in self._node_items:
                        self._node_items[lbl].set_state("path")

    def reset_colors(self) -> None:
        for item in self._node_items.values():
            item.set_state("default")
        for item in self._edge_items.values():
            item.set_state("default")
        self._graph.reset_colors()

    def _set_edge_state(self, edge_tpl: tuple, state: str) -> None:
        src, tgt = edge_tpl
        if (src, tgt) in self._edge_items:
            self._edge_items[(src, tgt)].set_state(state)
        elif (tgt, src) in self._edge_items:
            self._edge_items[(tgt, src)].set_state(state)

    # ------------------------------------------------------------------
    # Fit / Keyboard
    # ------------------------------------------------------------------

    def fit_in_view(self) -> None:
        if self._node_items:
            rect = self._scene.itemsBoundingRect()
            self.fitInView(rect.adjusted(-60, -60, 60, 60),
                           Qt.AspectRatioMode.KeepAspectRatio)

    def keyPressEvent(self, event: QKeyEvent) -> None:
        if event.key() == Qt.Key.Key_Escape:
            self._cancel_edge_drawing()
            self.set_mode(MODE_SELECT)
        elif event.key() == Qt.Key.Key_Delete:
            for item in self._scene.selectedItems():
                if isinstance(item, GraphNodeItem):
                    self._delete_node(item.label)
                    break
        else:
            super().keyPressEvent(event)

    def update_graph_type(self, directed: bool, weighted: bool) -> None:
        self._graph.directed = directed
        self._graph.weighted = weighted
        for item in self._edge_items.values():
            item.directed = directed
            item.weighted = weighted
            item.update()
        self.graph_changed.emit()
