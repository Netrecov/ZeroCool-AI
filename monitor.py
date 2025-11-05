import psutil
import socket
import json
import os
import time
import statistics
from datetime import datetime
from utils import log_diary
from memory import MemoryManager
from curiosity import CuriosityEngine
mem = MemoryManager()
cur = CuriosityEngine(mem)

class SystemMonitor:
    def __init__(self, baseline_file="data/baseline.json", interval=10):
        self.baseline_file = baseline_file
        self.interval = interval  # seconds between checks
        self.baseline = self.load_baseline()
        self.learn_rate = 0.1  # how quickly ZeroCool adjusts expectations

    def load_baseline(self):
        if os.path.exists(self.baseline_file):
            with open(self.baseline_file, "r") as f:
                return json.load(f)
        # default baseline
        return {
            "cpu": [],
            "memory": [],
            "process_count": [],
            "open_ports": []
        }

    def save_baseline(self):
        with open(self.baseline_file, "w") as f:
            json.dump(self.baseline, f, indent=4)

    def get_open_ports(self):
        ports = set()
        for conn in psutil.net_connections(kind='inet'):
            if conn.status == 'LISTEN' and conn.laddr:
                ports.add(conn.laddr.port)
        return sorted(list(ports))

    def observe(self):
        """Capture current system snapshot."""
        snapshot = {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "cpu": psutil.cpu_percent(interval=1),
            "memory": psutil.virtual_memory().percent,
            "process_count": len(psutil.pids()),
            "open_ports": self.get_open_ports()
        }
        return snapshot

    def update_baseline(self, snapshot):
        """Gradually adapt to new system behavior."""
        for key in ["cpu", "memory", "process_count"]:
            if key not in self.baseline or not self.baseline[key]:
                self.baseline[key] = [snapshot[key]]
            else:
                # Smoothly adjust baseline (running average)
                avg = statistics.mean(self.baseline[key])
                new_avg = avg + self.learn_rate * (snapshot[key] - avg)
                self.baseline[key].append(round(new_avg, 2))
                # Keep last 50 samples for rolling history
                self.baseline[key] = self.baseline[key][-50:]

        # Track open ports (unique set)
        self.baseline["open_ports"] = list(
            set(self.baseline.get("open_ports", []) + snapshot["open_ports"])
        )

    def detect_anomalies(self, snapshot):
        """Check for behavior outside normal range."""
        issues = []

        def check_metric(metric, tolerance):
            if self.baseline[metric]:
                avg = statistics.mean(self.baseline[metric])
                if snapshot[metric] > avg * (1 + tolerance):
                    issues.append(f"{metric} usage high ({snapshot[metric]} > baseline {avg:.1f})")
                elif snapshot[metric] < avg * (1 - tolerance):
                    issues.append(f"{metric} unusually low ({snapshot[metric]} < baseline {avg:.1f})")

        check_metric("cpu", 0.4)
        check_metric("memory", 0.4)
        check_metric("process_count", 0.5)

        baseline_ports = set(self.baseline.get("open_ports", []))
        current_ports = set(snapshot["open_ports"])
        new_ports = current_ports - baseline_ports
        if new_ports:
            issues.append(f"New open ports detected: {sorted(list(new_ports))}")

        return issues

    def monitor_loop(self):
        print("[ZeroCool Monitor] Entering monitor mode. Press Ctrl+C to stop.\n")
        log_diary("ZeroCool entered monitor mode.")

        try:
            while True:
                snapshot = self.observe()
                anomalies = self.detect_anomalies(snapshot)

                if anomalies:
                    for issue in anomalies:
                        message = f"[ZeroCool] {issue} at {snapshot['time']}"
                        print(message)
                        log_diary(message)
                        ev = mem.record_event(event_type="New Port", metric="ports", value=8443, severity="medium")
                        cur.update_curiosity_for_latest()
                        # optionally generate a short report string:
                        report = cur.generate_curiosity_report()
                        print(report)
                else:
                    print(f"[ZeroCool] All systems normal at {snapshot['time']}.")

                self.update_baseline(snapshot)
                self.save_baseline()
                time.sleep(self.interval)

        except KeyboardInterrupt:
            print("\n[ZeroCool] Monitor mode stopped by user.")
            log_diary("Monitor mode manually stopped.")
