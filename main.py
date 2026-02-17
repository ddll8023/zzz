"""
绝区零自动对话跳过脚本 - 主入口
"""

import sys
import os
import ctypes

from utils.path_utils import get_base_dir
from utils.logger_config import setup_logger
from core.config_loader import get_config
from core.controller import Controller
from PySide6.QtWidgets import QApplication

logger = setup_logger(name=__name__, level="INFO", console=True)

# 检查是否以管理员身份运行
def is_admin():
    """检查是否以管理员身份运行"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception as e:
        logger.error(f"检查管理员权限失败: {e}")
        return False

# 以管理员身份重新启动程序
def run_as_admin():
    """以管理员身份重新启动程序"""
    script = os.path.abspath(sys.argv[0])
    params = ' '.join([f'"{p}"' for p in sys.argv[1:]])

    # 使用 ShellExecuteW 以 runas 方式运行，触发 UAC
    ctypes.windll.shell32.ShellExecuteW(
        None,
        "runas",
        sys.executable,
        f'"{script}" {params}',
        None,
        1  # SW_SHOWNORMAL
    )



def main():
    """
    主函数
    """
    # 先创建 QApplication（必须在其他 Qt 组件之前）
    app = QApplication(sys.argv)

    logger.info("=" * 50)
    logger.info("绝区零自动对话跳过脚本启动")
    logger.info("=" * 50)

    try:
        # 加载配置
        config = get_config(os.path.join(get_base_dir(), "config", "settings.yaml"))
        logger.info("加载配置成功")
        # 创建并启动控制器
        controller = Controller(config)
        controller.start()

    except FileNotFoundError as e:
        logger.error(f"配置文件错误: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        logger.info("用户中断程序")
    except Exception as e:
        logger.error(f"程序发生错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    if not is_admin():
        run_as_admin()
        sys.exit(0)  # 退出当前进程，让新进程以管理员身份继续
    main()
