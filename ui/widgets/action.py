# -*- coding: utf-8 -*-
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from ..theme import Theme

class ActionWidget(QWidget):
    """动作执行组件"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        # 外层布局
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(5)

        # 顶部：标题 + 耗时
        top_layout = QHBoxLayout()

        self.action_title = QLabel("执行动作")
        self.action_title.setStyleSheet(f"color: {Theme.TEXT_SECONDARY}; font-size: 10px;")

        self.delay_label = QLabel("耗时: 0ms")
        self.delay_label.setStyleSheet(f"color: {Theme.TEXT_SECONDARY}; font-size: 10px; font-family: '{Theme.FONT_MONO}';")

        top_layout.addWidget(self.action_title)
        top_layout.addStretch()
        top_layout.addWidget(self.delay_label)

        # 动作内容 (如：点击 剧情跳过)
        self.action_label = QLabel("等待指令")
        self.action_label.setStyleSheet(f"color: {Theme.INFO_BLUE}; font-size: 14px; font-weight: bold;")

        # 详细参数 (如：坐标 (1200, 800))
        self.detail_label = QLabel("--")
        self.detail_label.setStyleSheet(f"color: {Theme.TEXT_PRIMARY}; font-family: '{Theme.FONT_MONO}'; font-size: 12px;")

        main_layout.addLayout(top_layout)
        main_layout.addWidget(self.action_label)
        main_layout.addWidget(self.detail_label)

        # 组件样式
        self.setStyleSheet(f"""
            ActionWidget {{
                background-color: {Theme.BACKGROUND};
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 8px;
            }}
        """)

    def update_action(self, action_type, detail, duration):
        """
        更新动作显示
        Args:
            action_type: 动作名称 (如 "剧情跳过")
            detail: 详情 (如 "坐标 (100, 200)" 或 "按键 F")
            duration: 耗时字符串
        """
        self.action_label.setText(f"执行: {action_type}")
        self.detail_label.setText(detail)
        self.delay_label.setText(f"耗时: {duration}")
