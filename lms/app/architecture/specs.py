"""LLD diagram specifications per subsystem (section id = the markdown file name). Names are the real modules, routes and
tables; the data diagrams take their columns and foreign keys from the models."""
S = {}

S['01-auth-roles'] = {
    'component': {'title': 'Authentication, roles and course scope: components', 'lanes': [
        ('actors', [('u', 'Browser', 'student · staff · admin')]),
        ('routes', [('login', 'POST /login', 'routes/auth.py'), ('signup', 'POST /signup · GET /verify', 'routes/auth.py'), ('reset', 'POST /forgot · /reset', 'routes/auth.py')]),
        ('logic', [('sec', 'security.py', 'session · CSRF · guards'), ('scope', 'scope.py', 'scoped() course of object'), ('courses', 'courses.py', 'enrol · roles')]),
        ('data', [('users', 'users', 'argon2 hash · session_version'), ('members', 'course_members', 'faculty · ta · student'), ('tok', 'email_tokens · login_failures', 'verify/reset · rate limit'), ('audit', 'audit_log', 'every change')]),
        ('external', [('mail', 'mailer → Gmail SMTP', 'verify / reset links')])],
        'edges': [('u', 'login', 'form + CSRF', 'solid'), ('u', 'signup', '', 'solid'), ('u', 'reset', '', 'solid'), ('login', 'sec', 'login_session()', 'solid'),
                  ('signup', 'courses', 'join code', 'solid'), ('reset', 'tok', 'token', 'solid'), ('sec', 'users', 'verify hash', 'solid'), ('sec', 'tok', 'failures', 'solid'),
                  ('scope', 'members', 'role in course', 'solid'), ('courses', 'members', '', 'solid'), ('sec', 'audit', 'audit()', 'dash'), ('reset', 'mail', 'link', 'dash')]},
    'sequence': {'title': 'Sign-in and a scoped request', 'participants': [('b', 'Browser'), ('a', 'routes/auth'), ('s', 'security'), ('d', 'PostgreSQL'), ('r', 'routes/teacher')],
                 'steps': [('msg', 'b', 'a', 'POST /login (username, password, csrf)'), ('msg', 'a', 's', 'rate limit check'), ('msg', 's', 'd', 'login_failures (user, address, 15 min)'),
                           ('msg', 'a', 'd', 'users: argon2 verify'), ('alt', 'alt: wrong password or demo persona → 401, failure recorded'),
                           ('msg', 'a', 's', 'login_session(): user id, session_version, csrf'), ('reply', 'a', 'b', '303 → role home'),
                           ('msg', 'b', 'r', 'POST /teacher/submission/{id}/grade'), ('msg', 'r', 's', 'require_staff + csrf_protect'),
                           ('msg', 's', 'd', 'scoped(): course of the submission; role in that course'), ('alt', 'alt: TA → only GRADING_POSTS; past term → read-only (marking until grading_until)'),
                           ('reply', 'r', 'b', '303 + flash')]},
    'tables': ['users', 'course_members', 'email_tokens', 'login_failures', 'audit_log'],
}

S['02-courses-terms'] = {
    'component': {'title': 'Courses, terms and settings: components', 'lanes': [
        ('actors', [('admin', 'Administrator', ''), ('fac', 'Faculty', '')]),
        ('routes', [('ac', '/admin/courses · /admin/terms', 'admin_courses.py'), ('cs', '/teacher/course', 'course_settings.py'), ('sync', '/teacher/sync', 'sync.py')]),
        ('logic', [('settings', 'settings.py', 'course settings + defaults'), ('policy', 'policy.py', 'cached reads'), ('roll', 'rollover.py', 'archive · next term')]),
        ('data', [('terms', 'terms', 'start · end · grading_until'), ('courses', 'courses', 'settings JSON'), ('settings_t', 'settings', 'site-wide'), ('arch', 'archives', 'read-only ZIPs')]),
        ('external', [('content', 'Image /content', 'week pages'), ('ass', '/assessments (ro)', 'private quizzes')])],
        'edges': [('admin', 'ac', '', 'solid'), ('fac', 'cs', '', 'solid'), ('fac', 'sync', '', 'solid'), ('ac', 'terms', '', 'solid'), ('ac', 'courses', '', 'solid'),
                  ('cs', 'settings', 'course_put()', 'solid'), ('settings', 'courses', 'settings JSON', 'solid'), ('policy', 'settings_t', '', 'dash'),
                  ('sync', 'content', 'read', 'dash'), ('sync', 'ass', 'read', 'dash'), ('roll', 'arch', 'ZIP', 'solid')]},
    'sequence': {'title': 'Reading a course setting (e.g. team rules)', 'participants': [('r', 'route'), ('p', 'policy.get'), ('c', 'cache (5 s)'), ('s', 'settings.course_value'), ('d', 'courses')],
                 'steps': [('msg', 'r', 'p', "get('team_rules')"), ('msg', 'p', 'c', 'hit for (key, course)?'), ('alt', 'alt: hit → copy returned'),
                           ('msg', 'p', 's', 'course_value(course, key)'), ('msg', 's', 'd', 'courses.settings[key]'), ('reply', 's', 'p', 'defaults ⊕ stored value'),
                           ('msg', 'p', 'c', 'store 5 s'), ('reply', 'p', 'r', 'dict (deep copy)')]},
    'tables': ['terms', 'courses', 'settings', 'archives'],
}

S['03-quizzes'] = {
    'component': {'title': 'Quizzes, attempts and voiding: components', 'lanes': [
        ('actors', [('stu', 'Student', ''), ('fac', 'Faculty / TA', '')]),
        ('routes', [('sq', '/student/quiz · /attempt/{id}', 'routes/student.py'), ('tq', '/teacher/quiz · /attempt/{id}/void', 'routes/teacher.py'), ('au', '/teacher/author', 'authoring.py')]),
        ('logic', [('logic', 'logic.py', 'states · attempts · time limit · void'), ('qf', 'quizfmt.py', 'validate · grade'), ('js', 'static/quiz.js', 'autosave · countdown')]),
        ('data', [('quizzes', 'quizzes', 'content JSON · locked'), ('attempts', 'attempts', 'snapshot · draft · status'), ('answers', 'answers', 'points · AI points'), ('grants', 'attempt_grants', 'extra attempts')]),
        ('external', [('w', 'worker', 'expired-attempt sweep · AI marking')])],
        'edges': [('stu', 'sq', '', 'solid'), ('fac', 'tq', '', 'solid'), ('fac', 'au', '', 'solid'), ('sq', 'logic', '', 'solid'), ('js', 'sq', 'POST /save', 'dash'),
                  ('logic', 'qf', 'grade()', 'solid'), ('logic', 'attempts', '', 'solid'), ('qf', 'answers', '', 'solid'), ('tq', 'logic', 'void_attempt()', 'solid'),
                  ('au', 'quizzes', '', 'solid'), ('logic', 'grants', '', 'solid'), ('w', 'attempts', 'finalize_all_expired', 'dash')]},
    'sequence': {'title': 'A timed attempt (LMS-019)', 'participants': [('b', 'Browser + quiz.js'), ('s', 'routes/student'), ('l', 'logic'), ('d', 'attempts / answers'), ('w', 'worker')],
                 'steps': [('msg', 'b', 's', 'POST /quiz/{id}/start'), ('msg', 's', 'l', 'can_start · snapshot + seed'), ('msg', 'l', 'd', 'attempt in_progress'),
                           ('msg', 'b', 's', 'POST /attempt/{id}/save (on change)'), ('msg', 's', 'l', 'save_draft() unless time is up'), ('msg', 'l', 'd', 'attempt.draft'),
                           ('note', 'b', 'b', 'countdown reaches 0 → submit ?auto=1'), ('msg', 'b', 's', 'POST /attempt/{id}/submit'),
                           ('alt', 'alt: within limit + 30 s → record the posted answers; later → finalize_expired() with the SAVED answers'),
                           ('msg', 'l', 'd', 'answers + score (quizfmt.grade)'), ('msg', 'w', 'l', 'every few minutes: finalize_all_expired()')]},
    'tables': ['quizzes', 'attempts', 'answers', 'attempt_grants'],
}

S['04-teams'] = {
    'component': {'title': 'Teams, the matrix and invitations: components', 'lanes': [
        ('actors', [('stu', 'Student', ''), ('fac', 'Faculty', '')]),
        ('routes', [('st', '/student/team (+ join, create, invite, answer, leave)', 'routes/community.py'), ('inv', '/invite/{id}', 'review page'), ('tt', '/teacher/teams', 'assign · lock · place')]),
        ('logic', [('teams', 'teams.py', 'rules · matrix · seats · feasibility'), ('invs', 'invitations.py', 'e-mail copy · status'), ('notif', 'notifications.py', 'in-LMS notices')]),
        ('data', [('members', 'course_members.team', 'membership'), ('invites', 'team_invites', 'pending · accepted · …'), ('tasks', 'team_tasks · meetings', 'workspace'), ('n', 'notifications', '')]),
        ('external', [('w', 'worker → mail', 'Gmail SMTP · demo inbox')])],
        'edges': [('stu', 'st', '', 'solid'), ('stu', 'inv', '', 'solid'), ('fac', 'tt', '', 'solid'), ('st', 'teams', '', 'solid'), ('tt', 'teams', '', 'solid'), ('inv', 'teams', 'answer()', 'solid'),
                  ('teams', 'members', 'row-locked seat', 'solid'), ('teams', 'invites', '', 'solid'), ('st', 'invs', 'notify + queue', 'solid'), ('invs', 'n', '', 'solid'),
                  ('invs', 'w', 'job after commit', 'dash')]},
    'sequence': {'title': 'Invitation: invite → e-mail → accept', 'participants': [('a', 'Inviter'), ('r', 'routes/community'), ('t', 'teams.py'), ('d', 'PostgreSQL'), ('w', 'worker + mailer'), ('b', 'Invitee')],
                 'steps': [('msg', 'a', 'r', 'POST /student/team/invite (to, message)'), ('msg', 'r', 't', 'invite(): rules, capacity, expiry (7 days or deadline)'),
                           ('msg', 't', 'd', 'team_invites pending'), ('msg', 'r', 'd', 'notification for the invitee'), ('msg', 'r', 'w', 'queue e-mail (after commit)'),
                           ('alt', 'alt: demo account → captured in the demo inbox, never SMTP'), ('msg', 'w', 'b', 'e-mail with /invite/{id}'),
                           ('msg', 'b', 'r', 'POST /student/team/answer/{id} accept'), ('msg', 't', 'd', 'row lock · capacity re-check · membership'), ('reply', 'r', 'b', 'team page')]},
    'tables': ['course_members', 'team_invites', 'team_tasks', 'meetings', 'notifications'],
}

S['05-reflections-peer'] = {
    'component': {'title': 'Reflections, documents and peer feedback: components', 'lanes': [
        ('actors', [('stu', 'Student / team', ''), ('staff', 'Faculty / TA', '')]),
        ('routes', [('f', '/forms/{id} · /save · /sign', 'routes/forms.py'), ('tf', '/teacher/forms/response/{id}', 'feedback · AI draft'), ('p', '/feedback/{form}/{to}', 'routes/peer.py')]),
        ('logic', [('forms', 'forms.py', 'templates · due rules · signatures'), ('peer', 'peer.py', 'targets · summaries'), ('ai', 'tasks._reflection_feedback', 'server model, draft only')]),
        ('data', [('ft', 'form_templates', ''), ('fr', 'form_responses · form_versions', 'answers · feedback'), ('pf', 'peer_forms · peer_responses', 'ratings never marks')]),
        ('external', [('llm', 'llm (server model)', 'AI drafts')])],
        'edges': [('stu', 'f', 'autosave', 'solid'), ('stu', 'p', '', 'solid'), ('staff', 'tf', '', 'solid'), ('f', 'forms', '', 'solid'), ('p', 'peer', '', 'solid'),
                  ('tf', 'ai', 'job', 'dash'), ('forms', 'ft', '', 'solid'), ('forms', 'fr', '', 'solid'), ('peer', 'pf', '', 'solid'), ('ai', 'llm', 'local only', 'dash'), ('tf', 'fr', 'feedback (TA: draft)', 'solid')]},
    'sequence': {'title': 'Reflection: submit → (AI draft) → feedback → release', 'participants': [('s', 'Student'), ('f', 'routes/forms'), ('d', 'form_responses'), ('t', 'TA / faculty'), ('w', 'worker + llm')],
                 'steps': [('msg', 's', 'f', 'POST /forms/{id}/save (autosave, then submit)'), ('msg', 'f', 'd', 'answers · status submitted · version'),
                           ('msg', 't', 'f', 'POST …/ai-feedback (optional)'), ('msg', 'f', 'w', 'job reflection_feedback'), ('reply', 'w', 't', 'draft shown, not saved'),
                           ('msg', 't', 'f', 'POST …/feedback (release ticked?)'), ('alt', 'alt: TA → feedback kept as a draft; faculty → released + notification'),
                           ('reply', 'f', 's', 'notice: feedback ready')]},
    'tables': ['form_templates', 'form_responses', 'form_versions', 'peer_forms', 'peer_responses'],
}

S['06-analytics'] = {
    'component': {'title': 'Analytics: components', 'lanes': [
        ('actors', [('fac', 'Faculty', ''), ('stu', 'Student', '')]),
        ('routes', [('ta', '/teacher/analysis (+ .csv)', 'routes/manage.py'), ('sp', '/student/progress', 'routes/student.py'), ('ex', '/assistant/explain', 'routes/assist.py')]),
        ('logic', [('an', 'analytics.py', 'course · team views'), ('le', 'learner.py', 'individual student'), ('gr', 'grades.py', 'weighted totals')]),
        ('data', [('d', 'attempts · submissions · form_responses · peer_responses · course_members', 'read-only, computed per request')]),
        ('external', [('gw', 'assist/gateway', 'explanation (optional, own AI)')])],
        'edges': [('fac', 'ta', '', 'solid'), ('stu', 'sp', '', 'solid'), ('fac', 'ex', '', 'solid'), ('ta', 'an', '', 'solid'), ('ta', 'le', '', 'solid'), ('sp', 'le', '', 'solid'),
                  ('an', 'gr', '', 'solid'), ('le', 'gr', '', 'solid'), ('an', 'd', 'SELECT', 'solid'), ('le', 'd', 'SELECT', 'solid'), ('ex', 'gw', 'figures only', 'dash')]},
    'sequence': {'title': 'An analytics view and its explanation', 'participants': [('b', 'Faculty'), ('r', 'routes/manage'), ('a', 'analytics.build'), ('d', 'PostgreSQL'), ('x', 'assist/explain')],
                 'steps': [('msg', 'b', 'r', 'GET /teacher/analysis?scope=…&view=…'), ('msg', 'r', 'a', 'build(params)'), ('msg', 'a', 'd', 'counts and marks (no cache)'),
                           ('reply', 'a', 'r', 'kpis · tables · charts'), ('msg', 'b', 'x', 'POST Explain these results'), ('alt', 'alt: one student → own AI only if the course allows restricted data'),
                           ('reply', 'x', 'b', 'the LMS figures + optional AI wording')]},
    'tables': ['attempts', 'submissions', 'form_responses', 'peer_responses'],
}

S['07-assistant'] = {
    'component': {'title': 'The LMS assistant: components', 'lanes': [
        ('actors', [('u', 'Any role', '✨ buttons, chat, planner')]),
        ('routes', [('ra', '/assistant/* · /teacher/ai-policy · /admin/ai-endpoints', 'routes/assist.py')]),
        ('logic', [('eng', 'engine · answers · planner · knowledge', 'Layer 1 facts'), ('gw', 'gateway.run', 'policy · cache · consent'), ('orc', 'orchestrator', 'free-model choice'), ('val', 'schemas · prompts', 'validation')]),
        ('data', [('conn', 'ai_connections', 'Fernet key (vault)'), ('use', 'ai_usage · ai_cache · ai_messages', ''), ('health', 'ai_model_health', 'shared, no user data')]),
        ('external', [('ng', 'netguard', 'https · public IP · pinned'), ('or', 'OpenRouter', ':free, $0, no fallback')])],
        'edges': [('u', 'ra', '', 'solid'), ('ra', 'eng', 'facts', 'solid'), ('ra', 'gw', 'on click', 'solid'), ('gw', 'orc', '', 'solid'), ('gw', 'val', '', 'solid'),
                  ('gw', 'conn', 'key', 'solid'), ('gw', 'use', '', 'solid'), ('orc', 'health', 'rank · cool-down', 'solid'), ('orc', 'ng', 'request', 'solid'), ('ng', 'or', 'TLS', 'solid')]},
    'sequence': {'title': '✨ Summarise with my AI', 'participants': [('b', 'User'), ('r', 'routes/assist'), ('e', 'engine'), ('g', 'gateway'), ('o', 'orchestrator'), ('p', 'OpenRouter')],
                 'steps': [('msg', 'b', 'r', 'POST /assistant/summary'), ('msg', 'r', 'e', 'student/staff/admin summary (facts)'), ('msg', 'r', 'r', 'minimise + scrub names'),
                           ('msg', 'r', 'g', 'run(feature, facts)'), ('msg', 'g', 'g', 'consent · policy · quiz lock · cache · in-flight'),
                           ('msg', 'g', 'o', 'candidates(): $0 list, ranked, not cooling'), ('msg', 'o', 'p', 'chat/completions (max_price 0, one model)'),
                           ('alt', 'alt: busy / empty / invalid → next model (max 3, 25 s); all fail → built-in text'),
                           ('reply', 'p', 'o', 'JSON + usage.cost'), ('msg', 'g', 'g', 'validate · cost = 0 check · ai_usage'), ('reply', 'r', 'b', 'AI wording next to the LMS facts')]},
    'tables': ['ai_connections', 'ai_usage', 'ai_cache', 'ai_messages', 'study_plans', 'ai_model_health', 'ai_endpoints'],
}

S['08-demo'] = {
    'component': {'title': 'The demonstration environment: components', 'lanes': [
        ('actors', [('adm', 'Presenter (admin)', '')]),
        ('routes', [('c', '/admin/demo (build, clock, snapshot, validate)', 'routes/demo.py'), ('sw', '/demo/switch · /demo/return', 'persona sessions'), ('ib', '/demo/inbox', 'captured mail')]),
        ('logic', [('svc', 'demo/service.py', 'build · clock · snapshots'), ('seed', 'demo/seed.py', 'Builder'), ('own', 'demo/ownership.py', 'owned rows · leaks · fingerprint')]),
        ('data', [('env', 'demo_envs', 'id on users, courses, terms'), ('mail', 'demo_mail', ''), ('snap', 'demo_snapshots', 'gzip JSON'), ('owned', 'all rows owned via FKs', '')]),
        ('external', [('mailer', 'mailer', 'demo → inbox, never SMTP')])],
        'edges': [('adm', 'c', '', 'solid'), ('adm', 'sw', '', 'solid'), ('adm', 'ib', '', 'solid'), ('c', 'svc', '', 'solid'), ('svc', 'seed', '', 'solid'), ('svc', 'own', 'delete_owned', 'solid'),
                  ('seed', 'owned', '', 'solid'), ('own', 'owned', 'by id only', 'solid'), ('svc', 'snap', '', 'solid'), ('mailer', 'mail', 'capture', 'dash'), ('sw', 'env', 'persona check', 'solid')]},
    'sequence': {'title': 'Switch to a persona and back', 'participants': [('p', 'Presenter'), ('r', 'routes/demo'), ('s', 'security'), ('d', 'users / audit_log')],
                 'steps': [('msg', 'p', 'r', 'POST /demo/switch (uid)'), ('msg', 'r', 'd', 'target.demo_env_id == env? (else 403)'), ('msg', 'r', 'd', 'audit demo_switch'),
                           ('msg', 'r', 's', 'login_session(persona) + presenter id, version, time'), ('reply', 'r', 'p', '303 → persona home (DEMO MODE banner)'),
                           ('msg', 'p', 'r', 'POST /demo/return'), ('msg', 'r', 'd', 'presenter still admin, same session_version, < 12 h?'), ('reply', 'r', 'p', '303 → /admin/demo')]},
    'tables': ['demo_envs', 'demo_mail', 'demo_snapshots'],
}

S['09-notifications-mail'] = {
    'component': {'title': 'Notifications, e-mail, reminders and the digest: components', 'lanes': [
        ('producers', [('ev', 'Events', 'invitation · release · feedback'), ('rem', 'automation.py', 'reminders'), ('dig', 'digest.py', 'daily digest')]),
        ('logic', [('notif', 'notifications.py / automation.notify', 'idempotent per key'), ('jobs', 'jobs.enqueue (RQ)', 'after commit')]),
        ('workers', [('w', 'worker.py scheduler + RQ', 'one job at a time'), ('mailer', 'mailer.py', 'build · send · capture')]),
        ('data', [('n', 'notifications', 'in-LMS'), ('el', 'email_log', 'never the body'), ('dm', 'demo_mail', 'demo only'), ('redis', 'Redis queue', 'job ids')]),
        ('external', [('smtp', 'Gmail SMTP', 'real accounts'), ('pit', 'Mailpit', 'laptop only')])],
        'edges': [('ev', 'notif', '', 'solid'), ('rem', 'notif', 'verified e-mail only', 'solid'), ('dig', 'jobs', '', 'solid'), ('notif', 'n', '', 'solid'), ('notif', 'jobs', 'e-mail job', 'solid'),
                  ('jobs', 'redis', '', 'solid'), ('w', 'redis', 'pop', 'solid'), ('w', 'mailer', '', 'solid'), ('mailer', 'el', '', 'solid'), ('mailer', 'dm', 'demo.example', 'dash'),
                  ('mailer', 'smtp', 'TLS', 'solid'), ('mailer', 'pit', 'local', 'dash')]},
    'sequence': {'title': 'A reminder that is also e-mailed', 'participants': [('s', 'worker scheduler'), ('a', 'automation'), ('d', 'notifications'), ('q', 'Redis (RQ)'), ('m', 'mailer'), ('x', 'Gmail SMTP')],
                 'steps': [('msg', 's', 'a', 'run() per course with reminders on'), ('msg', 'a', 'd', 'INSERT (kind, key, user) – unique, so never twice'),
                           ('alt', 'alt: already given → skip; address not verified → in the LMS only'), ('msg', 'a', 'q', "enqueue send_email(to, 'reminder')"),
                           ('msg', 's', 'm', 'worker pops the job'), ('msg', 'm', 'x', 'SMTP (allow-list; demo.example refused)'), ('msg', 'm', 'm', 'email_log: sent / failed / skipped')]},
    'tables': ['notifications', 'email_log', 'demo_mail', 'team_invites'],
}

S['10-deploy-backup'] = {
    'component': {'title': 'Release, deploy, backup and telemetry: components', 'lanes': [
        ('build', [('git', 'GitHub main', 'no AI trailer'), ('tests', 'pytest in Docker', ''), ('hub', 'Docker Hub', 'multi-arch tag')]),
        ('host', [('dep', '/root/deployXYZ.sh', 'backup · switch · health · rollback'), ('cron', '/etc/cron.d/agentic-se', 'backup · status · model'), ('nginx', 'nginx', 'TLS · nginx -t only')]),
        ('compose', [('app', 'app', ''), ('worker', 'worker', ''), ('db', 'db', 'pg_dump'), ('others', 'redis · llm · embed', '')]),
        ('files', [('bk', '/opt/agentic-se/backups', 'dumps'), ('st', '/opt/agentic-se/status', 'status.json (ro mount)'), ('env', '.env (600)', 'secrets, AI_KEY_KEK')])],
        'edges': [('git', 'tests', '', 'solid'), ('tests', 'hub', 'buildx --push', 'solid'), ('dep', 'hub', 'pull tag', 'solid'), ('dep', 'app', 'recreate', 'solid'), ('dep', 'worker', 'recreate', 'solid'),
                  ('dep', 'db', 'backup first', 'solid'), ('cron', 'bk', 'nightly', 'dash'), ('cron', 'st', 'every 10 s', 'dash'), ('st', 'app', 'read-only', 'dash'), ('dep', 'env', 'copy', 'dash')]},
    'sequence': {'title': 'A release', 'participants': [('c', 'Claude / operator'), ('h', 'Docker Hub'), ('s', 'deploy script'), ('d', 'db'), ('a', 'app + worker'), ('n', 'nginx')],
                 'steps': [('msg', 'c', 'c', 'tests pass · commit · push'), ('msg', 'c', 'h', 'buildx --push tag'), ('msg', 'c', 'd', 'DB-copy migration test (copy, migrate, start, compare, drop)'),
                           ('msg', 's', 'd', 'baseline + pg_dump (stop if empty)'), ('msg', 's', 's', 'copy .env, compose; set LMS_VERSION'), ('msg', 's', 'a', 'pull + recreate app, worker'),
                           ('alt', 'alt: not healthy within 90 s → previous tag, restore command printed'), ('msg', 's', 'n', 'nginx -t (no reload)'),
                           ('msg', 's', 'd', 'migration level · course-1 diff'), ('msg', 'c', 'a', 'smoke test on the public address · move latest')]},
    'tables': ['audit_log', 'settings'],
}

S['11-ai-orchestrator'] = {
    'component': {'title': 'The AI orchestrator: components', 'lanes': [
        ('caller', [('gw', 'gateway.run', 'facts · feature · role')]),
        ('orchestrator', [('cand', 'candidates()', 'pool → rank → ≤3'), ('score', 'score()', 'success × speed − empty + format'), ('run', 'run()', 'try loop 25 s'), ('note', 'note()', 'health + breaker')]),
        ('provider', [('pz', 'OpenRouter.priced_zero', ':free · every price 0'), ('zc', 'zero_cost()', 're-check each hop'), ('gen', 'generate()', 'max_price 0 · no fallback')]),
        ('data', [('models', 'model list (10 min cache)', 'GET /api/v1/models'), ('health', 'ai_model_health', 'ok · fail · empty · cooling'), ('usage', 'ai_usage', 'each attempt')]),
        ('external', [('ng', 'netguard.request', 'pinned IP · 443'), ('or', 'OpenRouter', 'chat/completions')])],
        'edges': [('gw', 'cand', '', 'solid'), ('cand', 'score', '', 'solid'), ('cand', 'pz', 'pool', 'solid'), ('pz', 'models', '', 'solid'), ('gw', 'run', '', 'solid'), ('run', 'zc', 'per hop', 'solid'),
                  ('run', 'gen', '', 'solid'), ('run', 'note', '', 'solid'), ('note', 'health', '', 'solid'), ('score', 'health', '', 'dash'), ('gen', 'ng', '', 'solid'), ('ng', 'or', 'TLS', 'solid'), ('gw', 'usage', '', 'dash')]},
    'sequence': {'title': 'The try loop: busy model → next model', 'participants': [('g', 'gateway'), ('o', 'orchestrator'), ('h', 'ai_model_health'), ('p', 'providers'), ('x', 'OpenRouter')],
                 'steps': [('msg', 'g', 'o', 'run(check, on_attempt)'), ('msg', 'o', 'h', 'candidates: A, C, B (A not cooling)'), ('msg', 'o', 'p', 'zero_cost(A)'),
                           ('msg', 'p', 'x', 'A (timeout ≤ 15 s)'), ('reply', 'x', 'p', '429 upstream'), ('msg', 'o', 'h', 'note(A, busy): cool 2 min → 4 → … 30'),
                           ('msg', 'o', 'p', 'zero_cost(C)'), ('msg', 'p', 'x', 'C'), ('reply', 'x', 'p', '200 JSON, usage.cost 0'), ('msg', 'o', 'o', 'check(): schema · ids · numbers'),
                           ('msg', 'o', 'h', 'note(C, ok, latency)'), ('reply', 'o', 'g', 'clean data, model C'), ('alt', 'alt: auth / quota / charge → stop at once; all fail → built-in text')]},
    'tables': ['ai_model_health', 'ai_usage', 'ai_connections'],
}

S['12-other-subsystems'] = {
    'component': {'title': 'Assignments, materials, discussions, AI Assessment: components', 'lanes': [
        ('actors', [('stu', 'Student', ''), ('fac', 'Faculty / TA', '')]),
        ('routes', [('task', '/student/task · /teacher/submission', 'submit · mark'), ('mat', '/materials', 'week pages'), ('disc', '/discussions', 'threads'), ('aiass', 'AI Assessment (orange)', 'answer · submission · batch')]),
        ('logic', [('logic', 'logic.py · grades.py', 'late · provisional'), ('ai', 'ai.py · batch.py · tasks.py', 'server model jobs'), ('m', 'materials.py', 'repo or course content')]),
        ('data', [('t', 'tasks · submissions · submission_files', ''), ('dt', 'threads · posts · announcements', ''), ('jobs', 'ai_jobs', 'queued · running · done')]),
        ('external', [('llm', 'llm (server)', 'draft or final mode'), ('up', '/data/uploads', 'files')])],
        'edges': [('stu', 'task', '', 'solid'), ('fac', 'task', '', 'solid'), ('stu', 'mat', '', 'solid'), ('stu', 'disc', '', 'solid'), ('fac', 'aiass', '', 'solid'), ('task', 'logic', '', 'solid'),
                  ('aiass', 'ai', 'job', 'solid'), ('mat', 'm', '', 'solid'), ('logic', 't', '', 'solid'), ('disc', 'dt', '', 'solid'), ('ai', 'jobs', '', 'solid'), ('ai', 'llm', '', 'dash'), ('task', 'up', 'files', 'dash')]},
    'sequence': {'title': 'AI Assessment of one written answer (draft mode)', 'participants': [('f', 'Faculty'), ('r', 'routes/manage'), ('j', 'ai_jobs'), ('w', 'worker'), ('l', 'llm')],
                 'steps': [('msg', 'f', 'r', 'POST /teacher/answer/{id}/ai'), ('msg', 'r', 'j', 'job queued (feature on?)'), ('msg', 'w', 'j', 'running'), ('msg', 'w', 'l', 'rubric check (JSON schema)'),
                           ('reply', 'l', 'w', 'points + feedback'), ('msg', 'w', 'j', 'done; answer.ai_points (draft)'), ('reply', 'r', 'f', 'progress circle → "Accept the AI score"'),
                           ('alt', 'alt: final mode (teacher chose it) → manual points set; still editable')]},
    'tables': ['tasks', 'submissions', 'submission_files', 'threads', 'posts', 'announcements', 'ai_jobs'],
}

S['00-hld'] = {
    'component': {'title': 'Queueing and messaging: the choice and the alternatives', 'lanes': [
        ('today', [('pg', 'PostgreSQL rows', 'the record: notifications, ai_jobs'), ('rq', 'Redis + RQ', 'carries job ids only'), ('wk', 'worker', 'one job at a time')]),
        ('next step', [('sl', 'PostgreSQL SKIP LOCKED / Redis Streams', 'heartbeats · retries · no new service')]),
        ('if many services', [('rmq', 'RabbitMQ', 'acks · dead-letter · priorities'), ('kafka', 'Kafka / Redpanda + outbox', 'event bus for many consumers')])],
        'edges': [('pg', 'rq', 'job id after commit', 'solid'), ('rq', 'wk', 'pop', 'solid'), ('rq', 'sl', 'when retries matter', 'dash'), ('sl', 'rmq', 'scale', 'dash'), ('sl', 'kafka', 'many consumers', 'dash')]},
}
