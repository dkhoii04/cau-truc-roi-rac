"""
ui/main_window.py  (v2 — Light Mode)
======================================
Cửa sổ chính với giao diện sáng, toolbar trực quan.

Layout:
  ┌──────────────────────────────────────────────────────────┐
  │  Toolbar: [Chọn] [Thêm cạnh] | [Mẫu▼] [Lưu] [Mở] [Xóa]│
  ├────────────┬─────────────────────────────┬───────────────┤
  │  Left Panel│      Canvas (trắng)         │  Right Panel  │
  │  Cài đặt   │                             │  Thuật toán   │
  │  Nhập text │                             │  Animation    │
  │  280px     │      Vẽ đồ thị              │  Log bước     │
  │            │                             │  280px        │
  ├────────────┴─────────────────────────────┴───────────────┤
  │  Bottom: Ma trận kề | Danh sách kề | Danh sách cạnh      │
  ├──────────────────────────────────────────────────────────┤
  │  Statusbar                                               │
  └──────────────────────────────────────────────────────────┘
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Generator, Optional

from PyQt6.QtCore import Qt, QTimer, pyqtSlot, QThread, pyqtSignal
from PyQt6.QtGui import QAction, QFont, QKeySequence, QIcon, QColor
from PyQt6.QtWidgets import (
    QFileDialog, QFrame, QHBoxLayout, QLabel,
    QMainWindow, QMessageBox, QSizePolicy,
    QSplitter, QStatusBar, QToolBar, QToolButton,
    QVBoxLayout, QWidget, QButtonGroup, QPushButton,
    QInputDialog, QLineEdit, QProgressDialog,
)

from core.graph import Graph
from core.graph_io import load_graph, parse_text_input, save_graph
from ui.algo_panel import AlgoPanel
from ui.canvas_widget import CanvasWidget, MODE_SELECT, MODE_ADD_EDGE
from ui.control_panel import ControlPanel

from algorithms.traversal import bfs, dfs
from algorithms.shortest_path import dijkstra, bellman_ford
from algorithms.bipartite import check_bipartite
from algorithms.spanning_tree import prim, kruskal
from algorithms.max_flow import ford_fulkerson
from algorithms.euler import fleury, hierholzer


class MainWindow(QMainWindow):
    """Cửa sổ chính — Light Mode."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Ứng Dụng Đồ Thị — Cấu Trúc Rời Rạc")
        self.resize(1440, 880)
        self.setMinimumSize(960, 640)

        self._graph = Graph(directed=False, weighted=False)

        # Animation
        self._algo_generator: Optional[Generator] = None
        self._algo_timer = QTimer(self)
        self._algo_timer.timeout.connect(self._advance_step)
        self._algo_running = False
        self._step_count = 0
        self._anim_speed_ms = 600

        self._setup_ui()
        self._setup_toolbar()
        self._setup_menu()
        self._connect_signals()

        # Load mẫu 1 để demo ngay khi mở
        self._load_sample(1)

    # ------------------------------------------------------------------
    # UI Setup
    # ------------------------------------------------------------------

    def _setup_ui(self) -> None:
        # Toàn bộ nền trắng
        self.setStyleSheet("""
            QMainWindow { background: #F8F9FA; }
        """)

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Horizontal splitter: left | canvas | right ────────────────
        self._h_splitter = QSplitter(Qt.Orientation.Horizontal)
        self._h_splitter.setHandleWidth(4)

        # Left panel
        self._control_panel = ControlPanel(self._graph)
        self._h_splitter.addWidget(self._control_panel)

        # Canvas (center)
        self._canvas = CanvasWidget(self._graph)
        self._canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        self._h_splitter.addWidget(self._canvas)

        # Right panel
        self._algo_panel = AlgoPanel(self._graph)
        self._h_splitter.addWidget(self._algo_panel)

        self._h_splitter.setSizes([260, 920, 260])
        self._h_splitter.setStretchFactor(1, 1)

        root.addWidget(self._h_splitter)

        # ── Status bar ────────────────────────────────────────────────
        self._status_label = QLabel("Sẵn sàng  •  Double-click vào canvas để tạo đỉnh")
        self._status_label.setStyleSheet("""
            QLabel {
                color: #495057;
                font-size: 12px;
                padding: 3px 10px;
            }
        """)
        status_bar = QStatusBar()
        status_bar.addWidget(self._status_label, 1)
        status_bar.setStyleSheet("""
            QStatusBar {
                background: #FFFFFF;
                border-top: 1px solid #DEE2E6;
                font-size: 12px;
            }
        """)
        self.setStatusBar(status_bar)

    # ------------------------------------------------------------------
    # Toolbar
    # ------------------------------------------------------------------

    def _setup_toolbar(self) -> None:
        toolbar = QToolBar("Main Toolbar")
        toolbar.setMovable(False)
        toolbar.setIconSize(__import__('PyQt6.QtCore', fromlist=['QSize']).QSize(20, 20))
        toolbar.setStyleSheet("""
            QToolBar {
                background: #FFFFFF;
                border-bottom: 1px solid #DEE2E6;
                padding: 4px 8px;
                spacing: 4px;
            }
            QToolButton {
                background: transparent;
                color: #495057;
                border: 1px solid transparent;
                border-radius: 6px;
                padding: 5px 12px;
                font-size: 12px;
                font-weight: 500;
            }
            QToolButton:hover {
                background: #F1F3F5;
                border-color: #DEE2E6;
            }
            QToolButton:checked {
                background: #EBF3FB;
                border-color: #4A90D9;
                color: #2980B9;
                font-weight: bold;
            }
            QToolButton:pressed {
                background: #D6EAF8;
            }
        """)
        self.addToolBar(toolbar)

        # ── Mode tools ────────────────────────────────────────────────
        lbl_mode = QLabel("  Chế độ: ")
        lbl_mode.setStyleSheet("color: #6C757D; font-size: 12px; margin-right: 4px;")
        toolbar.addWidget(lbl_mode)

        self._btn_mode_select = QToolButton()
        self._btn_mode_select.setText("🖱️  Di chuyển")
        self._btn_mode_select.setCheckable(True)
        self._btn_mode_select.setChecked(True)
        self._btn_mode_select.setToolTip("Chọn / Di chuyển đỉnh (S)")
        self._btn_mode_select.clicked.connect(lambda: self._set_tool_mode(MODE_SELECT))
        toolbar.addWidget(self._btn_mode_select)

        self._btn_mode_edge = QToolButton()
        self._btn_mode_edge.setText("➕  Thêm cạnh")
        self._btn_mode_edge.setCheckable(True)
        self._btn_mode_edge.setToolTip("Vẽ cạnh giữa 2 đỉnh (E)")
        self._btn_mode_edge.clicked.connect(lambda: self._set_tool_mode(MODE_ADD_EDGE))
        toolbar.addWidget(self._btn_mode_edge)

        # Button group (radio behavior)
        self._mode_group = QButtonGroup(self)
        self._mode_group.addButton(self._btn_mode_select)
        self._mode_group.addButton(self._btn_mode_edge)
        self._mode_group.setExclusive(True)

        toolbar.addSeparator()

        # ── Sample graphs ─────────────────────────────────────────────
        lbl_sample = QLabel(" Đồ thị mẫu: ")
        lbl_sample.setStyleSheet("color: #6C757D; font-size: 12px;")
        toolbar.addWidget(lbl_sample)

        for i, name in enumerate([
            ("1", "BFS/DFS"),
            ("2", "Dijkstra"),
            ("3", "MST"),
            ("4", "Max Flow"),
        ], 1):
            btn = QToolButton()
            btn.setText(f"  Mẫu {i}: {name[1]}  ")
            btn.setToolTip(f"Tải đồ thị mẫu {i} ({name[1]})")
            btn.clicked.connect(lambda checked, sid=i: self._load_sample(sid))
            toolbar.addWidget(btn)

        toolbar.addSeparator()

        # ── File actions ──────────────────────────────────────────────
        btn_new = QToolButton()
        btn_new.setText("🆕  Mới")
        btn_new.setToolTip("Tạo đồ thị mới (Ctrl+N)")
        btn_new.clicked.connect(self._new_graph)
        toolbar.addWidget(btn_new)

        btn_save = QToolButton()
        btn_save.setText("💾  Lưu")
        btn_save.setToolTip("Lưu đồ thị (Ctrl+S)")
        btn_save.clicked.connect(self._save_graph)
        toolbar.addWidget(btn_save)

        btn_open = QToolButton()
        btn_open.setText("📂  Mở")
        btn_open.setToolTip("Mở file đồ thị (Ctrl+O)")
        btn_open.clicked.connect(self._load_graph)
        toolbar.addWidget(btn_open)

        toolbar.addSeparator()

        btn_fit = QToolButton()
        btn_fit.setText("🔍  Fit")
        btn_fit.setToolTip("Vừa màn hình (Ctrl+Shift+F)")
        btn_fit.clicked.connect(self._canvas.fit_in_view)
        toolbar.addWidget(btn_fit)

        btn_clear = QToolButton()
        btn_clear.setText("🗑️  Xóa")
        btn_clear.setToolTip("Xóa toàn bộ đồ thị")
        btn_clear.setStyleSheet("""
            QToolButton {
                color: #E74C3C;
                border: 1px solid transparent;
                border-radius: 6px;
                padding: 5px 12px;
                font-size: 12px;
            }
            QToolButton:hover { background: #FDEDEC; border-color: #E74C3C; }
        """)
        btn_clear.clicked.connect(self._clear_graph)
        toolbar.addWidget(btn_clear)

        # Spacer + help
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        toolbar.addWidget(spacer)

        btn_help = QToolButton()
        btn_help.setText("❓  Trợ giúp")
        btn_help.clicked.connect(self._show_help)
        toolbar.addWidget(btn_help)

    def _set_tool_mode(self, mode: str) -> None:
        self._canvas.set_mode(mode)
        if mode == MODE_SELECT:
            self._btn_mode_select.setChecked(True)
        else:
            self._btn_mode_edge.setChecked(True)

    # ------------------------------------------------------------------
    # Menu
    # ------------------------------------------------------------------

    def _setup_menu(self) -> None:
        menubar = self.menuBar()
        menubar.setStyleSheet("""
            QMenuBar {
                background: #FFFFFF;
                color: #2C3E50;
                border-bottom: 1px solid #DEE2E6;
                font-size: 12px;
            }
            QMenuBar::item { padding: 5px 12px; border-radius: 4px; }
            QMenuBar::item:selected { background: #EBF3FB; color: #2980B9; }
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

        # File
        fm = menubar.addMenu("File")
        acts = [
            ("🆕 Đồ thị mới", QKeySequence.StandardKey.New, self._new_graph),
            ("📂 Mở file...", QKeySequence.StandardKey.Open, self._load_graph),
            ("💾 Lưu...", QKeySequence.StandardKey.Save, self._save_graph),
            None,
            ("❌ Thoát", "Ctrl+Q", self.close),
        ]
        for a in acts:
            if a is None:
                fm.addSeparator()
            else:
                act = QAction(a[0], self)
                act.setShortcut(a[1])
                act.triggered.connect(a[2])
                fm.addAction(act)

        # Graph
        gm = menubar.addMenu("Đồ Thị")
        act_fit = QAction("🔍 Vừa màn hình", self)
        act_fit.setShortcut("Ctrl+Shift+F")
        act_fit.triggered.connect(self._canvas.fit_in_view)
        gm.addAction(act_fit)

        act_clear = QAction("🗑️ Xóa đồ thị", self)
        act_clear.triggered.connect(self._clear_graph)
        gm.addAction(act_clear)
        gm.addSeparator()

        for i, name in enumerate(["BFS/DFS", "Dijkstra", "MST (Prim/Kruskal)", "Max Flow"], 1):
            a = QAction(f"📎 Mẫu {i}: {name}", self)
            a.triggered.connect(lambda checked, sid=i: self._load_sample(sid))
            gm.addAction(a)

        # Help
        hm = menubar.addMenu("Trợ Giúp")
        act_h = QAction("📖 Hướng dẫn", self)
        act_h.triggered.connect(self._show_help)
        hm.addAction(act_h)

        act_key = QAction("🔑 Cấu hình Gemini API Key...", self)
        act_key.triggered.connect(self._configure_api_key)
        hm.addAction(act_key)

        act_ab = QAction("ℹ️ Về ứng dụng", self)
        act_ab.triggered.connect(self._show_about)
        hm.addAction(act_ab)

    # ------------------------------------------------------------------
    # Connect signals
    # ------------------------------------------------------------------

    def _connect_signals(self) -> None:
        self._canvas.graph_changed.connect(self._on_graph_changed)
        self._canvas.status_message.connect(self._set_status)

        self._control_panel.graph_type_changed.connect(self._on_graph_type_changed)
        self._control_panel.text_input_applied.connect(self._on_text_input)
        self._control_panel.save_requested.connect(self._save_graph)
        self._control_panel.load_requested.connect(self._load_graph)
        self._control_panel.clear_requested.connect(self._clear_graph)
        self._control_panel.fit_requested.connect(self._canvas.fit_in_view)
        self._control_panel.show_repr_requested.connect(self._show_repr_overlay)
        self._control_panel.import_image_requested.connect(self._on_import_image)

        self._algo_panel.run_algorithm.connect(self._on_run_algorithm)
        self._algo_panel.step_forward.connect(self._advance_step)
        self._algo_panel.pause_resume.connect(self._toggle_pause)
        self._algo_panel.reset_animation.connect(self._reset_animation)
        self._algo_panel.speed_changed.connect(self._on_speed_changed)
        self._algo_panel.show_log_overlay.connect(self._show_log_overlay)

    # ------------------------------------------------------------------
    # Graph event handlers
    # ------------------------------------------------------------------

    @pyqtSlot()
    def _on_graph_changed(self) -> None:
        self._algo_panel.update_node_list(self._graph)

    @pyqtSlot(bool, bool)
    def _on_graph_type_changed(self, directed: bool, weighted: bool) -> None:
        self._canvas.update_graph_type(directed, weighted)
        self._on_graph_changed()
        kind = "có hướng" if directed else "vô hướng"
        wt = "có trọng số" if weighted else "không trọng số"
        self._set_status(f"Đồ thị: {kind}, {wt}")

    @pyqtSlot(str)
    def _on_text_input(self, text: str) -> None:
        if not text.strip():
            return

        # Lưu số node trước khi thêm (để auto-layout node mới)
        before_count = self._graph.node_count
        errors = parse_text_input(text, self._graph)

        # Auto-layout các node mới thêm (tọa độ = 0)
        self._auto_layout_new_nodes(before_count)

        self._canvas.reload_from_graph()
        self._canvas.fit_in_view()

        if errors:
            QMessageBox.warning(
                self, "Lỗi nhập liệu",
                "Một số dòng không hợp lệ:\n" + "\n".join(errors)
            )
        self._set_status(
            f"Đã thêm: {self._graph.node_count} đỉnh, {self._graph.edge_count} cạnh"
        )

    def _auto_layout_new_nodes(self, before_count: int) -> None:
        """Gán tọa độ vòng tròn cho các node mới thêm (x=0, y=0)."""
        new_nodes = [n for n in self._graph.nodes
                     if n.x == 0.0 and n.y == 0.0]
        total = len(new_nodes)
        if total == 0:
            return
        cx, cy = 350.0, 280.0
        r = max(120.0, 35.0 * total)
        for i, node in enumerate(new_nodes):
            angle = 2 * math.pi * i / total - math.pi / 2
            node.x = cx + r * math.cos(angle)
            node.y = cy + r * math.sin(angle)

    # ------------------------------------------------------------------
    # File handlers
    # ------------------------------------------------------------------

    def _new_graph(self) -> None:
        if QMessageBox.question(
            self, "Xác nhận", "Tạo đồ thị mới? Dữ liệu hiện tại sẽ mất.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        ) == QMessageBox.StandardButton.Yes:
            self._graph.clear()
            self._graph.directed = False
            self._graph.weighted = False
            self._canvas.reload_from_graph()
            self._control_panel.sync_from_graph(self._graph)
            self._reset_animation()
            self._set_status("Đã tạo đồ thị mới.")

    def _save_graph(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self, "Lưu đồ thị", str(Path.home()),
            "JSON (*.json);;Text (*.txt)"
        )
        if not path:
            return
        try:
            save_graph(self._graph, path)
            self._set_status(f"Đã lưu: {Path(path).name}")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi lưu file", str(e))

    def _load_graph(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Mở file đồ thị", str(Path.home()),
            "JSON (*.json);;Text (*.txt);;All (*)"
        )
        if not path:
            return
        try:
            self._graph = load_graph(path)
            self._canvas.graph = self._graph
            self._control_panel.sync_from_graph(self._graph)
            self._canvas.fit_in_view()
            self._reset_animation()
            self._set_status(f"Đã mở: {Path(path).name}")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi đọc file", str(e))

    def _clear_graph(self) -> None:
        if QMessageBox.question(
            self, "Xác nhận", "Xóa toàn bộ đồ thị?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        ) == QMessageBox.StandardButton.Yes:
            self._graph.clear()
            self._canvas.reload_from_graph()
            self._reset_animation()
            self._set_status("Đã xóa đồ thị.")

    # ------------------------------------------------------------------
    # Algorithm handlers
    # ------------------------------------------------------------------

    @pyqtSlot(str, dict)
    def _on_run_algorithm(self, algo_key: str, params: dict) -> None:
        self._reset_animation()
        self._canvas.reset_colors()

        # Validate graph not empty
        if self._graph.node_count == 0:
            QMessageBox.warning(self, "Lỗi", "Đồ thị chưa có đỉnh nào!")
            return

        try:
            gen = self._build_generator(algo_key, params)
        except Exception as e:
            QMessageBox.warning(self, "Lỗi", f"Không thể chạy thuật toán:\n{e}")
            return

        self._algo_generator = gen
        self._algo_running = True
        self._step_count = 0
        self._algo_panel.set_running_state(True)
        self._algo_panel.log_message(f"=== {algo_key.upper()} | {params} ===")
        self._algo_timer.start(self._anim_speed_ms)
        self._set_status(f"Đang chạy: {algo_key.upper()}")

    def _build_generator(self, algo_key: str, params: dict) -> Generator:
        g = self._graph
        src = params.get("source", "")
        tgt = params.get("target", "")

        builders = {
            "bfs":            lambda: bfs(g, src),
            "dfs":            lambda: dfs(g, src),
            "dijkstra":       lambda: dijkstra(g, src, tgt or None),
            "bellman_ford":   lambda: bellman_ford(g, src, tgt or None),
            "bipartite":      lambda: check_bipartite(g),
            "prim":           lambda: prim(g, src or None),
            "kruskal":        lambda: kruskal(g),
            "ford_fulkerson": lambda: ford_fulkerson(g, src, tgt),
            "fleury":         lambda: fleury(g),
            "hierholzer":     lambda: hierholzer(g),
        }
        if algo_key not in builders:
            raise ValueError(f"Thuật toán không hợp lệ: {algo_key}")
        return builders[algo_key]()

    def _advance_step(self) -> None:
        if self._algo_generator is None:
            self._stop_animation()
            return
        try:
            step = next(self._algo_generator)
            self._step_count += 1
            self._canvas.apply_step(step)
            self._algo_panel.log_step(step, self._step_count)
            msg = step.get("message", "")
            if step.get("action") == "done":
                self._stop_animation()
                self._set_status(f"✅ Hoàn tất: {msg[:90]}")
            else:
                self._set_status(f"[{self._step_count}] {msg[:90]}")
        except StopIteration:
            self._stop_animation()
        except Exception as e:
            self._stop_animation()
            QMessageBox.warning(self, "Lỗi animation", str(e))

    def _stop_animation(self) -> None:
        self._algo_timer.stop()
        self._algo_running = False
        self._algo_panel.set_running_state(False)

    def _toggle_pause(self) -> None:
        if self._algo_timer.isActive():
            self._algo_timer.stop()
            self._algo_running = False
            self._algo_panel.set_running_state(False)
            self._set_status("Đã tạm dừng.")
        elif self._algo_generator is not None:
            self._algo_timer.start(self._anim_speed_ms)
            self._algo_running = True
            self._algo_panel.set_running_state(True)
            self._set_status("Tiếp tục chạy...")

    def _reset_animation(self) -> None:
        self._stop_animation()
        self._algo_generator = None
        self._step_count = 0
        self._canvas.reset_colors()

    @pyqtSlot(int)
    def _on_speed_changed(self, ms: int) -> None:
        self._anim_speed_ms = ms
        if self._algo_timer.isActive():
            self._algo_timer.setInterval(ms)

    # ------------------------------------------------------------------
    # Sample graphs
    # ------------------------------------------------------------------

    def _load_sample(self, sample_id: int) -> None:
        self._graph.clear()
        self._reset_animation()

        if sample_id == 1:
            self._graph.directed = False
            self._graph.weighted = False
            positions = {
                "A": (420, 80),  "B": (220, 220), "C": (620, 220),
                "D": (100, 380), "E": (340, 380), "F": (540, 380),
                "G": (220, 520),
            }
            edges = [("A","B"),("A","C"),("B","D"),("B","E"),
                     ("C","F"),("D","G"),("E","G")]

        elif sample_id == 2:
            self._graph.directed = True
            self._graph.weighted = True
            positions = {
                "A": (80, 300), "B": (280, 140), "C": (280, 460),
                "D": (480, 300),"E": (480, 500), "F": (680, 400),
            }
            edges = [("A","B",4),("A","C",2),("B","C",1),("B","D",5),
                     ("C","D",8),("C","E",10),("D","E",2),("D","F",6),("E","F",3)]

        elif sample_id == 3:
            self._graph.directed = False
            self._graph.weighted = True
            positions = {
                "A": (80, 220),  "B": (240, 100),"C": (400, 220),
                "D": (560, 100), "E": (720, 220),"F": (560, 340),
                "G": (400, 460), "H": (240, 340),"I": (400, 340),
            }
            edges = [
                ("A","B",4), ("A","H",8), ("B","C",8), ("B","H",11),
                ("C","D",7), ("C","F",4), ("C","I",2), ("D","E",9),
                ("D","F",14),("E","F",10),("F","G",2), ("G","H",1),
                ("G","I",6), ("H","I",7),
            ]

        elif sample_id == 4:
            self._graph.directed = True
            self._graph.weighted = True
            positions = {
                "S": (80, 300),  "A": (280, 140),"B": (280, 460),
                "C": (480, 140), "D": (480, 460),"T": (680, 300),
            }
            edges = [("S","A",10),("S","B",10),("A","C",4),("A","B",2),
                     ("A","D",8), ("B","D",9), ("C","T",10),("D","C",6),("D","T",10)]
        else:
            return

        for label, (x, y) in positions.items():
            self._graph.add_node(label, x, y)
        for e in edges:
            if len(e) == 3:
                self._graph.add_edge(*e)
            else:
                self._graph.add_edge(*e, weight=1.0)

        self._control_panel.sync_from_graph(self._graph)
        self._canvas.reload_from_graph()
        self._canvas.fit_in_view()
        self._set_status(f"Đã tải đồ thị mẫu {sample_id}.")

    # ------------------------------------------------------------------
    # Help / About
    # ------------------------------------------------------------------

    def _show_help(self) -> None:
        QMessageBox.information(
            self, "Hướng dẫn sử dụng",
            "🖱️  TƯƠNG TÁC CANVAS:\n\n"
            "• Chế độ Di chuyển:\n"
            "   - Double-click vào vùng trống → Tạo đỉnh mới\n"
            "   - Kéo đỉnh → Di chuyển\n"
            "   - Chuột phải vào đỉnh → Thêm cạnh / Đổi tên / Xóa\n"
            "   - Chuột phải vào cạnh → Sửa trọng số / Xóa\n\n"
            "• Chế độ Thêm cạnh:\n"
            "   - Click đỉnh nguồn → Click đỉnh đích → Cạnh được tạo\n"
            "   - Esc để hủy\n\n"
            "• Scroll chuột → Zoom in/out\n"
            "• Click giữa + kéo → Pan\n"
            "• Delete → Xóa đỉnh đang chọn\n\n"
            "🧮  CHẠY THUẬT TOÁN:\n\n"
            "• Chọn thuật toán ở panel phải\n"
            "• Chọn đỉnh Source / Target nếu cần\n"
            "• Nhấn ▶ Chạy → Animation tự động\n"
            "• Điều chỉnh tốc độ bằng thanh kéo\n"
            "• ⏸ Dừng  •  ⏭ Bước tiếp  •  ↩ Reset\n"
        )

    def _show_about(self) -> None:
        QMessageBox.about(
            self, "Về ứng dụng",
            "<h2>Ứng Dụng Đồ Thị</h2>"
            "<p>Phiên bản 2.0  •  Môn Cấu Trúc Rời Rạc</p>"
            "<hr>"
            "<p><b>Thuật toán:</b> BFS, DFS, Dijkstra, Bellman-Ford, "
            "Prim, Kruskal, Ford-Fulkerson, Fleury, Hierholzer, Bipartite</p>"
            "<p><b>Công nghệ:</b> Python 3.10+, PyQt6</p>"
        )

    # ------------------------------------------------------------------
    # Keyboard shortcuts
    # ------------------------------------------------------------------

    def keyPressEvent(self, event) -> None:
        if event.key() == Qt.Key.Key_S and not event.modifiers():
            self._set_tool_mode(MODE_SELECT)
        elif event.key() == Qt.Key.Key_E and not event.modifiers():
            self._set_tool_mode(MODE_ADD_EDGE)
        else:
            super().keyPressEvent(event)

    # ------------------------------------------------------------------
    # Utilities
    # ------------------------------------------------------------------

    def _set_status(self, msg: str) -> None:
        self._status_label.setText(msg)

    @pyqtSlot(str)
    def _show_log_overlay(self, text: str) -> None:
        from ui.log_overlay import LogOverlay
        self._log_overlay = LogOverlay(self, text)

    @pyqtSlot()
    def _show_repr_overlay(self) -> None:
        from ui.repr_overlay import RepresentationOverlay
        self._repr_overlay = RepresentationOverlay(self, self._graph)

    # ------------------------------------------------------------------
    # AI Vision slots & handlers
    # ------------------------------------------------------------------

    def _configure_api_key(self) -> None:
        from core.ai_vision import load_api_key, save_api_key
        old_key = load_api_key()
        key, ok = QInputDialog.getText(
            self, "Cấu hình Gemini API Key",
            "Nhập Gemini API Key của bạn (miễn phí từ Google AI Studio):\n"
            "Chừa trống và nhấn OK để xóa key.",
            QLineEdit.EchoMode.Normal,
            old_key
        )
        if ok:
            save_api_key(key.strip())
            if key.strip():
                self._set_status("Đã cập nhật Gemini API Key.")
                QMessageBox.information(self, "Thành công", "Đã lưu Gemini API Key mới.")
            else:
                self._set_status("Đã xóa Gemini API Key.")
                QMessageBox.information(self, "Đã xóa", "Đã xóa API Key thành công.")

    @pyqtSlot()
    def _on_import_image(self) -> None:
        from core.ai_vision import load_api_key, save_api_key
        key = load_api_key()
        if not key:
            key, ok = QInputDialog.getText(
                self, "Nhập Gemini API Key",
                "Tính năng này sử dụng Gemini API miễn phí.\n"
                "1. Hãy truy cập: https://aistudio.google.com/app/apikey để lấy key.\n"
                "2. Dán API Key của bạn vào đây:",
                QLineEdit.EchoMode.Normal
            )
            if not ok or not key.strip():
                return
            key = key.strip()
            save_api_key(key)

        file_path, _ = QFileDialog.getOpenFileName(
            self, "Chọn ảnh đồ thị", "",
            "Hình ảnh (*.png *.jpg *.jpeg *.webp);;Tất cả các file (*)"
        )
        if not file_path:
            return

        progress = QProgressDialog(
            "Đang gửi ảnh tới Gemini AI để nhận diện đồ thị...\n(Quá trình này mất khoảng 5-10 giây)",
            None, 0, 0, self
        )
        progress.setWindowTitle("AI Đang Phân Tích")
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        progress.setCancelButton(None)
        progress.show()

        # Tạo thread phụ chạy ngầm tránh treo UI
        self._ai_worker = AIVisionWorker(file_path, key)

        def on_success(graph_data: dict) -> None:
            progress.accept()
            self._apply_ai_graph(graph_data)

        def on_failure(err_msg: str) -> None:
            progress.reject()
            if "API_KEY_INVALID" in err_msg or "400" in err_msg or "403" in err_msg:
                QMessageBox.warning(
                    self, "Lỗi API Key",
                    f"Gemini API báo lỗi xác thực. Có thể API Key không đúng hoặc đã hết hạn.\n\n"
                    f"Chi tiết: {err_msg}\n\n"
                    f"Hệ thống sẽ xóa API Key hiện tại để bạn có thể nhập lại."
                )
                save_api_key("")
            else:
                QMessageBox.critical(
                    self, "Lỗi nhận dạng AI",
                    f"Không thể nhận dạng đồ thị từ hình ảnh:\n{err_msg}"
                )

        self._ai_worker.finished.connect(on_success)
        self._ai_worker.error.connect(on_failure)
        self._ai_worker.start()

    def _apply_ai_graph(self, data: dict) -> None:
        try:
            self._graph.clear()
            self._reset_animation()

            meta = data.get("metadata", {})
            directed = meta.get("directed", False)
            weighted = meta.get("weighted", False)

            self._graph.directed = directed
            self._graph.weighted = weighted

            # Thêm các đỉnh và lấy tọa độ ước lượng
            nodes_list = data.get("nodes", [])
            for node_data in nodes_list:
                label = str(node_data.get("label", "")).strip()
                if not label:
                    continue
                x = float(node_data.get("x", 0.0))
                y = float(node_data.get("y", 0.0))
                self._graph.add_node(label, x, y)

            # Nếu tất cả tọa độ đều bằng 0, thực hiện auto-layout
            if all(n.x == 0.0 and n.y == 0.0 for n in self._graph.nodes):
                self._auto_layout_new_nodes(0)

            # Thêm các cạnh
            edges_list = data.get("edges", [])
            for edge_data in edges_list:
                src = str(edge_data.get("source", "")).strip()
                tgt = str(edge_data.get("target", "")).strip()
                if not src or not tgt:
                    continue
                weight = float(edge_data.get("weight", 1.0))

                # Đảm bảo các đỉnh nguồn/đích đã tồn tại
                if not self._graph.has_node(src):
                    self._graph.add_node(src)
                if not self._graph.has_node(tgt):
                    self._graph.add_node(tgt)

                self._graph.add_edge(src, tgt, weight=weight)

            # Cập nhật giao diện
            self._control_panel.sync_from_graph(self._graph)
            self._canvas.reload_from_graph()
            self._canvas.update_graph_type(directed, weighted)
            self._canvas.fit_in_view()
            self._on_graph_changed()

            kind = "có hướng" if directed else "vô hướng"
            wt = "có trọng số" if weighted else "không trọng số"
            self._set_status(f"Nhập đồ thị AI thành công: {kind}, {wt}")

            QMessageBox.information(
                self, "Thành công",
                f"Đã dựng thành công đồ thị từ hình ảnh bằng AI!\n\n"
                f"• Số đỉnh: {self._graph.node_count}\n"
                f"• Số cạnh: {self._graph.edge_count}\n"
                f"• Loại đồ thị: {'Có hướng' if directed else 'Vô hướng'}, "
                f"{'Có trọng số' if weighted else 'Không trọng số'}"
            )
        except Exception as e:
            QMessageBox.critical(
                self, "Lỗi phân tích đồ thị",
                f"Không thể phân tích hoặc thêm đồ thị từ dữ liệu AI trả về:\n{str(e)}"
            )


class AIVisionWorker(QThread):
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, image_path: str, api_key: str) -> None:
        super().__init__()
        self.image_path = image_path
        self.api_key = api_key

    def run(self) -> None:
        try:
            from core.ai_vision import analyze_graph_image
            result = analyze_graph_image(self.image_path, self.api_key)
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))
