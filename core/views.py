from datetime import date, timedelta
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST
from .forms import FORMS, Register
from .models import StudyActivity
from .services import performance, streaks

PAGES = {"subject": "subjects", "session": "planner", "mark": "marks"}
HOUR = 52  # pixel height of one hour in the calendar

def register(request):
    form = Register(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect("dashboard")
    return render(request, "registration/register.html", {"form": form})

@login_required
def dashboard(request):
    today = timezone.localdate()
    sessions = request.user.studysession_set.select_related("subject")
    return render(request, "dashboard.html", {
        "today": sessions.filter(date=today), "pending": sessions.filter(completed=False)[:6],
        "rows": performance(request.user), "streak": streaks(request.user)})

@login_required
def calendar(request):
    try:
        day = date.fromisoformat(request.GET.get("date", ""))
    except ValueError:
        day = timezone.localdate()
    view = "day" if request.GET.get("view") == "day" else "week"
    start = day if view == "day" else day - timedelta(days=day.weekday())
    dates = [start + timedelta(days=i) for i in range(1 if view == "day" else 7)]
    items = list(request.user.studysession_set.select_related("subject").filter(date__in=dates))
    mins = lambda s: s.start_time.hour * 60 + s.start_time.minute
    first = min([9] + [s.start_time.hour for s in items])
    last = min(24, max([18] + [(mins(s) + s.duration + 59) // 60 for s in items]))
    for s in items:
        s.top = (mins(s) - first * 60) * HOUR // 60
        s.height = max(28, min(s.duration, last * 60 - mins(s)) * HOUR // 60)
        s.colour = s.subject_id % 4
    step = timedelta(days=len(dates))
    return render(request, "calendar.html", {
        "columns": [(d, [s for s in items if s.date == d]) for d in dates],
        "hours": [f"{h:02d}:00" for h in range(first, last)], "height": (last - first) * HOUR,
        "view": view, "day": day, "prev": day - step, "next": day + step, "today": timezone.localdate()})

@login_required
def manage(request, kind, pk=None):
    """List, add and edit subjects, sessions and marks."""
    Form = FORMS[kind]
    owned = Form.Meta.model.objects.filter(user=request.user)
    item = get_object_or_404(owned, pk=pk) if pk else Form.Meta.model(user=request.user)
    form = Form(request.POST or None, instance=item, user=request.user)
    if form.is_valid():
        form.save()
        messages.success(request, "Saved.")
        return redirect(PAGES[kind])
    return render(request, "manage.html", {
        "kind": kind, "form": form, "items": owned, "editing": pk, "today": timezone.localdate()})

@login_required
@require_POST
def delete(request, kind, pk):
    get_object_or_404(FORMS[kind].Meta.model, pk=pk, user=request.user).delete()
    messages.success(request, "Deleted.")
    return redirect(PAGES[kind])

@login_required
@require_POST
def complete(request, pk):
    session = get_object_or_404(request.user.studysession_set, pk=pk)
    today = timezone.localdate()
    if session.date > today:
        messages.error(request, "You can complete a session on or after its date.")
    elif not session.completed:
        session.completed = True
        session.save()
        StudyActivity.objects.get_or_create(user=request.user, date=today)
        messages.success(request, "Session completed.")
    return redirect("planner")

@login_required
def analytics(request):
    rows = performance(request.user)
    return render(request, "analytics.html", {"rows": rows, "streak": streaks(request.user),
        "chart": {"labels": [r["name"] for r in rows], "values": [r["avg"] for r in rows]}})
