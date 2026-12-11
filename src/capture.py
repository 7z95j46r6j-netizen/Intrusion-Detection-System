#!/usr/bin/env python3
import os, sys, time, socket
from scapy.all import sniff, IP, TCP
from detection import Detector

detector = Detector()

def process(pkt):
    if pkt.haslayer(IP) and pkt.haslayer(TCP):
        ip = pkt[IP]
        tcp = pkt[TCP]
        data = {
            "src": ip.src,
            "dst": ip.dst,
            "dport": tcp.dport,
            "ts": time.time(),
        }
        print(f"{ip.src} -> {ip.dst} dport={tcp.dport}")
        detector.process_packet(data)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: capture.py <iface>")
        sys.exit(1)

    iface = sys.argv[1]
    print(f"[*] Starting IDS capture on {iface} (ctrl-c to stop)")
    sniff(iface=iface, prn=process, store=0)
