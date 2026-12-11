import time
from database import AlertDB

class Detector:
    def __init__(self):
        self.db = AlertDB()
        self.port_scans = {}  # { (src, dst): [(port, ts), ...] }
        self.scan_window = 5      # seconds
        self.scan_threshold = 5   # unique ports in window

    def process_packet(self, pkt):
        src = pkt["src"]
        dst = pkt["dst"]
        dport = pkt["dport"]
        ts = pkt["ts"]

        key = (src, dst)
        self.port_scans.setdefault(key, [])
        self.port_scans[key].append((dport, ts))

        # keep only recent attempts
        self.port_scans[key] = [
            (p, t) for (p, t) in self.port_scans[key] if ts - t < self.scan_window
        ]

        unique_ports = {p for (p, _) in self.port_scans[key]}
        if len(unique_ports) >= self.scan_threshold:
            details = f"Possible port scan: {src} -> {dst}, ports={sorted(unique_ports)}"
            print("[ALERT]", details)
            self.db.insert_alert("Port Scan", src, dst, details)
            # reset so we don’t spam
            self.port_scans[key] = []
