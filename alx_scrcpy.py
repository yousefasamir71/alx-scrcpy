import os
import shutil
import subprocess
import sys
from pathlib import Path

from PySide6.QtCore import QRect, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QGraphicsScene,
    QGraphicsView,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QRubberBand,
    QSplitter,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

# --- App Metadata ---
APP_NAME = "ALX Scrcpy"
APP_VERSION = "1.0.0"
APP_ICON_FILE = "assets/icon.ico"
CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def _base_dirs():
    """Return candidate directories where bundled resources or local scrcpy folders may live."""
    dirs = []
    if getattr(sys, "frozen", False):
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            dirs.append(Path(meipass))
        dirs.append(Path(sys.executable).resolve().parent)
    else:
        dirs.append(Path(__file__).resolve().parent)
    cwd = Path.cwd()
    if cwd not in dirs:
        dirs.append(cwd)
    return dirs


def find_scrcpy_binaries():
    """
    Locate adb and scrcpy executables automatically:
      1. Local 'scrcpy/' or 'scrcpy*' folder next to the app (or inside PyInstaller bundle)
      2. Next to the app executable/script
      3. System PATH (Windows / macOS / Linux)
    Returns (adb_path, scrcpy_path, working_dir).
    """
    ext = ".exe" if sys.platform == "win32" else ""
    adb_name = f"adb{ext}"
    scrcpy_name = f"scrcpy{ext}"

    for base in _base_dirs():
        candidates = [base / "scrcpy", *sorted(base.glob("scrcpy*"), reverse=True), base]
        for folder in candidates:
            if not folder.is_dir():
                continue
            adb_cand = folder / adb_name
            scrcpy_cand = folder / scrcpy_name
            if adb_cand.is_file() and scrcpy_cand.is_file():
                return str(adb_cand), str(scrcpy_cand), str(folder)

    adb_sys = shutil.which("adb")
    scrcpy_sys = shutil.which("scrcpy")
    work_dir = str(Path(scrcpy_sys).parent) if scrcpy_sys else None
    return adb_sys, scrcpy_sys, work_dir


def load_app_icon():
    """Load the app icon from assets/icon.ico (or fallback to embedded exe icon)."""
    try:
        for base in _base_dirs():
            for cand in (base / APP_ICON_FILE, base / "icon.ico", *sorted(base.glob("*.ico"))):
                if cand.is_file():
                    return QIcon(str(cand))
        if getattr(sys, "frozen", False):
            return QIcon(sys.executable)
    except Exception:
        pass
    return QIcon()


class CropView(QGraphicsView):
    cropSelected = Signal(QRect)

    def __init__(self):
        super().__init__()
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.pixmap = None
        self.origin = None
        self.crop_coords = None

        self.rubberBand = QRubberBand(QRubberBand.Rectangle, self)
        self.rubberBand.setStyleSheet(
            "background-color: rgba(63, 185, 80, 50); border: 2px solid #3fb950;"
        )

        self.setRenderHint(QPainter.Antialiasing)
        self.setRenderHint(QPainter.SmoothPixmapTransform)
        self.setMouseTracking(True)

    def load_pixmap(self, pixmap: QPixmap):
        self.scene.clear()
        self.pixmap = pixmap
        self.scene.addPixmap(self.pixmap)
        self.setSceneRect(self.pixmap.rect())
        self.fitInView(self.scene.sceneRect(), Qt.KeepAspectRatio)
        self.crop_coords = None
        self.rubberBand.hide()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.pixmap and not self.pixmap.isNull():
            self.fitInView(self.scene.sceneRect(), Qt.KeepAspectRatio)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.pixmap:
            self.origin = event.position().toPoint()
            self.rubberBand.setGeometry(QRect(self.origin, QSize()))
            self.rubberBand.show()
            event.accept()
        else:
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.rubberBand.isVisible():
            self.rubberBand.setGeometry(
                QRect(self.origin, event.position().toPoint()).normalized()
            )
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.rubberBand.isVisible():
            rect_widget = self.rubberBand.geometry()
            top_left_scene = self.mapToScene(rect_widget.topLeft())
            bottom_right_scene = self.mapToScene(rect_widget.bottomRight())
            scene_rect = QRectF(top_left_scene, bottom_right_scene).normalized().toRect()
            self.crop_coords = scene_rect.intersected(self.pixmap.rect())

            if self.crop_coords.width() > 0 and self.crop_coords.height() > 0:
                self.cropSelected.emit(self.crop_coords)

            self.rubberBand.hide()
            event.accept()
        else:
            super().mouseReleaseEvent(event)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.resize(1100, 850)

        self.adb_path, self.scrcpy_path, self.scrcpy_dir = find_scrcpy_binaries()

        self.setStyleSheet("""
            QMainWindow { background-color: #1e1e2e; }
            QPushButton {
                background-color: #89b4fa; color: #11111b; border-radius: 6px;
                padding: 10px 15px; font-weight: bold; font-size: 13px; border: none;
            }
            QPushButton:hover { background-color: #b4befe; }
            QPushButton:pressed { background-color: #74c7ec; }
            QPushButton:disabled { background-color: #45475a; color: #a6adc8; }
            QPushButton#btn_clear { background-color: #f38ba8; color: #11111b; }
            QPushButton#btn_clear:hover { background-color: #eba0ac; }
            QGraphicsView { background-color: #11111b; border: 2px solid #313244; border-radius: 8px; }
            QLabel { color: #cdd6f4; font-size: 14px; font-weight: bold; }
            QStatusBar { background-color: #181825; color: #a6adc8; font-size: 12px; }
        """)

        central_widget = QWidget()
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)

        top_btn_layout = QHBoxLayout()
        self.btn_capture = QPushButton("📸 Capture Screen")
        self.btn_full = QPushButton("📱 Full Screen")
        self.btn_qr = QPushButton("📷 QR Mode (Center)")
        self.btn_clear = QPushButton("❌ Clear Selection")
        self.btn_clear.setObjectName("btn_clear")
        self.btn_clear.setVisible(False)

        self.btn_run_crop = QPushButton("✂️ Run Selected Crop")
        self.btn_run_crop.setEnabled(False)

        top_btn_layout.addWidget(self.btn_capture)
        top_btn_layout.addWidget(self.btn_full)
        top_btn_layout.addWidget(self.btn_qr)
        top_btn_layout.addStretch()
        top_btn_layout.addWidget(self.btn_clear)
        top_btn_layout.addWidget(self.btn_run_crop)

        splitter = QSplitter(Qt.Horizontal)
        self.viewer = CropView()

        preview_widget = QWidget()
        preview_layout = QVBoxLayout(preview_widget)
        preview_layout.setContentsMargins(10, 0, 0, 0)

        preview_label = QLabel("Selected Area Preview (Zoomed):")
        self.preview_image = QLabel(
            "Draw a rectangle on the left\nto preview the zoomed area here..."
        )
        self.preview_image.setAlignment(Qt.AlignCenter)
        self.preview_image.setStyleSheet("""
            background-color: #11111b; border: 2px dashed #45475a;
            border-radius: 8px; color: #6c7086; font-size: 14px;
        """)

        preview_layout.addWidget(preview_label)
        preview_layout.addWidget(self.preview_image)

        splitter.addWidget(self.viewer)
        splitter.addWidget(preview_widget)
        splitter.setSizes([700, 400])

        main_layout.addLayout(top_btn_layout)
        main_layout.addWidget(splitter)
        self.setCentralWidget(central_widget)

        self.status = QStatusBar()
        self.setStatusBar(self.status)
        if self.adb_path and self.scrcpy_path:
            self.status.showMessage("Ready. Connect your phone and click 'Capture Screen'.")
        else:
            self.status.showMessage(
                "scrcpy/adb not found — place a 'scrcpy' folder next to the app or add it to PATH."
            )

        self.btn_capture.clicked.connect(self.capture_screen)
        self.btn_full.clicked.connect(self.run_full_screen)
        self.btn_qr.clicked.connect(self.run_qr_mode)
        self.btn_run_crop.clicked.connect(self.run_scrcpy_crop)
        self.btn_clear.clicked.connect(self.clear_selection)
        self.viewer.cropSelected.connect(self.update_preview)

    def _ensure_binaries(self):
        if not self.adb_path or not self.scrcpy_path:
            self.adb_path, self.scrcpy_path, self.scrcpy_dir = find_scrcpy_binaries()
        if not self.adb_path or not self.scrcpy_path:
            QMessageBox.critical(
                self,
                "scrcpy Not Found",
                "Could not locate 'scrcpy' and 'adb'.\n\n"
                "Download scrcpy and extract it into a 'scrcpy' folder next to this app, "
                "or add scrcpy to your system PATH.",
            )
            return False
        return True

    def update_preview(self, rect):
        if self.viewer.pixmap and rect.width() > 0 and rect.height() > 0:
            cropped_pixmap = self.viewer.pixmap.copy(rect)
            scaled_pixmap = cropped_pixmap.scaled(
                self.preview_image.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation,
            )
            self.preview_image.setPixmap(scaled_pixmap)
            self.btn_clear.setVisible(True)
            self.btn_run_crop.setEnabled(True)
            self.status.showMessage(
                f"Selected: {rect.width()}x{rect.height()} at X:{rect.x()}, Y:{rect.y()}"
            )

    def clear_selection(self):
        self.viewer.scene.clear()
        if self.viewer.pixmap:
            self.viewer.scene.addPixmap(self.viewer.pixmap)
        self.viewer.crop_coords = None
        self.preview_image.clear()
        self.preview_image.setText(
            "Draw a rectangle on the left\nto preview the zoomed area here..."
        )
        self.btn_clear.setVisible(False)
        self.btn_run_crop.setEnabled(False)
        self.status.showMessage("Selection cleared.")

    def run_process(self, command):
        try:
            subprocess.Popen(
                command,
                creationflags=CREATE_NO_WINDOW,
                cwd=self.scrcpy_dir or None,
            )
        except OSError:
            QMessageBox.critical(
                self,
                "Launch Error",
                "Failed to launch scrcpy. Make sure scrcpy is properly installed.",
            )

    def capture_screen(self):
        if not self._ensure_binaries():
            return

        self.hide()
        QApplication.processEvents()
        self.status.showMessage("Capturing screen... Please wait.")
        try:
            # Stream PNG directly into memory — leaves zero temporary files on phone or PC
            res = subprocess.run(
                [self.adb_path, "exec-out", "screencap", "-p"],
                capture_output=True,
                creationflags=CREATE_NO_WINDOW,
                check=True,
                timeout=15,
            )
            pixmap = QPixmap()
            if not res.stdout or not pixmap.loadFromData(res.stdout, "PNG"):
                raise ValueError("Invalid screenshot data received from device.")

            self.viewer.load_pixmap(pixmap)
            self.btn_run_crop.setEnabled(False)
            self.btn_clear.setVisible(False)
            self.preview_image.clear()
            self.preview_image.setText(
                "Draw a rectangle on the left\nto preview the zoomed area here..."
            )
            self.status.showMessage("Screen captured! Draw a rectangle to select the area.")
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError, ValueError):
            QMessageBox.critical(
                self,
                "Capture Failed",
                "Could not capture the phone screen.\n"
                "Make sure your phone is connected, unlocked, and USB Debugging is enabled.",
            )
            self.status.showMessage("Error: Failed to capture screen.")
        finally:
            self.show()

    def run_scrcpy_crop(self):
        if not self._ensure_binaries():
            return
        rect = self.viewer.crop_coords
        if rect and rect.width() > 0 and rect.height() > 0:
            crop_arg = f"{int(rect.width())}:{int(rect.height())}:{int(rect.x())}:{int(rect.y())}"
            self.status.showMessage(f"Launching scrcpy with crop: {crop_arg}")
            self.run_process([self.scrcpy_path, "--crop", crop_arg, "-S"])
        else:
            QMessageBox.warning(
                self, "Warning", "Please draw a valid rectangle on the image first."
            )

    def run_qr_mode(self):
        if not self._ensure_binaries():
            return
        if self.viewer.pixmap and not self.viewer.pixmap.isNull():
            w = self.viewer.pixmap.width()
            h = self.viewer.pixmap.height()
            side = min(w, h)
            x = (w - side) // 2
            y = (h - side) // 2
            crop_arg = f"{side}:{side}:{x}:{y}"
        else:
            crop_arg = "1080:1080:0:400"
        self.status.showMessage(f"Launching QR Mode ({crop_arg})...")
        self.run_process([self.scrcpy_path, "--crop", crop_arg, "-S"])

    def run_full_screen(self):
        if not self._ensure_binaries():
            return
        self.status.showMessage("Launching Full Screen...")
        self.run_process([self.scrcpy_path])


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    icon = load_app_icon()
    if not icon.isNull():
        app.setWindowIcon(icon)
    window = MainWindow()
    if not icon.isNull():
        window.setWindowIcon(icon)
    window.show()
    sys.exit(app.exec())
