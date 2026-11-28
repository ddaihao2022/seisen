# Seisen 桌宠

Seisen 是一个基于 PyQt5 的 Windows 桌面宠物，角色来自「黑西装青年三视图」人物卡。它以透明无边框窗口悬浮在桌面上，支持拖拽、转身、跳跃、气泡台词和系统托盘操作。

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

- Windows
- Python 3.8 及以上（开发验证使用 Python 3.13）
- PyQt5 5.15.11

## 安装与运行

```bash
pip install -r requirements.txt
python desktop_pet.py
```

也可以直接双击 `start_pet.bat` 启动（使用无控制台窗口的 `pythonw.exe`）。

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
- `assets/`：透明立绘、托盘图标与原始裁图
- `pet_settings.ini`：运行时生成本地配置，不纳入版本管理
- `requirements.txt`：Python 依赖

## 发行版

当前版本：`v1.0.0`

到 GitHub Releases 页面下载 `Seisen-desktop-pet-v1.0.0.zip`，解压后安装依赖并运行即可。
