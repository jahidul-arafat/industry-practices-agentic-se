"""Background jobs on Redis (RQ). One worker runs them one at a time, so AI requests never overlap.
With JOBS_INLINE (tests) or no Redis, jobs run straight away in the web process."""
import importlib
import logging

from . import config

log = logging.getLogger('lms.jobs')
_queue = None


def queue():
    global _queue
    if _queue is None and config.REDIS_URL and not config.JOBS_INLINE:
        from redis import Redis
        from rq import Queue
        _queue = Queue('lms', connection=Redis.from_url(config.REDIS_URL), default_timeout=config.AI_TIMEOUT + 60)
    return _queue


def call(path, *args, **kwargs):
    mod, fn = path.rsplit('.', 1)
    return getattr(importlib.import_module(mod), fn)(*args, **kwargs)


def enqueue(path, *args, timeout=None, **kwargs):
    """path: 'app.tasks.send_email' and so on. Returns True when queued, the result when run inline."""
    q = queue()
    if q is None:
        try:
            return call(path, *args, **kwargs)
        except Exception:  # an inline job must never break the page that asked for it
            log.exception('inline job %s failed', path)
            return None
    q.enqueue(path, *args, job_timeout=timeout or config.AI_TIMEOUT + 60, **kwargs)
    return True


def redis():
    if not config.REDIS_URL:
        return None
    from redis import Redis
    return Redis.from_url(config.REDIS_URL, socket_timeout=2)


def cache_get(key):
    try:
        r = redis()
        return r.get('lms:' + key) if r else None
    except Exception:
        return None


def cache_set(key, value, seconds=60):
    try:
        r = redis()
        if r:
            r.setex('lms:' + key, seconds, value)
    except Exception:
        pass


def cache_clear(prefix):
    try:
        r = redis()
        if r:
            for k in r.scan_iter('lms:' + prefix + '*'):
                r.delete(k)
    except Exception:
        pass
