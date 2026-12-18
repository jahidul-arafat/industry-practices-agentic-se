"""Locking, attempt limits, practice, reseal, grading of open answers, results release, privacy."""
import re
from datetime import timedelta

from app.models import Attempt, AuditLog, Quiz, now
from conftest import make_user


def quiz(db, key):
    db.expire_all()
    return db.query(Quiz).filter_by(key=key).one()


def unlock(db, key, **kw):
    q = quiz(db, key)
    q.locked = False
    for k, v in kw.items():
        setattr(q, k, v)
    db.commit()
    return q


def full_answers(q):
    """Form data answering every question of a quiz correctly (open answers get text)."""
    data = {}
    for x in q.content['questions']:
        t = x.get('type', 'single')
        qid = x['id']
        if t == 'single':
            data[f'q_{qid}'] = str(x['answer'])
        elif t == 'multiple':
            data[f'q_{qid}'] = [str(i) for i in x['answer']]
        elif t == 'true_false':
            data[f'q_{qid}'] = 'true' if x['answer'] else 'false'
        elif t == 'matching':
            for i in range(len(x['pairs'])):
                data[f'q_{qid}_{i}'] = str(i)
        elif t == 'ordering':
            for i in range(len(x['items'])):
                data[f'q_{qid}_{i}'] = str(i + 1)
        elif t == 'short_answer':
            data[f'q_{qid}'] = x['accepted'][0]
        elif t == 'fill_blank':
            for i, b in enumerate(x['blanks']):
                data[f'q_{qid}_{i}'] = b[0]
        elif t == 'open':
            data[f'q_{qid}'] = 'My written answer.'
    return data


def test_sync_imports_locked(content):
    qs = content.query(Quiz).all()
    keys = {q.key for q in qs}
    assert {'week-01/graded', 'week-02/graded', 'week-01/practice-1', 'week-02/practice-1', 'week-01/practice-2'} <= keys
    assert all(q.locked for q in qs)
    assert quiz(content, 'week-01/practice-1').is_sample
    assert quiz(content, 'week-01/practice-1').max_attempts == 5
    assert quiz(content, 'week-01/graded').max_attempts == 1


def test_sync_keeps_lock_state(content):
    from app.sync import sync
    unlock(content, 'week-01/graded', max_attempts=2)
    sync(content, log=lambda m: None)
    q = quiz(content, 'week-01/graded')
    assert not q.locked and q.max_attempts == 2


def test_locked_quiz_cannot_be_opened_started_or_submitted(content, login):
    make_user(content, 'stu')
    s = login('stu')
    q = quiz(content, 'week-01/graded')
    page = s.get(f'/student/quiz/{q.id}')
    assert 'locked' in page.text.lower() and 'name="q_q01"' not in page.text
    assert s.post(f'/student/quiz/{q.id}/start').status_code == 403
    p = quiz(content, 'week-01/practice-1')
    assert s.post(f'/student/practice/{p.id}', full_answers(p)).status_code == 403
    assert s.get(f'/figure/{p.id}/p08').status_code == 404
    # an attempt started while open cannot be submitted after a lock
    unlock(content, 'week-01/graded')
    r = s.post(f'/student/quiz/{q.id}/start')
    aid = int(r.headers['location'].rsplit('/', 1)[1])
    q = quiz(content, 'week-01/graded')
    q.locked = True
    content.commit()
    assert s.post(f'/student/attempt/{aid}/submit', full_answers(q)).status_code == 403
    assert content.get(Attempt, aid).status == 'in_progress'


def test_window_is_enforced(content, login):
    make_user(content, 'stu')
    s = login('stu')
    q = unlock(content, 'week-01/graded', opens_at=now() + timedelta(hours=1))
    assert s.post(f'/student/quiz/{q.id}/start').status_code == 403
    q = unlock(content, 'week-01/graded', opens_at=now() - timedelta(hours=2), closes_at=now() - timedelta(hours=1))
    assert s.post(f'/student/quiz/{q.id}/start').status_code == 403


def test_graded_attempt_limit_is_server_side(content, login):
    make_user(content, 'stu')
    s = login('stu')
    q = unlock(content, 'week-01/graded')
    r = s.post(f'/student/quiz/{q.id}/start')
    assert r.status_code == 303
    aid = int(r.headers['location'].rsplit('/', 1)[1])
    page = s.get(f'/student/attempt/{aid}')
    assert 'name="q_q01"' in page.text
    # the answer key and explanations are not on the page
    for x in q.content['questions']:
        assert x['explanation'] not in page.text
    # starting again resumes the same attempt
    assert s.post(f'/student/quiz/{q.id}/start').headers['location'].endswith(f'/{aid}')
    r = s.post(f'/student/attempt/{aid}/submit', full_answers(q))
    assert r.status_code == 303
    a = content.get(Attempt, aid)
    content.refresh(a)
    assert a.status == 'submitted' and a.score == a.max_score == len(q.content['questions'])
    # second submit of the same attempt and a new start are both refused
    assert s.post(f'/student/attempt/{aid}/submit', full_answers(q)).status_code == 403
    assert s.post(f'/student/quiz/{q.id}/start').status_code == 403
    assert content.query(Attempt).filter_by(user_id=a.user_id).count() == 1


def test_two_attempts_and_extra_grant(content, login):
    stu = make_user(content, 'stu')
    make_user(content, 'teach', role='faculty')
    s, t = login('stu'), login('teach')
    q = unlock(content, 'week-01/graded')
    t.get(f'/teacher/quiz/{q.id}')
    assert t.post(f'/teacher/quiz/{q.id}/settings', {'max_attempts': '3'}).status_code == 303   # refused: 1 or 2 only
    assert quiz(content, 'week-01/graded').max_attempts == 1
    t.post(f'/teacher/quiz/{q.id}/settings', {'max_attempts': '2', 'show_results': 'immediate'})
    assert quiz(content, 'week-01/graded').max_attempts == 2
    for _ in range(2):
        aid = int(s.post(f'/student/quiz/{q.id}/start').headers['location'].rsplit('/', 1)[1])
        s.post(f'/student/attempt/{aid}/submit', {})
    assert s.post(f'/student/quiz/{q.id}/start').status_code == 403
    t.post(f'/teacher/quiz/{q.id}/grant', {'student': stu.student_id, 'extra': '1'})
    assert s.post(f'/student/quiz/{q.id}/start').status_code == 303
    assert s.post(f'/student/quiz/{q.id}/start').status_code == 303   # resume, not a 4th
    assert content.query(Attempt).filter_by(user_id=stu.id).count() == 3
    assert content.query(AuditLog).filter_by(action='attempt_grant').count() == 1


def test_practice_five_attempts_instant_feedback(content, login):
    make_user(content, 'stu')
    s = login('stu')
    p = unlock(content, 'week-01/practice-1')
    page = s.get(f'/student/quiz/{p.id}')
    assert 'name="q_p01"' in page.text and 'Practice attempt 1 of 5' in page.text
    assert '/figure/' in page.text and s.get(f'/figure/{p.id}/p08').headers['content-type'].startswith('image/svg')
    for i in range(5):
        r = s.post(f'/student/practice/{p.id}', full_answers(p))
        assert r.status_code == 303
        res = s.get(r.headers['location'])
        assert 'waiting for your teacher' in res.text      # the open question
        assert p.content['questions'][0]['explanation'] in res.text
    assert s.post(f'/student/practice/{p.id}', full_answers(p)).status_code == 403
    a = content.query(Attempt).order_by(Attempt.id).first()
    assert a.score == a.max_score - 2 and a.needs_grading   # all auto questions right; the 2-mark open one waits


def test_reseal_voids_and_allows_again(content, login):
    stu = make_user(content, 'stu')
    make_user(content, 'teach', role='faculty')
    s, t = login('stu'), login('teach')
    q = unlock(content, 'week-01/graded')
    aid = int(s.post(f'/student/quiz/{q.id}/start').headers['location'].rsplit('/', 1)[1])
    s.post(f'/student/attempt/{aid}/submit', full_answers(q))
    t.get(f'/teacher/quiz/{q.id}')
    assert t.post(f'/teacher/quiz/{q.id}/reseal', {'reason': ''}).status_code == 303
    assert not quiz(content, 'week-01/graded').locked          # no reason: nothing happened
    t.post(f'/teacher/quiz/{q.id}/reseal', {'reason': 'Question 3 leaked', 'void_attempts': '1'})
    q = quiz(content, 'week-01/graded')
    assert q.locked
    content.expire_all()
    assert content.get(Attempt, aid).status == 'voided'
    assert s.post(f'/student/quiz/{q.id}/start').status_code == 403   # locked again
    unlock(content, 'week-01/graded')
    assert s.post(f'/student/quiz/{q.id}/start').status_code == 303   # voided attempt does not count
    log = content.query(AuditLog).filter_by(action='quiz_reseal').one()
    assert log.detail['reason'] == 'Question 3 leaked' and log.detail['voided'] == 1


def test_teacher_grades_open_answer(content, login):
    stu = make_user(content, 'stu')
    make_user(content, 'teach', role='faculty')
    s, t = login('stu'), login('teach')
    p = unlock(content, 'week-02/practice-1')
    s.post(f'/student/practice/{p.id}', full_answers(p))
    a = content.query(Attempt).one()
    t.get('/teacher/grading')
    page = t.get(f'/teacher/attempt/{a.id}')
    assert 'My written answer.' in page.text and 'Rubric' in page.text
    open_ans = [x for x in a.answers if x.status == 'manual'][0]
    assert t.post(f'/teacher/attempt/{a.id}/grade', {f'pts_{open_ans.id}': '9'}).status_code == 303   # over max: refused
    content.expire_all()
    assert content.get(Attempt, a.id).needs_grading
    t.post(f'/teacher/attempt/{a.id}/grade', {f'pts_{open_ans.id}': '1.5', f'fb_{open_ans.id}': 'Good point', 'feedback': 'Well done'})
    content.expire_all()
    a = content.get(Attempt, a.id)
    assert not a.needs_grading and a.score == a.max_score - 0.5 and a.feedback == 'Well done'
    res = s.get(f'/student/attempt/{a.id}')
    assert 'Good point' in res.text and 'Well done' in res.text
    log = content.query(AuditLog).filter_by(action='attempt_grade').one()
    assert log.detail['changes'][0]['to'] == 1.5


def test_results_after_release(content, login):
    make_user(content, 'stu')
    make_user(content, 'teach', role='faculty')
    s, t = login('stu'), login('teach')
    q = unlock(content, 'week-02/graded', show_results='after_release')
    aid = int(s.post(f'/student/quiz/{q.id}/start').headers['location'].rsplit('/', 1)[1])
    s.post(f'/student/attempt/{aid}/submit', full_answers(q))
    res = s.get(f'/student/attempt/{aid}')
    assert 'Your teacher will release the results' in res.text and q.content['questions'][0]['explanation'] not in res.text
    dash = s.get('/student')
    assert '100%' not in dash.text
    t.get(f'/teacher/quiz/{q.id}')
    t.post(f'/teacher/quiz/{q.id}/release')
    res = s.get(f'/student/attempt/{aid}')
    assert q.content['questions'][0]['explanation'] in res.text and '(100%)' in res.text


def test_student_cannot_see_other_students_or_teacher_pages(content, login):
    a_user = make_user(content, 'alice')
    make_user(content, 'bob')
    alice, bob = login('alice'), login('bob')
    p = unlock(content, 'week-01/practice-1')
    r = alice.post(f'/student/practice/{p.id}', full_answers(p))
    aid = int(r.headers['location'].rsplit('/', 1)[1])
    assert bob.get(f'/student/attempt/{aid}').status_code == 404
    assert bob.get(f'/figure/{p.id}/p08?attempt={aid}').status_code == 404
    for url in ('/teacher', '/teacher/students', f'/teacher/attempt/{aid}', f'/teacher/student/{a_user.id}',
                f'/teacher/quiz/{p.id}', '/teacher/grades.csv', f'/teacher/attempt/{aid}/script.pdf', '/teacher/audit', f'/teacher/preview/{p.id}'):
        assert bob.get(url).status_code == 403, url
    assert bob.post(f'/teacher/quiz/{p.id}/unlock').status_code == 403
    assert bob.post(f'/teacher/student/{a_user.id}/reset-password').status_code == 403
    # a student's own pages show no other student's name
    assert 'Alice' not in bob.get('/student').text


def test_faculty_is_not_admin(content, login):
    make_user(content, 'teach', role='faculty')
    t = login('teach')
    assert t.get('/teacher/staff').status_code == 403
    assert t.post('/teacher/sync').status_code == 403


def test_admin_adds_faculty_and_syncs(content, login):
    make_user(content, 'boss', role='admin')
    a = login('boss')
    a.get('/teacher/staff')
    r = a.post('/teacher/staff/add', {'full_name': 'New Teacher', 'email': 'nt@orangebd.com', 'role': 'faculty'})
    assert r.status_code == 200 and 'shown only once' in r.text
    a.get('/teacher/staff')
    assert a.post('/teacher/sync').status_code == 303


def test_html_escaping(content, login):
    make_user(content, 'teach', role='faculty')
    t = login('teach')
    t.get('/teacher/students')
    t.post('/teacher/students/add', {'student_id': '99', 'full_name': '<script>alert(1)</script>', 'email': 'xss@gmail.com'})
    page = t.get('/teacher/students').text
    assert '<script>alert(1)</script>' not in page and '&lt;script&gt;' in page


def test_practice_form_has_no_key_for_any_type(content, login):
    make_user(content, 'stu')
    s = login('stu')
    for key in ('week-01/practice-1', 'week-02/practice-1'):
        p = unlock(content, key)
        page = s.get(f'/student/quiz/{p.id}').text
        for x in p.content['questions']:
            for secret in [x.get('explanation'), x.get('rubric'), x.get('sample_answer')] + list(x.get('accepted') or []):
                if secret and len(secret) > 3:   # skip tiny answers like "5" that appear anywhere
                    assert secret not in page, (key, x['id'], secret)


def test_late_submission_counts_only_saved_answers(content, login):
    """LMS-019 (2.4): past the time limit and the 30-second grace, what arrives does not count; the saved answers are submitted."""
    make_user(content, 'stu')
    s = login('stu')
    q = unlock(content, 'week-01/graded')
    aid = int(s.post(f'/student/quiz/{q.id}/start').headers['location'].rsplit('/', 1)[1])
    a = content.get(Attempt, aid)
    a.started_at = now() - timedelta(minutes=q.content['time_limit_minutes'] + 30)
    content.commit()
    s.post(f'/student/attempt/{aid}/submit', full_answers(q))
    content.expire_all()
    a = content.get(Attempt, aid)
    assert a.status == 'submitted' and a.auto_submitted and not a.over_time and a.score == 0


def test_graded_only_from_private_folder(content, tmp_path):
    from app.sync import sync
    # a quiz.json among the public files is ignored
    pub = tmp_path / 'pub' / 'weeks' / 'week-03'
    pub.mkdir(parents=True)
    (pub / 'quiz.json').write_text(open(__import__('app.config', fromlist=['x']).ASSESSMENTS_DIR + '/weeks/week-01/quiz.json').read().replace('"week": 1', '"week": 3'))
    sync(content, content_dir=str(tmp_path / 'pub'), log=lambda m: None)
    assert content.query(Quiz).filter_by(key='week-03/graded').count() == 0
    # without the private folder, existing graded quizzes stay
    sync(content, assessments_dir=str(tmp_path / 'missing'), log=lambda m: None)
    assert quiz(content, 'week-01/graded').present


def test_graded_figure_comes_from_private_folder(content, login):
    make_user(content, 'stu')
    s = login('stu')
    q = quiz(content, 'week-01/graded')
    assert s.get(f'/figure/{q.id}/q04').status_code == 404        # locked: no figure
    unlock(content, 'week-01/graded')
    r = s.get(f'/figure/{q.id}/q04')
    assert r.status_code == 200 and r.headers['content-type'].startswith('image/svg')


def test_practice_sets_2_and_3_only_from_private_folder(content, tmp_path):
    from app.sync import sync
    assert quiz(content, 'week-01/practice-2').source_path == 'weeks/week-01/practice/set-2.json'
    # a set-2 among the public files is ignored
    pub = tmp_path / 'pub' / 'weeks' / 'week-04' / 'practice'
    pub.mkdir(parents=True)
    (pub / 'set-2.json').write_text(open(__import__('app.config', fromlist=['x']).ASSESSMENTS_DIR + '/weeks/week-01/practice/set-2.json').read().replace('"week": 1', '"week": 4'))
    sync(content, content_dir=str(tmp_path / 'pub'), log=lambda m: None)
    assert content.query(Quiz).filter_by(key='week-04/practice-2').count() == 0
