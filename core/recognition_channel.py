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

	def acknowledge(self, template_name: str) -> None:
		"""
		标记某模板已被执行（进入冷却）

		默认实现为空操作，需要冷却机制的通道自行覆盖。
		"""
		pass


class ButtonChannel(RecognitionChannel):
	"""
	按钮识别通道（标准通道）

	识别所有按钮模板，使用最佳匹配策略。
	"""

	def __init__(self, recognizer: ImageRecognizer, cooldown_time: float = 0.5):
		super().__init__(
			name="button",
			recognizer=recognizer,
			priority=10  # 较低优先级
		)
		# 从 YAML 加载所有模板（已按优先级排序）
		self._templates: List[ButtonTemplate] = get_all_templates()
		# 冷却机制：防止同一模板被重复触发
		self._cooldowns: dict[str, float] = {}       # 冷却字典 {path: 到期时间戳}
		self._cooldown_time: float = cooldown_time    # 冷却时长（秒）
		# 连续命中追踪（5秒内同一模板命中超过3次则跳过，防卡死）
		self._hit_counts: dict[str, Tuple[int, float]] = {}
		# 焦点模式：触发某模板后，下一帧只匹配特定目标模板
		self._focus_targets: Optional[set[str]] = None  # 目标模板路径集合
		self._focus_expiry: float = 0.0                  # 焦点模式到期时间

	def _recognize(self, image: np.ndarray) -> ChannelResult:
		now = time.time()

		# 过滤掉冷却中的模板
		active_templates: List[ButtonTemplate] = [
			t for t in self._templates
			if t.path not in self._cooldowns or now >= self._cooldowns[t.path]
		]

		if not active_templates:
			logger.debug("全部模板均在冷却中，跳过本轮识别")
			return ChannelResult(
				channel_name=self.name,
				template_name=None,
				recognition=None,
				vision_cost_ms=0.0,
				action_type=None,
				action_key=None
			)

		# 清理已过期的冷却记录
		expired = [k for k, v in self._cooldowns.items() if now >= v]
		for k in expired:
			del self._cooldowns[k]
		expired_hits = [k for k, v in self._hit_counts.items() if now - v[1] > 5.0]
		for k in expired_hits:
			del self._hit_counts[k]

		# 焦点模式下只保留目标模板（屏蔽其他模板干扰）
		if self._focus_targets is not None and now < self._focus_expiry:
			active_templates = [t for t in active_templates if t.path in self._focus_targets]
			if not active_templates:
				logger.debug(f"焦点目标尚未出现，等待中")
				return ChannelResult(
					channel_name=self.name,
					template_name=None,
					recognition=None,
					vision_cost_ms=0.0,
					action_type=None,
					action_key=None
				)
		else:
			# 焦点模式已过期，自动清除
			if self._focus_targets is not None:
				self._focus_targets = None
				self._focus_expiry = 0.0

		# 只对活跃模板进行识别
		template_confidences: dict[str, float] = {t.path: t.confidence for t in active_templates}
		template_name, result = self.recognizer.find_best_template(
			image, [t.path for t in active_templates], template_confidences=template_confidences
		)

		if template_name is not None and result is not None and result.found:
			# 检查连续命中上限（5秒内同一模板命中超过3次则跳过，防卡死）
			count_info = self._hit_counts.get(template_name)
			if count_info:
				hit_count, first_hit = count_info
				if now - first_hit < 5.0 and hit_count >= 3:
					logger.warning(f"模板 [{template_name}] 短时内连续命中{hit_count}次，跳过本轮")
					return ChannelResult(
						channel_name=self.name,
						template_name=None,
						recognition=None,
						vision_cost_ms=0.0,
						action_type=None,
						action_key=None
					)
				self._hit_counts[template_name] = (hit_count + 1, first_hit)
			else:
				self._hit_counts[template_name] = (1, now)

			# 焦点目标已匹配，退出焦点模式
			if self._focus_targets and template_name in self._focus_targets:
				logger.debug(f"焦点目标 [{template_name}] 已匹配，退出焦点模式")
				self._focus_targets = None
				self._focus_expiry = 0.0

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

	def acknowledge(self, template_name: str) -> None:
		"""标记某模板已被执行，进入冷却并检查焦点转向"""
		self._cooldowns[template_name] = time.time() + self._cooldown_time
		logger.info(f"模板进入冷却: [{template_name}], 冷却时间={self._cooldown_time}s")

		# 检查模板是否有 focus_next 配置，进入焦点模式
		name_only = template_name.replace("button/", "").replace(".png", "")
		template_obj = get_template_by_name(name_only)
		if template_obj and template_obj.focus_next:
			focus_path = f"button/{template_obj.focus_next}.png"
			self._focus_targets = {focus_path}
			self._focus_expiry = time.time() + self._cooldown_time
			logger.info(f"进入焦点模式: 仅识别 [{template_obj.focus_next}], 超时={self._cooldown_time}s")
		else:
			# 没有焦点目标时清空焦点状态
			self._focus_targets = None
			self._focus_expiry = 0.0

	def reset_cooldowns(self) -> None:
		"""清空所有冷却和焦点状态（重启/重置时调用）"""
		self._cooldowns.clear()
		self._hit_counts.clear()
		self._focus_targets = None
		self._focus_expiry = 0.0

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

	def acknowledge(self, channel_result: ChannelResult) -> None:
		"""
		通知对应通道：模板已被执行，进入冷却

		根据 channel_result 中的通道名称路由到正确的通道实例。
		"""
		if not channel_result.template_name:
			return
		for channel in self._channels:
			if channel.name == channel_result.channel_name:
				channel.acknowledge(channel_result.template_name)
				break

	def reset_cooldowns(self) -> None:
		"""清空所有通道的冷却状态"""
		for channel in self._channels:
			if hasattr(channel, 'reset_cooldowns'):
				channel.reset_cooldowns()

