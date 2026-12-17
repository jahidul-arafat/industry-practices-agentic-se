#!/usr/bin/env python3
"""Course portal for "Industry Practices in Agentic Software Engineering".

One codebase, two ways to run:

1. Live portal (in the Docker image, or a repo checkout):
     course-portal                 # inside the image; listens on 0.0.0.0:8080
     python3 portal/server.py      # from a repo checkout
   Quizzes are GRADED: marked on the server (the answer key never reaches the browser),
   and every attempt is saved to $RESULTS_DIR/<week>.jsonl for the instructor (/results, /results.csv).

2. Public course website (GitHub Pages, the course's front door):
     python3 portal/server.py --export docs
   Writes a static copy of the same site into docs/ (index.html, view/, files/, quiz/, datasets.html).
   Quizzes there run in PRACTICE mode: checked in the browser, nothing recorded.

Routes (live portal):
  /                      home: weeks, quizzes, datasets, figures
  /view/<path>.md        a Markdown file rendered as a page
  /files/<path>          any course file (PDF slides, datasets, scripts)
  /interactive/, /figures/, /assets/   figures and logos
  /datasets              every dataset in the course
  /quiz/<week>           a week's MCQ quiz (e.g. /quiz/week-01)
  /results               instructor view of all quiz attempts (+ /results.csv)

Env:  PORT (8080), COURSE_DIR (/course or the repo root), RESULTS_DIR (/workspace/quiz-results),
      INSTRUCTOR_PIN (optional; if set, /results needs ?pin=<PIN>)
Python standard library, plus the optional `markdown` package for nicer pages.
"""
import csv
import html
import io
import json
import mimetypes
import os
import re
import shutil
import sys
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
COURSE_DIR = os.path.abspath(os.environ.get('COURSE_DIR') or (os.path.join(HERE, '..') if os.path.exists(os.path.join(HERE, '..', 'weeks')) else '/course'))
RESULTS_DIR = os.environ.get('RESULTS_DIR', '/workspace/quiz-results')
PORT = int(os.environ.get('PORT', '8080'))
PIN = os.environ.get('INSTRUCTOR_PIN', '')
REPO_URL = 'https://github.com/thinking-automata/industry-practices-agentic-se'
PAGES_URL = 'https://thinking-automata.github.io/industry-practices-agentic-se'
PAGES_BASE = '/industry-practices-agentic-se'
DOCKER_IMAGE = 'jahidularafat/agentic-se-course'
LMS_URL = 'https://agentic-se.62-171-148-12.sslip.io'
DATA_EXT = ('.csv', '.tsv', '.json', '.txt', '.xlsx')
SKIP_DATA = ('quiz.json', 'figure.json', 'package.json', 'extensions.json', 'devcontainer.json')
SKIP_DIRS = {'.git', '.claude', 'node_modules', '__pycache__'}
# folders the static export writes into docs/ (cleaned before each export)
EXPORT_DIRS = ('view', 'files', 'quiz')
# course folders whose non-Markdown files are published on the website
PUBLISH_DIRS = ('weeks', 'templates', 'policies', 'docker', 'tools', 'portal', '.devcontainer')

MODE = {'static': False, 'base': ''}

try:
    import markdown as _md

    def render_md(text):
        return _md.markdown(text, extensions=['tables', 'fenced_code', 'toc', 'sane_lists'])
except ImportError:  # minimal fallback: readable, not pretty
    def render_md(text):
        return '<pre style="white-space:pre-wrap">' + html.escape(text) + '</pre>'


def q(path):
    return urllib.parse.quote(path)


def url(kind, rel=''):
    """Address of a page or file, for the live portal or the static website."""
    b, static = MODE['base'], MODE['static']
    if kind == 'home':
        return b + '/'
    if kind == 'view':  # rel is a .md path
        return f'{b}/view/{q(rel[:-3])}.html' if static else f'/view/{q(rel)}'
    if kind == 'raw':
        return f'{REPO_URL}/blob/main/{q(rel)}' if static else f'/files/{q(rel)}'
    if kind == 'file':
        return f'{b}/files/{q(rel)}'
    if kind in ('interactive', 'figures', 'assets'):
        return f'{b}/{kind}/{q(rel)}'
    if kind == 'quiz':
        return f'{b}/quiz/{rel}.html' if static else f'/quiz/{rel}'
    if kind == 'datasets':
        return f'{b}/datasets.html' if static else '/datasets'
    raise ValueError(kind)


CSS = """
:root{color-scheme:light;--bg:#EEF0F2;--paper:#FFFFFF;--fg:#22262B;--muted:#5C636B;--line:#C5CAD0;--accent:#1F3A5F;--ok:#2F6B3A;--bad:#8B2A2A;--card:#F8F9FA;--serif:Georgia,"Times New Roman",serif}
*{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 -apple-system,"Segoe UI",Arial,sans-serif}
.brandbar{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:10px 24px;background:var(--paper);border-bottom:1px solid var(--line)}
.brandbar img{height:40px;width:auto} .brandbar .mbstu{display:flex;align-items:center;gap:10px;font-family:var(--serif);color:var(--muted);font-size:15px}
nav{display:flex;gap:20px;flex-wrap:wrap;padding:8px 24px;border-bottom:1px solid var(--line);background:var(--card)}
nav a{color:var(--fg);text-decoration:none;font-size:15px} nav a:hover{color:var(--accent);text-decoration:underline}
main{max-width:960px;margin:24px auto;padding:28px 36px;background:var(--paper);border:1px solid var(--line)}
@media (max-width:700px){main{margin:0;padding:18px 16px;border:0}.brandbar img{height:30px}}
h1,h2,h3{font-family:var(--serif);font-weight:normal;color:var(--fg)} h1{font-size:28px;border-bottom:1px solid var(--line);padding-bottom:8px} h2{font-size:22px;margin-top:28px}
a{color:var(--accent)}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:15px} th,td{border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:6px 10px;text-align:left;vertical-align:top}
th{font-weight:600;background:var(--card)} code,pre{background:var(--card);border:1px solid #E1E4E8} code{padding:0 4px} pre{padding:12px;overflow:auto}
img{max-width:100%} .card{background:var(--card);border:1px solid var(--line);padding:14px 16px;margin:12px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.muted{color:var(--muted)} .btn{display:inline-block;background:var(--accent);color:#fff;border:0;padding:9px 18px;cursor:pointer;text-decoration:none;font-size:15px}
.btn.secondary{background:var(--paper);color:var(--accent);border:1px solid var(--accent)}
.lead{font-size:18px} .start{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px;margin:18px 0}
.start .card h3{margin:0 0 6px;font-size:19px}
.note{border-left:3px solid var(--accent);background:var(--card);padding:10px 14px;margin:14px 0}
.q{border-top:1px solid var(--line);padding:14px 0;margin:6px 0} .q h3{margin:0 0 8px;font-size:18px}
.opt{display:block;padding:7px 10px;border:1px solid var(--line);margin:6px 0;cursor:pointer;background:var(--paper)}
.opt input{margin-right:8px} .right{border:2px solid var(--ok);background:#EEF5EF} .wrong{border:2px solid var(--bad);background:#F7EDED}
.expl{margin-top:8px;padding:8px 12px;border-left:3px solid var(--accent);background:var(--card);font-size:15px}
input[type=text]{padding:7px;border:1px solid var(--line);background:var(--paper);color:var(--fg);width:100%;max-width:320px}
.score{font-family:var(--serif);font-size:30px}
footer{max-width:960px;margin:0 auto 30px;padding:0 36px;color:var(--muted);font-size:14px}
"""


def page(title, body):
    nav = (f'<a href="{url("home")}">Home</a><a href="{url("view", "docs/course-overview.md")}">Course</a>'
           f'<a href="{url("home")}#weeks">Weeks</a><a href="{url("home")}#quizzes">Quizzes</a>'
           f'<a href="{url("datasets")}">Datasets</a><a href="{url("interactive")}">Figures</a>'
           f'<a href="{url("view", "docker/README.md")}">Course image</a><a href="{LMS_URL}">Login</a><a href="{REPO_URL}">GitHub</a>')
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><link rel="icon" href="{url("assets", "mbstu-logo.png")}"><style>{CSS}</style></head><body>
<div class="brandbar"><span class="mbstu"><img src="{url("assets", "mbstu-logo.png")}" alt="MBSTU logo">Department of CSE, MBSTU</span><img src="{url("assets", "orangebd-logo.png")}" alt="Orangebd logo"></div>
<nav>{nav}</nav>
<main>{body}</main>
<footer>Industry Practices in Agentic Software Engineering · Department of CSE, MBSTU, with Orangebd · <a href="{REPO_URL}">source on GitHub</a></footer></body></html>"""


def safe_path(rel):
    path = os.path.abspath(os.path.join(COURSE_DIR, urllib.parse.unquote(rel)))
    if not path.startswith(COURSE_DIR + os.sep) and path != COURSE_DIR:
        return None
    return path


def first_heading(path):
    try:
        for line in open(path, encoding='utf-8'):
            if line.startswith('# '):
                return line[2:].strip()
    except OSError:
        pass
    return os.path.basename(os.path.dirname(path))


def weeks():
    root = os.path.join(COURSE_DIR, 'weeks')
    out = []
    for d in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        readme = os.path.join(root, d, 'README.md')
        if os.path.exists(readme):
            text = open(readme, encoding='utf-8').read()
            status = 'Outline' if ('is an outline' in text or 'Status:** outline' in text) else 'Ready'
            out.append({'id': d, 'title': first_heading(readme), 'quiz': os.path.exists(os.path.join(root, d, 'quiz.json')), 'status': status})
    return out


def load_quiz(week):
    if not re.fullmatch(r'week-\d{2}', week):
        return None
    path = os.path.join(COURSE_DIR, 'weeks', week, 'quiz.json')
    if not os.path.exists(path):
        return None
    quiz = json.load(open(path, encoding='utf-8-sig'))
    # format v2 (docs/quiz-format.md) has more question types; this page shows single choice and true/false,
    # the other types run in the LMS
    kept = []
    for qq in quiz.get('questions', []):
        t = qq.get('type', 'single')
        if t == 'single':
            kept.append(qq)
        elif t == 'true_false':
            kept.append(dict(qq, options=['True', 'False'], answer=0 if qq.get('answer') else 1))
    quiz['skipped'] = len(quiz.get('questions', [])) - len(kept)
    quiz['questions'] = kept
    return quiz


def public_quiz(quiz):
    public = {k: v for k, v in quiz.items() if k != 'questions'}
    public['questions'] = [{k: v for k, v in qq.items() if k not in ('answer', 'explanation')} for qq in quiz['questions']]
    return public


def grade(quiz, answers):
    results, score = [], 0
    for qq in quiz['questions']:
        chosen = answers.get(qq['id'])
        correct = isinstance(chosen, int) and chosen == qq['answer']
        score += 1 if correct else 0
        results.append({'id': qq['id'], 'correct': correct, 'answer': qq['answer'], 'explanation': qq.get('explanation', '')})
    total = len(quiz['questions'])
    percent = round(100 * score / total) if total else 0
    return {'score': score, 'total': total, 'percent': percent, 'passed': percent >= quiz.get('pass_mark', 60), 'results': results}


def datasets():
    out = []
    for dirpath, dirs, files in os.walk(os.path.join(COURSE_DIR, 'weeks')):
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in SKIP_DIRS]
        for f in sorted(files):
            if f.endswith(DATA_EXT) and f not in SKIP_DATA and os.path.basename(dirpath) != 'practice':
                full = os.path.join(dirpath, f)
                out.append((os.path.relpath(full, COURSE_DIR), os.path.getsize(full)))
    return sorted(out)


def rewrite_links(body_html, md_rel):
    base = os.path.dirname(md_rel)

    def fix(m):
        attr, link = m.group(1), m.group(2)
        if re.match(r'^(https?:|mailto:|#|/)', link):
            return m.group(0)
        path, _, anchor = link.partition('#')
        target = os.path.normpath(os.path.join(base, path)) if path else md_rel
        full = os.path.join(COURSE_DIR, target)
        if os.path.isdir(full):
            target = os.path.join(target, 'README.md') if os.path.exists(os.path.join(full, 'README.md')) else target
        if target.endswith('.md'):
            new = url('view', target)
        elif target.startswith(('docs/interactive/', 'docs/figures/', 'docs/assets/')):
            kind, _, rest = target[len('docs/'):].partition('/')
            new = url(kind, rest)
        elif os.path.isdir(os.path.join(COURSE_DIR, target)):
            new = f'{REPO_URL}/tree/main/{q(target)}'
        else:
            new = url('file', target)
        return f'{attr}="{new}' + ('#' + anchor if anchor else '') + '"'

    body_html = re.sub(r'(href|src)="([^"]+)"', fix, body_html)
    # README figures link to the public interactive pages; inside the site use the same site's copy
    return body_html.replace(PAGES_URL + '/interactive/', url('interactive'))


# ---------------- pages (shared by the live portal and the static export) ----------------

def render_home():
    ws = weeks()
    cards = ''.join(
        f'<div class="card"><b>{html.escape(w["title"])}</b> <span class="muted">· {w["status"]}</span><br>'
        f'<a href="{url("view", "weeks/" + w["id"] + "/README.md")}">Open week</a>'
        + (f' · <a href="{url("quiz", w["id"])}">Quiz</a>' if w['quiz'] else '') + '</div>' for w in ws)
    quizzes = ''.join(f'<li><a href="{url("quiz", w["id"])}">{html.escape(w["title"])}</a></li>' for w in ws if w['quiz']) \
        or '<li class="muted">Quizzes appear here as each week is completed.</li>'
    if MODE['static']:
        quiz_note = ('<p class="note">On this website quizzes run in <b>practice mode</b>: your answers are checked in your browser and nothing is recorded. '
                     f'For <b>graded</b> quizzes, your instructor runs the course portal from the <a href="{url("view", "docker/README.md")}">course image</a>.</p>')
        instructor = ''
    else:
        quiz_note = '<p class="note">Quizzes here are <b>graded</b>: answers are marked by this portal and saved for your instructor.</p>'
        instructor = '<li><a href="/results">Instructor: quiz results</a></li>'
    body = (
        '<h1>Industry Practices in Agentic Software Engineering</h1>'
        '<p class="lead">A 14-week, industry-led course for final-year CSE students, Department of CSE, MBSTU, with Orangebd.</p>'
        '<p>Built for graduates of 2028 and later. AI agents do most of the hands-on labour; students <b>brainstorm</b> with them, '
        '<b>understand</b> and <b>explain</b> what was produced, and <b>decide</b> what to keep. Every required tool is free.</p>'
        f'<p><a href="{url("interactive", "course-map.html")}"><img src="{url("figures", "course-map.svg")}" alt="Course map: click to open the interactive version"></a></p>'
        f'<p class="note"><b>Student and teacher login:</b> graded quizzes, practice sets, home tasks and feedback are in the '
        f'<a href="{LMS_URL}">course LMS</a>.</p>'
        '<div class="start">'
        f'<div class="card"><h3>Students</h3>Start with <a href="{url("view", "weeks/week-01/README.md")}">Week 1</a>. '
        f'Set up with the <a href="{url("view", "docker/README.md")}">course image</a> (no installs beyond Docker or Codespaces), '
        f'then read the <a href="{url("view", "docs/agentic-toolchain.md")}">learning method</a> and the '
        f'<a href="{url("view", "policies/ai-tools-policy.md")}">AI tools policy</a>.</div>'
        f'<div class="card"><h3>Instructors</h3>Read the <a href="{url("view", "docs/course-overview.md")}">course overview</a>: outcomes, weekly plan and assessment. '
        f'Each complete week has a session plan, lab, homework, slides and a quiz. Run graded quizzes with '
        f'<code>docker run -p 8080:8080 {DOCKER_IMAGE} course-portal</code>.</div>'
        '</div>'
        f'<h2 id="weeks">Weeks</h2><div class="grid">{cards}</div>'
        f'<h2 id="quizzes">Quizzes</h2>{quiz_note}<ul>{quizzes}</ul>'
        '<h2>Everything else</h2><ul>'
        f'<li><a href="{url("datasets")}">All datasets</a></li>'
        f'<li><a href="{url("interactive")}">All interactive figures</a></li>'
        f'<li><a href="{url("view", "docs/claude-code-free-models.md")}">Claude Code with free models (optional)</a></li>'
        f'<li><a href="{url("view", "docs/quiz-format.md")}">Quiz format (for instructors)</a></li>'
        f'<li><a href="{LMS_URL}">Student and teacher login (LMS)</a></li>'
        f'<li><a href="{REPO_URL}">Source repository on GitHub</a></li>{instructor}</ul>')
    return page('Industry Practices in Agentic Software Engineering', body)


def render_view(full):
    md_rel = os.path.relpath(full, COURSE_DIR)
    text = open(full, encoding='utf-8').read()
    body = rewrite_links(render_md(text), md_rel)
    crumbs = f'<p class="muted">{html.escape(md_rel)} · <a href="{url("raw", md_rel)}">source</a></p>'
    return page(first_heading(full), crumbs + body)


def render_datasets():
    rows = ''.join(f'<tr><td><a href="{url("file", p)}">{html.escape(p)}</a></td><td>{size:,} bytes</td></tr>' for p, size in datasets())
    body = ('<h1>Datasets</h1><p class="muted">Every data file used in the labs and homework. All sample data is fictional and anonymised. '
            'Inside the course image they are under <code>/course</code>.</p>'
            f'<table><tr><th>File</th><th>Size</th></tr>{rows or "<tr><td colspan=2>None yet</td></tr>"}</table>')
    return page('Datasets', body)


QUIZ_JS = r"""
const WEEK = __WEEK__;
const STATIC_QUIZ = __STATIC__;   // full quiz (practice mode) or null (graded by the server)
let QUIZ = null;
function grade(quiz, answers) {
  let score = 0; const results = quiz.questions.map(q => { const c = answers[q.id] === q.answer; if (c) score++;
    return {id: q.id, correct: c, answer: q.answer, explanation: q.explanation || ''}; });
  const total = quiz.questions.length, percent = total ? Math.round(100 * score / total) : 0;
  return {score, total, percent, passed: percent >= (quiz.pass_mark || 60), results};
}
function show(q) {
  QUIZ = q;
  document.getElementById('title').textContent = q.title;
  document.getElementById('meta').textContent = `${q.questions.length} questions` + (q.time_limit_minutes ? ` · suggested time ${q.time_limit_minutes} min` : '') + (q.pass_mark ? ` · pass mark ${q.pass_mark}%` : '');
  const box = document.getElementById('qs');
  q.questions.forEach((qq, i) => {
    const d = document.createElement('div'); d.className = 'q'; d.id = 'q_' + qq.id;
    const h = document.createElement('h3'); h.textContent = `${i + 1}. ${qq.question}`; d.appendChild(h);
    if (qq.co || qq.topic) { const m = document.createElement('div'); m.className = 'muted'; m.textContent = [qq.co, qq.topic].filter(Boolean).join(' · '); d.appendChild(m); }
    qq.options.forEach((o, j) => {
      const l = document.createElement('label'); l.className = 'opt'; l.id = `o_${qq.id}_${j}`;
      const inp = document.createElement('input'); inp.type = 'radio'; inp.name = qq.id; inp.value = j;
      l.appendChild(inp); l.appendChild(document.createTextNode(o)); d.appendChild(l);
    });
    box.appendChild(d);
  });
}
if (STATIC_QUIZ) show(STATIC_QUIZ); else fetch(`/api/quiz/${WEEK}`).then(r => r.json()).then(show);
document.getElementById('submit').addEventListener('click', async () => {
  const name = document.getElementById('name').value.trim(), sid = document.getElementById('sid').value.trim();
  if (!STATIC_QUIZ && (!name || !sid)) { alert('Please enter your name and student ID.'); return; }
  const answers = {};
  QUIZ.questions.forEach(q => { const c = document.querySelector(`input[name="${q.id}"]:checked`); if (c) answers[q.id] = +c.value; });
  const missing = QUIZ.questions.length - Object.keys(answers).length;
  if (missing && !confirm(`${missing} question(s) not answered. Submit anyway?`)) return;
  let res;
  if (STATIC_QUIZ) res = grade(STATIC_QUIZ, answers);
  else { const r = await fetch(`/api/quiz/${WEEK}/submit`, {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify({name, student_id: sid, answers})}); res = await r.json(); }
  document.querySelectorAll('input[type=radio]').forEach(i => i.disabled = true);
  document.getElementById('submit').style.display = 'none';
  res.results.forEach(x => {
    const chosen = answers[x.id];
    const right = document.getElementById(`o_${x.id}_${x.answer}`); if (right) right.classList.add('right');
    if (chosen !== undefined && chosen !== x.answer) { const w = document.getElementById(`o_${x.id}_${chosen}`); if (w) w.classList.add('wrong'); }
    const e = document.createElement('div'); e.className = 'expl';
    e.textContent = (x.correct ? '✔ Correct. ' : (chosen === undefined ? '— Not answered. ' : '✘ Not quite. ')) + x.explanation;
    document.getElementById('q_' + x.id).appendChild(e);
  });
  const s = document.getElementById('score');
  s.innerHTML = `<div class="score">${res.score} / ${res.total} (${res.percent}%)</div><div>${res.passed ? 'Passed' : 'Not passed yet'} · ` +
    (STATIC_QUIZ ? 'practice mode: nothing was recorded. <a href="">Try again</a></div>' : 'your attempt was saved.</div>');
  s.scrollIntoView({behavior: 'smooth'});
});
"""


def render_quiz(week):
    quiz = load_quiz(week)
    if not quiz:
        return None
    static = MODE['static']
    mode_note = ('<p class="note">Practice mode: answers are checked in your browser and nothing is recorded. '
                 'Graded quizzes run in the course portal your instructor starts from the course image.</p>') if static else \
                '<p class="note">Graded quiz: enter your name and student ID. Your attempt is saved for your instructor.</p>'
    who = '' if static else ('<div class="card"><label>Name<br><input type="text" id="name" autocomplete="name"></label><br>'
                             '<label>Student ID<br><input type="text" id="sid"></label></div>')
    hidden = '<input type="hidden" id="name" value=""><input type="hidden" id="sid" value="">' if static else ''
    js = QUIZ_JS.replace('__WEEK__', json.dumps(week)).replace('__STATIC__', json.dumps(quiz).replace('</', '<\\/') if static else 'null')
    if quiz.get('skipped'):
        mode_note += f'<p class="note">{quiz["skipped"]} question(s) of other types (matching, ordering, written answers…) run only in the <a href="{LMS_URL}">course LMS</a>.</p>'
    body = (f'<h1 id="title">Quiz</h1><p class="muted" id="meta"></p>{mode_note}{who}{hidden}'
            f'<p class="muted"><a href="{url("view", "weeks/" + week + "/README.md")}">← Back to the week</a></p>'
            '<div id="qs"></div><p><button class="btn" id="submit">Submit and see my score</button></p><div id="score" class="card"></div>'
            f'<script>{js}</script>')
    return page(quiz.get('title', 'Quiz'), body)


# ---------------- live portal ----------------

class Handler(BaseHTTPRequestHandler):
    server_version = 'AgenticSECourse/1.1'

    def send(self, code, body, ctype='text/html; charset=utf-8', extra=None):
        data = body.encode('utf-8') if isinstance(body, str) else body
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('X-Content-Type-Options', 'nosniff')
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def not_found(self):
        self.send(404, page('Not found', f'<h1>Not found</h1><p><a href="{url("home")}">Back to the course</a></p>'))

    def log_message(self, fmt, *args):
        sys.stderr.write('%s %s\n' % (self.address_string(), fmt % args))

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path, query = parsed.path, urllib.parse.parse_qs(parsed.query)
        if path in ('/', '/index.html'):
            return self.send(200, render_home())
        if path.startswith('/view/'):
            full = safe_path(path[len('/view/'):])
            if not full or not full.endswith('.md') or not os.path.isfile(full):
                return self.not_found()
            return self.send(200, render_view(full))
        if path.startswith('/files/'):
            return self.file(safe_path(path[len('/files/'):]))
        for kind in ('interactive', 'figures', 'assets'):
            if path in (f'/{kind}', f'/{kind}/'):
                return self.file(safe_path(f'docs/{kind}/index.html'))
            if path.startswith(f'/{kind}/'):
                return self.file(safe_path(f'docs/{kind}/' + path[len(kind) + 2:]))
        if path in ('/datasets', '/datasets.html'):
            return self.send(200, render_datasets())
        m = re.fullmatch(r'/quiz/(week-\d{2})(\.html)?', path)
        if m:
            out = render_quiz(m.group(1))
            return self.send(200, out) if out else self.not_found()
        m = re.fullmatch(r'/api/quiz/(week-\d{2})', path)
        if m:
            quiz = load_quiz(m.group(1))
            return self.send(200, json.dumps(public_quiz(quiz)), 'application/json') if quiz else self.not_found()
        if path in ('/results', '/results.csv'):
            if PIN and query.get('pin', [''])[0] != PIN:
                return self.send(403, page('Instructor only', '<h1>Instructor only</h1><p>Add <code>?pin=…</code> to the address.</p>'))
            return self.results(csv_out=path.endswith('.csv'))
        if path == '/healthz':
            return self.send(200, 'ok', 'text/plain')
        return self.not_found()

    def file(self, full):
        if not full or not os.path.isfile(full):
            return self.not_found()
        ctype = mimetypes.guess_type(full)[0] or 'application/octet-stream'
        if full.endswith(('.md', '.py', '.sh', '.ps1', '.tsv', '.csv', '.txt', '.tex', '.yml', '.yaml')):
            ctype = 'text/plain; charset=utf-8'
        elif full.endswith('.json'):
            ctype = 'application/json'
        self.send(200, open(full, 'rb').read(), ctype)

    def results(self, csv_out):
        rows = []
        if os.path.isdir(RESULTS_DIR):
            for f in sorted(os.listdir(RESULTS_DIR)):
                if f.endswith('.jsonl'):
                    for line in open(os.path.join(RESULTS_DIR, f), encoding='utf-8'):
                        try:
                            rows.append(json.loads(line))
                        except ValueError:
                            pass
        if csv_out:
            buf = io.StringIO()
            w = csv.writer(buf)
            w.writerow(['time', 'week', 'name', 'student_id', 'score', 'total', 'percent', 'passed'])
            for r in rows:
                w.writerow([r['time'], r['week'], r['name'], r['student_id'], r['score'], r['total'], r['percent'], r['passed']])
            return self.send(200, buf.getvalue(), 'text/csv; charset=utf-8', {'Content-Disposition': 'attachment; filename="quiz-results.csv"'})
        trs = ''.join(f'<tr><td>{html.escape(r["time"])}</td><td>{r["week"]}</td><td>{html.escape(r["name"])}</td><td>{html.escape(r["student_id"])}</td>'
                      f'<td>{r["score"]}/{r["total"]}</td><td>{r["percent"]}%</td></tr>' for r in rows)
        pin_q = f'?pin={q(PIN)}' if PIN else ''
        body = (f'<h1>Quiz results</h1><p class="muted">Saved in {html.escape(RESULTS_DIR)}. <a href="/results.csv{pin_q}">Download CSV</a></p>'
                f'<table><tr><th>Time</th><th>Week</th><th>Name</th><th>Student ID</th><th>Score</th><th>%</th></tr>{trs or "<tr><td colspan=6>No attempts yet</td></tr>"}</table>')
        self.send(200, page('Quiz results', body))

    def do_POST(self):
        m = re.fullmatch(r'/api/quiz/(week-\d{2})/submit', urllib.parse.urlparse(self.path).path)
        quiz = load_quiz(m.group(1)) if m else None
        if not quiz:
            return self.not_found()
        try:
            length = min(int(self.headers.get('Content-Length', '0')), 100_000)
            data = json.loads(self.rfile.read(length) or b'{}')
        except ValueError:
            return self.send(400, json.dumps({'error': 'bad request'}), 'application/json')
        answers = data.get('answers') or {}
        res = grade(quiz, answers)
        record = {'time': time.strftime('%Y-%m-%d %H:%M:%S'), 'week': m.group(1), 'name': str(data.get('name', ''))[:100],
                  'student_id': str(data.get('student_id', ''))[:50], 'score': res['score'], 'total': res['total'],
                  'percent': res['percent'], 'passed': res['passed'], 'answers': {k: v for k, v in answers.items() if isinstance(v, int)}}
        try:
            os.makedirs(RESULTS_DIR, exist_ok=True)
            with open(os.path.join(RESULTS_DIR, f'{m.group(1)}.jsonl'), 'a', encoding='utf-8') as fh:
                fh.write(json.dumps(record) + '\n')
        except OSError as e:
            sys.stderr.write(f'could not save result: {e}\n')
        self.send(200, json.dumps(res), 'application/json')


# ---------------- static export (GitHub Pages) ----------------

def export(out_dir):
    MODE.update(static=True, base=PAGES_BASE)
    out_dir = os.path.abspath(out_dir)
    for d in EXPORT_DIRS:
        shutil.rmtree(os.path.join(out_dir, d), ignore_errors=True)
    n_pages = n_files = n_quiz = 0

    def write(rel, text):
        path = os.path.join(out_dir, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, 'w', encoding='utf-8').write(text)

    write('index.html', render_home())
    write('datasets.html', render_datasets())
    write('404.html', page('Not found', f'<h1>Page not found</h1><p><a href="{url("home")}">Go to the course home page</a></p>'))
    for dirpath, dirs, files in os.walk(COURSE_DIR):
        rel_dir = os.path.relpath(dirpath, COURSE_DIR)
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not (rel_dir == 'docs' and d in EXPORT_DIRS + ('interactive', 'figures', 'assets'))]
        for f in files:
            full = os.path.join(dirpath, f)
            rel = os.path.relpath(full, COURSE_DIR)
            if f.endswith('.md'):
                write(os.path.join('view', rel[:-3] + '.html'), render_view(full))
                n_pages += 1
            elif rel.split(os.sep)[0] in PUBLISH_DIRS:
                dest = os.path.join(out_dir, 'files', rel)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                shutil.copy2(full, dest)
                n_files += 1
    for w in weeks():
        if w['quiz']:
            write(os.path.join('quiz', w['id'] + '.html'), render_quiz(w['id']))
            n_quiz += 1
    print(f'exported {n_pages} pages, {n_files} files, {n_quiz} quizzes to {out_dir}')


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == '--export':
        export(sys.argv[2] if len(sys.argv) > 2 else os.path.join(COURSE_DIR, 'docs'))
        return
    print(f'Course portal: http://localhost:{PORT}  (course: {COURSE_DIR}, results: {RESULTS_DIR})', flush=True)
    ThreadingHTTPServer(('0.0.0.0', PORT), Handler).serve_forever()


if __name__ == '__main__':
    main()
