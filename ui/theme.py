# -*- coding: utf-8 -*-
"""
UI 主题定义 - 暗夜极光风格
"""

class Theme:
    # 颜色常量
    # 背景: #1E1E1E (90% 透明度)
    BACKGROUND = "#1E1E1E"
    BACKGROUND_RGBA = "rgba(30, 30, 30, 230)"
    
    # 状态颜色
    STATUS_RUNNING = "#39FF14"  # Neon Green
    STATUS_WAITING = "#FFBF00"  # Amber
    STATUS_STOPPED = "#FF7F50"  # Coral Red
    
    # 信息颜色
    INFO_BLUE = "#00FFFF"      # Electric Blue
    
    # 文本颜色
    TEXT_PRIMARY = "#FFFFFF"
    TEXT_SECONDARY = "#B0B0B0"

    # 字体常量
    FONT_FAMILY = '"Segoe UI", "Microsoft YaHei", sans-serif'
    FONT_MONO = '"Consolas", "Monospace"'

    # 面板表面色
    SURFACE = "#2A2A2A"

    # 发光色（用于阴影和分隔线）
    GLOW_RUNNING = "rgba(57, 255, 20, 0.4)"
    GLOW_WAITING = "rgba(255, 191, 0, 0.4)"
    GLOW_STOPPED = "rgba(255, 127, 80, 0.4)"

    # 布局常量
    FIXED_WIDTH = 280
    FIXED_WIDTH_RATIO = 0.14
    POS_BOTTOM_OFFSET_RATIO = 0.35
    RADIUS = 8
    PADDING = 10
    SPACING = 6

    # 分隔线颜色
    DIVIDER_STYLE = "rgba(255, 255, 255, 0.06)"

    # 进度条渐变（霓虹绿 -> 春绿 -> 电光蓝）
    PROGRESS_BAR = "qlineargradient(x1:0, y1:0, x2:1, y2:0, " \
                   "stop:0 #39FF14, stop:0.5 #00FF7F, stop:1 #00FFFF)"

    # 通用样式表 (QSS)
    GLOBAL_STYLES = f"""
        QWidget {{
            background-color: {BACKGROUND};
            color: {TEXT_PRIMARY};
            font-family: {FONT_FAMILY};
        }}
        QLabel {{
            color: {TEXT_PRIMARY};
            background: transparent;
        }}
    """
