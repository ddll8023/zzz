import os
import random
import time
from typing import Any, Optional, Tuple

from pynput.keyboard import Listener as KeyboardListener, Key

from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QApplication

from core.config_loader import ConfigLoader
from utils.exception import KeyboardActionError, MouseActionError
from utils.logger_config import setup_logger
from core.window_manager import WindowManager
from core.screenshot import ScreenshotManager
from core.image_recognizer import ImageRecognizer, RecognitionResult
from core.action_executor import ActionExecutor
from config.images import get_name_mapping
from core.recognition_channel import ButtonChannel, ChannelScheduler, ChannelResult

# 尝试导入 UI
try:
	from ui.overlay import Overlay

	OVERLAY_AVAILABLE = True
except ImportError:
	OVERLAY_AVAILABLE = False
	Overlay = None

logger = setup_logger(__name__)


class Controller(QObject):
	"""
	对话跳过主控制器
	集成 PySide6 信号系统以驱动暗夜极光 UI
	"""

	# === 信号定义 ===
	status_changed = Signal(str)  # 发送状态: "运行中", "已暂停"
	vision_updated = Signal(str, float, str)  # 发送: 目标中文名, 置信度, 耗时
	action_triggered = Signal(str, str, str)  # 发送: 动作类型, 详情(坐标/按键), 耗时

	# === 中文名称映射（从 YAML 动态加载）===
	NAME_MAPPING = get_name_mapping()

	def __init__(self, config: ConfigLoader):
		super().__init__()
		self.config: ConfigLoader = config

		# 配置加载
		window_config: dict[str, Any] = config.get('window', {})
		controller_config: dict[str, Any] = config.get('controller', {})

		self.window_title: str = window_config.get('title', '绝区零')
		self.templates_dir_name: str = controller_config.get('templates_dir_name', 'templates')

		self.running: bool = False  # 运行状态
		self.paused: bool = True  # 暂停状态
		self.should_stop: bool = False  # 停止运行

		self._init_modules()
		self._init_channels()

		# UI 初始化
		self.overlay = None
		if OVERLAY_AVAILABLE and Overlay:
			self.overlay = Overlay()
			self._connect_signals()
			self.overlay.show()
			self.status_changed.emit("已暂停")

		self._keyboard_listener = None

	def _init_modules(self) -> None:
		self.window_manager: WindowManager = WindowManager(self.window_title)
		self.screenshot_manager: ScreenshotManager = ScreenshotManager()
		self.image_recognizer: ImageRecognizer = ImageRecognizer(
			templates_dir_name=self.templates_dir_name
		)
		self.action_executor: ActionExecutor = ActionExecutor()

	def _init_channels(self) -> None:
		"""初始化识别通道调度器"""
		controller_config: dict[str, Any] = self.config.get('controller', {})
		cooldown_time: float = controller_config.get('cooldown_time', 0.5)
		self.channel_scheduler: ChannelScheduler = ChannelScheduler()
		# 按钮标准通道
		btn_channel = ButtonChannel(self.image_recognizer, cooldown_time=cooldown_time)
		self.channel_scheduler.register(btn_channel)

	def _connect_signals(self):
		"""连接信号到 UI 槽函数"""
		if self.overlay:
			self.status_changed.connect(self.overlay.update_status)
			self.vision_updated.connect(self.overlay.update_vision)
			self.action_triggered.connect(self.overlay.update_action)

	def _get_chinese_name(self, template_name: str) -> str:
		"""从模板路径中提取文件名并查找中文名称"""
		basename = os.path.splitext(os.path.basename(template_name))[0]
		return self.NAME_MAPPING.get(basename, template_name)

	def start(self):
		if self.running:
			return
		self.running = True
		self.should_stop = False

		# 启动时清空冷却状态（防止上次运行的残留影响）
		self.channel_scheduler.reset_cooldowns()
		self._start_keyboard_listener()
		try:
			self._run_loop()
		except Exception as e:
			logger.error(f"运行异常: {e}")
		finally:
			self.stop()

	def stop(self):
		self.running = False
		self.should_stop = True
		if self._keyboard_listener:
			self._keyboard_listener.stop()
		# 停止时清空冷却状态
		self.channel_scheduler.reset_cooldowns()
		if self.overlay:
			self.overlay.close()
		# 清理资源
		if hasattr(self, 'screenshot_manager'):
			self.screenshot_manager.close()

	def _start_keyboard_listener(self):
		def on_press(key):
			try:
				if key == Key.f12:
					self.paused = not self.paused
					status = "已暂停" if self.paused else "运行中"
					self.status_changed.emit(status)
				elif key == Key.f10:
					self.should_stop = True
			except Exception as e:
				logger.error(f"按键监听异常: {e}")

		self._keyboard_listener = KeyboardListener(on_press=on_press)
		self._keyboard_listener.start()

	def _run_loop(self):
		app = QApplication.instance()

		while not self.should_stop:
			if app:
				app.processEvents()

			if self.paused:
				self.status_changed.emit("已暂停")
				continue

			self.status_changed.emit("运行中")

			try:
				# 1. 查找窗口
				hwnd = self.window_manager.find_window(self.window_title)
				if not hwnd:
					time.sleep(0.05)  # 窗口不存在时防止空转(50ms)
					continue

				# 2. 单次截图（所有通道共享）
				image = self.screenshot_manager.capture_window(hwnd)
				if image is None:
					continue

				# 3. 通道调度识别
				channel_result = self.channel_scheduler.execute(image)
				if channel_result is None or not channel_result.found:
					continue

				# 4. 识别成功日志 (INFO级别)
				cn_name = self._get_chinese_name(channel_result.template_name)
				logger.info(
					f"识别成功: [{cn_name}] {channel_result.template_name}, 置信度: {channel_result.recognition.confidence:.2f}, 耗时: {channel_result.vision_cost_ms:.0f}ms")

				# 5. 发送视觉信号
				self.vision_updated.emit(cn_name, channel_result.recognition.confidence, f"{channel_result.vision_cost_ms:.0f}ms")

				# 6. 先标记冷却（确保即使动作执行异常，冷却也被应用）
				self.channel_scheduler.acknowledge(channel_result)

				# 7. 执行动作
				detail, action_cost = self._execute_action(hwnd, channel_result, cn_name)

				# 8. 发送动作信号
				self.action_triggered.emit(cn_name, detail, f"{action_cost:.0f}ms")

			except Exception as e:
				logger.error(f"Loop error: {e}")

	def _execute_action(self, hwnd: int, channel_result: ChannelResult, cn_name: str,radom_xy: int = 5) -> Tuple[str, float]:
		"""
		根据通道结果执行对应动作

		Args:
			hwnd: 窗口句柄
			channel_result: 通道识别结果
			cn_name: 模板中文名称
		"""
		result: RecognitionResult = channel_result.recognition
		t0 = time.time()
		if channel_result.action_type == "key":
			key: str = channel_result.action_key
			if key is None:
				logger.warning(f"未找到模板 [{channel_result.template_name}] 对应的按键")
				raise KeyboardActionError(f"未找到模板 [{channel_result.template_name}] 对应的按键")
			# 按键操作需要设置窗口为前台窗口
			self.window_manager.set_foreground_window(hwnd)
			self.action_executor.press_key_with_timing(key)
			detail = f"按键 [{key.upper()}]"
		elif channel_result.action_type == "click":
			# 点击操作需要坐标转换
			win_rect = self.window_manager.get_window_rect(hwnd)
			if not win_rect:
				raise MouseActionError("获取窗口位置失败")
			abs_x = win_rect[0] + result.center[0]
			abs_y = win_rect[1] + result.center[1]
			self.window_manager.set_foreground_window(hwnd)
			self.action_executor.click_with_timing(abs_x, abs_y,radom_xy)
			detail = f"坐标 ({result.center[0]}, {result.center[1]})"
		else:
			logger.warning(f"未定义的通道动作类型: {channel_result.action_type}")
			detail = "未定义"
		action_cost = (time.time() - t0) * 1000
		logger.info(f"动作执行: [{cn_name}] {detail}, 耗时: {action_cost:.0f}ms")
		return detail, action_cost
