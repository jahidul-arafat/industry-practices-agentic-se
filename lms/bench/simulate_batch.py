#!/usr/bin/env python3
"""Simulated one-click AI Assessment of a whole graded quiz: N students x 2 written answers (plus 6 auto-marked questions),
run through the real batch code (app.batch) against the real model server, in a throwaway database.

Run in a one-off LMS container on the server, never against the live database:
  docker compose run --rm --no-deps -e DATABASE_URL=.../lms_sim -e REDIS_URL= -v /root/bench:/bench app \
      python /bench/simulate_batch.py --labels /bench/open-answers.json --students 60
The labelled answers (private assessments repo, bench/open-answers.json) supply the written answers; each student gets a variant.
Prints the batch time, units done, failures and the mean error against the hand labels of the base answers.
"""
import argparse
import json
import random
import subprocess


ap = argparse.ArgumentParser()
ap.add_argument('--labels', required=True)
ap.add_argument('--students', type=int, default=60)
ap.add_argument('--model-file', default='Qwen3-1.7B-Q4_K_M.gguf')
ap.add_argument('--alias', default='qwen3-1.7b')
ap.add_argument('--prompt', default='compact')
args = ap.parse_args()
subprocess.run(['alembic', 'upgrade', 'head'], check=True, capture_output=True)

from app import batch, courses, ctx, policy, settings  # noqa: E402
from app.db import SessionLocal  # noqa: E402
from app.models import Answer, Attempt, Quiz, Term, User  # noqa: E402

rng = random.Random(7)
labels = json.load(open(args.labels))
by_q = {}
for x in labels:
    by_q.setdefault((x['week'], x['qid']), []).append(x)
(open1, open2) = [by_q[k] for k in sorted(by_q)[:2]]
EXTRA = ['', ' I would also check this with the team.', ' This matters for the users.', ' In short, that is my answer.',
         ' We saw this in the lab.', ' It depends on the project, but mostly yes.']

db = SessionLocal()
t = Term(name='Simulation', position=1)
db.add(t)
db.flush()
c = courses.new_course(db, code='SIM-1', title='Simulation', term_id=t.id, status='active', settings={}, branding={})
settings.put(db, 'llm_model', {'file': args.model_file, 'alias': args.alias, 'prompt': args.prompt})
db.commit()
policy.clear()
questions = [{'id': 'o1', 'type': 'open', 'question': open1[0]['question'], 'rubric': open1[0]['rubric'], 'sample_answer': open1[0]['sample'],
              'points': open1[0]['max']},
             {'id': 'o2', 'type': 'open', 'question': open2[0]['question'], 'rubric': open2[0]['rubric'], 'sample_answer': open2[0]['sample'],
              'points': open2[0]['max']}]
for i in range(6):
    questions.append({'id': f'a{i}', 'type': 'single', 'question': f'Auto question {i}: which practice is right in case {i}?',
                      'options': ['Merge without review', 'Review and test first', 'Let the agent decide', 'Skip the tests'], 'answer': 1,
                      'explanation': 'Changes are reviewed and tested before they are merged.'})
content = {'format': 2, 'kind': 'graded', 'week': 1, 'title': 'Simulated quiz', 'questions': questions}
with ctx.using(c.id):
    q = Quiz(course_id=c.id, source='portal', key='week-01/graded-sim', week=1, kind='graded', set_no=0, title='Simulated quiz', content=content,
             content_hash='sim', source_path='(sim)', locked=False)
    db.add(q)
    teacher = User(username='sim-teacher@example.org', email='sim-teacher@example.org', full_name='Sim Teacher', role='faculty', roles=['faculty'],
                   password_hash='x', must_change_password=False)
    db.add(teacher)
    db.flush()
    courses.enrol(db, teacher, c.id, 'faculty')
    expected = []
    for s in range(args.students):
        u = User(username=f'sim{s:03d}@example.org', email=f'sim{s:03d}@example.org', full_name=f'Student {s:03d}', role='student',
                 roles=['student'], password_hash='x', must_change_password=False)
        db.add(u)
        db.flush()
        courses.enrol(db, u, c.id, 'student')
        a = Attempt(quiz_id=q.id, user_id=u.id, number=1, status='submitted', snapshot=content, seed=s, needs_grading=True, max_score=0)
        db.add(a)
        db.flush()
        pos = 0
        for qq, base in (('o1', open1[s % len(open1)]), ('o2', open2[(s * 3) % len(open2)])):
            text = base['answer'] + EXTRA[(s // len(open1)) % len(EXTRA)]
            expected.append((qq, s, base['expected']))
            db.add(Answer(attempt_id=a.id, question_id=qq, position=pos, response=text, status='manual', auto_points=0, max_points=base['max']))
            pos += 1
        for x in questions[2:]:
            pick = 1 if rng.random() < 0.7 else rng.choice([0, 2, 3])
            db.add(Answer(attempt_id=a.id, question_id=x['id'], position=pos, response=pick, status='correct' if pick == 1 else 'wrong',
                          auto_points=1 if pick == 1 else 0, max_points=1))
            pos += 1
    db.commit()
    job = batch.start(db, f'quiz:{q.id}', teacher)          # no Redis: runs inline, exactly the worker's code
    db.expire_all()
    from app.models import AIJob
    job = db.query(AIJob).filter_by(kind='batch').one()
    st = (job.result or {}).get('progress', {})
    marked = {(an.question_id, an.attempt.user.username): an.ai_points for an in db.query(Answer).filter(Answer.question_id.in_(['o1', 'o2']))}
    errs = [abs((marked.get((qq, f'sim{s:03d}@example.org')) or 0) - e) for qq, s, e in expected]
    print(json.dumps({'students': args.students, 'written_answers': len(expected), 'units': st.get('total'), 'done': st.get('done'),
                      'failed': len(st.get('failed') or []), 'seconds': st.get('elapsed'), 'minutes': round((st.get('elapsed') or 0) / 60, 1),
                      'state': st.get('state'), 'model': st.get('model'),
                      'mae_vs_labels': round(sum(errs) / len(errs), 2), 'within1_pct': round(100 * sum(e <= 1 for e in errs) / len(errs))}))
