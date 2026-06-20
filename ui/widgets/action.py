"""
动作执行组件 - 显示执行动作类型、详细参数和耗时
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from ..theme import Theme

class ActionWidget(QWidget):
    """动作执行组件"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(Theme.PADDING, Theme.PADDING,
                                       Theme.PADDING, Theme.PADDING)
        main_layout.setSpacing(Theme.SPACING)

        top_layout = QHBoxLayout()
        self.action_title = QLabel("执行动作")
        self.action_title.setStyleSheet(
            f"color: {Theme.TEXT_SECONDARY}; font-size: 10px;"
        )
        self.delay_label = QLabel("0ms")
        self.delay_label.setStyleSheet(
            f"color: {Theme.TEXT_SECONDARY}; "
            f"font-family: {Theme.FONT_MONO}; font-size: 10px;"
        )
        top_layout.addWidget(self.action_title)
        top_layout.addStretch()
        top_layout.addWidget(self.delay_label)

        action_layout = QHBoxLayout()
        self.icon_label = QLabel("\u26A1")
        self.icon_label.setStyleSheet("font-size: 12px;")
        self.action_label = QLabel("等待指令")
        self.action_label.setStyleSheet(
            f"color: {Theme.INFO_BLUE}; font-size: 14px; font-weight: bold;"
        )
        action_layout.addWidget(self.icon_label)
        action_layout.addWidget(self.action_label)
        action_layout.addStretch()

        self.detail_label = QLabel("--")
        self.detail_label.setStyleSheet(f"""
            QLabel {{
                color: {Theme.TEXT_PRIMARY};
                font-family: {Theme.FONT_MONO};
                font-size: 11px;
                background-color: rgba(255, 255, 255, 0.06);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 4px;
                padding: 2px 8px;
            }}
        """)

        main_layout.addLayout(top_layout)
        main_layout.addLayout(action_layout)
        main_layout.addWidget(self.detail_label)

        self.setStyleSheet("ActionWidget { background-color: transparent; }")

    def update_action(self, action_type: str, detail: str, duration: str) -> None:
        self.action_label.setText(action_type)
        self.detail_label.setText(detail)
        self.delay_label.setText(duration)
