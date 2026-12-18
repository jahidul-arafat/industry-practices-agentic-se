"""2.6.4: jobs cut off by a worker restart are closed when the worker starts, and any failed AI request can be run again."""
from test_v24 import back, demo, presenter, switch  # noqa: F401
from app import ai, tasks
from app.models import AIJob


def _jobs(db, course_id):
    run = AIJob(kind='questions', course_id=course_id, target='week:6', status='running',
                params={'week': 6, 'n': 2, 'types': ['single'], 'material': 'layered architecture separates presentation and data'})
    que = AIJob(kind='questions', course_id=course_id, target='week:6', status='queued', params=dict(run.params))
    done = AIJob(kind='questions', course_id=course_id, target='week:6', status='done', params=dict(run.params), result={'checked': [], 'draft': {}})
    db.add_all([run, que, done])
    db.commit()
    return run, que, done


def test_worker_start_marks_running_jobs_interrupted(db, demo):
    from app.demo import service as D
    c = D.course(db, demo)
    run, que, done = _jobs(db, c.id)
    cut = tasks.mark_interrupted()
    assert run.id in cut and que.id not in cut and done.id not in cut
    db.expire_all()
    assert db.get(AIJob, run.id).status == 'failed' and db.get(AIJob, run.id).error == tasks.INTERRUPTED
    assert db.get(AIJob, run.id).finished_at is not None
    assert db.get(AIJob, que.id).status == 'queued' and db.get(AIJob, done.id).status == 'done'
    assert tasks.mark_interrupted() == []                                   # nothing left the second time


def test_run_again_button_and_route(db, demo, login, monkeypatch):
    from app.demo import service as D
    from app import policy
    monkeypatch.setattr(policy, 'ai_on', lambda feature=None: True)
    monkeypatch.setattr(ai, 'question_drafts', lambda material, week, n, types: ({'questions': [
        {'type': 'single', 'question': 'Which style separates presentation and data?', 'options': ['Layered architecture', 'Monolith'], 'answer': 0}]}, 'qwen (llama.cpp)'))
    c = D.course(db, demo)
    run, que, done = _jobs(db, c.id)
    tasks.mark_interrupted()
    a = presenter(login, db)
    switch(a, db, 'coordinator@demo.example')
    page = a.get(f'/teacher/ai/questions/{run.id}').text
    assert 'Interrupted' in page and f'/teacher/ai/job/{run.id}/again' in page and 'Run again' in page
    assert a.post(f'/teacher/ai/job/{done.id}/again').status_code == 404           # only failed requests
    n0 = db.query(AIJob).filter_by(course_id=c.id, kind='questions').count()
    r = a.post(f'/teacher/ai/job/{run.id}/again', follow_redirects=False)
    assert r.status_code == 303
    new = db.query(AIJob).filter_by(course_id=c.id, kind='questions').order_by(AIJob.id.desc()).first()
    assert db.query(AIJob).filter_by(course_id=c.id, kind='questions').count() == n0 + 1
    assert r.headers['location'] == f'/teacher/ai/questions/{new.id}' and new.params['week'] == 6 and new.target == 'week:6'
    db.expire_all()
    assert new.status == 'done' and db.get(AIJob, run.id).status == 'failed'      # the failed row stays as the record
    back(a)
    switch(a, db, 'alex.morgan@demo.example')
    assert a.post(f'/teacher/ai/job/{run.id}/again').status_code == 403             # students cannot


def test_run_again_on_the_attempt_page_is_outside_the_grading_form():
    """The attempt page lists AI failures inside its grading form: the button points to a form placed after it."""
    import os
    t = open(os.path.join(os.path.dirname(os.path.dirname(__file__)), 'app', 'templates', 'teacher', 'attempt.html')).read()
    grade = t.split('/grade"', 1)[1].split('\n</form>', 1)
    assert 'run_again(j, csrf, True)' in grade[0] and 'run_again_form' in grade[1] and 'run_again_form' not in grade[0]
