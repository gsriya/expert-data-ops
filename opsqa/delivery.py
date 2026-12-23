import math


def forecast(done_per_day, total, deadline_day):
    """Will we finish on time at the recent pace? Uses the last 3 days."""
    done = sum(done_per_day)
    recent = done_per_day[-3:]
    pace = sum(recent) / len(recent)
    left = total - done
    days_needed = math.ceil(left / pace) if pace else None
    today = len(done_per_day)
    finish = today + days_needed if days_needed is not None else None
    return {"done": done, "left": left, "pace_per_day": round(pace, 1), "finish_day": finish,
            "on_track": finish is not None and finish <= deadline_day,
            "pace_needed": round(left / max(deadline_day - today, 1), 1)}
