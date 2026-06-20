import cv2
import numpy as np
import os
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

from utils.logger_config import setup_logger
from utils.path_utils import get_base_dir

logger = setup_logger(__name__)

# 模板匹配目标尺寸（所有分辨率截图统一缩放到此尺寸后匹配）
TARGET_WIDTH = 1920
TARGET_HEIGHT = 1080

@dataclass
class RecognitionResult:
    """图像识别结果数据类"""
    found: bool
    confidence: float
    center: Tuple[int, int]
    rect: Tuple[int, int, int, int]  # 格式: (x, y, width, height)

class ImageRecognizer:
    def __init__(self, templates_dir_name: str, confidence: float = 0.85, gray_scale: bool = True):
        """
        初始化图像识别器

        Args:
            templates_dir_name: 模板图片所在的文件夹路径名称
            confidence: 默认的置信度阈值 (0.0 - 1.0)
            gray_scale: 是否在识别前将图像转换为灰度图
        """
        # 转换为绝对路径，兼容打包后场景
        self.templates_dir: str = os.path.join(get_base_dir(), templates_dir_name)
        self.confidence: float = confidence
        self.gray_scale: bool = gray_scale
        self._template_cache: Dict[str, np.ndarray] = {}

    def _load_template(self, template_name: str) -> Optional[np.ndarray]:
        """
        带缓存的模板加载，缓存命中时直接返回，未命中时从磁盘加载并缓存

        Args:
            template_name: 模板文件名

        Returns:
            模板图像数组，加载失败返回 None
        """
        # 缓存命中
        if template_name in self._template_cache:
            return self._template_cache[template_name]

        # 缓存未命中，从磁盘加载
        template_path = os.path.join(self.templates_dir, template_name)
        load_flag = cv2.IMREAD_GRAYSCALE if self.gray_scale else cv2.IMREAD_COLOR
        template = cv2.imread(template_path, load_flag)

        if template is None:
            logger.error(f"无法加载模板文件: {template_path}")
            return None

        # 缓存模板
        self._template_cache[template_name] = template
        logger.debug(f"模板已缓存: {template_name}")
        return template

    def _preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        预处理图像
        1. 灰度转换
        2. 统一缩放到 1920x1080（确保模板匹配不受分辨率影响）
        """
        if self.gray_scale and len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            h, w = gray.shape[:2]
            if w != TARGET_WIDTH or h != TARGET_HEIGHT:
                gray = cv2.resize(gray, (TARGET_WIDTH, TARGET_HEIGHT), interpolation=cv2.INTER_AREA)
            return gray
        return image

    def recognize(self, image: np.ndarray, template_name: str, confidence: Optional[float] = None) -> RecognitionResult:
        """
        使用单个模板在图像中进行识别

        Args:
            image: 源图像数组 (numpy array)
            template_name: 模板文件名 (包含扩展名)
            confidence: 可选的置信度覆盖值，不传则使用类默认值

        Returns:
            RecognitionResult 对象
        """
        # 使用传入的置信度或类的默认值
        threshold = confidence if confidence else self.confidence
        template = self._load_template(template_name)

        if template is None:
            return RecognitionResult(False, 0.0, (0, 0), (0, 0, 0, 0))

        # 记录原始尺寸（用于后续坐标还原）
        orig_h, orig_w = image.shape[:2]

        # 预处理源图像（含缩放到目标尺寸）
        processed_img = self._preprocess_image(image)

        # 获取模板尺寸 (height, width)
        th, tw = template.shape[:2]

        # 获取源图像尺寸
        img_h, img_w = processed_img.shape[:2]

        # 检查源图像是否小于模板，如果是则无法匹配
        if img_h < th or img_w < tw:
            logger.warning(f"源图像尺寸 ({img_w}x{img_h}) 小于模板 {template_name} 尺寸 ({tw}x{th})")
            return RecognitionResult(False, 0.0, (0, 0), (0, 0, 0, 0))

        try:
            # 执行模板匹配
            res = cv2.matchTemplate(processed_img, template, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)

            # 检查最佳匹配是否超过阈值
            if max_val >= threshold:
                top_left = max_loc
                scale_x = orig_w / img_w
                scale_y = orig_h / img_h
                rx = int(top_left[0] * scale_x)
                ry = int(top_left[1] * scale_y)
                rw = int(tw * scale_x)
                rh = int(th * scale_y)
                center_x = rx + rw // 2
                center_y = ry + rh // 2

                logger.debug(f"识别成功: 模板={template_name}, 置信度={max_val:.3f}, 阈值={threshold}")

                return RecognitionResult(
                    found=True,
                    confidence=float(max_val),
                    center=(center_x, center_y),
                    rect=(rx, ry, rw, rh)
                )
            else:
                logger.debug(f"识别失败: 模板={template_name}, 置信度={max_val:.3f}, 阈值={threshold}")

                return RecognitionResult(
                    found=False,
                    confidence=float(max_val),
                    center=(0, 0),
                    rect=(0, 0, 0, 0)
                )

        except Exception as e:
            logger.error(f"识别过程发生异常: {str(e)}")
            return RecognitionResult(False, 0.0, (0, 0), (0, 0, 0, 0))

    def find_best_template(self, image: np.ndarray, template_names: List[str], confidence: Optional[float] = None, template_confidences: Optional[Dict[str, float]] = None) -> Tuple[Optional[str], Optional[RecognitionResult]]:
        """
        在给定的模板列表中寻找最佳匹配

        Args:
            image: 源图像
            template_names: 要尝试的模板文件名列表
            confidence: 默认置信度覆盖值
            template_confidences: 字典，key为模板名，value为该模板的置信度

        Returns:
            Tuple(best_template_name, best_result)
            如果没有找到任何匹配，返回 (None, None)
        """
        highest_confidence: float = -1.0

        for name in template_names:
            # 获取该模板的置信度，优先使用字典中的值
            conf: float = template_confidences.get(name, confidence) if template_confidences else confidence
            result: RecognitionResult = self.recognize(image, name, conf)

            # 早停逻辑：找到满足阈值的匹配后立即返回
            if result.found:
                logger.debug(f"早停命中: 模板={name}, 置信度={result.confidence:.3f}")
                return name, result

        logger.debug(f"未找到匹配, 最高置信度={highest_confidence:.3f}")
        return None, None
