from datetime import timedelta
from django.utils import timezone

def performance(user):
    """Average percentage per subject with a rule-based priority, weakest first."""
    rows = []
    for s in user.subject_set.prefetch_related("mark_set"):
        scores = [m.percentage for m in s.mark_set.all()]
        if not scores:
            continue
        avg = round(sum(scores) / len(scores), 1)
        if avg < 50:
            level, tip = "High", "Revise the basics and schedule sessions this week."
        elif avg < 65:
            level, tip = "Medium", "Revise weak topics and solve practice questions."
        elif avg < 80:
            level, tip = "Low", "Keep practising to push past 80%."
        else:
            level, tip = "On track", "Maintain with a short weekly review."
        rows.append({"name": s.name, "avg": avg, "level": level, "tip": tip, "css": level.split()[0].lower()})
    return sorted(rows, key=lambda r: r["avg"])

def streaks(user):
    days = sorted(set(user.studyactivity_set.values_list("date", flat=True)))
    longest = run = 0
    previous = None
    for d in days:
        run = run + 1 if previous and d - previous == timedelta(days=1) else 1
        longest = max(longest, run)
        previous = d
    alive = previous and (timezone.localdate() - previous).days <= 1
    return {"current": run if alive else 0, "longest": longest, "total": len(days)}
