"""
ui/control_panel.py  (v2 — Light Mode)
========================================
Panel bên trái: cài đặt loại đồ thị + nhập text + file I/O.
"""

from __future__ import annotations

from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QButtonGroup, QFrame, QGroupBox, QHBoxLayout,
    QLabel, QPlainTextEdit, QPushButton, QRadioButton,
    QScrollArea, QSizePolicy, QSpacerItem,
    QVBoxLayout, QWidget,
)

from core.graph import Graph


class ControlPanel(QWidget):
    """Panel điều khiển trái — Light Mode."""

    graph_type_changed = pyqtSignal(bool, bool)
    text_input_applied = pyqtSignal(str)
    save_requested = pyqtSignal()
    load_requested = pyqtSignal()
    clear_requested = pyqtSignal()
    fit_requested = pyqtSignal()
    show_repr_requested = pyqtSignal()
    import_image_requested = pyqtSignal()

    def __init__(self, graph: Graph, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("ControlPanel")
        self._graph = graph
        self._setup_ui()
        self.setFixedWidth(265)

    def _setup_ui(self) -> None:
        # Scroll area để chứa nội dung
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { border: none; background: white; }")
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        container = QWidget()
        container.setStyleSheet("background: white;")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        # Header
        header = QLabel("⚙️  Cài Đặt Đồ Thị")
        header.setStyleSheet("""
            QLabel {
                font-size: 14px;
                font-weight: bold;
                color: #2C3E50;
                border-bottom: 2px solid #4A90D9;
                padding-bottom: 6px;
            }
        """)
        layout.addWidget(header)

        layout.addWidget(self._build_graph_type_group())
        layout.addWidget(self._build_text_input_group())
        layout.addWidget(self._build_file_group())
        layout.addWidget(self._build_repr_group())
        layout.addSpacerItem(QSpacerItem(
            20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding
        ))

        scroll.setWidget(container)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

        # Separator bên phải
        self.setStyleSheet("""
            #ControlPanel {
                background-color: #FFFFFF;
                border-right: 1px solid #DEE2E6;
            }
        """)

    # ------------------------------------------------------------------

    def _build_graph_type_group(self) -> QGroupBox:
        group = QGroupBox("Loại Đồ Thị")
        group.setStyleSheet(self._group_style())
        layout = QVBoxLayout(group)
        layout.setSpacing(8)

        # Hướng
        layout.addWidget(QLabel("Hướng:"))
        dir_row = QHBoxLayout()
        self._rb_undirected = QRadioButton("Vô hướng")
        self._rb_directed = QRadioButton("Có hướng")
        self._rb_undirected.setChecked(not self._graph.directed)
        self._rb_directed.setChecked(self._graph.directed)
        for rb in (self._rb_undirected, self._rb_directed):
            rb.setStyleSheet(self._radio_style())
            dir_row.addWidget(rb)
        dg = QButtonGroup(self)
        dg.addButton(self._rb_undirected)
        dg.addButton(self._rb_directed)
        layout.addLayout(dir_row)

        # Trọng số
        layout.addWidget(QLabel("Trọng số:"))
        wt_row = QHBoxLayout()
        self._rb_unweighted = QRadioButton("Không")
        self._rb_weighted = QRadioButton("Có")
        self._rb_unweighted.setChecked(not self._graph.weighted)
        self._rb_weighted.setChecked(self._graph.weighted)
        for rb in (self._rb_unweighted, self._rb_weighted):
            rb.setStyleSheet(self._radio_style())
            wt_row.addWidget(rb)
        wg = QButtonGroup(self)
        wg.addButton(self._rb_unweighted)
        wg.addButton(self._rb_weighted)
        layout.addLayout(wt_row)

        btn = QPushButton("Áp Dụng")
        btn.setStyleSheet(self._btn_primary())
        btn.clicked.connect(self._on_apply_type)
        layout.addWidget(btn)

        return group

    def _on_apply_type(self) -> None:
        directed = self._rb_directed.isChecked()
        weighted = self._rb_weighted.isChecked()
        self._graph.directed = directed
        self._graph.weighted = weighted
        self.graph_type_changed.emit(directed, weighted)

    def _build_text_input_group(self) -> QGroupBox:
        group = QGroupBox("Nhập Cạnh (Văn Bản)")
        group.setStyleSheet(self._group_style())
        layout = QVBoxLayout(group)
        layout.setSpacing(8)

        hint = QLabel(
            "Mỗi dòng: <b>A B</b> hoặc <b>A B 5</b>\n"
            "Ví dụ:\n  A B 4\n  B C 2\n  C A 7"
        )
        hint.setStyleSheet("color: #6C757D; font-size: 11px;")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        self._text_input = QPlainTextEdit()
        self._text_input.setPlaceholderText("A B 4\nB C 2\nC A 7")
        self._text_input.setMaximumHeight(110)
        self._text_input.setStyleSheet("""
            QPlainTextEdit {
                background: #F8F9FA;
                color: #2C3E50;
                border: 1px solid #CED4DA;
                border-radius: 6px;
                padding: 6px;
                font-family: Consolas, monospace;
                font-size: 11px;
            }
            QPlainTextEdit:focus { border-color: #4A90D9; background: white; }
        """)
        layout.addWidget(self._text_input)

        row = QHBoxLayout()
        btn_apply = QPushButton("✅ Thêm vào đồ thị")
        btn_apply.setStyleSheet(self._btn_success())
        btn_apply.clicked.connect(
            lambda: self.text_input_applied.emit(self._text_input.toPlainText())
        )
        btn_clear = QPushButton("Xóa")
        btn_clear.setStyleSheet(self._btn_secondary())
        btn_clear.clicked.connect(self._text_input.clear)
        row.addWidget(btn_apply, 2)
        row.addWidget(btn_clear, 1)
        layout.addLayout(row)

        btn_ai_image = QPushButton("📸 Nhập từ ảnh (AI)")
        btn_ai_image.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_ai_image.setStyleSheet("""
            QPushButton {
                background: #8E44AD; color: white;
                border: none; border-radius: 6px;
                padding: 8px 12px; font-size: 11px; font-weight: bold;
            }
            QPushButton:hover { background: #7D3C98; }
            QPushButton:pressed { background: #6C3483; }
        """)
        btn_ai_image.clicked.connect(self.import_image_requested)
        layout.addWidget(btn_ai_image)

        return group

    def _build_file_group(self) -> QGroupBox:
        group = QGroupBox("File")
        group.setStyleSheet(self._group_style())
        row = QHBoxLayout(group)
        row.setSpacing(8)

        btn_save = QPushButton("💾 Lưu")
        btn_save.setStyleSheet(self._btn_primary())
        btn_save.clicked.connect(self.save_requested)

        btn_load = QPushButton("📂 Mở")
        btn_load.setStyleSheet(self._btn_secondary())
        btn_load.clicked.connect(self.load_requested)

        row.addWidget(btn_save)
        row.addWidget(btn_load)
        return group

    def _build_repr_group(self) -> QGroupBox:
        group = QGroupBox("Biểu Diễn Đồ Thị")
        group.setStyleSheet(self._group_style())
        layout = QVBoxLayout(group)
        layout.setSpacing(8)

        btn_show = QPushButton("📊  Xem Biểu Diễn Đồ Thị")
        btn_show.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_show.setStyleSheet(self._btn_primary())
        btn_show.clicked.connect(self.show_repr_requested)
        layout.addWidget(btn_show)

        return group

    def sync_from_graph(self, graph: Graph) -> None:
        self._graph = graph
        self._rb_directed.setChecked(graph.directed)
        self._rb_undirected.setChecked(not graph.directed)
        self._rb_weighted.setChecked(graph.weighted)
        self._rb_unweighted.setChecked(not graph.weighted)

    # ------------------------------------------------------------------
    # Styles
    # ------------------------------------------------------------------

    def _group_style(self) -> str:
        return """
            QGroupBox {
                color: #2C3E50;
                font-size: 12px;
                font-weight: bold;
                border: 1px solid #DEE2E6;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 8px;
                background: white;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 8px;
                left: 10px;
                color: #2980B9;
            }
            QLabel { font-size: 11px; color: #495057; }
        """

    def _radio_style(self) -> str:
        return """
            QRadioButton { color: #2C3E50; font-size: 11px; spacing: 5px; }
            QRadioButton::indicator {
                width: 14px; height: 14px;
                border-radius: 7px;
                border: 2px solid #ADB5BD;
            }
            QRadioButton::indicator:checked {
                background: #4A90D9;
                border-color: #4A90D9;
            }
        """

    def _btn_primary(self) -> str:
        return """
            QPushButton {
                background: #4A90D9; color: white;
                border: none; border-radius: 6px;
                padding: 7px 12px; font-size: 11px; font-weight: bold;
            }
            QPushButton:hover { background: #2980B9; }
            QPushButton:pressed { background: #1A6BA8; }
        """

    def _btn_success(self) -> str:
        return """
            QPushButton {
                background: #27AE60; color: white;
                border: none; border-radius: 6px;
                padding: 7px 12px; font-size: 11px; font-weight: bold;
            }
            QPushButton:hover { background: #1E8449; }
        """

    def _btn_secondary(self) -> str:
        return """
            QPushButton {
                background: #F1F3F5; color: #495057;
                border: 1px solid #DEE2E6; border-radius: 6px;
                padding: 7px 12px; font-size: 11px;
            }
            QPushButton:hover { background: #E9ECEF; border-color: #ADB5BD; }
        """

    def _btn_danger(self) -> str:
        return """
            QPushButton {
                background: white; color: #E74C3C;
                border: 1px solid #E74C3C; border-radius: 6px;
                padding: 7px 12px; font-size: 11px; font-weight: bold;
            }
            QPushButton:hover { background: #FDEDEC; }
        """
