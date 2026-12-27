#!/usr/bin/env bash
set -euo pipefail

SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="${HOME}/.local/share/seisen"
APPS_DIR="${HOME}/.local/share/applications"
AUTOSTART=0

for arg in "$@"; do
    case "$arg" in
        --autostart) AUTOSTART=1 ;;
        -h|--help)
            echo "用法: ./install_linux.sh [--autostart]"
            echo "  --autostart  同时写入开机自启"
            exit 0
            ;;
        *)
            echo "未知参数: $arg" >&2
            exit 1
            ;;
    esac
done

if ! command -v python3 >/dev/null 2>&1; then
    echo "未找到 python3，请先执行：sudo apt install python3" >&2
    exit 1
fi

mkdir -p "$INSTALL_DIR" "$APPS_DIR"
cp "$SRC_DIR/desktop_pet.py" "$SRC_DIR/requirements.txt" "$SRC_DIR/start_pet.sh" "$INSTALL_DIR/"
cp "$SRC_DIR/README.md" "$SRC_DIR/LICENSE" "$INSTALL_DIR/" 2>/dev/null || true
mkdir -p "$INSTALL_DIR/assets"
cp -r "$SRC_DIR/assets/." "$INSTALL_DIR/assets/"
chmod +x "$INSTALL_DIR/start_pet.sh"

DESKTOP_FILE="$APPS_DIR/seisen.desktop"
cat > "$DESKTOP_FILE" <<EOF
[Desktop Entry]
Type=Application
Name=Seisen
Comment=Seisen desktop pet
Exec="$INSTALL_DIR/start_pet.sh"
Icon=$INSTALL_DIR/assets/icon.png
Terminal=false
Categories=Utility;
StartupNotify=false
X-GNOME-Autostart-enabled=true
EOF

if [ "$AUTOSTART" -eq 1 ]; then
    mkdir -p "${HOME}/.config/autostart"
    cp "$DESKTOP_FILE" "${HOME}/.config/autostart/seisen.desktop"
fi

echo "已安装到 $INSTALL_DIR"
echo "桌面启动器：$DESKTOP_FILE"
if ! python3 -c "import PyQt5" >/dev/null 2>&1; then
    echo "注意：未检测到 PyQt5，请执行：python3 -m pip install -r $INSTALL_DIR/requirements.txt"
    echo "或 Ubuntu/Debian：sudo apt install python3-pyqt5"
fi
echo "可从应用菜单启动 Seisen，或运行：$INSTALL_DIR/start_pet.sh"
