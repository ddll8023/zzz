"""
截图管理模块
提供屏幕截图功能，支持区域截图、全屏截图、窗口截图

依赖:
- mss: 高性能屏幕截图库
- numpy: 数值计算，用于图像数组处理
- opencv-python: 图像处理，格式转换
"""

import os
from typing import Optional, Tuple
import win32gui
import cv2
import mss
import numpy as np
from mss.base import MSSBase

from utils.path_utils import get_base_dir
from utils.logger_config import setup_logger
from utils.exception import RegionInvalidError, ScreenshotError

logger = setup_logger(__name__)


class ScreenshotManager:
    """屏幕截图管理器"""

    def __init__(self):
        """初始化截图管理器"""
        # 初始化 mss 截图器
        self._sct: MSSBase = mss.mss()

    def capture_region(self, region: Tuple[int, int, int, int]) -> np.ndarray:
        """
        截取指定区域

        Args:
            region: (x, y, width, height) 区域坐标

        Returns:
            numpy.ndarray: BGR格式图像

        Raises:
            RegionInvalidError: 区域参数无效
        """
        # 检查区域参数
        x, y, width, height = region

        # 验证区域参数
        if width <= 0 or height <= 0:
            logger.error(f'截取区域失败,width:{width},height:{height}')
            raise RegionInvalidError(f"截取区域失败: width={width}, height={height}")
        if x < 0 or y < 0:
            logger.error(f'截取区域失败,x:{x},y:{y}')
            raise RegionInvalidError(f"截取区域失败: x={x}, y={y}")

        # 构建 mss 监控区域
        monitor = {
            "left": x,
            "top": y,
            "width": width,
            "height": height
        }

        try:
            # 使用 mss 截取区域
            mss_shot = self._sct.grab(monitor)

            # mss 返回 BGRA 格式，转换为 BGR
            image = np.array(mss_shot)[:, :, :3]  # 去掉 alpha 通道
            image = cv2.cvtColor(image, cv2.COLOR_BGRA2BGR)

            return image

        except Exception as e:
            logger.error(f'截取区域失败,e:{e}')
            raise RegionInvalidError(f"截取区域 {region} 失败: {e}")


    def capture_window(self, hwnd: int) -> Optional[np.ndarray]:
        """
        截取窗口

        Args:
            hwnd: 窗口句柄

        Returns:
            Optional[np.ndarray]: BGR格式图像，窗口无效时返回 None

        Raises:
            ScreenshotError: 截图失败
        """
        try:
            # 获取窗口完整区域（含边框）
            x, y, width, height = win32gui.GetWindowRect(hwnd)

            # 验证参数
            if width <= 0 or height <= 0:
                logger.warning(f'窗口句柄无效或窗口已关闭, hwnd:{hwnd}, width:{width}, height:{height}')
                raise RegionInvalidError(f"窗口 {hwnd} 无效或已关闭: width={width}, height={height}")

            # 截取窗口区域
            image = self.capture_region((x, y, width, height))

            logger.debug(f"截图成功: hwnd={hwnd}, 尺寸={width}x{height}")

            return image

        except RegionInvalidError as e:
            logger.error(f'截取窗口失败,hwnd:{hwnd},e:{e}')
            raise RegionInvalidError(f"截取窗口 {hwnd} 失败: e:{e}")
        except Exception as e:
            logger.error(f'截取窗口失败,hwnd:{hwnd},e:{e}')
            raise ScreenshotError(f"截取窗口 {hwnd} 失败: {e}")

    def close(self) -> None:
        """
        释放资源
        """
        logger.debug(f'释放截图管理器资源')
        self._sct.close()
        logger.info("截图管理器资源已释放")
