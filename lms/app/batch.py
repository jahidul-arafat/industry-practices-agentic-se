"""One-click AI Assessment of a whole graded quiz (or task): mark every open answer against its rubric, write feedback
for every wrong or partly wrong answer and a summary per student, then a class summary for the teacher.

Always reviewed first: nothing here is visible to students. The teacher reviews, edits and accepts the AI marks, then
releases the results (which can email each student). Progress lives in Redis (and on the job row) so the teacher's page
can show a live ring, survive a reload, and cancel."""
import json
import statistics
import time

from sqlalchemy import select
from sqlalchemy.orm.attributes import flag_modified

from . import ai, jobs, quizfmt
from .db import SessionLocal
from .models import AIJob, Answer, Attempt, Quiz, Submission, Task, now
from .security import audit
from .ctx import course_id as cid

KEY = 'batch:{}'
RETRIES = 2


def _key(jid):
    return KEY.format(jid)


def read_state(db, job):
    raw = jobs.cache_get(_key(job.id))
    if raw:
        return json.loads(raw)
    return (job.result or {}).get('progress') or {'state': job.status, 'done': 0, 'total': 0, 'percent': 0, 'log': [], 'failed': []}


def _save(db, job, st, final=False):
    st['updated'] = time.time()
    elapsed = st['updated'] - st['started']
    st['elapsed'] = int(elapsed)
    st['percent'] = int(100 * st['done'] / st['total']) if st['total'] else 100
    st['eta'] = int(elapsed / st['done'] * (st['total'] - st['done'])) if st['done'] and st['state'] == 'running' else None
    st['log'] = st['log'][-40:]
    jobs.cache_set(_key(job.id), json.dumps(st), 7 * 24 * 3600)
    res = dict(job.result or {})
    res['progress'] = json.loads(json.dumps(st))      # a copy: the JSON column only notices a new value
    job.result = res
    flag_modified(job, 'result')
    if final:
        job.status = {'done': 'done', 'cancelled': 'failed', 'failed': 'failed'}.get(st['state'], 'done')
        job.finished_at = now()
        if st['state'] == 'cancelled':
            job.error = 'cancelled by the teacher'
    db.commit()


def cancelled(jid):
    r = jobs.redis()
    try:
        return bool(r and r.get('lms:' + _key(jid) + ':cancel'))
    except Exception:
        return False


def request_cancel(jid):
    r = jobs.redis()
    if r:
        r.setex('lms:' + _key(jid) + ':cancel', 3600, '1')
        return True
    return False


def units_for(db, job, only_failed):
    kind, tid = job.target.split(':')
    tid = int(tid)
    if only_failed:
        prev = (job.result or {}).get('progress', {}).get('failed', [])
        return [tuple(f['unit']) for f in prev] + [('class', tid)]
    units = []
    if kind == 'quiz':
        quiz = db.get(Quiz, tid)
        atts = list(db.scalars(select(Attempt).where(Attempt.quiz_id == quiz.id, Attempt.status == 'submitted').order_by(Attempt.user_id, Attempt.number)))
        opens, wrong = [], {}
        for a in atts:
            qs = {q['id']: q for q in a.snapshot['questions']}
            for ans in a.answers:
                t = quizfmt.qtype(qs.get(ans.question_id, {}))
                if t == 'open' and ans.status in ('manual', 'graded'):
                    opens.append((ans.question_id, ans.id))
                elif t != 'open' and ans.status in ('wrong', 'partial'):
                    # the same wrong answer from many students needs only one feedback text
                    wrong.setdefault((ans.question_id, json.dumps(ans.response, sort_keys=True)), ans.id)
        # grouped by question: the question and rubric stay in the model's prompt cache from one student to the next
        units += [('open', aid) for _, aid in sorted(opens)]
        if not (job.params or {}).get('quick'):
            units += [('wrong', aid) for _, aid in sorted(wrong.items(), key=lambda kv: kv[0])]
        units += [('student', a.id) for a in atts]      # summary from the marks (no model call)
    else:
        for s in db.scalars(select(Submission).where(Submission.task_id == tid).order_by(Submission.user_id)):
            units.append(('submission', s.id))
    units.append(('class', tid))
    return units


def _who(db, unit):
    kind, uid = unit[0], unit[1]
    if kind == 'open':
        a = db.get(Answer, uid).attempt
        return a.user.full_name, a.id
    if kind == 'student':
        a = db.get(Attempt, uid)
        return a.user.full_name, a.id
    if kind == 'wrong':
        ans = db.get(Answer, uid)
        return f'wrong answers to {ans.question_id}', None
    if kind == 'submission':
        s = db.get(Submission, uid)
        return s.user.full_name, s.id
    return 'class summary', None


def _do(db, unit):
    kind, uid = unit[0], unit[1]
    if kind == 'open':
        ans = db.get(Answer, uid)
        q = next(x for x in ans.attempt.snapshot['questions'] if x['id'] == ans.question_id)
        r = ai.assess(q['question'], q.get('rubric'), q.get('sample_answer'), str(ans.response or ''), ans.max_points)
        ans.ai_points, ans.ai_feedback, ans.ai_model, ans.ai_at = r['score'], r['feedback'], r['model'], now()
        return f'marked an open answer: {r["score"]:g} / {ans.max_points:g}'
    if kind == 'wrong':
        ans = db.get(Answer, uid)
        q = next(x for x in ans.attempt.snapshot['questions'] if x['id'] == ans.question_id)
        text, model = ai.wrong_feedback(q['question'], quizfmt.response_text(q, ans.response), quizfmt.answer_text(q), q.get('explanation'))
        same = list(db.scalars(select(Answer).join(Attempt, Attempt.id == Answer.attempt_id).where(
            Attempt.quiz_id == ans.attempt.quiz_id, Attempt.status == 'submitted', Answer.question_id == ans.question_id,
            Answer.status.in_(('wrong', 'partial')))))
        n = 0
        for other in same:
            if json.dumps(other.response, sort_keys=True) == json.dumps(ans.response, sort_keys=True):
                other.ai_feedback, other.ai_model, other.ai_at = text, model, now()
                n += 1
        return f'feedback written for {ans.question_id} ({n} students gave this answer)'
    if kind == 'student':
        a = db.get(Attempt, uid)
        qs = {q['id']: q for q in a.snapshot['questions']}
        got = mx = 0.0
        missed, strong = [], []
        for ans in a.answers:
            q = qs.get(ans.question_id, {})
            p = ans.manual_points if ans.manual_points is not None else (ans.ai_points if ans.ai_points is not None and ans.status in ('manual', 'graded') else ans.auto_points)
            got, mx = got + p, mx + ans.max_points
            topic = (q.get('topic') or ans.question_id).split('·')[-1].strip()
            (strong if p >= ans.max_points else missed).append(topic)
        pct = round(100 * got / mx) if mx else 0
        uniq = lambda xs: list(dict.fromkeys(xs))
        parts = [f'You scored {got:g} of {mx:g} ({pct}%).']
        if strong:
            parts.append('You did well on: ' + ', '.join(uniq(strong)[:4]) + '.')
        if missed:
            parts.append('Review: ' + ', '.join(uniq(missed)[:5]) + '. Read the feedback on each of those questions.')
        a.ai_summary, a.ai_summary_model = ' '.join(parts), 'summary from the marks'
        return f'summary written ({pct}%)'
    if kind == 'submission':
        s = db.get(Submission, uid)
        from .tasks import submission_text
        r = ai.assess(f'{s.task.title}\n{s.task.description}', s.task.rubric, None, submission_text(s), s.task.max_points)
        s.ai_score, s.ai_feedback, s.ai_model, s.ai_at = r['score'], r['feedback'], r['model'], now()
        return f'assessed: {r["score"]:g} / {s.task.max_points:g}'
    return 'class summary written'


def class_summary(db, job):
    kind, tid = job.target.split(':')
    tid = int(tid)
    if kind == 'quiz':
        atts = list(db.scalars(select(Attempt).where(Attempt.quiz_id == tid, Attempt.status == 'submitted')))
        totals, missed, wrong_samples = [], {}, []
        quiz = db.get(Quiz, tid)
        qtext = {q['id']: q['question'] for q in quiz.content['questions']}
        for a in atts:
            tot = mx = 0
            for ans in a.answers:
                got = ans.manual_points if ans.manual_points is not None else (ans.ai_points if ans.ai_points is not None else ans.auto_points)
                tot, mx = tot + got, mx + ans.max_points
                if got < ans.max_points:
                    missed[ans.question_id] = missed.get(ans.question_id, 0) + 1
                    if len(wrong_samples) < 25:
                        wrong_samples.append(f'{ans.question_id}: {str(ans.response)[:120]}')
            totals.append(round(100 * tot / mx) if mx else 0)
        top = sorted(missed.items(), key=lambda kv: -kv[1])[:5]
        stats = {'students': len(atts), 'median': statistics.median(totals) if totals else None, 'mean': round(sum(totals) / len(totals)) if totals else None,
                 'distribution': [sum(1 for t in totals if lo <= t < lo + 20 or (lo == 80 and t == 100)) for lo in (0, 20, 40, 60, 80)],
                 'most_missed': [{'id': k, 'question': qtext.get(k, '')[:140], 'missed': v} for k, v in top]}
        facts = (f'{stats["students"]} students; median {stats["median"]}%, mean {stats["mean"]}%. Most missed: '
                 + '; '.join(f'{m["id"]} ({m["missed"]} students): {m["question"]}' for m in stats['most_missed'])
                 + '\nSample wrong answers:\n' + '\n'.join(wrong_samples))
    else:
        subs = list(db.scalars(select(Submission).where(Submission.task_id == tid)))
        scores = [s.ai_score for s in subs if s.ai_score is not None]
        task = db.get(Task, tid)
        stats = {'students': len(subs), 'median': statistics.median(scores) if scores else None, 'max': task.max_points}
        facts = f'{len(subs)} submissions for "{task.title}"; AI median {stats["median"]} of {task.max_points}. Sample feedback:\n' + '\n'.join(
            (s.ai_feedback or '')[:200] for s in subs[:15])
    try:
        text, model = ai.summarise('You write a short summary for the teacher of a whole class assessment: the overall picture, the questions most '
                                   'students missed, and 2-3 common misconceptions with what to reteach. Use only the facts. Plain English, 4-6 sentences.', facts, max_tokens=400)
    except ai.AIUnavailable as e:
        text, model = f'(No AI summary: {e})', None
    return {'stats': stats, 'text': text, 'model': model}


def run_batch(job_id, only_failed=False):
    from . import ctx
    db = SessionLocal()
    try:
        cid = db.get(AIJob, job_id).course_id
    finally:
        db.close()
    with ctx.using(cid):
        return _run_batch(job_id, only_failed)


def _run_batch(job_id, only_failed=False):
    db = SessionLocal()
    try:
        job = db.get(AIJob, job_id)
        prev = read_state(db, job) if only_failed else {}
        units = units_for(db, job, only_failed)
        st = {'state': 'running', 'total': len(units), 'done': 0, 'started': time.time(), 'step': 'starting', 'current': '',
              'log': (prev.get('log') or [])[-10:] if only_failed else [], 'failed': [], 'model': ai.marker_alias(),
              'students': len({_who(db, u)[1] for u in units if u[0] in ('student', 'submission')})}
        job.status = 'running'
        r = jobs.redis()
        if r:
            r.delete('lms:' + _key(job.id) + ':cancel')
        _save(db, job, st)
        seen_students = []
        for unit in units:
            if cancelled(job.id):
                st['state'] = 'cancelled'
                st['log'].append(f'{time.strftime("%H:%M:%S")} cancelled by the teacher')
                break
            name, sid = _who(db, unit)
            if sid and sid not in seen_students and unit[0] != 'class':
                seen_students.append(sid)
            st['current'] = f'student {len(seen_students)} of {st["students"]}' if unit[0] != 'class' else 'class summary'
            st['step'] = {'open': f'marking a written answer ({name})', 'wrong': f'writing feedback on {name}', 'student': f'summing up ({name})',
                          'submission': f'assessing ({name})', 'class': 'writing the class summary'}[unit[0]]
            _save(db, job, st)
            err = None
            for attempt in range(RETRIES):
                try:
                    if unit[0] == 'class':
                        res = dict(job.result or {})
                        res['class'] = class_summary(db, job)
                        job.result = res
                        flag_modified(job, 'result')
                        msg = 'class summary written'
                    else:
                        msg = _do(db, unit)
                    db.commit()
                    err = None
                    break
                except (ai.AIUnavailable, ValueError, KeyError, TypeError, StopIteration) as e:
                    db.rollback()
                    job = db.get(AIJob, job_id)
                    err = f'{type(e).__name__}: {e}'[:300]
            st['done'] += 1
            if err:
                st['failed'].append({'unit': list(unit), 'who': name, 'error': err})
                st['log'].append(f'{time.strftime("%H:%M:%S")} FAILED {st["step"]}: {err}')
            else:
                st['log'].append(f'{time.strftime("%H:%M:%S")} {name}: {msg}')
            _save(db, job, st)
        if st['state'] == 'running':
            st['state'] = 'done'
            st['step'] = 'finished: review the marks, then release' if not st['failed'] else f'finished with {len(st["failed"])} failed items'
        _save(db, job, st, final=True)
        from .models import User
        audit(db, None, db.get(User, job.requested_by) if job.requested_by else None, 'ai_batch_' + st['state'], job.target, units=st['total'], failed=len(st['failed']),
              seconds=st['elapsed'], model=ai.marker_alias(), prompt=ai.marker_prompt())
        db.commit()
        return st['state']
    finally:
        db.close()


def start(db, target, user, quick=False):
    """Queue a batch for 'quiz:<id>' or 'task:<id>'. Refuses a second one while one is running for the same target."""
    from fastapi import HTTPException
    from . import policy
    if not policy.ai_on('assess'):
        raise HTTPException(403, 'AI Assessment is turned off on this portal (Admin → AI).')
    running = db.scalar(select(AIJob).where(AIJob.course_id == cid(), AIJob.kind == 'batch', AIJob.target == target, AIJob.status.in_(('queued', 'running'))))
    if running:
        return running
    job = AIJob(kind='batch', course_id=cid(), target=target, requested_by=user.id, params={'quick': bool(quick)}, status='queued')
    db.add(job)
    db.commit()
    jobs.cache_set(_key(job.id), json.dumps({'state': 'queued', 'done': 0, 'total': 0, 'percent': 0, 'started': time.time(), 'log': [], 'failed': [],
                                             'step': 'waiting for the worker', 'current': ''}), 7 * 24 * 3600)
    audit(db, None, user, 'ai_batch_start', target, quick=bool(quick))
    db.commit()
    jobs.enqueue('app.batch.run_batch', job.id, timeout=6 * 3600)
    return job


def latest(db, target):
    return db.scalar(select(AIJob).where(AIJob.course_id == cid(), AIJob.kind == 'batch', AIJob.target == target).order_by(AIJob.id.desc()).limit(1))
