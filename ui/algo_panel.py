"""
ui/algo_panel.py  (v2 — Light Mode)
=====================================
Panel bên phải: chọn thuật toán, điều khiển animation, log bước.
"""

from __future__ import annotations

from PyQt6.QtCore import pyqtSignal, Qt, QEvent
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QComboBox, QFrame, QGroupBox, QHBoxLayout,
    QLabel, QPlainTextEdit, QPushButton, QScrollArea,
    QSizePolicy, QSlider, QSpacerItem, QVBoxLayout, QWidget,
)

from core.graph import Graph


ALGORITHMS = [
    ("— Chọn thuật toán —",          "",               False, False),
    ("BFS — Duyệt chiều rộng",        "bfs",            True,  False),
    ("DFS — Duyệt chiều sâu",         "dfs",            True,  False),
    ("Dijkstra — Đường đi ngắn nhất", "dijkstra",       True,  True),
    ("Bellman-Ford",                  "bellman_ford",   True,  True),
    ("Kiểm tra đồ thị hai phía",      "bipartite",      False, False),
    ("Prim — Cây khung nhỏ nhất",     "prim",           True,  False),
    ("Kruskal — Cây khung nhỏ nhất",  "kruskal",        False, False),
    ("Ford-Fulkerson — Luồng cực đại","ford_fulkerson", True,  True),
    ("Fleury — Đường Euler",          "fleury",         False, False),
    ("Hierholzer — Chu trình Euler",  "hierholzer",     False, False),
]


class AlgoPanel(QWidget):
    """Panel thuật toán — Light Mode."""

    run_algorithm   = pyqtSignal(str, dict)
    step_forward    = pyqtSignal()
    pause_resume    = pyqtSignal()
    reset_animation = pyqtSignal()
    speed_changed   = pyqtSignal(int)
    show_log_overlay = pyqtSignal(str)

    def __init__(self, graph: Graph, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("AlgoPanel")
        self._graph = graph
        self._setup_ui()
        self.setFixedWidth(265)
        self.setStyleSheet("""
            #AlgoPanel {
                background-color: #FFFFFF;
                border-left: 1px solid #DEE2E6;
            }
        """)

    def _setup_ui(self) -> None:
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

        header = QLabel("🧮  Thuật Toán")
        header.setStyleSheet("""
            QLabel {
                font-size: 14px;
                font-weight: bold;
                color: #2C3E50;
                border-bottom: 2px solid #27AE60;
                padding-bottom: 6px;
            }
        """)
        layout.addWidget(header)

        layout.addWidget(self._build_algo_select_group())
        layout.addWidget(self._build_animation_group())
        layout.addWidget(self._build_log_group())
        layout.addSpacerItem(QSpacerItem(
            20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding
        ))

        scroll.setWidget(container)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    # ------------------------------------------------------------------

    def _build_algo_select_group(self) -> QGroupBox:
        group = QGroupBox("Chọn Thuật Toán")
        group.setStyleSheet(self._group_style())
        layout = QVBoxLayout(group)
        layout.setSpacing(8)

        self._algo_combo = QComboBox()
        self._algo_combo.setStyleSheet(self._combo_style())
        for display, _, _, _ in ALGORITHMS:
            self._algo_combo.addItem(display)
        self._algo_combo.currentIndexChanged.connect(self._on_algo_changed)
        layout.addWidget(self._algo_combo)

        # Source row
        self._src_row = QWidget()
        src_layout = QHBoxLayout(self._src_row)
        src_layout.setContentsMargins(0, 0, 0, 0)
        lbl_src = QLabel("Nguồn:")
        lbl_src.setFixedWidth(52)
        self._src_combo = QComboBox()
        self._src_combo.setStyleSheet(self._combo_style())
        src_layout.addWidget(lbl_src)
        src_layout.addWidget(self._src_combo)
        self._src_row.setVisible(False)
        layout.addWidget(self._src_row)

        # Target row
        self._tgt_row = QWidget()
        tgt_layout = QHBoxLayout(self._tgt_row)
        tgt_layout.setContentsMargins(0, 0, 0, 0)
        lbl_tgt = QLabel("Đích:")
        lbl_tgt.setFixedWidth(52)
        self._tgt_combo = QComboBox()
        self._tgt_combo.setStyleSheet(self._combo_style())
        tgt_layout.addWidget(lbl_tgt)
        tgt_layout.addWidget(self._tgt_combo)
        self._tgt_row.setVisible(False)
        layout.addWidget(self._tgt_row)

        # Run button
        self._btn_run = QPushButton("▶   Chạy Thuật Toán")
        self._btn_run.setStyleSheet("""
            QPushButton {
                background: #27AE60; color: white;
                border: none; border-radius: 8px;
                padding: 10px; font-size: 13px; font-weight: bold;
            }
            QPushButton:hover { background: #1E8449; }
            QPushButton:pressed { background: #17643B; }
            QPushButton:disabled {
                background: #ADB5BD; color: #6C757D;
            }
        """)
        self._btn_run.setEnabled(False)
        self._btn_run.clicked.connect(self._on_run)
        layout.addWidget(self._btn_run)

        return group

    def _on_algo_changed(self, idx: int) -> None:
        _, _, needs_src, needs_tgt = ALGORITHMS[idx]
        self._src_row.setVisible(needs_src)
        self._tgt_row.setVisible(needs_tgt)
        self._btn_run.setEnabled(idx > 0)
        self._log_text.clear()
        self.reset_animation.emit()

    def _on_run(self) -> None:
        idx = self._algo_combo.currentIndex()
        if idx <= 0:
            return
        _, key, needs_src, needs_tgt = ALGORITHMS[idx]
        params = {}
        if needs_src:
            params["source"] = self._src_combo.currentText()
        if needs_tgt:
            params["target"] = self._tgt_combo.currentText()
        self.run_algorithm.emit(key, params)

    # ------------------------------------------------------------------

    def _build_animation_group(self) -> QGroupBox:
        group = QGroupBox("Điều Khiển Animation")
        group.setStyleSheet(self._group_style())
        layout = QVBoxLayout(group)
        layout.setSpacing(8)

        # Control buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(6)

        self._btn_pause = QPushButton("⏸")
        self._btn_pause.setFixedSize(48, 38)
        self._btn_pause.setToolTip("Dừng / Tiếp tục")
        self._btn_pause.setStyleSheet(self._btn_icon_style("#F39C12", "#D68910"))
        self._btn_pause.clicked.connect(self.pause_resume)

        self._btn_step = QPushButton("⏭")
        self._btn_step.setFixedSize(48, 38)
        self._btn_step.setToolTip("Bước tiếp theo")
        self._btn_step.setStyleSheet(self._btn_icon_style("#4A90D9", "#2980B9"))
        self._btn_step.clicked.connect(self.step_forward)

        self._btn_reset = QPushButton("↩")
        self._btn_reset.setFixedSize(48, 38)
        self._btn_reset.setToolTip("Reset")
        self._btn_reset.setStyleSheet(self._btn_icon_style("#E74C3C", "#C0392B"))
        self._btn_reset.clicked.connect(self.reset_animation)

        btn_row.addWidget(self._btn_pause)
        btn_row.addWidget(self._btn_step)
        btn_row.addWidget(self._btn_reset)
        btn_row.addStretch()
        layout.addLayout(btn_row)

        # Speed
        speed_layout = QHBoxLayout()
        lbl_speed = QLabel("Tốc độ:")
        lbl_speed.setFixedWidth(52)
        lbl_speed.setStyleSheet("color: #495057; font-size: 11px;")
        speed_layout.addWidget(lbl_speed)

        self._speed_slider = QSlider(Qt.Orientation.Horizontal)
        self._speed_slider.setRange(1, 10)
        self._speed_slider.setValue(4)
        self._speed_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                background: #DEE2E6; height: 4px; border-radius: 2px;
            }
            QSlider::handle:horizontal {
                background: #4A90D9; width: 16px; height: 16px;
                margin: -6px 0; border-radius: 8px;
                border: 2px solid white;
                box-shadow: 0 1px 3px rgba(0,0,0,0.2);
            }
            QSlider::sub-page:horizontal {
                background: #4A90D9; border-radius: 2px;
            }
        """)
        self._speed_slider.valueChanged.connect(self._on_speed_changed)
        speed_layout.addWidget(self._speed_slider)

        self._speed_lbl = QLabel("600ms")
        self._speed_lbl.setFixedWidth(48)
        self._speed_lbl.setStyleSheet("color: #4A90D9; font-size: 10px; font-weight: bold;")
        speed_layout.addWidget(self._speed_lbl)
        layout.addLayout(speed_layout)

        return group

    def _on_speed_changed(self, val: int) -> None:
        ms = int(100 + (val - 1) * (2000 - 100) / 9)
        self._speed_lbl.setText(f"{ms}ms")
        self.speed_changed.emit(ms)

    # ------------------------------------------------------------------

    def _build_log_group(self) -> QGroupBox:
        group = QGroupBox("Nhật Ký Bước")
        group.setStyleSheet(self._group_style())
        layout = QVBoxLayout(group)
        layout.setSpacing(6)

        self._log_text = QPlainTextEdit()
        self._log_text.setReadOnly(True)
        self._log_text.setMaximumHeight(350)
        self._log_text.setToolTip("Click vào đây hoặc bấm 'Phóng to' để xem đầy đủ nhật ký")
        self._log_text.installEventFilter(self)
        self._log_text.setFont(QFont("Consolas", 9))
        self._log_text.setStyleSheet("""
            QPlainTextEdit {
                background: #F8F9FA;
                color: #2C3E50;
                border: 1px solid #DEE2E6;
                border-radius: 6px;
                padding: 6px;
                font-family: Consolas, monospace;
            }
        """)
        layout.addWidget(self._log_text)

        # Hàng nút zoom + clear
        btn_row = QHBoxLayout()
        btn_zoom = QPushButton("🔍 Phóng to")
        btn_zoom.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_zoom.setStyleSheet("""
            QPushButton {
                background: #EBF3FB; color: #2980B9;
                border: 1px solid #DEE2E6; border-radius: 5px;
                padding: 4px 12px; font-size: 11px; font-weight: bold;
            }
            QPushButton:hover { background: #D6EAF8; border-color: #2980B9; }
        """)
        btn_zoom.clicked.connect(self._on_zoom)

        btn_clear = QPushButton("Xóa log")
        btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_clear.setStyleSheet("""
            QPushButton {
                background: #F1F3F5; color: #6C757D;
                border: 1px solid #DEE2E6; border-radius: 5px;
                padding: 4px 12px; font-size: 11px;
            }
            QPushButton:hover { background: #E9ECEF; }
        """)
        btn_clear.clicked.connect(self._log_text.clear)

        btn_row.addWidget(btn_zoom)
        btn_row.addWidget(btn_clear)
        layout.addLayout(btn_row)

        return group

    def _on_zoom(self) -> None:
        self.show_log_overlay.emit(self._log_text.toPlainText())

    def eventFilter(self, obj, event) -> bool:
        if obj is self._log_text and event.type() == QEvent.Type.MouseButtonPress:
            if event.button() == Qt.MouseButton.LeftButton:
                self._on_zoom()
                return True
        return super().eventFilter(obj, event)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def update_node_list(self, graph: Graph) -> None:
        labels = sorted(n.label for n in graph.nodes)
        for combo in (self._src_combo, self._tgt_combo):
            combo.clear()
            for lbl in labels:
                combo.addItem(lbl)

    def log_step(self, step: dict, step_num: int) -> None:
        msg = step.get("message", "")
        # Remove emojis for cleaner text output
        for emoji in ["⚠️ ", "✅ ", "❌ ", "🌿 ", "🚫 ", "⚠️", "✅", "❌", "🌿", "🚫"]:
            msg = msg.replace(emoji, "")
        self._log_text.appendPlainText(f"[{step_num:3d}] {msg}")
        sb = self._log_text.verticalScrollBar()
        sb.setValue(sb.maximum())

    def log_message(self, msg: str) -> None:
        self._log_text.appendPlainText(msg)

    def set_running_state(self, running: bool) -> None:
        self._btn_pause.setText("⏸" if running else "▶")
        self._btn_run.setEnabled(not running)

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
                color: #27AE60;
            }
            QLabel { font-size: 11px; color: #495057; }
        """

    def _combo_style(self) -> str:
        return """
            QComboBox {
                background: #F8F9FA; color: #2C3E50;
                border: 1px solid #CED4DA; border-radius: 6px;
                padding: 5px 8px; font-size: 11px;
            }
            QComboBox:hover { border-color: #4A90D9; }
            QComboBox::drop-down { border: none; width: 20px; }
            QComboBox QAbstractItemView {
                background: white; color: #2C3E50;
                border: 1px solid #DEE2E6;
                selection-background-color: #EBF3FB;
                selection-color: #2980B9;
                outline: none;
            }
        """

    def _btn_icon_style(self, color: str, hover: str) -> str:
        return f"""
            QPushButton {{
                background: {color}; color: white;
                border: none; border-radius: 8px;
                font-size: 16px; font-weight: bold;
            }}
            QPushButton:hover {{ background: {hover}; }}
            QPushButton:pressed {{ background: {hover}; opacity: 0.8; }}
        """
