"""
配置加载模块
负责读取和提供配置文件访问接口
"""
import os
import yaml
from typing import Any, Optional
from utils.logger_config import setup_logger

logger = setup_logger(__name__)


class ConfigLoader:
	"""配置加载器"""

	def __init__(self, config_path: str):
		"""
		初始化配置加载器

		Args:
			config_path: 配置文件路径，默认从 config/settings.yaml 读取
		"""
		self.config_path: str = config_path
		self._config: dict[str, Any] = {}
		self._load_config()

	def _load_config(self) -> None:
		"""加载配置文件"""
		logger.debug(f"加载配置文件,config_path:{self.config_path}")
		if not os.path.exists(self.config_path):
			raise FileNotFoundError(f"配置文件不存在: {self.config_path}")

		with open(self.config_path, "r", encoding="utf-8") as f:
			self._config = yaml.safe_load(f)
		logger.debug(f"配置文件加载成功")

	def get(self, key: str, default: Any = None) -> Any:
		"""
		获取配置项

		Args:
			key: 配置键，支持点分隔，如 "window.title"
			default: 默认值

		Returns:
			配置值，不存在则返回默认值
		"""
		keys: list[str] = key.split(".")
		value: dict[str, Any] = self._config

		for k in keys:
			if isinstance(value, dict):
				value = value.get(k)
				if value is None:
					logger.error(f"获取配置项失败,key:{key},value:{value},不存在该配置项")
					return default
			else:
				logger.error(f"获取配置项失败,key:{key},value:{value},不是字典类型")
				return default
		logger.debug(f"获取配置项成功,key:{key},value:{value}")
		return value


# 全局配置实例
_config_instance: Optional[ConfigLoader] = None


def get_config(config_path: str) -> ConfigLoader:
	"""
	获取全局配置实例

	Args:
		config_path: 配置文件路径

	Returns:
		ConfigLoader 实例
	"""
	global _config_instance
	try:
		if _config_instance is None:
			_config_instance = ConfigLoader(config_path)
		logger.debug(f"获取全局配置实例,config_path:{config_path}")
		return _config_instance
	except Exception as e:
		logger.error(f"加载配置失败,e:{e}")
		raise e
