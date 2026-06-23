"""
ui/log_overlay.py
==================
Widget phủ (overlay) hiển thị toàn màn hình nhật ký thuật toán.
Làm mờ nền xung quanh và tự động đóng khi click ra ngoài vùng trung tâm.
"""

from PyQt6.QtCore import Qt, QEvent
from PyQt6.QtGui import QPainter, QColor, QFont
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPlainTextEdit, QPushButton, QGraphicsDropShadowEffect,
)


class LogOverlay(QWidget):
    """
    Widget overlay hiển thị toàn màn hình nhật ký thuật toán.
    Tự động co giãn theo MainWindow.
    """

    def __init__(self, parent: QWidget, log_text: str) -> None:
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Trải rộng phủ kín cửa sổ cha
        self.setGeometry(parent.rect())

        self.dialog_width = 720
        self.dialog_height = 540

        self._setup_ui(log_text)

        # Lắng nghe sự kiện của cửa sổ cha để tự động resize theo cửa sổ cha
        parent.installEventFilter(self)
        self.show()
        self.raise_()

    def _setup_ui(self, log_text: str) -> None:
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Khung hộp thoại trung tâm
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

        # Hiệu ứng đổ bóng nâng nổi bật
        shadow = QGraphicsDropShadowEffect(self.container)
        shadow.setBlurRadius(30)
        shadow.setOffset(0, 10)
        shadow.setColor(QColor(0, 0, 0, 70))
        self.container.setGraphicsEffect(shadow)

        # Layout trong hộp thoại
        layout = QVBoxLayout(self.container)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        # Tiêu đề
        title_row = QHBoxLayout()
        title = QLabel("📋  Chi Tiết Nhật Ký Bước", self.container)
        title.setStyleSheet("""
            QLabel {
                font-size: 15px;
                font-weight: bold;
                color: #2C3E50;
            }
        """)
        title_row.addWidget(title)

        hint = QLabel("Nhấp chuột ra vùng tối xung quanh để đóng", self.container)
        hint.setStyleSheet("color: #8E95A5; font-size: 11px;")
        title_row.addStretch()
        title_row.addWidget(hint)
        layout.addLayout(title_row)

        # Khung văn bản nhật ký
        self.text_edit = QPlainTextEdit(self.container)
        self.text_edit.setReadOnly(True)
        self.text_edit.setPlainText(log_text)
        self.text_edit.setFont(QFont("Consolas", 10))
        self.text_edit.setStyleSheet("""
            QPlainTextEdit {
                background: #F8F9FA;
                color: #2C3E50;
                border: 1px solid #DEE2E6;
                border-radius: 8px;
                padding: 12px;
                line-height: 1.6;
            }
        """)
        layout.addWidget(self.text_edit)

        # Tự động cuộn xuống cuối
        sb = self.text_edit.verticalScrollBar()
        sb.setValue(sb.maximum())

        # Hàng nút đóng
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

    def paintEvent(self, event) -> None:
        # Vẽ màn tối mờ xung quanh (dimmed background overlay)
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 110))

    def mousePressEvent(self, event) -> None:
        # Nếu nhấp chuột ra ngoài container thì đóng hộp thoại
        pos = event.position().toPoint()
        if not self.container.geometry().contains(pos):
            self.close()
        else:
            super().mousePressEvent(event)

    def eventFilter(self, obj, event) -> bool:
        # Tự cập nhật lại kích thước phủ kín cửa sổ cha khi cha resize
        if event.type() == QEvent.Type.Resize and obj is self.parent():
            self.setGeometry(self.parent().rect())
        return super().eventFilter(obj, event)
