"""
悬浮窗主窗口
暗夜极光风格的半透明悬浮窗，包含状态栏、视觉感知和动作执行面板。
"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QVBoxLayout, QWidget, QLabel
from PySide6.QtWidgets import QGraphicsDropShadowEffect
from ui.theme import Theme
from ui.widgets.header import HeaderWidget
from ui.widgets.vision import VisionWidget
from ui.widgets.action import ActionWidget

class Overlay(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)

        screen = QApplication.primaryScreen().geometry()
        new_width = max(Theme.FIXED_WIDTH, int(screen.width() * Theme.FIXED_WIDTH_RATIO))
        self.setFixedWidth(new_width)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(Theme.PADDING, Theme.PADDING,
                                  Theme.PADDING, Theme.PADDING)
        layout.setSpacing(Theme.SPACING)

        self.header = HeaderWidget()
        self.vision = VisionWidget()
        self.action = ActionWidget()

        dpr = QApplication.primaryScreen().devicePixelRatio()
        divider_h = max(1, int(1 * dpr))

        self.divider1 = QLabel()
        self.divider1.setFixedHeight(divider_h)
        self.divider1.setStyleSheet(f"background-color: {Theme.DIVIDER_STYLE};")

        self.divider2 = QLabel()
        self.divider2.setFixedHeight(divider_h)
        self.divider2.setStyleSheet(f"background-color: {Theme.DIVIDER_STYLE};")

        layout.addWidget(self.header)
        layout.addWidget(self.divider1)
        layout.addWidget(self.vision)
        layout.addWidget(self.divider2)
        layout.addWidget(self.action)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setOffset(0, 0)
        shadow.setColor(Theme.GLOW_RUNNING)
        self.header_shadow = shadow
        self.header.setGraphicsEffect(shadow)

        self.dragging = False
        self.drag_position = None

        self.move(int(screen.width() * 0.02),
                  int(screen.height() * (1 - Theme.POS_BOTTOM_OFFSET_RATIO)))

    def update_status(self, status: str):
        self.header.update_status(status)
        if "运行" in status:
            color = Theme.GLOW_RUNNING
        elif "暂停" in status or "等待" in status:
            color = Theme.GLOW_WAITING
        else:
            color = Theme.GLOW_STOPPED
        self.header_shadow.setColor(color)
        self.divider1.setStyleSheet(f"background-color: {color};")

    def update_vision(self, target: str, confidence: float, duration: str):
        self.vision.update_result(target, confidence, duration)

    def update_action(self, action_type: str, detail: str, duration: str):
        self.action.update_action(action_type, detail, duration)

    # === 拖拽逻辑 ===
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dragging = True
            self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if self.dragging:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    def mouseReleaseEvent(self, event):
        self.dragging = False
