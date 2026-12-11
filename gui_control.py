#!/usr/bin/env python3
"""
gui_control.py — IDS dashboard + simple control panel to start/stop capture,
run demo, and run an arbitrary scanner command. For demo/tournament use.
"""
import sys
import os
import sqlite3
import shlex
import subprocess
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QLineEdit, QTextEdit, QMessageBox
)
from PyQt5.QtCore import QTimer, Qt
from PyQt5.QtGui import QFont

PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(PROJECT_ROOT, "src", "alerts.db")
CAPTURE_SCRIPT = os.path.join(PROJECT_ROOT, "src", "capture.py")
DEMO_SCRIPT = os.path.join(PROJECT_ROOT, "tools", "run_demo.sh")

class ProcessRunner:
    def __init__(self):
        self.proc = None

    def start(self, cmd, shell=False):
        if self.proc:
            raise RuntimeError("Process already running")
        self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, shell=shell, text=True)
        return self.proc

    def is_running(self):
        return self.proc is not None and (self.proc.poll() is None)

    def terminate(self):
        if self.proc and self.is_running():
            try:
                self.proc.terminate()
            except Exception:
                pass
        self.proc = None

    def read_now(self):
        if not self.proc:
            return ""
        out = ""
        try:
            while True:
                line = self.proc.stdout.readline()
                if not line:
                    break
                out += line
        except Exception:
            pass
        return out

class IDSControlUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("IDS Alerts Dashboard + Control")
        self.resize(1000, 600)

        self.capture_runner = ProcessRunner()
        self.demo_runner = ProcessRunner()
        self.scan_runner = ProcessRunner()

        main = QVBoxLayout()
        self.setLayout(main)

        title = QLabel("🛡️ IDS Dashboard & Control")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        main.addWidget(title)

        controls = QHBoxLayout()

        self.iface_input = QLineEdit("eth0")
        self.iface_input.setFixedWidth(110)
        controls.addWidget(QLabel("Interface:"))
        controls.addWidget(self.iface_input)

        self.btn_start_capture = QPushButton("Start Capture")
        self.btn_start_capture.clicked.connect(self.do_start_capture)
        controls.addWidget(self.btn_start_capture)

        self.btn_stop_capture = QPushButton("Stop Capture")
        self.btn_stop_capture.clicked.connect(self.do_stop_capture)
        controls.addWidget(self.btn_stop_capture)

        self.btn_demo = QPushButton("Run Demo (safe)")
        self.btn_demo.clicked.connect(self.do_run_demo)
        controls.addWidget(self.btn_demo)

        self.scan_cmd_input = QLineEdit("python3 ~/my_scanner/scanner.py -t 172.26.150.146 -p 1-200")
        self.scan_cmd_input.setPlaceholderText("Paste scanner CLI here")
        controls.addWidget(self.scan_cmd_input)

        self.btn_run_scan = QPushButton("Run Scanner")
        self.btn_run_scan.clicked.connect(self.do_run_scanner)
        controls.addWidget(self.btn_run_scan)

        main.addLayout(controls)

        status_layout = QHBoxLayout()
        self.status_label = QLabel("Status: idle")
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()
        main.addLayout(status_layout)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", "Type", "Source", "Destination", "Details", "Timestamp"])
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        main.addWidget(self.table, stretch=2)

        main.addWidget(QLabel("Process Output"))
        self.console = QTextEdit()
        self.console.setReadOnly(True)
        self.console.setMaximumHeight(200)
        main.addWidget(self.console)

        self.timer = QTimer()
        self.timer.timeout.connect(self._tick)
        self.timer.start(1000)

        self.setStyleSheet("""
            QWidget { background-color: #f7f9fb; font-family: Segoe UI, Arial; font-size: 11pt; }
            QHeaderView::section { background-color: #e6edf3; padding: 6px; border: 1px solid #cfcfcf; }
            QPushButton { background-color: #3b8ad8; color: #fff; padding: 6px 10px; border-radius: 6px; }
            QPushButton:hover { background-color: #2f73c0; }
            QTextEdit { background-color: #ffffff; border: 1px solid #dcdcdc; }
        """)

        self.load_alerts()

    def _tick(self):
        self.load_alerts()
        self._read_process_output()

    def _read_process_output(self):
        text = ""
        if self.capture_runner.proc:
            text += self.capture_runner.read_now()
        if self.demo_runner.proc:
            text += self.demo_runner.read_now()
        if self.scan_runner.proc:
            text += self.scan_runner.read_now()

        if text:
            self.console.moveCursor(self.console.textCursor().End)
            self.console.insertPlainText(text)
            self.console.moveCursor(self.console.textCursor().End)

        statuses = []
        if self.capture_runner.is_running():
            statuses.append("capture=running")
        else:
            statuses.append("capture=stopped")
        if self.demo_runner.is_running():
            statuses.append("demo=running")
        else:
            statuses.append("demo=stopped")
        if self.scan_runner.is_running():
            statuses.append("scanner=running")
        else:
            statuses.append("scanner=stopped")
        self.status_label.setText("Status: " + " | ".join(statuses))

    def load_alerts(self):
        if not os.path.exists(DB_PATH):
            return
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("SELECT id, type, src, dst, details, timestamp FROM alerts ORDER BY id DESC LIMIT 100;")
            rows = c.fetchall()
            conn.close()
        except Exception as e:
            rows = []
            print("DB load error:", e)

        self.table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                item = QTableWidgetItem(str(val))
                item.setFlags(item.flags() ^ Qt.ItemIsEditable)
                self.table.setItem(i, j, item)

    def do_start_capture(self):
        if self.capture_runner.is_running():
            QMessageBox.information(self, "Info", "Capture already running.")
            return
        iface = self.iface_input.text().strip() or "eth0"
        cmd = [sys.executable, CAPTURE_SCRIPT, iface]
        try:
            self.capture_runner.start(cmd)
            self.console.append(f"> Started capture: {' '.join(shlex.quote(x) for x in cmd)}\n")
        except Exception as e:
            QMessageBox.critical(self, "Failed", f"Failed to start capture: {e}")

    def do_stop_capture(self):
        if not self.capture_runner.is_running():
            try:
                subprocess.run(["pkill", "-f", CAPTURE_SCRIPT], check=False)
                self.console.append("> pkill issued for capture script\n")
            except Exception:
                pass
            QMessageBox.information(self, "Info", "Capture not running (pkill attempted).")
            return
        self.capture_runner.terminate()
        self.console.append("> Stopped capture\n")

    def do_run_demo(self):
        if self.demo_runner.is_running():
            QMessageBox.information(self, "Info", "Demo already running.")
            return
        if not os.path.exists(DEMO_SCRIPT):
            QMessageBox.warning(self, "Missing", f"Demo script not found: {DEMO_SCRIPT}")
            return
        try:
            subprocess.run(["chmod", "+x", DEMO_SCRIPT], check=False)
            self.demo_runner.start([DEMO_SCRIPT], shell=True)
            self.console.append(f"> Running demo: {DEMO_SCRIPT}\n")
        except Exception as e:
            QMessageBox.critical(self, "Failed", f"Cannot start demo: {e}")

    def do_run_scanner(self):
        if self.scan_runner.is_running():
            QMessageBox.information(self, "Info", "Scanner already running.")
            return
        cmdline = self.scan_cmd_input.text().strip()
        if not cmdline:
            QMessageBox.warning(self, "Input", "Please paste the scanner command to run.")
            return
        try:
            self.scan_runner.start(cmdline, shell=True)
            self.console.append(f"> Running scanner: {cmdline}\n")
        except Exception as e:
            QMessageBox.critical(self, "Failed", f"Cannot start scanner: {e}")

def require_sudo_warning():
    if os.geteuid() != 0:
        return ("Warning: You are not running this GUI as root. "
                "Starting capture may fail unless capture.py can run without root (rare). "
                "For full functionality run:\n\n  sudo ./gui_control.py")
    return None

def main():
    app = QApplication(sys.argv)
    w = IDSControlUI()
    if (msg := require_sudo_warning()):
        QMessageBox.warning(w, "Permission notice", msg)
        w.console.append(msg + "\n")
    w.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
