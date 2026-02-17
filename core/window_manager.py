"""
窗口管理模块
负责游戏窗口的查找和状态检测

依赖:
- win32gui: Windows窗口API封装，提供窗口枚举、获取属性等功能
- win32con: Windows常量定义，如窗口显示状态常量
- win32process: Windows进程相关API，用于获取窗口所属进程信息
- ctypes: Python原生库，用于调用Windows底层API
"""

import win32gui  # Windows窗口管理API
import win32con  # Windows常量定义
from typing import Optional, Tuple, Dict, Any
from ctypes import windll  # ctypes类型定义和Windows API调用
from utils.logger_config import setup_logger
from utils.exception import WindowNotFoundError, WindowRectError, WindowManagerError

logger = setup_logger(__name__)



class WindowManager:
    """窗口管理器"""

    def __init__(self, window_title: Optional[str] = None):
        """
        初始化窗口管理器

        Args:
            window_title: 游戏窗口标题，用于查找目标窗口
        """
        # 目标窗口标题，部分匹配模式
        self.window_title: str = window_title or get_active_window_title()
        # 缓存的窗口句柄，避免重复查找
        self._window_handle: Optional[int] = None

        self._init_window_handle()

    

    def _init_window_handle(self) -> None:
        """初始化窗口句柄"""
        logger.debug(f'初始化窗口句柄')
        self._window_handle: Optional[int] = self.find_window(self.window_title)
        logger.debug(f'初始化窗口句柄成功,window_handle:{self._window_handle}')


    def find_window(self, title: Optional[str] = None) -> Optional[int]:
        """
        查找窗口句柄

        Args:
            title: 窗口标题（部分匹配）

        Returns:
            窗口句柄，未找到返回 None
        """
        target_title = title or self.window_title

        def enum_callback(hwnd: int, windows: list) -> bool:
            """
            窗口枚举回调函数
            遍历所有窗口，筛选可见且标题匹配的窗口

            Args:
                hwnd: 当前遍历到的窗口句柄
                windows: 用于收集匹配窗口的列表
            """
            # 只处理可见窗口，过滤掉最小化或隐藏的窗口
            if win32gui.IsWindowVisible(hwnd):
                # 获取窗口标题文字
                window_text = win32gui.GetWindowText(hwnd)
                # 标题部分匹配（支持模糊查找）
                if target_title in window_text:
                    windows.append(hwnd)
            # 返回True继续枚举，返回False停止枚举
            return True

        # windows列表通过引用传递给回调函数
        windows = []
        try:
            win32gui.EnumWindows(enum_callback, windows)
        except Exception as e:
            raise WindowNotFoundError(f"查找窗口失败: {e}")

        # 返回第一个匹配的窗口（通常是最先找到的）
        if windows:
            return windows[0]
        logger.error(f'查找窗口失败,window_handle:{target_title}')
        return None

    def get_window_rect(self, hwnd: Optional[int] = None) -> Optional[Tuple[int, int, int, int]]:
        """
        获取窗口矩形区域

        Args:
            hwnd: 窗口句柄

        Returns:
            (left, top, right, bottom) 坐标元组
        """
        logger.debug(f'获取窗口矩形,hwnd:{hwnd}')
        target_hwnd = hwnd or self._window_handle
        # 如果没有指定窗口句柄且缓存为空，返回None
        if target_hwnd is None:
            raise WindowNotFoundError(f"获取窗口矩形失败: 窗口句柄为空")

        try:
            # GetWindowRect 返回 (left, top, right, bottom)
            # right和bottom是窗口右边界和下边界的坐标（非宽度和高度）
            rect = win32gui.GetWindowRect(target_hwnd)
            logger.debug(f'获取窗口矩形成功,rect:{rect}')
            return rect
        except Exception as e:
            raise WindowRectError(f"获取窗口矩形失败: {e}")

    def set_foreground_window(self, hwnd: Optional[int] = None) -> bool:
        """
        将窗口置前

        Args:
            hwnd: 窗口句柄

        Returns:
            是否成功
        """
        logger.debug(f'将窗口置前,hwnd:{hwnd}')
        target_hwnd = hwnd or self._window_handle
        if target_hwnd is None:
            logger.error(f'将窗口置前失败,窗口句柄为空')
            raise WindowNotFoundError(f"将窗口置前失败: 窗口句柄为空")

        try:
            # 先将窗口从最小化状态恢复（SW_RESTORE = 1）
            # 如果窗口已经最大化或正常显示，此操作无影响
            win32gui.ShowWindow(target_hwnd, win32con.SW_RESTORE)
            # 调用Windows底层API将窗口置前
            # windll.user32 直接访问user32.dll，无需通过win32gui封装
            windll.user32.SetForegroundWindow(target_hwnd)
            logger.debug(f'将窗口置前成功')
            return True
        except Exception as e:
            logger.error(f'将窗口置前失败,e:{e}')
            raise WindowManagerError(f"将窗口置前失败: {e}")


def get_active_window_title() -> str:
    """
    获取当前前台（活动）窗口的标题

    Returns:
        窗口标题文字，若失败返回空字符串
    """
    logger.debug(f'获取当前前台窗口的标题')
    try:
        # GetForegroundWindow 获取当前前台窗口句柄
        hwnd = win32gui.GetForegroundWindow()
        # 获取该窗口的标题文字
        _ = win32gui.GetWindowText(hwnd)
        logger.debug(f'获取当前前台窗口的标题成功,title:{_}')
        return _
    except Exception as e:
        logger.error(f'获取当前前台窗口的标题失败,e:{e}')
        raise WindowManagerError(f"获取当前前台窗口的标题失败: {e}")
    
