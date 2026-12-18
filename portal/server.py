#!/usr/bin/env python3
"""Course portal for "Industry Practices in Agentic Software Engineering".

One codebase, two ways to run:

1. Live portal (in the Docker image, or a repo checkout):
     course-portal                 # inside the image; listens on 0.0.0.0:8080
     python3 portal/server.py      # from a repo checkout
   Practice sets are checked in the browser; nothing is recorded.

2. Public course website (GitHub Pages, the course's front door):
     python3 portal/server.py --export docs
   Writes a static copy of the same site into docs/ (index.html, view/, files/, quiz/, datasets.html).
   Practice sets there work the same way.

Graded quizzes and practice sets 2-3 are NOT here: they are private and run only in the course LMS (lms/, LMS_URL).

Routes (live portal):
  /                      home: weeks, quizzes, datasets, figures
  /view/<path>.md        a Markdown file rendered as a page
  /files/<path>          any course file (PDF slides, datasets, scripts)
  /interactive/, /figures/, /assets/   figures and logos
  /datasets              every dataset in the course
  /quiz/<week>/set-1     a week's public practice set (e.g. /quiz/week-01/set-1; /quiz/week-01 opens it too)
  /journey/<week>        a week's step-by-step journey: spiral roadmap, one card at a time (weeks/week-NN/journey.json)

Env:  PORT (8080), COURSE_DIR (/course or the repo root)
Python standard library, plus the optional `markdown` package for nicer pages.
"""
import html
import json
import mimetypes
import os
import re
import shutil
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
COURSE_DIR = os.path.abspath(os.environ.get('COURSE_DIR') or (os.path.join(HERE, '..') if os.path.exists(os.path.join(HERE, '..', 'weeks')) else '/course'))
PORT = int(os.environ.get('PORT', '8080'))
REPO_URL = 'https://github.com/thinking-automata/industry-practices-agentic-se'
PAGES_URL = 'https://thinking-automata.github.io/industry-practices-agentic-se'
PAGES_BASE = '/industry-practices-agentic-se'
DOCKER_IMAGE = 'jahidularafat/agentic-se-course'
LMS_URL = 'https://orange-lms.62-171-148-12.sslip.io'
DATA_EXT = ('.csv', '.tsv', '.json', '.txt', '.xlsx')
SKIP_DATA = ('quiz.json', 'figure.json', 'journey.json', 'package.json', 'extensions.json', 'devcontainer.json')
SKIP_DIRS = {'.git', '.claude', 'node_modules', '__pycache__'}
# folders the static export writes into docs/ (cleaned before each export)
EXPORT_DIRS = ('view', 'files', 'quiz', 'journey')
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
    if kind == 'quiz':  # rel is 'week-01/set-1'
        return f'{b}/quiz/{rel.replace("/", "-")}.html' if static else f'/quiz/{rel}'
    if kind == 'datasets':
        return f'{b}/datasets.html' if static else '/datasets'
    if kind == 'journey':  # rel is 'week-01'
        return f'{b}/journey/{rel}.html' if static else f'/journey/{rel}'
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
           f'<a href="{url("home")}#weeks">Weeks</a><a href="{url("home")}#quizzes">Practice</a>'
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
            sets = [1] if os.path.exists(os.path.join(root, d, 'practice', 'set-1.json')) else []  # only set 1 is public
            journey = os.path.exists(os.path.join(root, d, 'journey.json'))
            out.append({'id': d, 'title': first_heading(readme), 'sets': sets, 'status': status, 'journey': journey})
    return out


def load_quiz(week, set_no=1):
    """A practice set (weeks/week-NN/practice/set-K.json). Graded quizzes are private and never loaded here."""
    if not re.fullmatch(r'week-\d{2}', week) or set_no != 1:  # sets 2-3 and graded quizzes are private (LMS only)
        return None
    path = os.path.join(COURSE_DIR, 'weeks', week, 'practice', f'set-{set_no}.json')
    if not os.path.exists(path):
        return None
    quiz = json.load(open(path, encoding='utf-8-sig'))
    if quiz.get('kind', 'practice') != 'practice':
        return None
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


def datasets():
    out = []
    for dirpath, dirs, files in os.walk(os.path.join(COURSE_DIR, 'weeks')):
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in SKIP_DIRS]
        for f in sorted(files):
            if f.endswith(DATA_EXT) and f not in SKIP_DATA and os.path.basename(dirpath) != 'practice':
                full = os.path.join(dirpath, f)
                out.append((os.path.relpath(full, COURSE_DIR), os.path.getsize(full)))
    return sorted(out)


def resolve_link(link, base, md_rel=''):
    """Address of a link written relative to the course folder `base` (a Markdown file's folder)."""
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
    return new + ('#' + anchor if anchor else '')


def rewrite_links(body_html, md_rel):
    base = os.path.dirname(md_rel)

    def fix(m):
        attr, link = m.group(1), m.group(2)
        if re.match(r'^(https?:|mailto:|#|/)', link):
            return m.group(0)
        return f'{attr}="{resolve_link(link, base, md_rel)}"'

    body_html = re.sub(r'(href|src)="([^"]+)"', fix, body_html)
    # READMEs link to the public website's figures and journeys; inside the site use the same site's copy
    body_html = re.sub(re.escape(PAGES_URL) + r'/journey/(week-\d{2})\.html', lambda m: url('journey', m.group(1)), body_html)
    return body_html.replace(PAGES_URL + '/interactive/', url('interactive'))


# ---------------- pages (shared by the live portal and the static export) ----------------

def render_home():
    ws = weeks()
    cards = ''.join(
        f'<div class="card"><b>{html.escape(w["title"])}</b> <span class="muted">· {w["status"]}</span><br>'
        + (f'<a href="{url("journey", w["id"])}"><b>Start here: journey</b></a> · ' if w['journey'] else '')
        + f'<a href="{url("view", "weeks/" + w["id"] + "/README.md")}">Open week</a>'
        + ''.join(f' · <a href="{url("quiz", w["id"] + "/set-" + str(n))}">Practice {n}</a>' for n in w['sets']) + '</div>' for w in ws)
    quizzes = ''.join(f'<li>{html.escape(w["title"])}: '
                      + ', '.join(f'<a href="{url("quiz", w["id"] + "/set-" + str(n))}">practice set {n}</a>' for n in w['sets']) + '</li>'
                      for w in ws if w['sets']) \
        or '<li class="muted">Practice sets appear here as each week is completed.</li>'
    quiz_note = ('<p class="note">Practice sets are checked in your browser and nothing is recorded. '
                 f'Your weekly quiz, more practice and your progress are in the <a href="{LMS_URL}">course LMS</a>.</p>')
    instructor = ''
    body = (
        '<h1>Industry Practices in Agentic Software Engineering</h1>'
        '<p class="lead">A 14-week, industry-led course for final-year CSE students, Department of CSE, MBSTU, with Orangebd.</p>'
        '<p>Built for graduates of 2028 and later. AI agents do most of the hands-on labour; students <b>brainstorm</b> with them, '
        '<b>understand</b> and <b>explain</b> what was produced, and <b>decide</b> what to keep. Every required tool is free.</p>'
        f'<p><a href="{url("interactive", "course-map.html")}"><img src="{url("figures", "course-map.svg")}" alt="Course map: click to open the interactive version"></a></p>'
        f'<p class="note"><b>Student and teacher login:</b> weekly quizzes, practice sets, home tasks and feedback are in the '
        f'<a href="{LMS_URL}">course LMS</a>.</p>'
        '<div class="start">'
        f'<div class="card"><h3>Students</h3>Start with the <a href="{url("journey", "week-01")}">Week 1 journey</a>: one small step at a time. '
        f'Set up with the <a href="{url("view", "docker/README.md")}">course image</a> (no installs beyond Docker or Codespaces), '
        f'then read the <a href="{url("view", "docs/agentic-toolchain.md")}">learning method</a> and the '
        f'<a href="{url("view", "policies/ai-tools-policy.md")}">AI tools policy</a>.</div>'
        f'<div class="card"><h3>Instructors</h3>Read the <a href="{url("view", "docs/course-overview.md")}">course overview</a>: outcomes, weekly plan and assessment. '
        f'Each complete week has a session plan, lab, homework, slides and practice sets. Weekly quizzes run in the '
        f'<a href="{LMS_URL}">course LMS</a>; see <a href="{url("view", "docs/assessments.md")}">assessments</a>.</div>'
        '</div>'
        f'<h2 id="weeks">Weeks</h2><div class="grid">{cards}</div>'
        f'<h2 id="quizzes">Practice sets</h2>{quiz_note}<ul>{quizzes}</ul>'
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
const QUIZ = __QUIZ__;   // a practice set: checked here in the browser, nothing is sent or recorded
function grade(quiz, answers) {
  let score = 0; const results = quiz.questions.map(q => { const c = answers[q.id] === q.answer; if (c) score++;
    return {id: q.id, correct: c, answer: q.answer, explanation: q.explanation || ''}; });
  const total = quiz.questions.length, percent = total ? Math.round(100 * score / total) : 0;
  return {score, total, percent, passed: percent >= (quiz.pass_mark || 60), results};
}
(function show(q) {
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
})(QUIZ);
document.getElementById('submit').addEventListener('click', () => {
  const answers = {};
  QUIZ.questions.forEach(q => { const c = document.querySelector(`input[name="${q.id}"]:checked`); if (c) answers[q.id] = +c.value; });
  const missing = QUIZ.questions.length - Object.keys(answers).length;
  if (missing && !confirm(`${missing} question(s) not answered. Check anyway?`)) return;
  const res = grade(QUIZ, answers);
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
    'practice: nothing was recorded. <a href="">Try again</a></div>';
  s.scrollIntoView({behavior: 'smooth'});
});
"""


def render_quiz(week, set_no=1):
    quiz = load_quiz(week, set_no)
    if not quiz:
        return None
    mode_note = ('<p class="note">Practice set: your answers are checked in your browser and nothing is recorded. '
                 f'Your weekly quiz runs in the <a href="{LMS_URL}">course LMS</a>.</p>')
    if quiz.get('skipped'):
        mode_note += f'<p class="note">{quiz["skipped"]} question(s) of other types (matching, ordering, written answers…) run only in the <a href="{LMS_URL}">course LMS</a>.</p>'
    js = QUIZ_JS.replace('__QUIZ__', json.dumps(quiz).replace('</', '<\\/'))
    body = (f'<h1 id="title">Practice set</h1><p class="muted" id="meta"></p>{mode_note}'
            f'<p class="muted"><a href="{url("view", "weeks/" + week + "/README.md")}">← Back to the week</a></p>'
            '<div id="qs"></div><p><button class="btn" id="submit">Check my answers</button></p><div id="score" class="card"></div>'
            f'<script>{js}</script>')
    return page(quiz.get('title', 'Practice set'), body)


def load_journey(week):
    """A week's journey (weeks/week-NN/journey.json, docs/journey-format.md) with every link resolved for this site."""
    if not re.fullmatch(r'week-\d{2}', week):
        return None
    path = os.path.join(COURSE_DIR, 'weeks', week, 'journey.json')
    if not os.path.exists(path):
        return None
    j = json.load(open(path, encoding='utf-8'))
    base = f'weeks/{week}'

    def addr(href):
        if href == 'lms:':
            return LMS_URL
        m = re.fullmatch(r'practice:(\d)', href)
        if m:
            return url('quiz', f'{week}/set-{m.group(1)}')
        if re.match(r'^https?://', href):
            return href
        return resolve_link(href, base)

    for m in j.get('milestones', []):
        for key in ('links', 'tabs'):
            m[key] = [dict(x, url=addr(x['href'])) for x in m.get(key, [])]
    j['more_url'] = addr(j.get('more_detail', 'README.md'))
    return j


def render_journey(week):
    j = load_journey(week)
    if not j:
        return None
    asset = lambda name: open(os.path.join(HERE, name), encoding='utf-8').read()
    data = json.dumps(j, ensure_ascii=False).replace('</', '<\\/')
    body = (f'<style>{asset("journey.css")}</style>'
            f'<h1>{html.escape(j.get("title", "Journey"))}</h1>'
            f'<p class="lead">{html.escape(j.get("intro", ""))}</p>'
            '<div id="journey"><noscript><p class="note">This page needs JavaScript. '
            f'Use the <a href="{html.escape(j["more_url"])}">week page</a> instead.</p></noscript></div>'
            f'<p class="jy-more muted">Want everything on one page? <a href="{html.escape(j["more_url"])}">More detail</a>'
            + (f' · <a href="{url("view", f"weeks/{week}/details.md")}">week details</a>'
               if os.path.exists(os.path.join(COURSE_DIR, 'weeks', week, 'details.md')) else '') + '</p>'
            f'<script>window.JOURNEY = {data};</script><script>{asset("journey.js")}</script>')
    return page(j.get('title', 'Journey'), body)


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
        path = parsed.path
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
        m = re.fullmatch(r'/quiz/(week-\d{2})(?:[/-]set-([1-3]))?(\.html)?', path)
        if m:
            out = render_quiz(m.group(1), int(m.group(2) or 1))
            return self.send(200, out) if out else self.not_found()
        m = re.fullmatch(r'/journey/(week-\d{2})(\.html)?', path)
        if m:
            out = render_journey(m.group(1))
            return self.send(200, out) if out else self.not_found()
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
        for n in w['sets']:
            write(os.path.join('quiz', f'{w["id"]}-set-{n}.html'), render_quiz(w['id'], n))
            n_quiz += 1
    n_journey = 0
    for w in weeks():
        if w['journey']:
            write(os.path.join('journey', f'{w["id"]}.html'), render_journey(w['id']))
            n_journey += 1
    print(f'exported {n_pages} pages, {n_files} files, {n_quiz} practice sets, {n_journey} journeys to {out_dir}')


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == '--export':
        export(sys.argv[2] if len(sys.argv) > 2 else os.path.join(COURSE_DIR, 'docs'))
        return
    print(f'Course portal: http://localhost:{PORT}  (course: {COURSE_DIR})', flush=True)
    ThreadingHTTPServer(('0.0.0.0', PORT), Handler).serve_forever()


if __name__ == '__main__':
    main()
