#!/usr/bin/env python3
"""Course portal for "Industry Practices in Agentic Software Engineering".

Serves the whole course from the Docker image (or a repo checkout):
  /                      home: weeks, quizzes, datasets, figures
  /view/<path>           a Markdown file rendered as a page
  /files/<path>          any course file (PDF slides, datasets, scripts)
  /interactive/<file>    the interactive figures
  /datasets              every dataset in the course
  /quiz/<week>           a week's MCQ quiz (e.g. /quiz/week-01)
  /results               instructor view of all quiz attempts (+ /results.csv)

Quizzes are marked on the server, so the answer key never reaches the browser.
Every attempt is appended to $RESULTS_DIR/<week>.jsonl.

Run:  course-portal            (inside the image; listens on 0.0.0.0:8080)
      python3 portal/server.py (from a repo checkout)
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
import sys
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
COURSE_DIR = os.path.abspath(os.environ.get('COURSE_DIR') or (os.path.join(HERE, '..') if os.path.exists(os.path.join(HERE, '..', 'weeks')) else '/course'))
RESULTS_DIR = os.environ.get('RESULTS_DIR', '/workspace/quiz-results')
PORT = int(os.environ.get('PORT', '8080'))
PIN = os.environ.get('INSTRUCTOR_PIN', '')
DATA_EXT = ('.csv', '.tsv', '.json', '.txt', '.xlsx')
SKIP_DATA = ('quiz.json', 'figure.json', 'package.json', 'extensions.json', 'devcontainer.json')

try:
    import markdown as _md

    def render_md(text):
        return _md.markdown(text, extensions=['tables', 'fenced_code', 'toc', 'sane_lists'])
except ImportError:  # minimal fallback: readable, not pretty
    def render_md(text):
        return '<pre style="white-space:pre-wrap">' + html.escape(text) + '</pre>'

CSS = """
:root{color-scheme:light;--bg:#EEF0F2;--paper:#FFFFFF;--fg:#22262B;--muted:#5C636B;--line:#C5CAD0;--accent:#1F3A5F;--ok:#2F6B3A;--bad:#8B2A2A;--card:#F8F9FA;--serif:Georgia,"Times New Roman",serif}
*{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 -apple-system,"Segoe UI",Arial,sans-serif}
.brandbar{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:10px 24px;background:var(--paper);border-bottom:1px solid var(--line)}
.brandbar img{height:40px;width:auto} .brandbar .mbstu{display:flex;align-items:center;gap:10px;font-family:var(--serif);color:var(--muted);font-size:15px}
nav{display:flex;gap:20px;flex-wrap:wrap;padding:8px 24px;border-bottom:1px solid var(--line);background:var(--card)}
nav a{color:var(--fg);text-decoration:none;font-size:15px} nav a:hover{color:var(--accent);text-decoration:underline}
main{max-width:960px;margin:24px auto;padding:28px 36px;background:var(--paper);border:1px solid var(--line)}
h1,h2,h3{font-family:var(--serif);font-weight:normal;color:var(--fg)} h1{font-size:28px;border-bottom:1px solid var(--line);padding-bottom:8px} h2{font-size:22px;margin-top:28px}
a{color:var(--accent)}
table{border-collapse:collapse;width:100%;margin:12px 0;font-size:15px} th,td{border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:6px 10px;text-align:left;vertical-align:top}
th{font-weight:600;background:var(--card)} code,pre{background:var(--card);border:1px solid #E1E4E8} code{padding:0 4px} pre{padding:12px;overflow:auto}
img{max-width:100%} .card{background:var(--card);border:1px solid var(--line);padding:14px 16px;margin:12px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.muted{color:var(--muted)} .btn{display:inline-block;background:var(--accent);color:#fff;border:0;padding:9px 18px;cursor:pointer;text-decoration:none;font-size:15px}
.q{border-top:1px solid var(--line);padding:14px 0;margin:6px 0} .q h3{margin:0 0 8px;font-size:18px}
.opt{display:block;padding:7px 10px;border:1px solid var(--line);margin:6px 0;cursor:pointer;background:var(--paper)}
.opt input{margin-right:8px} .right{border:2px solid var(--ok);background:#EEF5EF} .wrong{border:2px solid var(--bad);background:#F7EDED}
.expl{margin-top:8px;padding:8px 12px;border-left:3px solid var(--accent);background:var(--card);font-size:15px}
input[type=text]{padding:7px;border:1px solid var(--line);background:var(--paper);color:var(--fg);width:100%;max-width:320px}
.score{font-family:var(--serif);font-size:30px}
"""


def page(title, body):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><style>{CSS}</style></head><body>
<div class="brandbar"><span class="mbstu"><img src="/assets/mbstu-logo.png" alt="MBSTU logo">Department of CSE, MBSTU</span><img src="/assets/orangebd-logo.png" alt="Orangebd logo"></div>
<nav><a href="/">Home</a><a href="/view/README.md">Course</a><a href="/#weeks">Weeks</a><a href="/#quizzes">Quizzes</a><a href="/datasets">Datasets</a><a href="/interactive/">Figures</a></nav>
<main>{body}</main></body></html>"""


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
            out.append({'id': d, 'title': first_heading(readme), 'quiz': os.path.exists(os.path.join(root, d, 'quiz.json'))})
    return out


def load_quiz(week):
    if not re.fullmatch(r'week-\d{2}', week):
        return None
    path = os.path.join(COURSE_DIR, 'weeks', week, 'quiz.json')
    if not os.path.exists(path):
        return None
    return json.load(open(path, encoding='utf-8'))


def datasets():
    out = []
    for dirpath, dirs, files in os.walk(os.path.join(COURSE_DIR, 'weeks')):
        dirs[:] = [d for d in dirs if not d.startswith('.') and d != 'node_modules']
        for f in sorted(files):
            if f.endswith(DATA_EXT) and f not in SKIP_DATA:
                full = os.path.join(dirpath, f)
                out.append((os.path.relpath(full, COURSE_DIR), os.path.getsize(full)))
    return sorted(out)


def rewrite_links(body_html, md_rel):
    base = os.path.dirname(md_rel)

    def fix(m):
        attr, url = m.group(1), m.group(2)
        if re.match(r'^(https?:|mailto:|#|/)', url):
            return m.group(0)
        path, _, anchor = url.partition('#')
        target = os.path.normpath(os.path.join(base, path)) if path else md_rel
        full = os.path.join(COURSE_DIR, target)
        if os.path.isdir(full):
            target = os.path.join(target, 'README.md')
        if target.endswith('.md'):
            new = '/view/' + urllib.parse.quote(target)
        elif target.startswith('docs/interactive/'):
            new = '/interactive/' + urllib.parse.quote(target[len('docs/interactive/'):])
        else:
            new = '/files/' + urllib.parse.quote(target)
        return f'{attr}="{new}' + ('#' + anchor if anchor else '') + '"'

    body_html = re.sub(r'(href|src)="([^"]+)"', fix, body_html)
    # README figures link to GitHub Pages; inside the image, open the local interactive copy instead
    return body_html.replace('https://thinking-automata.github.io/industry-practices-agentic-se/interactive/', '/interactive/')


QUIZ_JS = r"""
const WEEK = __WEEK__;
let QUIZ = null;
fetch(`/api/quiz/${WEEK}`).then(r => r.json()).then(q => {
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
});
document.getElementById('submit').addEventListener('click', async () => {
  const name = document.getElementById('name').value.trim(), sid = document.getElementById('sid').value.trim();
  if (!name || !sid) { alert('Please enter your name and student ID.'); return; }
  const answers = {};
  QUIZ.questions.forEach(q => { const c = document.querySelector(`input[name="${q.id}"]:checked`); if (c) answers[q.id] = +c.value; });
  const missing = QUIZ.questions.length - Object.keys(answers).length;
  if (missing && !confirm(`${missing} question(s) not answered. Submit anyway?`)) return;
  const r = await fetch(`/api/quiz/${WEEK}/submit`, {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify({name, student_id: sid, answers})});
  const res = await r.json();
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
  s.innerHTML = `<div class="score">${res.score} / ${res.total} (${res.percent}%)</div><div>${res.passed ? 'Passed' : 'Not passed yet'} · your attempt was saved.</div>`;
  s.scrollIntoView({behavior: 'smooth'});
});
"""


class Handler(BaseHTTPRequestHandler):
    server_version = 'AgenticSECourse/1.0'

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
        self.send(404, page('Not found', '<h1>Not found</h1><p><a href="/">Back to the course</a></p>'))

    def log_message(self, fmt, *args):
        sys.stderr.write('%s %s\n' % (self.address_string(), fmt % args))

    # ---------- GET ----------
    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        path, query = url.path, urllib.parse.parse_qs(url.query)
        if path == '/':
            return self.home()
        if path.startswith('/view/'):
            return self.view(path[len('/view/'):])
        if path.startswith('/files/'):
            return self.file(safe_path(path[len('/files/'):]))
        if path in ('/interactive', '/interactive/'):
            return self.file(safe_path('docs/index.html'), rewrite_index=True)
        if path.startswith('/interactive/'):
            return self.file(safe_path('docs/interactive/' + path[len('/interactive/'):]))
        if path.startswith('/assets/'):
            return self.file(safe_path('docs/assets/' + path[len('/assets/'):]))
        if path == '/datasets':
            return self.datasets_page()
        m = re.fullmatch(r'/quiz/(week-\d{2})', path)
        if m:
            return self.quiz_page(m.group(1))
        m = re.fullmatch(r'/api/quiz/(week-\d{2})', path)
        if m:
            q = load_quiz(m.group(1))
            if not q:
                return self.not_found()
            public = {k: v for k, v in q.items() if k != 'questions'}
            public['questions'] = [{k: v for k, v in qq.items() if k not in ('answer', 'explanation')} for qq in q['questions']]
            return self.send(200, json.dumps(public), 'application/json')
        if path in ('/results', '/results.csv'):
            if PIN and query.get('pin', [''])[0] != PIN:
                return self.send(403, page('Instructor only', '<h1>Instructor only</h1><p>Add <code>?pin=…</code> to the address.</p>'))
            return self.results(csv_out=path.endswith('.csv'))
        if path == '/healthz':
            return self.send(200, 'ok', 'text/plain')
        return self.not_found()

    def home(self):
        ws = weeks()
        cards = ''.join(f'<div class="card"><b>{html.escape(w["title"])}</b><br><a href="/view/weeks/{w["id"]}/README.md">Open week</a>'
                        + (f' · <a href="/quiz/{w["id"]}">Take the quiz</a>' if w['quiz'] else '') + '</div>' for w in ws)
        quizzes = ''.join(f'<li><a href="/quiz/{w["id"]}">{html.escape(w["title"])}</a></li>' for w in ws if w['quiz']) or '<li class="muted">No quizzes yet.</li>'
        body = (f'<h1>Industry Practices in Agentic Software Engineering</h1>'
                f'<p class="muted">Everything for the course is inside this container: materials, exercises, homework, datasets, figures and quizzes. Course image: {html.escape(os.environ.get("COURSE_WEEK", "local"))}.</p>'
                '<p><a class="btn" href="/view/README.md">Read the course overview</a></p>'
                f'<h2 id="quizzes">Quizzes</h2><ul>{quizzes}</ul>'
                f'<h2 id="weeks">Weeks</h2><div class="grid">{cards}</div>'
                '<h2>More</h2><ul><li><a href="/datasets">All datasets</a></li><li><a href="/interactive/">Interactive figures</a></li>'
                '<li><a href="/view/docs/agentic-toolchain.md">Learning method and free AI toolchain</a></li>'
                '<li><a href="/view/policies/ai-tools-policy.md">AI tools policy</a></li><li><a href="/view/docker/README.md">Using this course image</a></li>'
                '<li><a href="/results">Instructor: quiz results</a></li></ul>')
        self.send(200, page('Agentic SE course', body))

    def view(self, rel):
        full = safe_path(rel)
        if not full or not full.endswith('.md') or not os.path.isfile(full):
            return self.not_found()
        md_rel = os.path.relpath(full, COURSE_DIR)
        text = open(full, encoding='utf-8').read()
        body = rewrite_links(render_md(text), md_rel)
        crumbs = f'<p class="muted">{html.escape(md_rel)} · <a href="/files/{urllib.parse.quote(md_rel)}">raw</a></p>'
        self.send(200, page(first_heading(full), crumbs + body))

    def file(self, full, rewrite_index=False):
        if not full or not os.path.isfile(full):
            return self.not_found()
        ctype = mimetypes.guess_type(full)[0] or 'application/octet-stream'
        if full.endswith(('.md', '.py', '.sh', '.ps1', '.tsv', '.csv', '.txt', '.tex', '.json', '.yml', '.yaml')):
            ctype = 'text/plain; charset=utf-8' if not full.endswith('.json') else 'application/json'
        data = open(full, 'rb').read()
        if rewrite_index:
            data = data.replace(b'href="interactive/', b'href="/interactive/')
        self.send(200, data, ctype)

    def datasets_page(self):
        rows = ''.join(f'<tr><td><a href="/files/{urllib.parse.quote(p)}">{html.escape(p)}</a></td><td>{size:,} bytes</td></tr>' for p, size in datasets())
        body = '<h1>Datasets</h1><p class="muted">Every data file used in the labs and homework. All sample data is fictional and anonymised.</p>' \
               f'<table><tr><th>File</th><th>Size</th></tr>{rows or "<tr><td colspan=2>None yet</td></tr>"}</table>'
        self.send(200, page('Datasets', body))

    def quiz_page(self, week):
        if not load_quiz(week):
            return self.not_found()
        body = ('<h1 id="title">Quiz</h1><p class="muted" id="meta"></p>'
                '<div class="card"><label>Name<br><input type="text" id="name" autocomplete="name"></label><br>'
                '<label>Student ID<br><input type="text" id="sid"></label></div>'
                '<div id="qs"></div><p><button class="btn" id="submit">Submit and see my score</button></p><div id="score" class="card"></div>'
                f'<script>{QUIZ_JS.replace("__WEEK__", json.dumps(week))}</script>')
        self.send(200, page('Quiz', body))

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
        pin_q = f'?pin={urllib.parse.quote(PIN)}' if PIN else ''
        body = (f'<h1>Quiz results</h1><p class="muted">Saved in {html.escape(RESULTS_DIR)}. <a href="/results.csv{pin_q}">Download CSV</a></p>'
                f'<table><tr><th>Time</th><th>Week</th><th>Name</th><th>Student ID</th><th>Score</th><th>%</th></tr>{trs or "<tr><td colspan=6>No attempts yet</td></tr>"}</table>')
        self.send(200, page('Quiz results', body))

    # ---------- POST ----------
    def do_POST(self):
        m = re.fullmatch(r'/api/quiz/(week-\d{2})/submit', urllib.parse.urlparse(self.path).path)
        if not m:
            return self.not_found()
        week = m.group(1)
        quiz = load_quiz(week)
        if not quiz:
            return self.not_found()
        try:
            length = min(int(self.headers.get('Content-Length', '0')), 100_000)
            data = json.loads(self.rfile.read(length) or b'{}')
        except ValueError:
            return self.send(400, json.dumps({'error': 'bad request'}), 'application/json')
        answers = data.get('answers') or {}
        results, score = [], 0
        for q in quiz['questions']:
            chosen = answers.get(q['id'])
            correct = isinstance(chosen, int) and chosen == q['answer']
            score += 1 if correct else 0
            results.append({'id': q['id'], 'correct': correct, 'answer': q['answer'], 'explanation': q.get('explanation', '')})
        total = len(quiz['questions'])
        percent = round(100 * score / total) if total else 0
        passed = percent >= quiz.get('pass_mark', 60)
        record = {'time': time.strftime('%Y-%m-%d %H:%M:%S'), 'week': week, 'name': str(data.get('name', ''))[:100],
                  'student_id': str(data.get('student_id', ''))[:50], 'score': score, 'total': total, 'percent': percent,
                  'passed': passed, 'answers': {k: v for k, v in answers.items() if isinstance(v, int)}}
        try:
            os.makedirs(RESULTS_DIR, exist_ok=True)
            with open(os.path.join(RESULTS_DIR, f'{week}.jsonl'), 'a', encoding='utf-8') as fh:
                fh.write(json.dumps(record) + '\n')
        except OSError as e:
            sys.stderr.write(f'could not save result: {e}\n')
        self.send(200, json.dumps({'score': score, 'total': total, 'percent': percent, 'passed': passed, 'results': results}), 'application/json')


def main():
    print(f'Course portal: http://localhost:{PORT}  (course: {COURSE_DIR}, results: {RESULTS_DIR})', flush=True)
    ThreadingHTTPServer(('0.0.0.0', PORT), Handler).serve_forever()


if __name__ == '__main__':
    main()
