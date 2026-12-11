# Intrusion Detection System (IDS)

A Python-based network intrusion detection prototype
designed to monitor network traffic, identify potential
port-scanning activity, and display security alerts
through a graphical interface.

## Features

- Live network packet capture using Scapy.
- IPv4 and TCP packet inspection.
- Rule-based port scan detection.
- Time-window-based traffic analysis.
- Persistent alert storage using SQLite.
- PyQt5 graphical user interface.
- Network interface selection.
- Start and stop capture controls.
- Automatic alert refresh.
- Security event timestamps in IST.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Scapy 2.6.1 | Network packet capture |
| PyQt5 5.15.11 | Graphical interface |
| SQLite | Persistent alert storage |
| pytz | Timezone management |
| Linux | Development environment |
| Git | Version control |

## System Architecture

Network Traffic
    -> Packet Capture
    -> Detection Engine
    -> SQLite Database
    -> Graphical Dashboard

## Detection Methodology

The detection engine groups observed TCP packets
by their source and destination IP addresses.

It maintains a five-second observation window
for each source-destination pair.

When five or more distinct destination ports
are observed within that window, the system
generates a potential port scan alert.

The alert is stored in the SQLite database
and displayed through the graphical interface.

## Project Structure

    Intrusion-Detection-System/
    ├── src/
    │   ├── __init__.py
    │   ├── capture.py
    │   ├── database.py
    │   └── detection.py
    ├── tools/
    │   ├── run_demo.sh
    │   └── show_alerts.py
    ├── gui.py
    ├── gui_control.py
    ├── requirements.txt
    ├── .gitignore
    └── README.md

## Installation

Requires Python 3, a Linux environment,
and a graphical desktop environment for the GUI.

Create a virtual environment:

    python3 -m venv ids-env
    source ids-env/bin/activate

Install dependencies:

    pip install -r requirements.txt

## Usage

Launch the primary graphical interface:

    python gui.py

Select an available network interface and
start packet capture.

Packet capture requires appropriate operating
system permissions.

Alternatively, capture packets on the local
loopback interface:

    sudo ids-env/bin/python src/capture.py lo

View stored alerts:

    python tools/show_alerts.py

## Technical Concepts

- Network traffic analysis
- TCP/IP networking
- Intrusion detection systems
- Rule-based security monitoring
- Time-window-based detection
- Database integration
- Graphical application development
- Subprocess management
- Modular software architecture

## Current Limitations

- Detection is limited to potential TCP port scans.
- IPv6 and UDP detection are not implemented.
- Legitimate traffic may trigger false positives.
- Brute-force and machine learning detection
  are not implemented in the current engine.
- The secondary control dashboard contains
  experimental shell-command execution features
  and environment-specific defaults.
- The historical demo script is not fully
  compatible with the current detection engine.
- Subprocess output handling may cause GUI blocking.
- The project is an educational prototype,
  not a production-grade security solution.

## Future Improvements

- Additional intrusion detection rules.
- IPv6 and UDP traffic support.
- Configurable detection thresholds.
- Improved subprocess management.
- Automated testing.
- Alert filtering and reporting.
- Reduced false-positive rates.

## Ethical Use

This project is intended for educational purposes
and authorised network security monitoring.

Only capture or analyse traffic on networks
where you have explicit permission.

## Development

Initial repository creation: September 2025.

Developed as an academic cybersecurity project
with AI-assisted development support.

## Author

Suryansh Singh Parihar

BCA Graduate | Cybersecurity and Computer Science
