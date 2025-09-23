#!/usr/bin/env python3
# tools/show_alerts.py — pretty-print latest IDS alerts
import sys, os
sys.path.insert(0, os.path.join(os.getcwd(), "src"))
try:
    from database import AlertDB
except Exception as e:
    print("Error: cannot import AlertDB from src/database.py:", e)
    sys.exit(1)

def main():
    db = AlertDB()
    rows = db.fetch_alerts(50)
    if not rows:
        print("No alerts stored.")
        return
    print(f"{'id':>3}  {'type':20}  {'src':20}  {'dst':20}  {'details'}")
    print("-"*100)
    for r in rows:
        id_, typ, src, dst, details, ts = r
        print(f"{id_:>3}  {typ:20}  {src:20}  {dst:20}  {details}  ({ts})")

if __name__ == '__main__':
    main()
