# Seisen 桌宠

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc-sa/4.0/)

Seisen 是一个基于 PyQt5 的跨平台桌面宠物，支持 Windows、macOS 与 Linux（Ubuntu / Debian 等），角色来自「黑西装青年三视图」人物卡。它以透明无边框窗口悬浮在桌面上，支持拖拽、转身、跳跃、气泡台词和系统托盘操作。

![Seisen 正面立绘](assets/front.png)

## 功能

- 透明背景、无边框、默认置顶
- 轻微呼吸动画
- 鼠标拖拽移动，单击跳跃并说话
- 双击人物或滚轮切换正面、侧面、背面、左侧四个视角
- 右键菜单：转身、跳一下、说句话、自动说话、置顶、透明度、回到右下角、退出
- 系统托盘图标，双击显示或隐藏
- 位置、视角、透明度等设置自动保存到本地 `pet_settings.ini`

## 环境要求

- Windows、macOS 或 Linux（X11 / XWayland 体验最佳）
- Python 3.8 及以上（开发验证使用 Windows + Python 3.13）
- PyQt5 5.15.11

## 安装与运行

```bash
pip install -r requirements.txt
```

Windows：双击 `start_pet.bat`，或运行 `python desktop_pet.py`。

macOS：双击 `start_pet.command`，或运行 `python3 desktop_pet.py`。如果系统拦截首次打开，右键点击脚本选择「打开」。当前提供的是源码版启动脚本，不是 `.app` / `.dmg` 安装包。

Linux（Ubuntu / Debian）：

```bash
sudo apt update
sudo apt install python3 python3-pyqt5
./start_pet.sh
```

也可使用 pip 安装依赖（缺 Qt xcb 插件时补 `libxcb-cursor0 libxkbcommon-x11-0`）：

```bash
sudo apt install python3-venv python3-pip libxcb-cursor0 libxkbcommon-x11-0
python3 -m pip install -r requirements.txt
./start_pet.sh
```

一键安装到 `~/.local/share/seisen` 并生成桌面启动器（加 `--autostart` 可顺便设置开机自启）：

```bash
./install_linux.sh --autostart
```

Linux 端配置保存在 `~/.config/Seisen/pet_settings.ini`（遵循 XDG_CONFIG_HOME）。

## 操作方式

| 操作 | 效果 |
| --- | --- |
| 按住人物拖动 | 移动桌宠 |
| 单击人物 | 跳一下并冒气泡 |
| 双击人物 | 切换到下一个视角 |
| 鼠标滚轮 | 切换视角 |
| 右键 | 打开菜单 |
| 左 / 右方向键 | 切换视角 |
| 空格 / 上方向键 | 跳一下 |
| Q | 退出 |

## 项目文件

- `desktop_pet.py`：桌宠主程序
- `start_pet.bat`：Windows 一键启动脚本
- `start_pet.command`：macOS 一键启动脚本
- `start_pet.sh`：Linux 一键启动脚本
- `install_linux.sh`：Linux 安装与桌面启动器生成脚本
- `assets/`：透明立绘、托盘图标与原始裁图
- `pet_settings.ini`：运行时生成本地配置，不纳入版本管理
- `requirements.txt`：Python 依赖

## 发行版

当前版本：`v1.3.0`

到 GitHub Releases 页面下载 `Seisen-desktop-pet-v1.3.0.zip`，解压后安装依赖并运行对应平台的启动脚本即可。Windows 端已验证；macOS 与 Linux 端提供源码与启动脚本，未在本机做实机验证。

### Linux 已知事项

- 推荐 X11 或 XWayland 会话；纯 Wayland 下 Qt5 的窗口置顶与拖动可能受窗口管理器限制。
- GNOME 桌面默认不显示系统托盘，需安装 `gnome-shell-extension-appindicator`；KDE / XFCE 通常原生支持。
- 字体优先使用 Noto Sans CJK SC / 思源黑体 / 文泉驿，未安装时回退到系统默认字体。

## 许可证

本项目采用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 协议，完整法律文本见 [LICENSE](LICENSE)。

- **BY（署名）**：分享或改编需保留作者署名、协议声明与原始链接
- **NC（非商业）**：不得用于商业目的或获取商业利益
- **SA（相同方式共享）**：改编作品须以相同协议发布

版权所有：代鱼 (ddaihao2022)。
