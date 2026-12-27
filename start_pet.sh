#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

if ! command -v python3 >/dev/null 2>&1; then
    echo "未找到 python3，Ubuntu/Debian 可执行：sudo apt install python3" >&2
    exit 1
fi

if ! python3 -c "import PyQt5" >/dev/null 2>&1; then
    echo "未检测到 PyQt5，请执行：python3 -m pip install -r requirements.txt" >&2
    echo "或 Ubuntu/Debian：sudo apt install python3-pyqt5" >&2
    exit 1
fi

if [ -n "${WAYLAND_DISPLAY:-}" ] && [ -z "${DISPLAY:-}" ]; then
    echo "提示：当前为纯 Wayland 会话，Qt5 置顶/拖动可能受限，建议使用 X11 或 XWayland 登录" >&2
fi

exec python3 desktop_pet.py
