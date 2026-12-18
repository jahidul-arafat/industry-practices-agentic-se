"""Build the demo and prove isolation and reset (prints a JSON report). Local or DB-copy use:
    docker compose exec -T app python tools/demo_proof.py [stage]
It fingerprints course 1 and everything owned by it and its people before and after building, switching stage and
resetting the demo; the fingerprints must be identical."""
import json
import sys
import time

sys.path.insert(0, '/srv')
from app import ctx  # noqa: E402
from app.db import SessionLocal  # noqa: E402
from app.demo import ownership as O, service as D  # noqa: E402

stage = sys.argv[1] if len(sys.argv) > 1 else 'w06'
db = SessionLocal()
with ctx.using(1):
    real = O.real_scope(db, 1)
    before = O.fingerprint(db, real)
    t = time.time()
    counts1, deleted1 = D.build(db, stage)
    db.commit()
    built_s = round(time.time() - t, 1)
    e = D.env(db)
    v = D.validate(db, e)
    leaks = O.leaks(db, e.id)
    mid = O.fingerprint(db, O.real_scope(db, 1))
    counts2, deleted2 = D.build(db, stage)          # reset to the same stage
    db.commit()
    after = O.fingerprint(db, O.real_scope(db, 1))
print(json.dumps({'stage': stage, 'build_seconds': built_s, 'records': sum(counts1.values()), 'by_table': counts1,
                  'reset_deleted': deleted2, 'reset_records': sum(counts2.values()), 'reset_same_counts': counts1 == counts2,
                  'validation': [[n, tgt, act] for n, tgt, act in v['rows']], 'checks': v['checks'], 'leaks': leaks,
                  'course1_tables': len(before), 'course1_rows': sum(x[0] for x in before.values()),
                  'course1_digest_before': O.digest(before), 'course1_digest_after_build': O.digest(mid),
                  'course1_digest_after_reset': O.digest(after), 'course1_unchanged': before == mid == after}, indent=1))
