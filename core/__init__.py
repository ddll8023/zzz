# 核心模块

from .window_manager import WindowManager
from .screenshot import ScreenshotManager
from .image_recognizer import ImageRecognizer, RecognitionResult
from .recognition_channel import (
    RecognitionChannel,
    ButtonChannel,
    ChannelScheduler,
    ChannelResult,
)

__all__ = [
    'WindowManager',
    'ScreenshotManager',
    'ImageRecognizer',
    'RecognitionResult',
    'RecognitionChannel',
    'ButtonChannel',
    'ChannelScheduler',
    'ChannelResult',
]
