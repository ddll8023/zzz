# -*- coding: utf-8 -*-
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt, QTimer
from ..theme import Theme

class VisionWidget(QWidget):
    """视觉感知组件"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(5)

        # 标题
        self.title_label = QLabel("视觉感知")
        self.title_label.setStyleSheet(f"color: {Theme.TEXT_SECONDARY}; font-size: 10px;")

        # 目标内容
        self.target_label = QLabel("扫描中...")
        self.target_label.setStyleSheet(f"color: {Theme.TEXT_PRIMARY}; font-size: 16px; font-weight: bold;")

        # 置信度
        self.conf_label = QLabel("置信度: --%")
        self.conf_label.setStyleSheet(f"color: {Theme.INFO_BLUE}; font-family: '{Theme.FONT_MONO}';")

        # 耗时
        self.duration_label = QLabel("耗时: 0ms")
        self.duration_label.setStyleSheet(f"color: {Theme.TEXT_SECONDARY}; font-family: '{Theme.FONT_MONO}'; font-size: 10px;")

        layout.addWidget(self.title_label)
        layout.addWidget(self.target_label)
        layout.addWidget(self.conf_label)
        layout.addWidget(self.duration_label)

        # 样式定义
        self.default_style = f"""
            VisionWidget {{
                background-color: {Theme.BACKGROUND};
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 8px;
            }}
        """
        self.active_style = f"""
            VisionWidget {{
                background-color: {Theme.BACKGROUND};
                border: 1px solid {Theme.STATUS_RUNNING};
                border-radius: 8px;
            }}
        """
        self.setStyleSheet(self.default_style)

        # 闪烁定时器
        self.flash_timer = QTimer(self)
        self.flash_timer.setInterval(200) # 闪烁持续200ms
        self.flash_timer.setSingleShot(True)
        self.flash_timer.timeout.connect(lambda: self.setStyleSheet(self.default_style))

    def update_result(self, target_name, confidence, duration):
        """更新识别结果"""
        self.target_label.setText(f"识别: {target_name}")
        self.conf_label.setText(f"置信度: {confidence*100:.1f}%")
        self.duration_label.setText(f"耗时: {duration}")

        # 高置信度时闪烁边框
        if confidence > 0.8:
            self.setStyleSheet(self.active_style)
            self.flash_timer.start()
