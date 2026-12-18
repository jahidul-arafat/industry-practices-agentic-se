"""2.6: live telemetry for Admin > Live system grid.

Sources, all cheap: one Redis INCR per request (requests per minute), a few COUNT queries, the RQ queue length, and the JSON
file the host collector writes (deploy/status.sh: this project's containers only, plus host totals and nginx's state; read
through a read-only mount; the Docker socket is never mounted). Output carries no secrets, no addresses, no user names, no
keys and no other service on the host."""
import json
import os
import re
import time
from datetime import timedelta

from sqlalchemy import func, select, text

from . import config
from .models import AIJob, AIUsage, DemoMail, EmailLog, now

_r = None
_r_failed_at = 0
KEEP_S = 900
LLM_KINDS = {'assess_answer': 'marking', 'assess_submission': 'marking', 'batch': 'batch marking', 'draft_feedback': 'drafting feedback',
             'explain': 'explaining an answer', 'questions': 'drafting questions', 'at_risk': 'explaining a student', 'digest': 'writing the digest'}


def _redis():
    global _r, _r_failed_at
    if _r is None and config.REDIS_URL and time.time() - _r_failed_at > 60:
        try:
            from redis import Redis
            _r = Redis.from_url(config.REDIS_URL, socket_timeout=0.2, socket_connect_timeout=0.2)
        except Exception:
            _r_failed_at = time.time()
    return _r


SELF = ('/admin/system/grid', '/static/', '/healthz')     # the grid's own polling and static files are not traffic


def count_request(status, path=''):
    """One pipelined INCR per request into a per-minute key (kept 15 minutes). Never raises, never slows a page noticeably."""
    global _r, _r_failed_at
    if path.startswith(SELF):
        return
    r = _redis()
    if r is None:
        return
    m = int(time.time() // 60)
    try:
        p = r.pipeline(transaction=False)
        p.incr(f'lms:req:{m}')
        p.expire(f'lms:req:{m}', KEEP_S)
        if status >= 500:
            p.incr(f'lms:err:{m}')
            p.expire(f'lms:err:{m}', KEEP_S)
        p.execute()
    except Exception:
        _r, _r_failed_at = None, time.time()


def requests_series(minutes=10):
    r = _redis()
    if r is None:
        return [], []
    m = int(time.time() // 60)
    keys = [f'lms:req:{m - i}' for i in range(minutes, 0, -1)] + [f'lms:err:{m - i}' for i in range(minutes, 0, -1)]
    try:
        vals = [int(v or 0) for v in r.mget(keys)]
    except Exception:
        return [], []
    return vals[:minutes], vals[minutes:]


def host_status():
    try:
        with open(config.HOST_STATUS_FILE) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def _pct(s):
    try:
        return round(float(str(s).strip().rstrip('%')), 1)
    except ValueError:
        return None


def _container(hs, service):
    for c in (hs or {}).get('containers') or []:
        n = str(c.get('name') or '')
        if n.startswith('agentic-se-') and re.match(rf'^agentic-se-{service}-\d+$', n):
            return c
    return None


def _state(c, stale):
    if c is None:
        return 'unknown'
    st = str(c.get('state') or '')
    if not st.startswith('running'):
        return 'down'
    if 'unhealthy' in st:
        return 'degraded'
    cpu, mem = c.get('cpu_pct'), c.get('mem_pct')
    if stale or (cpu or 0) > 90 or (mem or 0) > 90:
        return 'degraded'
    return 'healthy'


def _uptime(c):
    s = (c or {}).get('started')
    if not s:
        return None
    try:
        from datetime import datetime
        st = datetime.fromisoformat(s.replace('Z', '+00:00')[:32])
        if st.tzinfo is None:                                 # Docker reports UTC
            from datetime import timezone
            st = st.replace(tzinfo=timezone.utc)
        return int((now() - st).total_seconds())
    except ValueError:
        return None


def _backups():
    d = config.HOST_BACKUPS_DIR
    try:
        files = [(f, os.stat(os.path.join(d, f))) for f in os.listdir(d) if f.endswith('.dump')]
    except OSError:
        return None
    files.sort(key=lambda x: -x[1].st_mtime)
    return [{'name': f, 'size_mb': round(st.st_size / 1e6, 1), 'age_h': round((time.time() - st.st_mtime) / 3600, 1)} for f, st in files[:6]]


def snapshot(db):
    t = now()
    hs = host_status()
    age = None
    if hs and hs.get('at'):
        try:
            from datetime import datetime
            at = datetime.fromisoformat(hs['at'])
            if at.tzinfo is None:
                from datetime import timezone
                at = at.replace(tzinfo=timezone.utc)
            age = int((t - at).total_seconds())
        except ValueError:
            age = None
    stale = age is None or age > 90
    req, err = requests_series(10)
    rpm = req[-1] if req else 0
    # app-side figures
    fresh = t - timedelta(seconds=config.AI_TIMEOUT + 120)          # older "running" rows were cut off (e.g. a worker restart)
    running = db.execute(select(AIJob.kind, func.count()).where(AIJob.status == 'running', AIJob.created_at >= fresh).group_by(AIJob.kind)).all()
    stale_jobs = db.scalar(select(func.count()).select_from(AIJob).where(AIJob.status == 'running', AIJob.created_at < fresh)) or 0
    queued = db.scalar(select(func.count()).select_from(AIJob).where(AIJob.status == 'queued')) or 0
    try:
        qlen = len(__import__('app.jobs', fromlist=['queue']).queue() or [])
    except Exception:
        qlen = None
    try:
        conns = db.scalar(text('select count(*) from pg_stat_activity where datname = current_database()'))
        active = db.scalar(text("select count(*) from pg_stat_activity where datname = current_database() and state = 'active'")) or 0
        dbsize = db.scalar(text('select pg_database_size(current_database())'))
    except Exception:
        conns = dbsize = None
        active = 0
    hour = t - timedelta(hours=1)
    mail = dict(db.execute(select(EmailLog.status, func.count()).where(EmailLog.at >= hour).group_by(EmailLog.status)).all())
    captured = db.scalar(select(func.count()).select_from(DemoMail).where(DemoMail.created_at >= hour)) or 0
    q15 = t - timedelta(minutes=15)
    ai = dict(db.execute(select(AIUsage.outcome, func.count()).where(AIUsage.at >= q15).group_by(AIUsage.outcome)).all())
    ai_ok_model = db.scalar(select(AIUsage.model).where(AIUsage.ok.is_(True)).order_by(AIUsage.id.desc()).limit(1))
    redis_mem = None
    r = _redis()
    if r is not None:
        try:
            redis_mem = r.info('memory').get('used_memory_human')
        except Exception:
            redis_mem = None
    backups = _backups()

    def node(nid, label, service=None, activity='idle', status=None, metrics=None):
        c = _container(hs, service) if service else None
        st = status or (_state(c, stale) if service else 'healthy')
        return {'id': nid, 'label': label, 'status': st, 'activity': activity, 'cpu': (c or {}).get('cpu_pct'),
                'mem': (c or {}).get('mem'), 'mem_pct': (c or {}).get('mem_pct'), 'uptime_s': _uptime(c), 'metrics': metrics or {}}

    llm_jobs = sum(n for k, n in running if k in LLM_KINDS)
    llm_what = ', '.join(f'{LLM_KINDS[k]} ({n})' for k, n in running if k in LLM_KINDS)
    embed_jobs = sum(n for k, n in running if k == 'similarity')
    worker_jobs = sum(n for _, n in running)
    sent, failed, skipped = mail.get('sent', 0), mail.get('failed', 0), mail.get('skipped', 0)
    ai_ok, ai_total = ai.get('ok', 0), sum(ai.values())
    newest = backups[0] if backups else None
    nginx_state = (hs or {}).get('nginx')
    host = (hs or {}).get('host') or {}
    nodes = [
        node('nginx', 'nginx (TLS)', None, f'{rpm} requests in the last minute',
             'healthy' if nginx_state == 'active' else ('down' if nginx_state in ('inactive', 'failed') else 'unknown'), {'requests_per_min': rpm}),
        node('app', 'app (FastAPI)', 'app', f'{rpm} requests/min' + (f', {err[-1]} errors' if err and err[-1] else ''),
             metrics={'requests_per_min': rpm, 'errors_per_min': err[-1] if err else 0, 'series': req}),
        node('worker', 'worker (RQ)', 'worker', ((f'running {worker_jobs} job' + ('s' if worker_jobs != 1 else '')) if worker_jobs else 'idle')
             + (f' · {stale_jobs} stale' if stale_jobs else ''),
             metrics={'jobs_running': worker_jobs, 'jobs_queued': queued, 'queue_length': qlen, 'stale_jobs': stale_jobs}),
        node('db', 'PostgreSQL', 'db', f'{active} active · {conns} open' if conns is not None else 'connections unknown',
             metrics={'connections': conns, 'active': active, 'size_mb': round(dbsize / 1e6, 1) if dbsize else None}),
        node('redis', 'Redis', 'redis', f'queue {qlen}' if qlen is not None else 'queue unknown', metrics={'queue_length': qlen, 'memory': redis_mem}),
        node('llm', 'llm (Qwen)', 'llm', llm_what or 'idle (unloads when idle)', metrics={'jobs': llm_jobs}),
        node('embed', 'embed (llama.cpp)', 'embed', f'embedding ({embed_jobs})' if embed_jobs else 'idle', metrics={'jobs': embed_jobs}),
        node('mail', 'mail', None, f'1 h: {sent} sent · {captured} demo · {failed} fail',
             'degraded' if failed else 'healthy', {'sent': sent, 'captured': captured, 'failed': failed, 'skipped': skipped}),
        node('ai', 'AI gateway', None,
             f'15 min: {ai_total} tries, {ai_ok} answered' if ai_total else 'idle (only on a ✨ click)',
             'degraded' if ai_total and not ai_ok else 'healthy', {'attempts_15m': ai_total, 'answered_15m': ai_ok, 'outcomes': ai}),
        node('backup', 'backups', None, f'newest {newest["age_h"]} h · {newest["size_mb"]} MB' if newest else 'no backup found',
             'healthy' if newest and newest['age_h'] < 26 else ('degraded' if newest else 'unknown'), {'count': len(backups or []), 'newest_age_h': newest['age_h'] if newest else None}),
        node('host', 'host (all services)', None,
             (f'load {round(host.get("load1") or 0, 1)}/{host.get("cpus")} · RAM {round(host.get("mem_pct") or 0)}% · disk {round(host.get("disk_pct") or 0)}%') if host else 'host totals unavailable',
             ('degraded' if (host.get('mem_pct') or 0) > 92 or (host.get('disk_pct') or 0) > 95 else 'healthy') if host else 'unknown', host),
    ]

    def w(x, scale):
        return 0 if not x else min(1.0, 0.15 + (x / scale))
    edges = [('browser', 'nginx', w(rpm, 60)), ('nginx', 'app', w(rpm, 60)), ('app', 'db', w(active, 5)), ('app', 'redis', w(rpm, 120)),
             ('worker', 'redis', w((qlen or 0) + worker_jobs, 5)), ('worker', 'db', w(worker_jobs, 3)), ('worker', 'llm', w(llm_jobs, 3)),
             ('worker', 'embed', w(embed_jobs, 2)), ('worker', 'mail', w(sent + captured + failed, 20)), ('app', 'ai', w(ai_total, 6)),
             ('ai', 'openrouter', w(ai_ok, 6)), ('backup', 'db', 0.2 if newest and newest['age_h'] < 0.2 else 0)]
    return {'at': t.isoformat(timespec='seconds'), 'version': __import__('app').__version__, 'collector_age_s': age,
            'nodes': nodes, 'edges': [{'from': a, 'to': b, 'flow': round(f, 2)} for a, b, f in edges]}


def events(db, nid, limit=10):
    """Recent events for one node, sanitised (no names, addresses, keys or content)."""
    out = []
    if nid in ('worker', 'llm', 'embed'):
        q = select(AIJob).order_by(AIJob.id.desc()).limit(limit)
        if nid == 'llm':
            q = q.where(AIJob.kind.in_(list(LLM_KINDS)))
        elif nid == 'embed':
            q = q.where(AIJob.kind == 'similarity')
        for j in db.scalars(q):
            out.append({'at': j.created_at.isoformat(timespec='seconds'), 'text': f'{j.kind} · {j.status}' + (f' · {j.model}' if j.model else '')})
    elif nid == 'mail':
        for e in db.scalars(select(EmailLog).order_by(EmailLog.id.desc()).limit(limit)):
            out.append({'at': e.at.isoformat(timespec='seconds'), 'text': f'{e.template} · {e.status}'})
    elif nid == 'ai':
        from .models import AIModelHealth
        t = now()
        for h in db.query(AIModelHealth).order_by(AIModelHealth.ok.desc()).limit(5):      # ranking and breaker state (shared, no user data)
            cool = h.cooldown_until and h.cooldown_until > t
            out.append({'at': 'model', 'text': f'{h.model} · {h.ok} ok / {h.fail} failed' + (f' · {h.latency_ms} ms' if h.latency_ms else '')
                        + (f' · cooling down until {h.cooldown_until:%H:%M}' if cool else ' · available')})
        for u in db.scalars(select(AIUsage).order_by(AIUsage.id.desc()).limit(limit)):
            out.append({'at': u.at.isoformat(timespec='seconds'), 'text': f'{u.feature} · {u.model or "-"} · {u.outcome} · {u.cost_status}'})
        return out[:limit + 5]
    elif nid == 'backup':
        for b in _backups() or []:
            out.append({'at': f'{b["age_h"]} h ago', 'text': f'{b["name"]} · {b["size_mb"]} MB'})
    elif nid in ('app', 'nginx'):
        req, err = requests_series(10)
        for i, (n, e) in enumerate(zip(req, err)):
            out.append({'at': f'{10 - i} min ago', 'text': f'{n} requests' + (f', {e} errors' if e else '')})
    elif nid == 'db':
        try:
            for st, n in db.execute(text("select coalesce(state, '?'), count(*) from pg_stat_activity where datname = current_database() group by 1")):
                out.append({'at': 'now', 'text': f'{n} connections {st}'})
        except Exception:
            pass
    return out[:limit]
