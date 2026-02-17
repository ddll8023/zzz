"""
异常模块
定义项目通用的异常类
"""

class WindowManagerError(Exception):
    """窗口管理器基类异常"""

class WindowNotFoundError(WindowManagerError):
    """未找到目标窗口"""

class WindowRectError(WindowManagerError):
    """获取窗口矩形区域失败"""






class ScreenshotError(Exception):
    """截图基类异常"""


class RegionInvalidError(ScreenshotError):
    """截图区域无效"""


class MonitorNotFoundError(ScreenshotError):
    """未找到显示器"""





class RecognitionError(Exception):
    """识别基类异常"""


class TemplateNotFoundError(RecognitionError):
    """模板文件不存在"""




class ActionExecutorError(Exception):
    """动作执行器基类异常"""

class MouseActionError(ActionExecutorError):
    """鼠标操作失败"""

class KeyboardActionError(ActionExecutorError):
    """键盘操作失败"""
