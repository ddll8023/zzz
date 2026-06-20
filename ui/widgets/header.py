"""
顶部状态栏组件 - 单行紧凑布局，带呼吸灯
"""
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel
from PySide6.QtCore import Qt, QTimer
from ..theme import Theme

class HeaderWidget(QWidget):
    """顶部状态栏组件 - 单行紧凑布局，带呼吸灯"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self._cur_r = 255
        self._cur_g = 127
        self._cur_b = 80
        self._dot_alpha = 1.0
        self._dot_dimming = False
        self.init_ui()
        self.init_breathing()

    def init_ui(self) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(Theme.PADDING, 5, Theme.PADDING, 5)
        layout.setSpacing(Theme.SPACING)

        self.dot_label = QLabel("\u25CF")
        self.dot_label.setStyleSheet(
            f"color: {Theme.STATUS_STOPPED}; font-size: 10px;"
        )
        self.dot_label.setFixedWidth(12)

        self.title_label = QLabel("AutoHelper")
        self.title_label.setStyleSheet(
            f"color: {Theme.TEXT_SECONDARY}; font-size: 12px;"
        )

        self.status_label = QLabel("已停止")
        self.status_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.status_label.setStyleSheet(
            f"color: {Theme.STATUS_STOPPED}; font-size: 14px; font-weight: bold;"
        )

        layout.addWidget(self.dot_label)
        layout.addWidget(self.title_label)
        layout.addStretch(1)
        layout.addWidget(self.status_label)

    def init_breathing(self) -> None:
        self.breath_timer = QTimer(self)
        self.breath_timer.setInterval(50)
        self.breath_timer.timeout.connect(self._breath_step)
        self.breath_timer.start()

    def _breath_step(self) -> None:
        step = 0.05
        if self._dot_dimming:
            self._dot_alpha -= step
            if self._dot_alpha <= 0.3:
                self._dot_alpha = 0.3
                self._dot_dimming = False
        else:
            self._dot_alpha += step
            if self._dot_alpha >= 1.0:
                self._dot_alpha = 1.0
                self._dot_dimming = True
        self.dot_label.setStyleSheet(
            f"color: rgba({self._cur_r}, {self._cur_g}, {self._cur_b}, "
            f"{self._dot_alpha:.2f}); font-size: 10px;"
        )

    def _hex_to_rgb(self, hex_color: str) -> tuple:
        h = hex_color.lstrip("#")
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)

    def update_status(self, status_text: str) -> None:
        self.status_label.setText(status_text)

        if "运行" in status_text:
            target = Theme.STATUS_RUNNING
        elif "暂停" in status_text or "等待" in status_text:
            target = Theme.STATUS_WAITING
        else:
            target = Theme.STATUS_STOPPED

        self.status_label.setStyleSheet(
            f"color: {target}; font-size: 14px; font-weight: bold;"
        )

        self._cur_r, self._cur_g, self._cur_b = self._hex_to_rgb(target)
