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
    assert res['checked'][0]['check'] == ['check the answer key before unlocking']               # every key is the teacher's to confirm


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


def test_planner_plans_overdue_late_work_first_and_scrubs_names(db, demo, login, monkeypatch):
    from datetime import timedelta
    from app.assist import planner as P
    from app.models import now
    t = now()
    tasks = [{'id': 'a', 'title': 'Overdue but accepted', 'url': '/x', 'est': 60, 'due': t - timedelta(days=2), 'late_ok': True},
             {'id': 'b', 'title': 'Closed', 'url': '/y', 'est': 30, 'due': t - timedelta(days=2), 'late_ok': False}]
    slots, unplanned = P.build(tasks, {k: 120 for k, _ in P.DAYS}, 45, t)
    assert slots[0]['title'] == 'Overdue but accepted' and [x['id'] for x in unplanned] == ['b']
    import json as _j
    from test_v25 import FakeNet, connect, as_alex
    from app import config
    from app.assist import netguard as N, providers as PR
    from cryptography.fernet import Fernet
    net = FakeNet()
    monkeypatch.setattr(N, 'request', net)
    monkeypatch.setattr(config, 'AI_KEY_KEK', Fernet.generate_key().decode())
    PR.OpenRouter._cache.update(models=None, at=0)
    a, alex = as_alex(login, db)
    connect(a)
    net.reply = {'headline': 'Plan.', 'points': ['Start early.']}
    a.post('/assistant/plan/ai')
    sent = _j.dumps(net.inference()[-1][2], ensure_ascii=False)
    for name in ('Olivia Hassan', 'Noah Williams', 'Emma Chen', 'Alex Morgan'):
        assert name not in sent, name


def test_grounding_ignores_generic_words():
    q = {'type': 'single', 'question': 'Which pattern encapsulates data and behaviour?', 'options': ['Factory Pattern', 'Class', 'Layer', 'Queue'], 'answer': 0}
    assert tasks._grounding(q, 'design patterns such as observer and strategy; classes encapsulate data and behaviour') != []
    q2 = dict(q, options=['Observer Pattern', 'Class', 'Layer', 'Queue'])
    assert tasks._grounding(q2, 'design patterns such as observer and strategy') == []



def test_263_drafts_use_the_teachers_own_free_ai_first_then_the_local_model(db, demo, login, monkeypatch):
    import json as _j
    from test_v25 import FakeNet
    from app import config
    from app.assist import netguard as N, providers as PR, vault
    from app.models import AIConnection, AIUsage, User
    from cryptography.fernet import Fernet
    from app.demo import service as D
    net = FakeNet()
    monkeypatch.setattr(N, 'request', net)
    monkeypatch.setattr(config, 'AI_KEY_KEK', Fernet.generate_key().decode())
    PR.OpenRouter._cache.update(models=None, at=0)
    coord = db.query(User).filter_by(email='coordinator@demo.example').one()
    from app.assist import gateway as G
    db.add(AIConnection(user_id=coord.id, provider='openrouter', model='auto', key_enc=vault.seal('sk-test-key-1234', coord.id),
                        key_hint='x', enabled=True, consent_at=__import__('app.models', fromlist=['now']).now(),
                        features={'_consent': G.CONSENT_VERSION}, status='connected'))
    db.commit()
    assert not G.ready(db, coord, 'drafts')[0]                          # QA07 D9: off until the teacher ticks it
    conn = db.query(AIConnection).filter_by(user_id=coord.id).one()
    conn.features = {'_consent': G.CONSENT_VERSION, 'drafts': True}
    db.commit()
    local = []
    monkeypatch.setattr(ai, 'question_drafts', lambda *a, **k: (local.append(1) or {'questions': [dict(QS[3])]}, 'qwen (llama.cpp)'))
    net.reply = {'questions': [dict(QS[0]), dict(QS[3])]}
    c = D.course(db, demo)
    j = AIJob(kind='questions', course_id=c.id, target='week:6', requested_by=coord.id, status='queued',
              params={'week': 6, 'n': 2, 'types': ['single', 'true_false'], 'material': 'layered architecture separates presentation, business logic and data', 'personal': True})
    db.add(j)
    db.commit()
    with ctx.using(c.id):
        res, model = tasks._questions(db, j)
    assert 'your own AI' in model and not local and len(res['draft']['questions']) == 2
    body = net.inference()[-1][2]
    assert body['provider']['max_price']['completion'] == 0 and 'coordinator' not in _j.dumps(body)
    assert db.query(AIUsage).filter_by(user_id=coord.id, feature='drafts', ok=True).count() == 1
    net.status = 429                                                     # the free models are busy: the server's model takes over
    with ctx.using(c.id):
        res, model = tasks._questions(db, j)
    assert local and model == 'qwen (llama.cpp)'


def test_qa07_stale_jobs_do_not_mark_containers_degraded(db, login):
    """D1: the stale-job count and the 'collector is out of date' flag are separate."""
    from datetime import timedelta
    from app import telemetry
    from app.models import now
    db.add(AIJob(kind='batch', course_id=1, target='task:1', status='running', created_at=now() - timedelta(days=1)))
    db.commit()
    snap = telemetry.snapshot(db)
    w = {x['id']: x for x in snap['nodes']}['worker']
    assert w['metrics']['stale_jobs'] == 1
    assert not any(x['status'] == 'degraded' and x['id'] in ('app', 'db', 'redis') for x in snap['nodes']
                   if x.get('metrics', {}).get('cpu_pct') is not None)


def test_qa07_bulk_unlocks_hold_ai_draft_sets(db, demo, login, monkeypatch):
    """D2 + D6: an AI-drafted set is marked, one set per draft, and no bulk unlock opens it."""
    from app.demo import service as D
    from app import policy
    monkeypatch.setattr(ai, 'question_drafts', lambda material, week, n, types: ({'questions': [dict(QS[0]), dict(QS[3])]}, 'qwen (llama.cpp)'))
    monkeypatch.setattr(policy, 'ai_on', lambda feature=None: True)
    a = presenter(login, db)
    switch(a, db, 'coordinator@demo.example')
    a.get('/teacher/ai/questions')
    a.post('/teacher/ai/questions', {'week': '6', 'n': '2', 'types': ['single', 'true_false']}, follow_redirects=True)
    c = D.course(db, demo)
    j = db.query(AIJob).filter_by(kind='questions', course_id=c.id).order_by(AIJob.id.desc()).first()
    a.post(f'/teacher/ai/questions/{j.id}/create', follow_redirects=True)
    n1 = db.query(Quiz).filter_by(course_id=c.id).count()
    r = a.post(f'/teacher/ai/questions/{j.id}/create', follow_redirects=True)       # second click: same set
    assert db.query(Quiz).filter_by(course_id=c.id).count() == n1 and 'already has a practice set' in r.text
    q = db.query(Quiz).filter_by(course_id=c.id).order_by(Quiz.id.desc()).first()
    assert q.content.get('ai_draft') and 'AI draft' in q.title and policy.unit_label(6, False) in q.title
    r = a.post('/teacher/week/6/practice/unlock', follow_redirects=True)
    db.refresh(q)
    assert q.locked and 'Not unlocked' in r.text
    a.post(f'/teacher/quiz/{q.id}/unlock', follow_redirects=True)                    # one by one, after review: allowed
    db.refresh(q)
    assert not q.locked


def test_qa07_grounding_uses_whole_words():
    """D3: common words and pieces of words do not count as grounding."""
    material = 'the quarterly report lists every module'
    q = {'type': 'single', 'question': 'Name the port', 'options': ['port used only across adapters', 'b', 'c'], 'answer': 0}
    assert tasks._grounding(q, material)                                              # flagged: nothing real matches
    q2 = {'type': 'single', 'question': 'What lists every module?', 'options': ['Quarterly Report', 'b', 'c'], 'answer': 0}
    assert not tasks._grounding(q2, material)


def test_qa07_reflection_draft_is_per_version_and_never_prefilled(db, demo, login, monkeypatch):
    """D4, D5, D8: draft tied to the version; the box is prefilled only on request; no draft for your own work."""
    from app.demo import service as D
    from app.models import FormResponse
    from app import policy
    monkeypatch.setattr(policy, 'ai_on', lambda feature=None: True)
    c = D.course(db, demo)
    r = db.query(FormResponse).filter_by(course_id=c.id, status='submitted').first()
    j = AIJob(kind='reflection_feedback', course_id=c.id, target=f'form_response:{r.id}:v{r.version}', status='done',
              result={'feedback': 'DRAFT-TEXT-XYZ'}, model='qwen (llama.cpp)')
    old = AIJob(kind='reflection_feedback', course_id=c.id, target=f'form_response:{r.id}:v{(r.version or 1) + 99}', status='done',
                result={'feedback': 'OLD-VERSION-TEXT'}, model='qwen (llama.cpp)')
    db.add_all([j, old])
    db.commit()
    a = presenter(login, db)
    switch(a, db, 'coordinator@demo.example')
    page = a.get(f'/teacher/forms/response/{r.id}').text
    assert 'DRAFT-TEXT-XYZ' in page and 'OLD-VERSION-TEXT' not in page
    box = page.split('id="fb"', 1)[1].split('</textarea>', 1)[0]
    assert 'DRAFT-TEXT-XYZ' not in box                                                 # not prefilled
    page = a.get(f'/teacher/forms/response/{r.id}?use_ai=1').text
    box = page.split('id="fb"', 1)[1].split('</textarea>', 1)[0]
    assert 'DRAFT-TEXT-XYZ' in box                                                     # only when asked


def test_263_every_lld_is_drawn(db, login):
    """Each subsystem has a component, a sequence and a data diagram; arrow markers are unique on the page."""
    import re
    from conftest import make_user
    from app.architecture import specs
    from app.models import Base
    make_user(db, 'arch.admin', role='admin')
    a = login('arch.admin')
    for sid in specs.S:
        if sid != '00-hld':
            sec = a.get(f'/admin/architecture?s={sid}').text.split(f'id="{sid}"', 1)[1]
            assert sec.count('<svg class="dg"') == 3, sid
            assert 'Component diagram' in sec and 'Sequence diagram' in sec and 'Data diagram' in sec
            ids = re.findall(r'<marker id="(da\d+)"', sec)
            assert len(ids) == 3 and len(set(ids)) == 3
    page = a.get('/admin/architecture?s=01-auth-roles').text
    for sid, spec in specs.S.items():                          # every table named in a spec exists in the models
        assert all(t in Base.metadata.tables for t in spec.get('tables', [])), sid
    assert 'style=' not in page.split('<svg class="dg"', 1)[1]  # CSP: classes only
