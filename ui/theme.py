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
