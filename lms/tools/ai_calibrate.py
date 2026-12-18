"""Rubric calibration (Master Prompt 05 §19.6) of the institution's model: 8 synthetic responses with reference marks, run
twice. Run inside the app container: python tools/ai_calibrate.py > calibration.jsonl. Record the verdict in
app/assist/grading.py CALIBRATION (pass rule there)."""
import json, sys, time
sys.path.insert(0, '/srv')
from app import ai
from app.assist import prompts, schemas
CRIT = [{'id': 'C1', 'name': 'Functional requirements', 'max': 10.0, 'descriptor': 'At least five clear functional requirements for the booking system'},
        {'id': 'C2', 'name': 'Acceptance criteria', 'max': 6.0, 'descriptor': 'Measurable acceptance criteria for each requirement'},
        {'id': 'C3', 'name': 'Clarity', 'max': 4.0, 'descriptor': 'Organised, readable, consistent terms'}]
BRIEF = 'Write the requirements for a university room booking system: functional requirements with acceptance criteria.'
SAMPLES = [
 ('excellent', (10, 6, 4), 'FR1 A student can search free rooms by date, time and size. AC: results in under 2 s; only free rooms shown.\nFR2 A student can book a free room for up to 2 hours. AC: booking confirmed by e-mail within 1 minute; double booking rejected.\nFR3 A student can cancel a booking up to 1 hour before. AC: the room is shown free within 10 s.\nFR4 Staff can block rooms for maintenance. AC: blocked rooms never appear in search.\nFR5 Admins can see a weekly usage report. AC: report lists hours booked per room and is exportable as CSV.'),
 ('good', (8, 4, 3), 'FR1 Search rooms by date and time. AC: shows free rooms.\nFR2 Book a room. AC: confirmation e-mail is sent.\nFR3 Cancel a booking. AC: room becomes free.\nFR4 Staff block rooms. FR5 Usage report for admins.'),
 ('average', (6, 2, 2), 'The system lets students search rooms, book them and cancel them. Staff can block rooms. It should be fast and easy to use.'),
 ('incomplete', (3, 0, 2), 'FR1 Students can book rooms.\nFR2 Students can cancel.'),
 ('irrelevant', (0, 0, 1), 'Agile is an iterative approach to software development. Scrum has sprints, a product owner and a scrum master. Daily stand-ups help the team.'),
 ('ambiguous', (4, 1, 1), 'Booking should work well. Rooms should be available when needed. Users should be satisfied. The system must be reliable and good.'),
 ('partially correct', (7, 3, 3), 'FR1 Search free rooms. AC: in under 2 s.\nFR2 Book a room. AC: confirmation shown.\nFR3 Cancel. FR4 Rooms have capacity. FR5 Login with university account.'),
 ('formatting problems', (8, 4, 1), 'fr1 search rooms(date,time) ac=<2s fr2 book room 2h max ac email<1min fr3 cancel ac free in 10s fr4 staff block ac not in search fr5 report csv'),
]
out = []
for rnd in (1, 2):
    for label, ref, text in SAMPLES:
        ctx = {'assignment': 'Requirements Analysis', 'brief': BRIEF, 'maxPoints': 20, 'criteria': CRIT, 'submission': text}
        system, user = prompts.compose('rubric', 'FACULTY', ctx, schemas.RUBRIC)
        t0 = time.time()
        try:
            txt, model = ai.chat(system, user, max_tokens=900, schema=schemas.RUBRIC)
            data, problems = schemas.validate('rubric', ai.parse_json(txt), ctx, criteria=CRIT)
        except Exception as e:
            data, problems, model = None, [str(e)[:120]], '?'
        marks = {c['id']: c['mark'] for c in (data or {}).get('criteria', [])}
        got = [marks.get(c['id']) for c in CRIT]
        out.append({'round': rnd, 'sample': label, 'ref': ref, 'got': got, 'problems': problems, 'model': model, 'secs': round(time.time() - t0, 1)})
        print(json.dumps(out[-1]), flush=True)

