"""Study planner (Layer 1, deterministic): fits the student's open tasks into the hours they say they have, most urgent first,
in sessions of their chosen length, never after a task's deadline. Official deadlines are never changed."""
from datetime import timedelta

from . import engine as E

DAYS = [('mon', 'Monday'), ('tue', 'Tuesday'), ('wed', 'Wednesday'), ('thu', 'Thursday'), ('fri', 'Friday'), ('sat', 'Saturday'), ('sun', 'Sunday')]


def build(tasks, availability, session=45, t=None, start_hour=18):
    """availability: {'mon': minutes, ...}. Returns ([{day, date, start, end, title, url, task}], unplanned)."""
    from ..models import now
    from ..web import tz
    t = t or now()
    today = t.astimezone(tz()).date()
    left = {x['id']: x['est'] for x in tasks}
    slots = []
    for i in range(7):
        d = today + timedelta(days=i)
        key = DAYS[d.weekday()][0]
        cap = int(availability.get(key) or 0)
        clock = start_hour * 60
        while cap >= 15:
            # 2.6.1: overdue work that still accepts late submissions is planned first, from today
            pick = next((x for x in tasks if left[x['id']] > 0 and (x['due'] is None or x['due'].astimezone(tz()).date() >= d
                                                                     or (x.get('late_ok') and x['due'] < t))), None)
            if not pick:
                break
            mins = min(session, cap, left[pick['id']])
            slots.append({'day': DAYS[d.weekday()][1], 'date': d.isoformat(), 'start': f'{clock // 60:02d}:{clock % 60:02d}',
                          'end': f'{(clock + mins) // 60:02d}:{(clock + mins) % 60:02d}', 'title': pick['title'], 'url': pick['url'],
                          'task': pick['id'], 'minutes': mins})
            left[pick['id']] -= mins
            cap -= mins
            clock += mins + 10
    unplanned = [x for x in tasks if left[x['id']] > 0]
    return slots, unplanned
