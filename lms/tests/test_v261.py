"""LMS 2.6.1: AI feature audit fixes. Question drafts: the course's own material, no duplicates, a grounding warning, and a
LOCKED practice set (nothing reaches students until a teacher unlocks it; no answer keys on student pages)."""
import pytest

from conftest import make_user
from test_v24 import back, demo, presenter, switch  # noqa: F401
from app import ai, ctx, tasks
from app.models import AIJob, Quiz


def _job(db, course_id, questions, material='layered architecture separates presentation business logic and data'):
    j = AIJob(kind='questions', course_id=course_id, target='week:6', status='queued',
              params={'week': 6, 'n': 5, 'types': ['single', 'true_false', 'short_answer'], 'material': material})
    db.add(j)
    db.commit()
    return j


QS = [{'id': 'x', 'type': 'single', 'question': 'Which style separates presentation, business logic and data?',
       'options': ['Layered architecture', 'Peer-to-peer', 'Pipe and filter', 'Event sourcing'], 'answer': 0, 'explanation': 'Layers.'},
      {'id': 'y', 'type': 'single', 'question': 'Which style separates presentation, business logic and data?',
       'options': ['Layered architecture', 'Peer-to-peer', 'Pipe and filter', 'Event sourcing'], 'answer': 0, 'explanation': 'Dup.'},
      {'id': 'z', 'type': 'short_answer', 'question': 'Name the pattern with a broker.', 'accepted': ['Microkernel federation'], 'explanation': 'x'},
      {'id': 'w', 'type': 'true_false', 'question': 'Layers can talk to any other layer.', 'answer': False, 'explanation': 'x'}]


def test_drafts_dedupe_and_grounding(db, monkeypatch):
    monkeypatch.setattr(ai, 'question_drafts', lambda *a, **k: ({'questions': [dict(q) for q in QS]}, 'qwen (llama.cpp)'))
    j = _job(db, 1, QS)
    with ctx.using(1):
        res, _ = tasks._questions(db, j)
    errs = {c['question']['question'][:20]: c for c in res['checked']}
    assert 'the same question appears twice' in res['checked'][1]['errors']
    assert len(res['draft']['questions']) == 3                                                 # the duplicate is left out
    assert res['checked'][2]['check'] and 'check this answer' in res['checked'][2]['check'][0]   # key not in the material
    assert not res['checked'][0]['check']


def test_drafts_use_the_courses_own_week_and_become_a_locked_set(db, demo, login, monkeypatch):
    from app.demo import service as D
    seen = {}
    monkeypatch.setattr(ai, 'question_drafts', lambda material, week, n, types: (seen.update(m=material) or {'questions': [dict(QS[0]), dict(QS[3])]}, 'qwen (llama.cpp)'))
    from app import policy
    monkeypatch.setattr(policy, 'ai_on', lambda feature=None: True)
    a = presenter(login, db)
    switch(a, db, 'coordinator@demo.example')
    a.get('/teacher/ai/questions')
    r = a.post('/teacher/ai/questions', {'week': '6', 'n': '2', 'types': ['single', 'true_false']}, follow_redirects=True)
    assert 'Software design' in seen['m'] and 'Agentic' not in seen['m']                        # the demo week, not the repository
    c = D.course(db, demo)
    j = db.query(AIJob).filter_by(kind='questions', course_id=c.id).order_by(AIJob.id.desc()).first()
    assert j.status == 'done' and 'Create a locked practice set' in a.get(f'/teacher/ai/questions/{j.id}').text
    n0 = db.query(Quiz).filter_by(course_id=c.id).count()
    r = a.post(f'/teacher/ai/questions/{j.id}/create', follow_redirects=True)
    assert 'LOCKED' in r.text
    q = db.query(Quiz).filter_by(course_id=c.id).order_by(Quiz.id.desc()).first()
    assert db.query(Quiz).filter_by(course_id=c.id).count() == n0 + 1 and q.locked and q.kind == 'practice'
    back(a)
    switch(a, db, 'alex.morgan@demo.example')
    page = a.get(f'/student/quiz/{q.id}').text
    assert 'locked' in page.lower() and 'Layered architecture' not in page                       # no questions, no key
    from app.models import Attempt
    assert a.post(f'/student/quiz/{q.id}/start').status_code in (303, 400, 403)
    assert a.post(f'/student/practice/{q.id}', {'q_p01': '0'}).status_code in (400, 403, 404)        # locked: no practice either
    assert db.query(Attempt).filter_by(quiz_id=q.id).count() == 0
    assert a.post(f'/teacher/ai/questions/{j.id}/create').status_code == 403                     # students cannot do it


def test_planner_ai_wording_and_reflection_ai_draft(db, demo, login, monkeypatch):
    import json as _j
    from test_v25 import FakeNet, connect, as_alex, FREE  # noqa: F401
    from app import config
    from app.assist import netguard as N, providers as PR
    from cryptography.fernet import Fernet
    net = FakeNet()
    monkeypatch.setattr(N, 'request', net)
    monkeypatch.setattr(config, 'AI_KEY_KEK', Fernet.generate_key().decode())
    PR.OpenRouter._cache.update(models=None, at=0)
    a, alex = as_alex(login, db)
    connect(a)
    net.reply = {'headline': 'Your week, step by step.', 'points': ['Start with the session at 18:00.', 'Keep the unplanned items for later.']}
    page = a.post('/assistant/plan/ai').text
    assert 'Your week, step by step.' in page and 'Verified $0' in page
    sent = _j.dumps(net.inference()[-1][2])
    assert 'Alex' not in sent and 'alex.morgan' not in sent
    # reflection feedback draft: institution model only (no outside request), never saved or released by itself
    from app import ai, policy
    from app.demo import service as D
    from app.models import FormResponse
    monkeypatch.setattr(policy, 'ai_on', lambda feature=None: True)
    calls = []
    monkeypatch.setattr(ai, 'reflection_feedback', lambda text: (calls.append(text) or 'You explain the challenge clearly. Add one example.', 'qwen (llama.cpp)'))
    back(a)
    switch(a, db, 'ta01@demo.example')
    c = D.course(db, demo)
    r = db.query(FormResponse).filter(FormResponse.course_id == c.id, FormResponse.status == 'submitted', FormResponse.feedback.is_(None),
                                      FormResponse.user_id.is_not(None)).first()
    n_out = len(net.inference())
    a.get(f'/teacher/forms/response/{r.id}')
    page = a.post(f'/teacher/forms/response/{r.id}/ai-feedback', follow_redirects=True).text
    assert 'AI draft' in page and 'You explain the challenge clearly.' in page and len(net.inference()) == n_out
    db.refresh(r)
    assert r.feedback is None and not r.feedback_released                                          # a draft only
    student = db.get(__import__('app.models', fromlist=['User']).User, r.user_id)
    assert student.full_name not in calls[0]


def test_stale_running_jobs_are_not_shown_as_work(db, login):
    from datetime import timedelta
    from app import telemetry
    from app.models import now
    db.add(AIJob(kind='batch', course_id=1, target='task:1', status='running', created_at=now() - timedelta(days=1)))
    db.add(AIJob(kind='assess_answer', course_id=1, target='answer:1', status='running', created_at=now()))
    db.commit()
    n = {x['id']: x for x in telemetry.snapshot(db)['nodes']}
    assert n['worker']['metrics']['jobs_running'] == 1 and n['worker']['metrics']['stale_jobs'] == 1 and '1 stale' in n['worker']['activity']
    assert n['llm']['activity'].startswith('marking (1)')
