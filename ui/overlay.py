from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QVBoxLayout, QWidget
from ui.theme import Theme
from ui.widgets.header import HeaderWidget
from ui.widgets.vision import VisionWidget
from ui.widgets.action import ActionWidget
class Overlay(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 窗口属性
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # 布局
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        
        # 组件
        self.header = HeaderWidget()
        self.vision = VisionWidget()
        self.action = ActionWidget()
        
        layout.addWidget(self.header)
        layout.addWidget(self.vision)
        layout.addWidget(self.action)
        
        # 拖拽状态
        self.dragging = False
        self.drag_position = None

        screen = QApplication.primaryScreen().geometry()
        self.move(50, screen.height() - 500)

    def update_status(self, status: str):
        """更新状态"""
        self.header.update_status(status)
        
    def update_vision(self, target: str, confidence: float, duration: str):
        """更新视觉识别结果"""
        self.vision.update_result(target, confidence, duration)

    def update_action(self, action_type: str, detail: str, duration: str):
        """更新动作执行信息"""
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
