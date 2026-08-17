#!/usr/bin/env python3
from __future__ import annotations

import os
import tempfile
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QIcon
from PyQt6.QtWidgets import (
    QApplication,
    QColorDialog,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPushButton,
    QSpinBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

try:
    from leviathan_ui import WipeWindow, CustomTitleBar
except Exception:
    WipeWindow = None
    CustomTitleBar = None

PREFS_PATH = Path(os.environ.get("DANENONE_PREFS", Path.home() / ".local/state/influent-danenone/visual-preferences.conf")).expanduser()


def read_preferences() -> dict[str, str]:
    values = {}
    if PREFS_PATH.exists():
        for line in PREFS_PATH.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                values[key.strip()] = value.strip()
    return values


def write_preferences(values: dict[str, str]) -> None:
    PREFS_PATH.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix="visual-preferences.", dir=PREFS_PATH.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as output:
            for key in sorted(values):
                output.write(f"{key}={values[key]}\n")
            output.flush()
            os.fsync(output.fileno())
        os.replace(temp_name, PREFS_PATH)
        os.chmod(PREFS_PATH, 0o600)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)


class SettingsWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.values = read_preferences()
        self.setWindowTitle("Configuración de Influent Danenone")
        self.resize(920, 620)
        self._build_ui()
        self._apply_effects()

    def _apply_effects(self):
        if WipeWindow is not None:
            try:
                WipeWindow.create().set_mode("mica").set_radius(14).apply(self)
            except Exception:
                pass

    def _build_ui(self):
        root = QWidget()
        root.setObjectName("root")
        root.setStyleSheet("QWidget#root{background:#10191c;} QLabel{color:#e9fff8;} QListWidget{background:rgba(255,255,255,0.08);border:1px solid rgba(255,255,255,0.18);border-radius:12px;color:#e9fff8;padding:6px;} QListWidget::item{padding:12px;border-radius:8px;} QListWidget::item:selected{background:#168f83;} QLineEdit,QComboBox,QSpinBox{background:rgba(255,255,255,0.10);border:1px solid rgba(255,255,255,0.25);border-radius:8px;color:#e9fff8;padding:8px;} QPushButton{background:rgba(255,255,255,0.12);border:1px solid rgba(255,255,255,0.25);border-radius:9px;color:#e9fff8;padding:9px 13px;} QPushButton:hover{background:rgba(22,143,131,0.36);}")
        self.setCentralWidget(root)
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(16, 12, 16, 16)
        if CustomTitleBar is not None:
            try:
                root_layout.addWidget(CustomTitleBar(self, title="Configuración"))
            except Exception:
                pass
        header = QLabel("Configuración de Influent Danenone")
        header.setStyleSheet("font-size:25px;font-weight:700;")
        root_layout.addWidget(header)
        body = QHBoxLayout()
        self.navigation = QListWidget()
        for name in ("Sistema", "Personalización", "Escritorio", "Notch", "Actualizaciones"):
            self.navigation.addItem(QListWidgetItem(name))
        self.navigation.setCurrentRow(0)
        self.navigation.currentRowChanged.connect(self.pages_changed)
        body.addWidget(self.navigation, 0)
        self.pages = QStackedWidget()
        self.pages.addWidget(self._system_page())
        self.pages.addWidget(self._appearance_page())
        self.pages.addWidget(self._desktop_page())
        self.pages.addWidget(self._notch_page())
        self.pages.addWidget(self._updates_page())
        body.addWidget(self.pages, 1)
        root_layout.addLayout(body, 1)

    def pages_changed(self, index: int):
        self.pages.setCurrentIndex(index)

    def _page(self, title: str) -> tuple[QWidget, QVBoxLayout]:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(18, 18, 18, 18)
        heading = QLabel(title)
        heading.setStyleSheet("font-size:21px;font-weight:700;")
        layout.addWidget(heading)
        return page, layout

    def _system_page(self):
        page, layout = self._page("Sistema")
        layout.addWidget(QLabel("Influent Danenone · preferencias del shell"))
        card = QGroupBox("Estado")
        form = QFormLayout(card)
        form.addRow("Archivo de preferencias", QLabel(str(PREFS_PATH)))
        form.addRow("Permisos", QLabel("0600 · guardado atómico"))
        layout.addWidget(card)
        layout.addStretch(1)
        return page

    def _appearance_page(self):
        page, layout = self._page("Personalización")
        self.theme = QComboBox()
        self.theme.addItems(["light", "dark", "auto"])
        self.theme.setCurrentText(self.values.get("theme", "light"))
        self.accent = QLineEdit(self.values.get("accent_color", "#168f83"))
        choose = QPushButton("Elegir color")
        choose.clicked.connect(self.choose_accent)
        color_row = QHBoxLayout()
        color_row.addWidget(self.accent, 1)
        color_row.addWidget(choose)
        form = QFormLayout()
        form.addRow("Tema", self.theme)
        form.addRow("Color de acento", color_row)
        save = QPushButton("Aplicar cambios")
        save.clicked.connect(self.save)
        layout.addLayout(form)
        layout.addWidget(save)
        layout.addStretch(1)
        return page

    def choose_accent(self):
        color = QColorDialog.getColor(QColor(self.accent.text()), self)
        if color.isValid():
            self.accent.setText(color.name())

    def _desktop_page(self):
        page, layout = self._page("Escritorio")
        self.wallpaper = QLineEdit(self.values.get("wallpaper", ""))
        choose = QPushButton("Elegir fondo")
        choose.clicked.connect(self.choose_wallpaper)
        row = QHBoxLayout()
        row.addWidget(self.wallpaper, 1)
        row.addWidget(choose)
        layout.addWidget(QLabel("Fondo de pantalla"))
        layout.addLayout(row)
        save = QPushButton("Aplicar fondo")
        save.clicked.connect(self.save)
        layout.addWidget(save)
        layout.addStretch(1)
        return page

    def choose_wallpaper(self):
        path, _ = QFileDialog.getOpenFileName(self, "Elegir fondo", str(Path.home()), "Imágenes (*.png *.jpg *.jpeg *.webp)")
        if path:
            self.wallpaper.setText(path)

    def _notch_page(self):
        page, layout = self._page("Notch")
        self.notch_width = QSpinBox()
        self.notch_width.setRange(180, 900)
        self.notch_width.setValue(int(self.values.get("notch_width", "360")))
        self.notch_height = QSpinBox()
        self.notch_height.setRange(24, 160)
        self.notch_height.setValue(int(self.values.get("notch_height", "34")))
        self.notch_radius = QSpinBox()
        self.notch_radius.setRange(0, 80)
        self.notch_radius.setValue(int(self.values.get("notch_radius", "24")))
        form = QFormLayout()
        form.addRow("Ancho", self.notch_width)
        form.addRow("Alto", self.notch_height)
        form.addRow("Radio", self.notch_radius)
        layout.addLayout(form)
        save = QPushButton("Aplicar notch")
        save.clicked.connect(self.save)
        layout.addWidget(save)
        layout.addStretch(1)
        return page

    def _updates_page(self):
        page, layout = self._page("Actualizaciones")
        self.update_mode = QComboBox()
        self.update_mode.addItems(["automatic", "approved", "manual", "disabled"])
        self.update_mode.setCurrentText(self.values.get("update_policy", "automatic"))
        form = QFormLayout()
        form.addRow("Política", self.update_mode)
        layout.addLayout(form)
        save = QPushButton("Guardar política")
        save.clicked.connect(self.save)
        layout.addWidget(save)
        layout.addWidget(QLabel("Las actualizaciones se comprueban mediante flut y se notifican en el estado de Danenone."))
        layout.addStretch(1)
        return page

    def save(self):
        self.values.update({
            "theme": self.theme.currentText(),
            "accent_color": self.accent.text().strip(),
            "wallpaper": self.wallpaper.text().strip(),
            "notch_width": str(self.notch_width.value()),
            "notch_height": str(self.notch_height.value()),
            "notch_radius": str(self.notch_radius.value()),
            "update_policy": self.update_mode.currentText(),
        })
        write_preferences(self.values)
        self.statusBar().showMessage("Preferencias guardadas", 3000)


def main() -> int:
    application = QApplication(sys.argv)
    icon = Path(__file__).resolve().parent / "app" / "app-icon.ico"
    if icon.exists():
        application.setWindowIcon(QIcon(str(icon)))
    window = SettingsWindow()
    window.show()
    return application.exec()


if __name__ == "__main__":
    raise SystemExit(main())
