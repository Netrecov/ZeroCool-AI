import time
from datetime import datetime, timedelta
from utils import log_diary

# We use the MemoryManager from memory.py
# to avoid circular imports, import at runtime where needed or pass memory instance in.

class CuriosityEngine:
    def __init__(self, memory_manager, threshold=0.7, decay_per_hour=0.01):
        """
        memory_manager: instance of MemoryManager
        threshold: report threshold (0.0-1.0)
        decay_per_hour: how much curiosity decays each hour for repeated items
        """
        self.mem = memory_manager
        self.threshold = float(threshold)
        self.decay_per_hour = float(decay_per_hour)

    def _novelty_score(self, event_type):
        stats = self.mem.get_event_stats(event_type)
        count = stats.get("count", 0)
        if count <= 1:
            return 0.45
        elif count <= 3:
            return 0.25
        elif count <= 10:
            return 0.10
        return 0.0

    def _uncertainty_score(self, event):
        # confidence is 0.0-1.0 where low confidence increases curiosity
        conf = event.get("confidence", 0.5)
        # if confidence < 0.6 => higher uncertainty
        if conf >= 0.9:
            return 0.0
        return max(0.0, 0.3 * (1.0 - conf))

    def _rarity_score(self, event_type):
        stats = self.mem.get_event_stats(event_type)
        last_seen = stats.get("last_seen")
        if not last_seen:
            return 0.2
        try:
            t = datetime.fromisoformat(last_seen.replace("Z", ""))
        except Exception:
            return 0.1
        hours_ago = (datetime.utcnow() - t).total_seconds() / 3600.0
        if hours_ago > 72:
            return 0.2
        if hours_ago > 24:
            return 0.1
        return 0.0

    def _familiarity_penalty(self, event_type):
        stats = self.mem.get_event_stats(event_type)
        count = stats.get("count", 0)
        if count > 20:
            return 0.3
        if count > 10:
            return 0.15
        return 0.0

    def score_event(self, event):
        """
        Compute curiosity score for single event (not persisted here).
        event: dict returned from MemoryManager.record_event()
        """
        etype = event.get("type")
        novelty = self._novelty_score(etype)
        uncertainty = self._uncertainty_score(event)
        rarity = self._rarity_score(etype)
        familiarity = self._familiarity_penalty(etype)
        base = 0.2

        score = base + novelty + uncertainty + rarity - familiarity
        score = max(0.0, min(1.0, score))
        return score

    def update_curiosity_for_latest(self):
        """
        Walk recent events (by default the last 50) and compute/update curiosity scores.
        Returns list of (index, event, score) for those above threshold.
        """
        events = self.mem.get_all_events(limit=200)  # examine up to last 200 events
        alerted = []
        # iterate with index to allow updating back into memory
        for idx, ev in enumerate(events[::-1]):  # newest-first
            # compute actual index in stored events
            real_idx = len(self.mem.memory["events"]) - 1 - idx
            score = self.score_event(ev)
            # apply decay based on last seen time
            stats = self.mem.get_event_stats(ev["type"])
            last_seen = stats.get("last_seen")
            if last_seen:
                try:
                    t = datetime.fromisoformat(last_seen.replace("Z", ""))
                    hours = (datetime.utcnow() - t).total_seconds() / 3600.0
                    score = max(0.0, score - hours * self.decay_per_hour)
                except Exception:
                    pass

            # persist score into event
            self.mem.update_event_curiosity(real_idx, score)

            if score >= self.threshold:
                alerted.append((real_idx, ev, score))

        if alerted:
            for idx, ev, sc in alerted:
                msg = f"[ZeroCool] Curious about '{ev['type']}' (score={sc:.2f}) last seen {ev.get('timestamp')}"
                log_diary(msg)
        return alerted

    def get_top_curiosities(self, n=5):
        """Return top-n event types sorted by highest per-event curiosity score (most recent)."""
        events = self.mem.get_all_events(limit=1000)
        # compute type -> max score
        type_scores = {}
        for ev in events:
            t = ev.get("type")
            sc = ev.get("curiosity_score", 0.0)
            best = type_scores.get(t, 0.0)
            if sc > best:
                type_scores[t] = sc
        sorted_types = sorted(type_scores.items(), key=lambda kv: kv[1], reverse=True)
        return sorted_types[:n]

    def decay_all(self):
        """Global decay pass for curiosity scores (call periodically)."""
        changed = False
        now = datetime.utcnow()
        for i, ev in enumerate(self.mem.memory.get("events", [])):
            old = ev.get("curiosity_score", 0.0)
            # simple decay
            new = max(0.0, old - self.decay_per_hour)
            if new != old:
                self.mem.memory["events"][i]["curiosity_score"] = new
                changed = True
        if changed:
            self.mem._atomic_save()
            log_diary("[Curiosity] Global decay applied to curiosity scores.")

    def generate_curiosity_report(self, top_n=5):
        tops = self.get_top_curiosities(top_n)
        if not tops:
            return "[ZeroCool] I have no current curiosities."
        lines = ["[ZeroCool] Current curiosities:"]
        for t, s in tops:
            lines.append(f"- {t}: score {s:.2f}")
        report = "\n".join(lines)
        log_diary(report)
        return report
