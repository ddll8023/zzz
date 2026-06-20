# 图片路径常量文件
# 从 templates.yaml 动态加载模板配置
import os
import yaml
from dataclasses import dataclass
from typing import Optional, List


@dataclass
class ButtonTemplate:
    """按钮模板数据类"""
    name: str
    path: str
    action: str
    key: Optional[str]
    confidence: float
    chinese_name: str
    priority: int
    focus_next: Optional[str] = None  # 触发后焦点转向的目标模板名（如 "confirm_1"）


# 配置路径
_config_dir = os.path.dirname(os.path.abspath(__file__))
_templates_config_path = os.path.join(_config_dir, "templates.yaml")


def _load_templates() -> List[ButtonTemplate]:
    """从 YAML 加载模板配置"""
    with open(_templates_config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    templates = []
    for item in config.get("templates", []):
        templates.append(ButtonTemplate(
            name=item["name"],
            path=item["path"],
            action=item["action"],
            key=item.get("key"),
            confidence=item["confidence"],
            chinese_name=item["chinese_name"],
            priority=item.get("priority", 999),
            focus_next=item.get("focus_next")
        ))
    # 按优先级排序
    templates.sort(key=lambda t: t.priority)
    return templates


# 预加载所有模板（按优先级排序）
_all_templates: List[ButtonTemplate] = _load_templates()


def get_all_templates() -> List[ButtonTemplate]:
    """获取所有模板列表（已按优先级排序）"""
    return _all_templates


def get_template_by_name(name: str) -> Optional[ButtonTemplate]:
    """根据名称获取模板"""
    for template in _all_templates:
        if template.name == name:
            return template
    return None


def get_name_mapping() -> dict:
    """获取中文名称映射"""
    return {t.name: t.chinese_name for t in _all_templates}
