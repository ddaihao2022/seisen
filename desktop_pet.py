import math
import os
import random
import sys
from pathlib import Path

from PyQt5.QtCore import QPoint, QSettings, Qt, QTimer
from PyQt5.QtGui import (
    QCursor,
    QFont,
    QFontDatabase,
    QIcon,
    QImage,
    QPainter,
    QPixmap,
)
from PyQt5.QtWidgets import (
    QApplication,
    QLabel,
    QMenu,
    QSystemTrayIcon,
    QWidget,
)

APP_DIR = Path(__file__).resolve().parent
ASSETS = APP_DIR / "assets"

if sys.platform.startswith("linux"):
    config_home = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    SETTINGS_DIR = Path(config_home) / "Seisen"
    SETTINGS_FILE = SETTINGS_DIR / "pet_settings.ini"
else:
    SETTINGS_FILE = APP_DIR / "pet_settings.ini"

CHARACTER_NAME = "Seisen"

VIEWS = ["front", "side", "back", "side_left"]
FRAME_COUNT = 24

FONT_CANDIDATES = {
    "win32": ["Microsoft YaHei", "PingFang SC", "SimHei"],
    "darwin": ["PingFang SC", "Hiragino Sans GB", "Heiti SC"],
    "linux": [
        "Noto Sans CJK SC",
        "Source Han Sans SC",
        "WenQuanYi Micro Hei",
        "WenQuanYi Zen Hei",
        "Droid Sans Fallback",
    ],
}


def ui_font(size):
    key = "win32" if sys.platform == "win32" else ("darwin" if sys.platform == "darwin" else "linux")
    available = set(QFontDatabase().families())
    for family in FONT_CANDIDATES[key]:
        if family in available:
            return QFont(family, size)
    font = QFont()
    font.setPointSize(size)
    return font


LINES = [
    "你好呀，我是 " + CHARACTER_NAME,
    "今天也要好好写代码",
    "伸个懒腰吧，乖",
    "别一直盯着屏幕啦",
    "要不要起来走走",
    "我陪你一会儿",
    "点击我可以听我说话",
    "双击我换个角度",
    "拖动我可以换位置",
    "右键有隐藏菜单哦",
]


class DesktopPet(QWidget):
    def __init__(self):
        super().__init__()
        if sys.platform.startswith("linux"):
            SETTINGS_DIR.mkdir(parents=True, exist_ok=True)
        self.settings = QSettings(str(SETTINGS_FILE), QSettings.IniFormat)

        screen = QApplication.primaryScreen().availableGeometry()
        self.pet_height = max(300, min(440, int(screen.height() * 0.42)))
        self.window_width = 400
        self.window_height = self.pet_height + 110

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setFixedSize(self.window_width, self.window_height)
        self.setMouseTracking(True)
        self.setToolTip(CHARACTER_NAME + "：拖动移动，双击转身，右键菜单")

        self.view_index = max(0, VIEWS.index(self.settings.value("view", "front", str)))
        self.opacity = float(self.settings.value("opacity", 1.0))
        self.always_on_top = bool(self.settings.value("alwaysOnTop", True, bool))
        self.auto_talk = bool(self.settings.value("autoTalk", True, bool))

        self.frames = {}
        self._load_frames()

        self.phase = 0
        self.jump_progress = 1.0
        self.dragging = False
        self.drag_moved = False
        self.drag_offset = QPoint()

        self.bubble = QLabel(self)
        self.bubble.setFont(ui_font(12))
        self.bubble.setWordWrap(True)
        self.bubble.setMaximumWidth(self.window_width - 40)
        self.bubble.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.bubble.setStyleSheet(
            "QLabel {"
            "background-color: rgba(255,255,255,0.95);"
            "color: #1f2329;"
            "border: 1px solid rgba(0,0,0,0.10);"
            "border-radius: 12px;"
            "padding: 8px 12px;"
            "}"
        )
        self.bubble.hide()

        self.bubble_timer = QTimer(self)
        self.bubble_timer.setSingleShot(True)
        self.bubble_timer.timeout.connect(self.bubble.hide)

        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self._tick_animation)
        self.anim_timer.start(60)

        self.jump_timer = QTimer(self)
        self.jump_timer.setInterval(16)
        self.jump_timer.timeout.connect(self._tick_jump)

        self.auto_timer = QTimer(self)
        self.auto_timer.setSingleShot(True)
        self.auto_timer.timeout.connect(self._auto_talk_tick)

        self._restore_position()
        self.setWindowOpacity(self.opacity)
        if not self.always_on_top:
            self._apply_window_flags(False)

        self.tray = None
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray = QSystemTrayIcon(QIcon(str(ASSETS / "icon.png")), self)
            self.tray.setToolTip(CHARACTER_NAME + " 桌宠")
            self.tray.setContextMenu(self._build_menu(self))
            self.tray.activated.connect(self._on_tray_activated)
            self.tray.show()

        QTimer.singleShot(600, lambda: self.say("你好呀，我是 " + CHARACTER_NAME + "，来做你的桌宠了", 4200))
        self._schedule_auto_talk()

    # ---------- asset and animation ----------

    def _load_frames(self):
        for view in VIEWS:
            source = QPixmap(str(ASSETS / (view + ".png")))
            if source.isNull():
                raise RuntimeError("缺少素材: " + view + ".png")
            width = max(1, round(source.width() * self.pet_height / source.height()))
            scaled = source.scaled(
                width, self.pet_height, Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
            frames = []
            for i in range(FRAME_COUNT):
                angle = 2 * math.pi * i / FRAME_COUNT
                sy = 1.0 + 0.012 * math.sin(angle)
                dx = 1.2 * math.sin(angle * 0.5)
                dy = 1.6 * (1 - math.cos(angle)) / 2
                canvas = QPixmap(width + 8, self.pet_height + 8)
                canvas.fill(Qt.transparent)
                painter = QPainter(canvas)
                painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
                painter.translate(dx, 4 + self.pet_height * (1 - sy) + dy)
                painter.scale(1.0, sy)
                painter.drawPixmap(4, 0, scaled)
                painter.end()
                frames.append(canvas)
            self.frames[view] = frames

    @property
    def current_view(self):
        return VIEWS[self.view_index]

    @property
    def current_frame(self):
        return self.frames[self.current_view][self.phase]

    def _tick_animation(self):
        self.phase = (self.phase + 1) % FRAME_COUNT
        self.update()

    def _tick_jump(self):
        self.jump_progress += 0.045
        if self.jump_progress >= 1.0:
            self.jump_progress = 1.0
            self.jump_timer.stop()
        self.update()

    def _pet_rect(self):
        frame = self.current_frame
        jump = 0.0
        if self.jump_progress < 1.0:
            jump = -18.0 * math.sin(math.pi * self.jump_progress)
        x = (self.width() - frame.width()) // 2
        y = self.height() - 20 - frame.height() + int(jump)
        return frame, QPoint(x, y)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
        frame, pos = self._pet_rect()
        painter.drawPixmap(pos, frame)
        painter.end()

    # ---------- interaction ----------

    def _hit_pet(self, pos):
        frame, origin = self._pet_rect()
        x = pos.x() - origin.x()
        y = pos.y() - origin.y()
        if x < 0 or y < 0 or x >= frame.width() or y >= frame.height():
            return False
        image = frame.toImage().convertToFormat(QImage.Format_RGBA8888)
        return image.pixelColor(x, y).alpha() > 24

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self._hit_pet(event.pos()):
            self.dragging = True
            self.drag_moved = False
            self.drag_offset = event.globalPos() - self.frameGeometry().topLeft()
            self.setCursor(QCursor(Qt.ClosedHandCursor))
            event.accept()
        else:
            event.ignore()

    def mouseMoveEvent(self, event):
        if self.dragging and event.buttons() & Qt.LeftButton:
            self.move(event.globalPos() - self.drag_offset)
            self.drag_moved = True
            event.accept()
        else:
            event.ignore()

    def mouseReleaseEvent(self, event):
        if not self.dragging:
            return
        self.dragging = False
        self.unsetCursor()
        if not self.drag_moved:
            self.jump()
            self.say(random.choice(LINES))
        event.accept()

    def mouseDoubleClickEvent(self, event):
        if self._hit_pet(event.pos()):
            self.rotate(1)
            event.accept()
        else:
            event.ignore()

    def wheelEvent(self, event):
        self.rotate(1 if event.angleDelta().y() < 0 else -1)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Left:
            self.rotate(-1)
        elif event.key() == Qt.Key_Right:
            self.rotate(1)
        elif event.key() in (Qt.Key_Space, Qt.Key_Up):
            self.jump()
        elif event.key() == Qt.Key_Q:
            self.quit_app()
        else:
            event.ignore()

    def contextMenuEvent(self, event):
        menu = self._build_menu(self)
        menu.exec_(event.globalPos())

    def rotate(self, step=1):
        self.view_index = (self.view_index + step) % len(VIEWS)
        self.settings.setValue("view", self.current_view)
        self.update()

    def jump(self):
        self.jump_progress = 0.0
        self.jump_timer.start()

    def say(self, text, duration=2800):
        self.bubble.setText(text)
        self.bubble.adjustSize()
        frame, origin = self._pet_rect()
        bubble_x = (self.width() - self.bubble.width()) // 2
        bubble_y = max(2, origin.y() - self.bubble.height() - 10)
        self.bubble.move(bubble_x, bubble_y)
        self.bubble.show()
        self.bubble_timer.start(duration)

    # ---------- menu / settings ----------

    def _build_menu(self, parent):
        menu = QMenu(parent)
        menu.setFont(ui_font(11))

        menu.addAction("转个身", lambda: self.rotate(1))
        menu.addAction("跳一下", self.jump)
        menu.addAction("说句话", lambda: self.say(random.choice(LINES)))
        menu.addSeparator()

        auto_action = menu.addAction("自动说话")
        auto_action.setCheckable(True)
        auto_action.setChecked(self.auto_talk)
        auto_action.triggered.connect(self._set_auto_talk)

        top_action = menu.addAction("置顶显示")
        top_action.setCheckable(True)
        top_action.setChecked(self.always_on_top)
        top_action.triggered.connect(self._set_always_on_top)

        opacity_menu = menu.addMenu("透明度")
        for value in (1.0, 0.85, 0.7, 0.5):
            action = opacity_menu.addAction(str(int(value * 100)) + "%")
            action.setCheckable(True)
            action.setChecked(abs(self.opacity - value) < 0.01)
            action.triggered.connect(lambda checked=False, v=value: self._set_opacity(v))

        menu.addSeparator()
        menu.addAction("回到右下角", self.reset_position)
        menu.addAction("退出", self.quit_app)
        return menu

    def _set_auto_talk(self, checked):
        self.auto_talk = bool(checked)
        self.settings.setValue("autoTalk", self.auto_talk)
        if self.auto_talk:
            self._schedule_auto_talk()
        else:
            self.auto_timer.stop()

    def _set_always_on_top(self, checked):
        self.always_on_top = bool(checked)
        self.settings.setValue("alwaysOnTop", self.always_on_top)
        self._apply_window_flags(self.always_on_top)

    def _apply_window_flags(self, enabled):
        pos = self.pos()
        flags = self.windowFlags()
        if enabled:
            flags |= Qt.WindowStaysOnTopHint
        else:
            flags &= ~Qt.WindowStaysOnTopHint
        self.setWindowFlags(flags)
        self.move(pos)
        self.show()
        self.raise_()

    def _set_opacity(self, value):
        self.opacity = value
        self.setWindowOpacity(value)
        self.settings.setValue("opacity", value)

    def _schedule_auto_talk(self):
        if self.auto_talk:
            self.auto_timer.start(random.randint(22, 45) * 1000)

    def _auto_talk_tick(self):
        self.say(random.choice(LINES), 2200)
        self._schedule_auto_talk()

    def _on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.DoubleClick:
            if self.isVisible():
                self.hide()
            else:
                self.show()
                self.raise_()

    def _restore_position(self):
        screen = QApplication.primaryScreen().availableGeometry()
        x = int(self.settings.value("x", -1))
        y = int(self.settings.value("y", -1))
        if x >= 0 and y >= 0 and screen.contains(QPoint(x, y)):
            self.move(x, y)
        else:
            self.reset_position()

    def reset_position(self):
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.right() - self.width() - 60, screen.bottom() - self.height() - 10)

    def save_settings(self):
        self.settings.setValue("x", self.x())
        self.settings.setValue("y", self.y())
        self.settings.setValue("view", self.current_view)
        self.settings.setValue("opacity", self.opacity)
        self.settings.setValue("alwaysOnTop", self.always_on_top)
        self.settings.setValue("autoTalk", self.auto_talk)
        self.settings.sync()

    def quit_app(self):
        self.save_settings()
        if self.tray is not None:
            self.tray.hide()
        QApplication.quit()

    def closeEvent(self, event):
        self.save_settings()
        event.accept()


def main():
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setStyle("Fusion")

    pet = DesktopPet()
    app.aboutToQuit.connect(pet.save_settings)
    pet.show()
    pet.raise_()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
