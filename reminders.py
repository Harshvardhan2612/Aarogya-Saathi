from datetime import datetime, timedelta
from ics import Calendar, Event
from prescription_ai import to_int

DOSE_TIMES = ["08:00", "13:00", "21:00"]

def _dose_times(timing):
    parts = [p.strip() for p in str(timing).split("-")]
    if len(parts) != 3:
        return ["09:00"]
    times = [t for flag, t in zip(parts, DOSE_TIMES) if flag == "1"]
    return times or ["09:00"]

def followup_ics(doctor, days):
    cal = Calendar()
    ev = Event(name=f"Follow-up: {doctor or 'Doctor'}")
    ev.begin = (datetime.now() + timedelta(days=days)).replace(hour=10, minute=0, second=0, microsecond=0)
    ev.duration = timedelta(minutes=30)
    cal.events.add(ev)
    return str(cal)

def course_ics(meds_df):
    cal = Calendar()
    start = datetime.now().replace(second=0, microsecond=0)
    for _, row in meds_df.iterrows():
        name = str(row.get("name", "")).strip()
        if not name or name.lower() == "nan":
            continue
        days = to_int(row.get("duration_days"), 0)
        for day in range(days):
            for t in _dose_times(row.get("timing")):
                h, m = map(int, t.split(":"))
                ev = Event(name=f"Take {name} ({row.get('dosage', '')})")
                ev.begin = (start + timedelta(days=day)).replace(hour=h, minute=m)
                ev.duration = timedelta(minutes=5)
                cal.events.add(ev)
    return str(cal)