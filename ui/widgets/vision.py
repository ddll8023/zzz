"""
视觉感知组件 - 显示识别目标、置信度进度条和耗时
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar
from PySide6.QtCore import QTimer
from ..theme import Theme

class VisionWidget(QWidget):
    """视觉感知组件"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(Theme.PADDING, Theme.PADDING,
                                  Theme.PADDING, Theme.PADDING)
        layout.setSpacing(Theme.SPACING)

        self.title_label = QLabel("视觉感知")
        self.title_label.setStyleSheet(
            f"color: {Theme.TEXT_SECONDARY}; font-size: 10px;"
        )

        target_layout = QHBoxLayout()
        self.icon_label = QLabel("\U0001F50D")
        self.icon_label.setStyleSheet("font-size: 12px;")
        self.target_label = QLabel("扫描中...")
        self.target_label.setStyleSheet(
            f"color: {Theme.TEXT_PRIMARY}; font-size: 16px; font-weight: bold;"
        )
        target_layout.addWidget(self.icon_label)
        target_layout.addWidget(self.target_label)
        target_layout.addStretch()

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(4)
        self.progress_bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: rgba(255, 255, 255, 0.08);
                border: none;
                border-radius: 2px;
            }}
            QProgressBar::chunk {{
                background: {Theme.PROGRESS_BAR};
                border-radius: 2px;
            }}
        """)

        info_layout = QHBoxLayout()
        self.conf_label = QLabel("置信度: --%")
        self.conf_label.setStyleSheet(
            f"color: {Theme.INFO_BLUE}; "
            f"font-family: {Theme.FONT_MONO}; font-size: 11px;"
        )
        self.duration_label = QLabel("0ms")
        self.duration_label.setStyleSheet(
            f"color: {Theme.TEXT_SECONDARY}; "
            f"font-family: {Theme.FONT_MONO}; font-size: 10px;"
        )
        info_layout.addWidget(self.conf_label)
        info_layout.addStretch()
        info_layout.addWidget(self.duration_label)

        layout.addWidget(self.title_label)
        layout.addLayout(target_layout)
        layout.addWidget(self.progress_bar)
        layout.addLayout(info_layout)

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

        self.flash_timer = QTimer(self)
        self.flash_timer.setInterval(200)
        self.flash_timer.setSingleShot(True)
        self.flash_timer.timeout.connect(lambda: self.setStyleSheet(self.default_style))

    def update_result(self, target_name: str, confidence: float, duration: str) -> None:
        self.target_label.setText(target_name)
        self.conf_label.setText(f"置信度: {confidence*100:.1f}%")
        self.progress_bar.setValue(int(confidence * 100))
        self.duration_label.setText(duration)

        if confidence > 0.8:
            self.setStyleSheet(self.active_style)
            self.flash_timer.start()
