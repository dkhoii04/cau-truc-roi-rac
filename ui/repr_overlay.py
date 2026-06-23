"""
ui/repr_overlay.py
==================
Widget phủ (overlay) hiển thị biểu diễn đồ thị (3 tab: Ma trận kề, Danh sách kề, Danh sách cạnh)
trong hộp thoại lớn giữa màn hình, làm mờ nền xung quanh và tự đóng khi click ra ngoài.
"""

from PyQt6.QtCore import Qt, QEvent
from PyQt6.QtGui import QPainter, QColor, QFont
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTabWidget, QTableWidget, QTableWidgetItem, QTextEdit,
    QPushButton, QGraphicsDropShadowEffect,
)

from core.graph import Graph


class RepresentationOverlay(QWidget):
    """Overlay hiển thị 3 tab biểu diễn đồ thị toán học."""

    def __init__(self, parent: QWidget, graph: Graph) -> None:
        super().__init__(parent)
        self._graph = graph
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Phủ kín MainWindow
        self.setGeometry(parent.rect())

        self.dialog_width = 800
        self.dialog_height = 580

        self._setup_ui()
        self._update_representations()

        # Resize theo cha
        parent.installEventFilter(self)
        self.show()
        self.raise_()

    def _setup_ui(self) -> None:
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Container chính
        self.container = QWidget(self)
        self.container.setFixedSize(self.dialog_width, self.dialog_height)
        self.container.setObjectName("OverlayContainer")
        self.container.setStyleSheet("""
            QWidget#OverlayContainer {
                background-color: #FFFFFF;
                border: 1px solid #DEE2E6;
                border-radius: 12px;
            }
        """)

        # Shadow
        shadow = QGraphicsDropShadowEffect(self.container)
        shadow.setBlurRadius(35)
        shadow.setOffset(0, 10)
        shadow.setColor(QColor(0, 0, 0, 80))
        self.container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self.container)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        # Tiêu đề
        title_row = QHBoxLayout()
        title = QLabel("📊  Biểu Diễn Đồ Thị Toán Học", self.container)
        title.setStyleSheet("font-size: 15px; font-weight: bold; color: #2C3E50;")
        title_row.addWidget(title)

        hint = QLabel("Nhấp chuột ra vùng tối xung quanh để đóng", self.container)
        hint.setStyleSheet("color: #8E95A5; font-size: 11px;")
        title_row.addStretch()
        title_row.addWidget(hint)
        layout.addLayout(title_row)

        # Tab widget
        self._tabs = QTabWidget(self.container)
        self._tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #DEE2E6;
                border-radius: 6px;
                background: white;
            }
            QTabBar::tab {
                background: #F8F9FA;
                color: #6C757D;
                padding: 8px 24px;
                border: 1px solid #DEE2E6;
                border-bottom: none;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                margin-right: 4px;
                font-size: 12px;
                font-weight: 500;
            }
            QTabBar::tab:selected {
                background: white;
                color: #2980B9;
                border-color: #DEE2E6;
                border-bottom: 1px solid white;
                font-weight: bold;
            }
            QTabBar::tab:hover:!selected {
                color: #2C3E50;
                background: #ECEFF1;
            }
        """)
        layout.addWidget(self._tabs)

        # Tab 1: Ma trận kề
        self._matrix_table = QTableWidget(self._tabs)
        self._matrix_table.setStyleSheet("""
            QTableWidget {
                background: white; color: #2C3E50;
                gridline-color: #E9ECEF; border: none;
                font-family: Consolas; font-size: 10pt;
            }
            QTableWidget::item { padding: 4px; }
            QTableWidget::item:selected { background: #EBF3FB; color: #2980B9; }
            QHeaderView::section {
                background: #F8F9FA; color: #2980B9;
                border: 1px solid #DEE2E6;
                padding: 6px 10px; font-weight: bold; font-size: 10pt;
            }
        """)
        self._tabs.addTab(self._matrix_table, "Ma Trận Kề")

        # Tab 2: Danh sách kề
        self._adj_text = QTextEdit(self._tabs)
        self._adj_text.setReadOnly(True)
        self._adj_text.setFont(QFont("Consolas", 10))
        self._adj_text.setStyleSheet("QTextEdit { background: white; color: #2C3E50; border: none; padding: 12px; }")
        self._tabs.addTab(self._adj_text, "Danh Sách Kề")

        # Tab 3: Danh sách cạnh
        self._edge_text = QTextEdit(self._tabs)
        self._edge_text.setReadOnly(True)
        self._edge_text.setFont(QFont("Consolas", 10))
        self._edge_text.setStyleSheet("QTextEdit { background: white; color: #2C3E50; border: none; padding: 12px; }")
        self._tabs.addTab(self._edge_text, "Danh Sách Cạnh")

        # Nút đóng
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.close_btn = QPushButton("Đóng", self.container)
        self.close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.close_btn.setStyleSheet("""
            QPushButton {
                background: #F1F3F5; color: #495057;
                border: 1px solid #DEE2E6; border-radius: 6px;
                padding: 8px 24px; font-size: 12px; font-weight: bold;
            }
            QPushButton:hover { background: #E9ECEF; border-color: #CED4DA; }
            QPushButton:pressed { background: #DEE2E6; }
        """)
        self.close_btn.clicked.connect(self.close)
        btn_row.addWidget(self.close_btn)
        layout.addLayout(btn_row)

        self.main_layout.addWidget(self.container)

    def _update_representations(self) -> None:
        self._update_matrix()
        self._update_adj_list()
        self._update_edge_list()

    def _update_matrix(self) -> None:
        labels, matrix = self._graph.to_adjacency_matrix()
        n = len(labels)
        self._matrix_table.clear()
        self._matrix_table.setRowCount(n)
        self._matrix_table.setColumnCount(n)
        self._matrix_table.setHorizontalHeaderLabels(labels)
        self._matrix_table.setVerticalHeaderLabels(labels)

        for i in range(n):
            for j in range(n):
                val = matrix[i][j]
                text = f"{val:g}" if val != 0 else "0"
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)

                if val != 0:
                    item.setForeground(QColor("#1A5276"))
                    item.setBackground(QColor("#D6EAF8"))
                else:
                    item.setForeground(QColor("#ADB5BD"))
                    item.setBackground(QColor("#FAFAFA"))

                self._matrix_table.setItem(i, j, item)

        self._matrix_table.resizeColumnsToContents()
        self._matrix_table.resizeRowsToContents()

    def _update_adj_list(self) -> None:
        adj = self._graph.to_adjacency_list()
        lines: list[str] = []
        for label in sorted(adj.keys()):
            neighbors = adj[label]
            if not neighbors:
                lines.append(f"<b style='color:#2980B9'>{label}</b>: <span style='color:#ADB5BD'>∅</span>")
            else:
                if self._graph.weighted:
                    parts = ", ".join(
                        f"<b style='color:#27AE60'>{v}</b>"
                        f"<span style='color:#6C757D;font-size:9pt'>(w={w:g})</span>"
                        for v, w in sorted(neighbors)
                    )
                else:
                    parts = ", ".join(f"<b style='color:#27AE60'>{v}</b>" for v, _ in sorted(neighbors))
                lines.append(f"<b style='color:#2980B9'>{label}</b>: {parts}")
        html = "<br>".join(lines) if lines else "<i style='color:#ADB5BD'>Chưa có đỉnh</i>"
        self._adj_text.setHtml(f"<div style='font-family:Consolas;font-size:11pt;line-height:1.8;'>{html}</div>")

    def _update_edge_list(self) -> None:
        edges = self._graph.to_edge_list()
        arrow = "→" if self._graph.directed else "—"
        lines: list[str] = [
            f"<span style='color:#6C757D;font-size:9pt'>// {self._graph.node_count} đỉnh, {self._graph.edge_count} cạnh</span>",
            ""
        ]
        if not edges:
            lines.append("<i style='color:#ADB5BD'>Không có cạnh</i>")
        else:
            for src, tgt, w in sorted(edges):
                if self._graph.weighted:
                    lines.append(
                        f"<b style='color:#8E44AD'>{src}</b> <span style='color:#E74C3C'>{arrow}</span> <b style='color:#8E44AD'>{tgt}</b> "
                        f"<span style='background:#FEF9E7;color:#E67E22;padding:1px 5px;border-radius:3px'>w={w:g}</span>"
                    )
                else:
                    lines.append(f"<b style='color:#8E44AD'>{src}</b> <span style='color:#E74C3C'>{arrow}</span> <b style='color:#8E44AD'>{tgt}</b>")
        self._edge_text.setHtml(f"<div style='font-family:Consolas;font-size:11pt;line-height:1.8;'>{html}</div>" if 'html' in locals() else f"<div style='font-family:Consolas;font-size:11pt;line-height:1.8;'>{'<br>'.join(lines)}</div>")

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 110))

    def mousePressEvent(self, event) -> None:
        pos = event.position().toPoint()
        if not self.container.geometry().contains(pos):
            self.close()
        else:
            super().mousePressEvent(event)

    def eventFilter(self, obj, event) -> bool:
        if event.type() == QEvent.Type.Resize and obj is self.parent():
            self.setGeometry(self.parent().rect())
        return super().eventFilter(obj, event)
