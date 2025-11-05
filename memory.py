import os
import json
from datetime import datetime, timedelta
from statistics import mean
from utils import log_diary  # assumes you already have this

DEFAULT_PATH = os.path.join("data", "memory.json")


class MemoryManager:
    def __init__(self, path=DEFAULT_PATH):
        self.path = path
        self._ensure_data_dir()
        self.memory = self._load_memory()

    def _ensure_data_dir(self):
        d = os.path.dirname(self.path)
        if d and not os.path.exists(d):
            os.makedirs(d, exist_ok=True)

    def _load_memory(self):
        if os.path.exists(self.path):
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                log_diary("[MemoryManager] Failed to load memory file; starting fresh.")
        # default structure
        return {"events": [], "stats": {}}

    def _atomic_save(self):
        temp = f"{self.path}.tmp"
        with open(temp, "w", encoding="utf-8") as f:
            json.dump(self.memory, f, indent=2, default=str)
        os.replace(temp, self.path)

    def record_event(self, event_type, metric=None, value=None, baseline=None,
                     severity="low", confidence=None, extra=None):
        """
        Create and store a structured event.
        - event_type: string label, e.g. "CPU spike", "new port"
        - metric: short metric key, e.g. "cpu", "ports"
        - value: numeric or other descriptive value
        - baseline: baseline value (if applicable)
        - severity: 'low'|'medium'|'high'
        - confidence: optional float 0.0-1.0 (if None, memory sets default)
        - extra: optional dict with other context
        """
        ts = datetime.utcnow().isoformat() + "Z"
        if extra is None:
            extra = {}

        # default confidence heuristic
        if confidence is None:
            confidence = 0.5  # neutral until we compute otherwise

        event = {
            "timestamp": ts,
            "type": event_type,
            "metric": metric,
            "value": value,
            "baseline": baseline,
            "severity": severity,
            "confidence": float(confidence),
            "curiosity_score": 0.0,
            "extra": extra
        }

        # append event
        self.memory.setdefault("events", []).append(event)

        # update stats
        stats = self.memory.setdefault("stats", {})
        st = stats.setdefault(event_type, {"count": 0, "last_seen": None, "avg_value": None})
        st["count"] = st.get("count", 0) + 1
        st["last_seen"] = ts

        # update avg_value if numeric
        if isinstance(value, (int, float)):
            prev_avg = st.get("avg_value")
            if prev_avg is None:
                st["avg_value"] = value
            else:
                # incremental mean with cap window not needed here
                st["avg_value"] = (prev_avg * (st["count"] - 1) + value) / st["count"]

        self._atomic_save()
        log_diary(f"[Memory] Recorded event '{event_type}' (severity={severity}).")

        return event  # returns the stored event dict

    def get_event_stats(self, event_type):
        stats = self.memory.get("stats", {}).get(event_type)
        if not stats:
            return {"count": 0, "last_seen": None, "avg_value": None}
        return stats

    def get_all_events(self, limit=None):
        events = self.memory.get("events", [])
        if limit is not None:
            return events[-limit:]
        return list(events)

    def get_recent_events(self, hours=24):
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        out = []
        for e in reversed(self.memory.get("events", [])):
            try:
                t = datetime.fromisoformat(e["timestamp"].replace("Z", ""))
            except Exception:
                continue
            if t >= cutoff:
                out.append(e)
            else:
                break
        return list(reversed(out))

    def summarize_memory(self):
        stats = self.memory.get("stats", {})
        total_events = len(self.memory.get("events", []))
        summary = {
            "total_events": total_events,
            "types_tracked": len(stats),
            "top_types": sorted(stats.items(), key=lambda kv: kv[1].get("count", 0), reverse=True)[:10]
        }
        # make top_types readable
        summary["top_types"] = [{"type": t, "count": s["count"], "last_seen": s["last_seen"]} for t, s in summary["top_types"]]
        return summary

    def prune_memory(self, days=30):
        """Remove events older than `days` to keep file small."""
        cutoff = datetime.utcnow() - timedelta(days=days)
        new_events = []
        for e in self.memory.get("events", []):
            try:
                t = datetime.fromisoformat(e["timestamp"].replace("Z", ""))
            except Exception:
                continue
            if t >= cutoff:
                new_events.append(e)
        before = len(self.memory.get("events", []))
        self.memory["events"] = new_events
        # rebuild stats (simple)
        stats = {}
        for e in new_events:
            et = e["type"]
            st = stats.setdefault(et, {"count": 0, "last_seen": None, "avg_value": None})
            st["count"] += 1
            st["last_seen"] = e["timestamp"]
            if isinstance(e.get("value"), (int, float)):
                prev = st.get("avg_value")
                if prev is None:
                    st["avg_value"] = e["value"]
                else:
                    st["avg_value"] = (prev * (st["count"] - 1) + e["value"]) / st["count"]
        self.memory["stats"] = stats
        self._atomic_save()
        log_diary(f"[Memory] Pruned memory ({before} -> {len(new_events)}) keeping last {days} days.")

    def update_event_curiosity(self, event_index, new_score):
        """Update curiosity_score for a specific stored event (by index)."""
        try:
            self.memory["events"][event_index]["curiosity_score"] = float(max(0.0, min(1.0, new_score)))
            self._atomic_save()
        except Exception as e:
            log_diary(f"[Memory] Failed to update curiosity score: {e}")

    def set_event_confidence(self, event_index, confidence):
        try:
            self.memory["events"][event_index]["confidence"] = float(max(0.0, min(1.0, confidence)))
            self._atomic_save()
        except Exception as e:
            log_diary(f"[Memory] Failed to update confidence: {e}")
