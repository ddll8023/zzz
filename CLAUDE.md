# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

绝区零自动对话跳过脚本 - 基于图像识别的游戏自动化工具。

## 技术栈

- Python 3 + PySide6 (GUI)
- OpenCV (图像识别/模板匹配)
- pyautogui (鼠标/键盘模拟)
- win32gui/win32con (Windows API)
- mss (屏幕截图)
- PyYAML (配置文件)

## 常用命令

```bash

# 运行程序（需要管理员权限）
python main.py
# 或
run.bat
```

## 架构设计

### 核心模块 (core/)

| 模块 | 职责 |
|------|------|
| `controller.py` | 主控制器，协调各模块，核心循环 |
| `window_manager.py` | 游戏窗口查找、置前 |
| `screenshot.py` | 窗口截图 (mss) |
| `image_recognizer.py` | 模板图像识别 (OpenCV) |
| `recognition_channel.py` | 识别通道调度（优先级策略） |
| `action_executor.py` | 鼠标点击/按键模拟 |
| `config_loader.py` | YAML 配置加载 |

### 识别通道机制

采用通道调度模式，支持优先级：
- `ButtonChannel`: 按钮模板（跳过/确认），负责所有按钮识别

单次截图被所有通道共享，按优先级依次执行。

### UI 模块 (ui/)

PySide6 实现的悬浮窗，包含状态显示、视觉识别结果、动作执行信息。

### 模板目录 (templates/)

存放按钮模板图片，路径定义在 `config/images.py` 的 `ButtonTemplate` 枚举中。

### 配置 (config/)

- `settings.yaml`: 窗口标题、超时时间等
- `images.py`: 模板路径、置信度阈值、动作类型映射

## 热键

- **F12**: 暂停/继续
- **F10**: 停止程序

## 注意事项

- 程序需要管理员权限运行（自动提权）
- 必须以管理员权限运行才能操作游戏窗口
- 窗口标题在 `config/settings.yaml` 中配置
- 在执行修改之前一定要确保已经和用户进行分析和讨论项目和方案