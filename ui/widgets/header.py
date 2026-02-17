# -*- coding: utf-8 -*-
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel
from PySide6.QtCore import Qt
from ..theme import Theme

class HeaderWidget(QWidget):
    """顶部状态栏组件"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        # 主布局
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 5, 10, 5)

        # 左侧程序名
        self.title_label = QLabel("AutoHelper")
        self.title_label.setStyleSheet(f"color: {Theme.TEXT_SECONDARY}; font-size: 12px;")

        # 中间状态大字
        self.status_label = QLabel("已停止")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet(
            f"color: {Theme.STATUS_STOPPED}; font-size: 24px; font-weight: bold;"
        )

        # 添加到布局
        layout.addWidget(self.title_label)
        layout.addStretch(1)
        layout.addWidget(self.status_label)
        layout.addStretch(1)

    def update_status(self, status_text):
        """更新状态显示"""
        self.status_label.setText(status_text)

        # 根据文本内容决定颜色
        if "运行" in status_text:
            color = Theme.STATUS_RUNNING
        elif "暂停" in status_text or "等待" in status_text:
            color = Theme.STATUS_WAITING
        else:
            color = Theme.STATUS_STOPPED

        self.status_label.setStyleSheet(f"color: {color}; font-size: 24px; font-weight: bold;")
