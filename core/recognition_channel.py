"""
识别通道抽象层

将按钮识别拆分为独立通道，
支持不同的优先级和调度策略。
"""

import time
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import numpy as np

from core.image_recognizer import ImageRecognizer, RecognitionResult
from config.images import ButtonTemplate, get_all_templates, get_template_by_name

logger = logging.getLogger(__name__)


@dataclass
class ChannelResult:
	"""通道识别结果数据类"""
	channel_name: str  # 通道名称
	template_name: Optional[str]  # 匹配到的模板名
	recognition: Optional[RecognitionResult]  # 识别结果
	vision_cost_ms: float  # 识别耗时(毫秒)
	action_type: Optional[str]  # 动作类型: "key" / "click" / None
	action_key: Optional[str]  # 按键名（仅 action_type=="key" 时有效）

	@property
	def found(self) -> bool:
		"""是否找到匹配"""
		return self.recognition is not None and self.recognition.found


class RecognitionChannel(ABC):
	"""
	识别通道抽象基类

	每个通道负责一组模板的识别，并返回统一的 ChannelResult。
	"""

	def __init__(self, name: str, recognizer: ImageRecognizer, priority: int = 0):
		"""
		Args:
			name: 通道名称
			recognizer: 图像识别器实例（共享）
			priority: 优先级，数值越小优先级越高
		"""
		self.name = name
		self.recognizer = recognizer
		self.priority = priority

	def execute(self, image: np.ndarray) -> ChannelResult:
		"""
		执行通道识别

		Args:
			image: 当前帧截图

		Returns:
			ChannelResult 识别结果
		"""
		t0 = time.time()
		result = self._recognize(image)
		cost_ms = (time.time() - t0) * 1000
		result.vision_cost_ms = cost_ms
		return result

	@abstractmethod
	def _recognize(self, image: np.ndarray) -> ChannelResult:
		"""
		子类实现的具体识别逻辑

		Args:
			image: 当前帧截图

		Returns:
			ChannelResult
		"""
		...

	@abstractmethod
	def get_template_names(self) -> List[str]:
		"""返回本通道负责的模板列表"""
		...


class ButtonChannel(RecognitionChannel):
	"""
	按钮识别通道（标准通道）

	识别所有按钮模板，使用最佳匹配策略。
	"""

	def __init__(self, recognizer: ImageRecognizer):
		super().__init__(
			name="button",
			recognizer=recognizer,
			priority=10  # 较低优先级
		)
		# 从 YAML 加载所有模板（已按优先级排序）
		self._templates: List[ButtonTemplate] = get_all_templates()

	def _recognize(self, image: np.ndarray) -> ChannelResult:
		# 遍历所有按钮模板，每个模板使用各自的置信度阈值，找到后立即返回
		template_confidences: dict[str, float] = {t.path: t.confidence for t in self._templates}
		template_name, result = self.recognizer.find_best_template(
			image, [t.path for t in self._templates], template_confidences=template_confidences
		)

		if template_name is not None and result is not None and result.found:
			# 从路径中提取模板名称
			template_name_only = template_name.replace("button/", "").replace(".png", "")
			template_obj = get_template_by_name(template_name_only)
			action_type = template_obj.action if template_obj else "click"
			action_key = template_obj.key if template_obj and template_obj.key else None

			return ChannelResult(
				channel_name=self.name,
				template_name=template_name,
				recognition=result,
				vision_cost_ms=0.0,
				action_type=action_type,
				action_key=action_key
			)

		# 未找到匹配
		return ChannelResult(
			channel_name=self.name,
			template_name=None,
			recognition=result,
			vision_cost_ms=0.0,
			action_type=None,
			action_key=None
		)

	def get_template_names(self) -> List[str]:
		return [t.path for t in self._templates]


class ChannelScheduler:
	"""
	通道调度器

	管理多个识别通道，按优先级调度执行，共享同一帧截图。
	"""

	def __init__(self):
		self._channels: List[RecognitionChannel] = []

	def register(self, channel: RecognitionChannel) -> None:
		"""注册通道并按优先级排序"""
		self._channels.append(channel)
		# self._channels.sort(key=lambda c: c.priority)
		logger.info(f"通道已注册: {channel.name} (优先级={channel.priority})")

	def execute(self, image: np.ndarray) -> Optional[ChannelResult]:
		"""
		按优先级依次执行通道，返回第一个命中的结果

		Args:
			image: 当前帧截图（单次截图，所有通道共享）

		Returns:
			命中的 ChannelResult，全部未命中返回 None
		"""
		for channel in self._channels:
			result = channel.execute(image)

			if result.found:
				logger.debug(
					f"通道 [{channel.name}] 命中: 模板={result.template_name}, 置信度={result.recognition.confidence:.3f}, 耗时={result.vision_cost_ms:.0f}ms")
				return result

		logger.debug("所有通道均未命中")
		return None

