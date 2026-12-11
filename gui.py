#!/usr/bin/env python3
import sys
import subprocess
import threading
import signal
import os
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton,
    QTextEdit, QLabel, QHBoxLayout, QMessageBox, QComboBox
)
from PyQt5.QtGui import QFont, QColor, QTextCursor, QPalette
from PyQt5.QtCore import Qt, QTimer

from src.database import AlertDB

class IDS_GUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Intrusion Detection System (IDS)")
        self.setGeometry(250, 120, 800, 600)

        # Apply soft background color
        self.setAutoFillBackground(True)
        palette = self.palette()
        palette.setColor(QPalette.Window, QColor("#f3f6fa"))
        self.setPalette(palette)

        layout = QVBoxLayout()

        title = QLabel("🚨 Intrusion Detection System")
        title.setFont(QFont("Arial", 20, QFont.Bold))
        title.setStyleSheet("color: #2c3e50; margin-bottom: 15px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Interface selection
        iface_layout = QHBoxLayout()
        self.iface_dropdown = QComboBox()
        self.iface_dropdown.addItems(["lo", "eth0", "wlan0"])  # Add real ones if needed
        iface_layout.addWidget(QLabel("Select Interface:"))
        iface_layout.addWidget(self.iface_dropdown)
        layout.addLayout(iface_layout)

        # Buttons with modern style
        btn_layout = QHBoxLayout()

        self.start_btn = QPushButton("▶ Start Capture")
        self.start_btn.setStyleSheet(
            "QPushButton {background-color:#2ecc71; color:white; border-radius:8px; padding:8px; font-size:14px;}"
            "QPushButton:hover {background-color:#27ae60;}"
        )
        self.start_btn.clicked.connect(self.start_capture)
        btn_layout.addWidget(self.start_btn)

        self.stop_btn = QPushButton("⏹ Stop Capture")
        self.stop_btn.setStyleSheet(
            "QPushButton {background-color:#e74c3c; color:white; border-radius:8px; padding:8px; font-size:14px;}"
            "QPushButton:hover {background-color:#c0392b;}"
        )
        self.stop_btn.clicked.connect(self.stop_capture)
        self.stop_btn.setEnabled(False)
        btn_layout.addWidget(self.stop_btn)

        layout.addLayout(btn_layout)

        # Alerts display
        self.alert_box = QTextEdit()
        self.alert_box.setReadOnly(True)
        self.alert_box.setFont(QFont("Courier", 11))
        self.alert_box.setStyleSheet(
            "background-color:#ffffff; border:1px solid #bdc3c7; border-radius:6px; padding:6px;"
        )
        layout.addWidget(self.alert_box)

        # Database
        self.db = AlertDB()
        self.capture_process = None

        # Refresh alerts automatically
        self.timer = QTimer()
        self.timer.timeout.connect(self.load_alerts)
        self.timer.start(2000)  # refresh every 2s

        self.setLayout(layout)

    def start_capture(self):
        iface = self.iface_dropdown.currentText()
        try:
            self.capture_process = subprocess.Popen(
                ["sudo", sys.executable, "src/capture.py", iface],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                preexec_fn=os.setsid
            )
            self.start_btn.setEnabled(False)
            self.stop_btn.setEnabled(True)
            self.alert_box.append(f"[INFO] Started capture on {iface}\n")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not start capture:\n{e}")

    def stop_capture(self):
        if self.capture_process:
            try:
                os.killpg(os.getpgid(self.capture_process.pid), signal.SIGTERM)
                self.alert_box.append("[INFO] Capture stopped.\n")
            except Exception as e:
                self.alert_box.append(f"[ERROR] Failed to stop capture: {e}\n")
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)

    def load_alerts(self):
        rows = self.db.fetch_alerts(20)
        self.alert_box.clear()
        for r in rows[::-1]:  # newest last
            id, type_, src, dst, details, ts = r
            self.alert_box.append(
                f"[{ts}] {type_}: {src} -> {dst}\n{details}\n"
            )
        self.alert_box.moveCursor(QTextCursor.End)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = IDS_GUI()
    window.show()
    sys.exit(app.exec_())
