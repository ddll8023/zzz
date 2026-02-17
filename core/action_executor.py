"""
动作执行模块
提供鼠标点击和键盘模拟功能
使用 pyautogui 实现鼠标和键盘控制

注意：pyautogui 在导入时会尝试获取屏幕信息，可能导致卡住。
因此使用延迟导入，在实际调用时才导入。
"""
from typing import Tuple
from utils.logger_config import setup_logger
from utils.exception import MouseActionError, KeyboardActionError
import random
import time

# 延迟导入 pyautogui
_pyautogui = None

def _get_pyautogui():
    """延迟加载 pyautogui"""
    global _pyautogui
    if _pyautogui is None:
        import pyautogui as pg
        # pg.PAUSE = 0.05  # 每次操作后延时 100ms
        _pyautogui = pg
    return _pyautogui

logger = setup_logger(__name__)


class ActionExecutor:
    """动作执行器"""

    def __init__(self):
        """初始化动作执行器"""
        logger.debug('初始化动作执行器')
        # pyautogui 使用函数式调用，无需初始化 Controller
        logger.debug('初始化动作执行器成功')

    def click_with_timing(self, x: int, y: int,rand_offset: int=0, button: str = 'left'):
        """
        在指定位置点击并返回动作执行耗时（仅pyautogui调用时间，不含窗口操作和坐标计算）
        :param x: 屏幕X坐标
        :param y: 屏幕Y坐标
        :param rand_offset: 坐标随机偏移阈值
        :param button: 'left' 左键, 'right' 右键
        """
        try:
            # 移动鼠标到目标位置
            target_x,target_y=self.move_to(x, y,rand_offset)
            # 执行点击
            _get_pyautogui().click(button=button)

            logger.debug(f"点击成功: 坐标=({target_x}, {target_y})")
        except Exception as e:
            logger.error(f'执行点击失败,x:{x},y:{y},e:{e}')
            raise MouseActionError(f"执行点击失败: {e}")

    def move_to(self, x: int, y: int,rand_offset: int=0,duration: float = 0) -> Tuple[int, int]:
        """移动鼠标到指定位置"""
        try:
            target_x = x + random.randint(-rand_offset, rand_offset)
            target_y = y + random.randint(-rand_offset, rand_offset)
            _get_pyautogui().moveTo(target_x, target_y,duration=duration)
            return target_x, target_y
        except Exception as e:
            logger.error(f'移动鼠标失败,x:{x},y:{y},e:{e}')
            raise MouseActionError(f"移动鼠标失败: {e}")


    def press_key_with_timing(self, key: str, press_time: float = 0):
        """
        按下按键并返回动作执行耗时（仅pyautogui调用时间，不含窗口操作和坐标计算）
        :param key: 按键名称
        :param press_time: 按住时间，单位秒。>0=按下后等待press_time秒再释放
        :return: 动作执行耗时（毫秒）
        """
        try:
            pg = _get_pyautogui()
            pyautogui_key = self._parse_key(key)
            pg.keyDown(pyautogui_key)
            time.sleep(press_time)
            pg.keyUp(pyautogui_key)
            logger.debug(f"按键成功: 按键={key}")

        except Exception as e:
            logger.error(f'按下按键失败,key:{key},e:{e}')
            raise KeyboardActionError(f"按下按键失败: {e}")

    def _parse_key(self, key: str) -> str:
        """解析按键字符串为 pyautogui 按键名称"""
        key_lower = key.lower()

        # pyautogui 按键名称映射
        pyautogui_keys = {
            'space': 'space',
            'enter': 'enter',
            'return': 'enter',
            'esc': 'esc',
            'escape': 'esc',
            'tab': 'tab',
            'backspace': 'backspace',
            'delete': 'delete',
            'home': 'home',
            'end': 'end',
            'page_up': 'pageup',
            'page_down': 'pagedown',
            'up': 'up',
            'down': 'down',
            'left': 'left',
            'right': 'right',
            'f1': 'f1',
            'f2': 'f2',
            'f3': 'f3',
            'f4': 'f4',
            'f5': 'f5',
            'f6': 'f6',
            'f7': 'f7',
            'f8': 'f8',
            'f9': 'f9',
            'f10': 'f10',
            'f11': 'f11',
            'f12': 'f12',
        }

        if key_lower in pyautogui_keys:
            return pyautogui_keys[key_lower]

        # 单字符按键
        if len(key_lower) == 1 and key_lower.isalnum():
            return key_lower

        logger.error(f'解析按键失败,key:{key},e:不支持的按键名称')
        raise KeyboardActionError(f"解析按键失败: 不支持的按键名称 {key}")
