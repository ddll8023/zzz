"""
路径工具模块
提供程序路径相关的工具函数，兼容打包后的场景
"""

import os
import sys


def get_base_dir():
    """获取程序基础目录（兼容打包后）

    Returns:
        str: 程序基础目录路径
            - 打包后：程序所在目录
            - 开发时：项目根目录
    """
    if getattr(sys, 'frozen', False):
        # 打包后：程序所在目录
        return os.path.dirname(sys.executable)
    else:
        # 开发时：项目根目录
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
