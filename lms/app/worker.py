"""The background worker: runs queued jobs one at a time (RQ on Redis), and once a minute checks
whether the daily digest is due (semester dates and send time are set on the Admin page)."""
import logging
import threading
import time

from redis import Redis
from rq import Queue, Worker

from . import config, digest, tasks
from .db import SessionLocal

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(name)s %(levelname)s %(message)s')
log = logging.getLogger('lms.worker')


def scheduler(q):
    last_clean = 0
    while True:
        try:
            db = SessionLocal()
            try:
                if digest.due(db) and not q.fetch_job('daily-digest-' + time.strftime('%Y%m%d')):
                    q.enqueue('app.tasks.send_digest', job_id='daily-digest-' + time.strftime('%Y%m%d'), job_timeout=config.AI_TIMEOUT + 120)
                    log.info('daily digest queued')
            finally:
                db.close()
            if time.time() - last_clean > 86400:
                tasks.clean_old_jobs()
                last_clean = time.time()
        except Exception:
            log.exception('scheduler tick failed')
        time.sleep(60)


def main():
    conn = Redis.from_url(config.REDIS_URL)
    q = Queue('lms', connection=conn)
    threading.Thread(target=scheduler, args=(q,), daemon=True).start()
    Worker([q], connection=conn).work(with_scheduler=False)


if __name__ == '__main__':
    main()
