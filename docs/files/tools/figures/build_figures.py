#!/usr/bin/env python3
"""Build the interactive figures for every README.

Each figure is described by a spec (title, lanes, clickable nodes, edges).
For each spec this script writes:
  docs/interactive/<slug>.html   self-contained interactive page (served by GitHub Pages)
  docs/figures/<slug>.svg        static preview shown in the README
and inserts a clickable preview into the README between
  <!-- figure:start --> and <!-- figure:end -->

Specs come from two places:
  1. built in below: the course map and the outline weeks (from WEEKS)
  2. any figure.json next to a README (used for complete weeks), e.g. weeks/week-01/stream-b/figure.json

figure.json format:
{
  "title": "...", "subtitle": "...",
  "lanes": ["Lane 1", "Lane 2"],
  "nodes": [{"id": "a", "lane": 0, "col": 0, "label": "Short label", "detail": "Shown when clicked.",
             "link": "relative/path/from/the/README.md", "kind": "a|b|gate|ai|evidence"}],
  "edges": [["a", "b"], ["b", "c", "optional label"]]
}

Usage: python3 tools/figures/build_figures.py        (run from anywhere)
Standard library only.
"""
import html
import json
import os
import re
import textwrap

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
REPO_URL = 'https://github.com/thinking-automata/industry-practices-agentic-se'
PAGES_URL = 'https://thinking-automata.github.io/industry-practices-agentic-se'

# Layout
LANE_LABEL_W = 150
COL_W = 170
NODE_W = 146
NODE_H = 64
LANE_H = 104
TOP = 70
PAD = 20

# Plain academic palette: light ash background, greyscale boxes, one quiet navy accent. No orange, no dark mode.
KIND_COLOURS = {  # fill, stroke, dash
    'a': ('#FFFFFF', '#2B3138', ''),
    'b': ('#E4E8ED', '#1F3A5F', ''),
    'ai': ('#F4F5F7', '#5C636B', '5 3'),
    'gate': ('#FFFFFF', '#1F3A5F', ''),
    'evidence': ('#ECEEF0', '#8A9199', '2 3'),
}
SERIF = 'Georgia, \'Times New Roman\', serif'

# Outline weeks: (week, stream A topic, stream B lab, event, deliverable, gate)
WEEKS = [
    (1, 'How industry really works', 'Team formation; tool and AI agent setup', None, 'Team charter; setup check', None),
    (2, 'Thinking before building', 'Interviews; AI-grouped themes; issues board', None, 'Problem canvas v1; issues', None),
    (3, 'Design thinking I: empathise and define', 'Personas and journey maps with the agent', None, 'Two personas; one journey map', None),
    (4, 'As-is analysis', 'BPMN 2.0 as-is model, drafted with the agent', 'Visits: teams 1-3', 'As-is BPMN with pain points', None),
    (5, 'Industry standards', 'As-is review with mentor', None, 'Gate 1 submission', 'Gate 1: 15%'),
    (6, 'To-be design', 'To-be BPMN; user stories with the agent', None, 'To-be BPMN; user stories', None),
    (7, 'Design thinking II: ideate, prototype, test', 'Prototype with Lovable (free plan)', 'Visits: teams 4-6', 'Lovable prototype', None),
    (8, 'From process to product', 'User testing of the prototype', None, 'Gate 2 submission', 'Gate 2: 20%'),
    (9, 'Project management and Scrum', 'Sprint 1 planning; agent lab I: spec first', None, 'Sprint 1 backlog', None),
    (10, 'Team dynamics and conflict', 'Sprint review and retro; agent lab II', 'Visits: teams 7-9', 'Retro notes; charter update', None),
    (11, 'Quality and responsible practice', 'Sprint 2; agent lab III: release', None, 'Gate 3 submission', 'Gate 3: 20%'),
    (12, 'Industry trends', 'Accessibility fixes; docs with the agent', 'Visits: remaining teams', 'Accessibility fixes; user guide', None),
    (13, 'Presenting and careers', 'Demo rehearsal; individual vivas', None, 'Demo script; viva', None),
    (14, 'Wrap-up', 'Demo Day with judges', None, 'Live demo; final release', 'Gate 4: 25%'),
]


def course_map_spec():
    lanes = ['Weeks 1-7 · Stream A', 'Weeks 1-7 · Stream B', 'Weeks 8-14 · Stream A', 'Weeks 8-14 · Stream B']
    nodes, edges = [], []
    for (n, a, b, ev, deliv, gate) in WEEKS:
        half = 0 if n <= 7 else 2
        col = (n - 1) % 7
        link = f'weeks/week-{n:02d}/'
        nodes.append({'id': f'a{n}', 'lane': half, 'col': col, 'kind': 'a', 'label': f'W{n} · {a}',
                      'detail': f'Week {n}, Stream A (Shamim Hossain, 2 h): {a}. Non-technical teaching; exercises done with an AI assistant, then students explain and critique.',
                      'link': link})
        detail = f'Week {n}, Stream B (Orangebd experts, 1 h + mentor): {b}. Team deliverable: {deliv}.'
        if ev:
            detail += f' {ev}.'
        if gate:
            detail += f' {gate}.'
        nodes.append({'id': f'b{n}', 'lane': half + 1, 'col': col, 'kind': 'gate' if gate else 'b',
                      'label': f'W{n} · {b}' + (f' · {gate}' if gate else ''), 'detail': detail, 'link': link})
        edges.append([f'a{n}', f'b{n}'])
        if n not in (7, 14):
            edges.append([f'b{n}', f'b{n + 1}'])
    edges.append(['b7', 'a8', 'continues'])
    return {
        'slug': 'course-map', 'readme': 'README.md',
        'title': 'Course map: 14 weeks, two streams',
        'subtitle': 'Click a week to see what happens in Stream A (think) and Stream B (build), and open that week. Orange = Stream A, blue = Stream B, gold = gate.',
        'lanes': lanes, 'nodes': nodes, 'edges': edges,
    }


def week_spec(n, a, b, ev, deliv, gate):
    link_self = './'
    nodes = [
        {'id': 'a1', 'lane': 0, 'col': 0, 'kind': 'a', 'label': a,
         'detail': f'Stream A session (2 h, Shamim Hossain): {a}. Teaching is non-technical, with a real Orangebd case.', 'link': link_self},
        {'id': 'a2', 'lane': 0, 'col': 1, 'kind': 'ai', 'label': 'AI-assisted group exercise',
         'detail': 'Groups brainstorm or map with an AI chat assistant instead of paper or whiteboards.', 'link': '../../docs/agentic-toolchain.md'},
        {'id': 'a3', 'lane': 0, 'col': 2, 'kind': 'a', 'label': 'Explain and critique',
         'detail': 'Each group explains the AI output in its own words and names at least one weakness.', 'link': '../../docs/agentic-toolchain.md'},
        {'id': 'b1', 'lane': 1, 'col': 0, 'kind': 'b', 'label': b,
         'detail': f'Stream B lab (1 h + mentor check-in, Orangebd experts): {b}.' + (f' {ev}.' if ev else ''), 'link': link_self},
        {'id': 'b2', 'lane': 1, 'col': 1, 'kind': 'ai', 'label': 'Agent does the work',
         'detail': 'GitHub Copilot (Track 1) or the local Ollama agent (Track 2) produces the draft, on a branch.', 'link': '../../docs/agentic-toolchain.md'},
        {'id': 'b3', 'lane': 1, 'col': 2, 'kind': 'b', 'label': 'Inspect, explain, improve',
         'detail': 'Students read every change, explain it, and fix at least one weakness before merging.', 'link': '../../docs/agentic-toolchain.md'},
        {'id': 'e1', 'lane': 2, 'col': 0, 'kind': 'evidence', 'label': deliv,
         'detail': f'Team deliverable this week: {deliv}.', 'link': link_self},
        {'id': 'e2', 'lane': 2, 'col': 1, 'kind': 'evidence', 'label': 'AI usage log row',
         'detail': 'Every AI session used for project work is logged: tool, purpose, accepted, changed, how checked.', 'link': '../../templates/ai-usage-log.md'},
    ]
    edges = [['a1', 'a2'], ['a2', 'a3'], ['a3', 'b1', 'apply'], ['b1', 'b2'], ['b2', 'b3'], ['b3', 'e1'], ['e1', 'e2']]
    if gate:
        nodes.append({'id': 'g', 'lane': 2, 'col': 2, 'kind': 'gate', 'label': gate,
                      'detail': f'{gate} of the course mark. See Assessment in the course overview.', 'link': '../../docs/course-overview.md#assessment'})
        edges.append(['e2', 'g'])
    return {
        'slug': f'week-{n:02d}', 'readme': f'weeks/week-{n:02d}/README.md',
        'title': f'Week {n}: {a}',
        'subtitle': 'Click any step. Every task follows Ask → Inspect → Explain → Challenge and improve → Log.',
        'lanes': ['Stream A · think', 'Stream B · build', 'Evidence'], 'nodes': nodes, 'edges': edges,
    }


def collect_specs():
    specs = [course_map_spec()]
    for (n, a, b, ev, deliv, gate) in WEEKS:
        week_dir = os.path.join(ROOT, f'weeks/week-{n:02d}')
        # complete weeks provide their own figure.json; then the generated outline figure is skipped
        # Weeks 1-2 are complete weeks: their sessions add figure.json files; never touch them here
        if n > 2 and not os.path.exists(os.path.join(week_dir, 'figure.json')):
            specs.append(week_spec(n, a, b, ev, deliv, gate))
    for dirpath, _dirs, files in os.walk(os.path.join(ROOT, 'weeks')):
        if 'figure.json' in files and 'README.md' in files:
            rel_dir = os.path.relpath(dirpath, ROOT)
            spec = json.load(open(os.path.join(dirpath, 'figure.json'), encoding='utf-8'))
            spec['slug'] = rel_dir.replace(os.sep, '-').replace('weeks-', '', 1)
            spec['readme'] = os.path.join(rel_dir, 'README.md')
            specs.append(spec)
    return specs


def wrap(label, width=21, max_lines=3):
    lines = textwrap.wrap(label, width) or ['']
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1][: width - 1] + '…'
    return lines


def geometry(spec):
    cols = max(n['col'] for n in spec['nodes']) + 1
    width = LANE_LABEL_W + cols * COL_W + PAD
    height = TOP + len(spec['lanes']) * LANE_H + PAD
    pos = {}
    for n in spec['nodes']:
        x = LANE_LABEL_W + n['col'] * COL_W + (COL_W - NODE_W) / 2
        y = TOP + n['lane'] * LANE_H + (LANE_H - NODE_H) / 2
        pos[n['id']] = (x, y)
    return width, height, pos


def edge_path(p1, p2):
    (x1, y1), (x2, y2) = p1, p2
    if abs(y1 - y2) < 1:  # same lane: left to right
        a = (x1 + NODE_W, y1 + NODE_H / 2) if x2 > x1 else (x1, y1 + NODE_H / 2)
        b = (x2, y2 + NODE_H / 2) if x2 > x1 else (x2 + NODE_W, y2 + NODE_H / 2)
        return f'M{a[0]:.0f},{a[1]:.0f} L{b[0]:.0f},{b[1]:.0f}', ((a[0] + b[0]) / 2, a[1] - 6)
    # different lanes: leave from bottom (or top), elbow
    down = y2 > y1
    a = (x1 + NODE_W / 2, y1 + (NODE_H if down else 0))
    b = (x2 + NODE_W / 2, y2 + (0 if down else NODE_H))
    midy = (a[1] + b[1]) / 2
    return (f'M{a[0]:.0f},{a[1]:.0f} L{a[0]:.0f},{midy:.0f} L{b[0]:.0f},{midy:.0f} L{b[0]:.0f},{b[1]:.0f}',
            ((a[0] + b[0]) / 2 + 4, midy - 4))


def static_svg(spec):
    width, height, pos = geometry(spec)
    e = html.escape
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height + 34}" width="{width}" height="{height + 34}" font-family="Arial, Helvetica, sans-serif">',
           '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#888"/></marker></defs>',
           f'<rect width="{width}" height="{height + 34}" fill="#EEF0F2"/>',
           f'<text x="{PAD}" y="34" font-size="20" font-family="{SERIF}" fill="#22262B">{e(spec["title"])}</text>',
           f'<line x1="{PAD}" y1="46" x2="{width - PAD}" y2="46" stroke="#C5CAD0" stroke-width="1"/>']
    for i, lane in enumerate(spec['lanes']):
        y = TOP + i * LANE_H
        out.append(f'<rect x="8" y="{y + 4}" width="{width - 16}" height="{LANE_H - 8}" rx="2" fill="{"#F4F5F7" if i % 2 else "#F8F9FA"}" stroke="#D5D9DE" stroke-width="0.8"/>')
        for j, line in enumerate(wrap(lane, 18, 2)):
            out.append(f'<text x="{PAD}" y="{y + LANE_H / 2 - 4 + j * 15}" font-size="12.5" font-style="italic" font-family="{SERIF}" fill="#4A5158">{e(line)}</text>')
    for edge in spec['edges']:
        d, (lx, ly) = edge_path(pos[edge[0]], pos[edge[1]])
        out.append(f'<path d="{d}" fill="none" stroke="#7A828B" stroke-width="1.3" marker-end="url(#arr)"/>')
        if len(edge) > 2:
            out.append(f'<text x="{lx:.0f}" y="{ly:.0f}" font-size="11" fill="#777" text-anchor="middle">{e(edge[2])}</text>')
    for n in spec['nodes']:
        x, y = pos[n['id']]
        fill, stroke, dash = KIND_COLOURS.get(n.get('kind', 'b'), KIND_COLOURS['b'])
        sw = '2.4' if n.get('kind') == 'gate' else '1.3'
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ''
        out.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{NODE_W}" height="{NODE_H}" rx="3" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash_attr}/>')
        lines = wrap(n['label'])
        y0 = y + NODE_H / 2 - (len(lines) - 1) * 7.5 + 4.5
        for j, line in enumerate(lines):
            out.append(f'<text x="{x + NODE_W / 2:.0f}" y="{y0 + j * 15:.0f}" font-size="12.5" fill="#22262B" text-anchor="middle">{e(line)}</text>')
    out.append(f'<line x1="{PAD}" y1="{height + 4}" x2="{width - PAD}" y2="{height + 4}" stroke="#C5CAD0" stroke-width="1"/>')
    out.append(f'<text x="{width / 2:.0f}" y="{height + 24}" font-size="13.5" font-family="{SERIF}" font-style="italic" fill="#1F3A5F" text-anchor="middle">Click the figure to open the interactive version →</text>')
    out.append('</svg>')
    return '\n'.join(out)


HTML_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root { color-scheme: light; --bg:#EEF0F2; --fg:#22262B; --muted:#5C636B; --line:#C5CAD0; --lane1:#F8F9FA; --lane2:#F4F5F7; --panel:#FFFFFF; --edge:#7A828B;
  --a-fill:#FFFFFF; --a-stroke:#2B3138; --b-fill:#E4E8ED; --b-stroke:#1F3A5F; --ai-fill:#F4F5F7; --ai-stroke:#5C636B;
  --gate-fill:#FFFFFF; --gate-stroke:#1F3A5F; --ev-fill:#ECEEF0; --ev-stroke:#8A9199; --focus:#1F3A5F;
  --serif: Georgia, "Times New Roman", serif; }
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--fg); font:15px/1.55 -apple-system, "Segoe UI", Arial, sans-serif; }
.brandbar { display:flex; align-items:center; justify-content:space-between; gap:16px; padding:12px 20px; border-bottom:1px solid var(--line); background:var(--panel); }
.brandbar img { height:38px; width:auto; } .brandbar .mbstu { display:flex; align-items:center; gap:10px; font-family:var(--serif); color:var(--muted); font-size:14px; }
header { padding:18px 20px 8px; border-bottom:1px solid var(--line); margin:0 20px; padding-left:0; padding-right:0; }
h1 { font-family:var(--serif); font-weight:normal; font-size:24px; margin:0 0 4px; }
.sub { color:var(--muted); margin:0; }
.wrap { display:grid; grid-template-columns:minmax(0,1fr) 320px; gap:16px; padding:12px 20px 24px; }
@media (max-width: 860px) { .wrap { grid-template-columns:1fr; } }
.canvas { overflow-x:auto; border:1px solid var(--line); background:var(--panel); }
svg text { fill:var(--fg); }
.lane-label { font-style:italic; font-family:var(--serif); fill:var(--muted); font-size:12.5px; }
.node { cursor:pointer; outline:none; }
.node rect { stroke-width:1.3; }
.node:hover rect, .node:focus rect { stroke-width:2.4; }
.node.sel rect { stroke:var(--focus); stroke-width:3; }
.node text { font-size:12.5px; pointer-events:none; }
.k-a rect { fill:var(--a-fill); stroke:var(--a-stroke); } .k-b rect { fill:var(--b-fill); stroke:var(--b-stroke); }
.k-ai rect { fill:var(--ai-fill); stroke:var(--ai-stroke); stroke-dasharray:5 3; } .k-gate rect { fill:var(--gate-fill); stroke:var(--gate-stroke); stroke-width:2.4; }
.k-evidence rect { fill:var(--ev-fill); stroke:var(--ev-stroke); stroke-dasharray:2 3; }
.edge { fill:none; stroke:var(--edge); stroke-width:1.3; } .edge.hi { stroke:var(--focus); stroke-width:2.4; }
.elabel { font-size:11px; fill:var(--muted); }
aside { background:var(--panel); border:1px solid var(--line); padding:16px; align-self:start; position:sticky; top:12px; }
aside h2 { font-family:var(--serif); font-weight:normal; font-size:18px; margin:0 0 8px; } aside p { margin:0 0 12px; }
aside a { color:var(--focus); }
.legend { display:flex; flex-wrap:wrap; gap:10px; padding:0 20px; color:var(--muted); font-size:13px; }
.sw { display:inline-block; width:12px; height:12px; margin-right:5px; vertical-align:-1px; border:1.5px solid; }
.hint { color:var(--muted); font-size:13px; }
footer { padding:0 20px 20px; color:var(--muted); font-size:13px; }
footer a { color:inherit; }
</style>
</head>
<body>
<div class="brandbar"><span class="mbstu"><img src="../assets/mbstu-logo.png" alt="MBSTU logo">Department of CSE, MBSTU</span><img src="../assets/orangebd-logo.png" alt="Orangebd logo"></div>
<header><h1>__TITLE__</h1><p class="sub">__SUBTITLE__</p></header>
<div class="legend">
  <span><span class="sw" style="background:var(--a-fill);border-color:var(--a-stroke)"></span>Stream A · think</span>
  <span><span class="sw" style="background:var(--b-fill);border-color:var(--b-stroke)"></span>Stream B · build</span>
  <span><span class="sw" style="background:var(--ai-fill);border-color:var(--ai-stroke)"></span>AI does the work</span>
  <span><span class="sw" style="background:var(--gate-fill);border-color:var(--gate-stroke)"></span>Gate</span>
  <span><span class="sw" style="background:var(--ev-fill);border-color:var(--ev-stroke)"></span>Evidence</span>
</div>
<div class="wrap">
  <div class="canvas"><svg id="fig" role="img" aria-label="__TITLE__"></svg></div>
  <aside id="panel" aria-live="polite"><h2>Click a step</h2><p class="hint">Select any box to see what happens there. Use Tab and Enter with the keyboard.</p></aside>
</div>
<footer>Source: <a href="__README_URL__">__README__</a> in the course repository. Generated by tools/figures/build_figures.py.</footer>
<script>
const SPEC = __SPEC__;
const G = __GEOM__;
const NS = "http://www.w3.org/2000/svg";
const svg = document.getElementById("fig");
svg.setAttribute("viewBox", `0 0 ${G.width} ${G.height}`);
svg.setAttribute("width", G.width); svg.setAttribute("height", G.height);
function el(tag, attrs, parent) { const n = document.createElementNS(NS, tag); for (const k in attrs) n.setAttribute(k, attrs[k]); (parent||svg).appendChild(n); return n; }
const defs = el("defs", {}); const m = el("marker", {id:"arr", viewBox:"0 0 10 10", refX:9, refY:5, markerWidth:7, markerHeight:7, orient:"auto-start-reverse"}, defs);
el("path", {d:"M0,0 L10,5 L0,10 z", fill:"#888"}, m);
SPEC.lanes.forEach((lane, i) => {
  const y = G.top + i * G.laneH;
  el("rect", {x:8, y:y+4, width:G.width-16, height:G.laneH-8, rx:8, style:`fill:var(${i%2?"--lane2":"--lane1"})`});
  G.laneLines[i].forEach((line, j) => { const t = el("text", {x:G.pad, y:y+G.laneH/2-4+j*15, class:"lane-label"}); t.textContent = line; });
});
const edgeEls = [];
G.edges.forEach(e => {
  const p = el("path", {d:e.d, class:"edge", "marker-end":"url(#arr)"}); edgeEls.push({from:e.from, to:e.to, p});
  if (e.label) { const t = el("text", {x:e.lx, y:e.ly, class:"elabel", "text-anchor":"middle"}); t.textContent = e.label; }
});
const panel = document.getElementById("panel");
let selected = null;
function select(n, g) {
  if (selected) selected.classList.remove("sel");
  selected = g; g.classList.add("sel");
  edgeEls.forEach(e => e.p.classList.toggle("hi", e.from === n.id || e.to === n.id));
  panel.innerHTML = "";
  const h = document.createElement("h2"); h.textContent = n.label; panel.appendChild(h);
  const p = document.createElement("p"); p.textContent = n.detail || ""; panel.appendChild(p);
  if (n.url) { const a = document.createElement("a"); a.href = n.url; a.target = "_blank"; a.rel = "noopener"; a.textContent = "Open in the repository →"; panel.appendChild(a); }
  history.replaceState(null, "", "#" + n.id);
}
SPEC.nodes.forEach(n => {
  const [x, y] = G.pos[n.id];
  const g = el("g", {class:`node k-${n.kind||"b"}`, tabindex:0, role:"button", "aria-label":n.label});
  el("rect", {x, y, width:G.nodeW, height:G.nodeH, rx:9}, g);
  const lines = G.lines[n.id]; const y0 = y + G.nodeH/2 - (lines.length-1)*7.5 + 4.5;
  lines.forEach((line, j) => { const t = el("text", {x:x+G.nodeW/2, y:y0+j*15, "text-anchor":"middle"}, g); t.textContent = line; });
  g.addEventListener("click", () => select(n, g));
  g.addEventListener("keydown", ev => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); select(n, g); } });
  if (location.hash === "#" + n.id) setTimeout(() => select(n, g), 0);
});
</script>
</body>
</html>
"""


def github_url(readme_rel, link):
    if not link:
        return None
    if link.startswith('http'):
        return link
    base_dir = os.path.dirname(readme_rel)
    path, _, anchor = link.partition('#')
    target = os.path.normpath(os.path.join(base_dir, path)) if path else readme_rel
    kind = 'tree' if (path.endswith('/') or os.path.isdir(os.path.join(ROOT, target))) else 'blob'
    if target == '.':
        return REPO_URL + (('#' + anchor) if anchor else '')
    return f'{REPO_URL}/{kind}/main/{target}' + (('#' + anchor) if anchor else '')


def interactive_html(spec):
    width, height, pos = geometry(spec)
    edges = []
    for edge in spec['edges']:
        d, (lx, ly) = edge_path(pos[edge[0]], pos[edge[1]])
        edges.append({'from': edge[0], 'to': edge[1], 'd': d, 'lx': round(lx), 'ly': round(ly), 'label': edge[2] if len(edge) > 2 else ''})
    nodes = []
    for n in spec['nodes']:
        nn = dict(n)
        nn['url'] = github_url(spec['readme'], n.get('link'))
        nodes.append(nn)
    geom = {'width': width, 'height': height, 'top': TOP, 'laneH': LANE_H, 'pad': PAD, 'nodeW': NODE_W, 'nodeH': NODE_H,
            'pos': {k: [round(v[0]), round(v[1])] for k, v in pos.items()},
            'lines': {n['id']: wrap(n['label']) for n in spec['nodes']},
            'laneLines': [wrap(l, 18, 2) for l in spec['lanes']], 'edges': edges}
    page_spec = {'lanes': spec['lanes'], 'nodes': nodes}
    out = HTML_TEMPLATE
    for key, val in {'__TITLE__': html.escape(spec['title']), '__SUBTITLE__': html.escape(spec.get('subtitle', '')),
                     '__README__': html.escape(spec['readme']), '__README_URL__': f'{REPO_URL}/blob/main/{spec["readme"]}',
                     '__SPEC__': json.dumps(page_spec).replace('</', '<\\/'), '__GEOM__': json.dumps(geom)}.items():
        out = out.replace(key, val)
    return out


def embed_readme(spec):
    readme = os.path.join(ROOT, spec['readme'])
    text = open(readme, encoding='utf-8').read()
    svg_rel = os.path.relpath(os.path.join(ROOT, 'docs/figures', spec['slug'] + '.svg'), os.path.dirname(readme))
    block = ('<!-- figure:start -->\n'
             f'<a href="{PAGES_URL}/interactive/{spec["slug"]}.html"><img src="{svg_rel}" '
             f'alt="{html.escape(spec["title"])}. Click to open the interactive version." width="100%"></a>\n\n'
             '*Click the figure to open the interactive version.*\n'
             '<!-- figure:end -->')
    if '<!-- figure:start -->' in text:
        text = re.sub(r'<!-- figure:start -->.*?<!-- figure:end -->', lambda _m: block, text, flags=re.S)
    else:
        # insert after the first heading line (and a status quote line if present)
        lines = text.split('\n')
        idx = 1
        while idx < len(lines) and (lines[idx].strip() == '' or lines[idx].startswith('>')):
            idx += 1
        lines.insert(idx, block + '\n')
        text = '\n'.join(lines)
    open(readme, 'w', encoding='utf-8').write(text)


def main():
    os.makedirs(os.path.join(ROOT, 'docs/interactive'), exist_ok=True)
    os.makedirs(os.path.join(ROOT, 'docs/figures'), exist_ok=True)
    open(os.path.join(ROOT, 'docs/.nojekyll'), 'w').close()
    specs = collect_specs()
    for spec in specs:
        ids = {n['id'] for n in spec['nodes']}
        for edge in spec['edges']:
            assert edge[0] in ids and edge[1] in ids, f'{spec["slug"]}: bad edge {edge}'
        open(os.path.join(ROOT, 'docs/interactive', spec['slug'] + '.html'), 'w', encoding='utf-8').write(interactive_html(spec))
        open(os.path.join(ROOT, 'docs/figures', spec['slug'] + '.svg'), 'w', encoding='utf-8').write(static_svg(spec))
        embed_readme(spec)
        print('built', spec['slug'], '->', spec['readme'])
    # list of all figures (docs/index.html is the course website home, written by portal/server.py --export)
    items = '\n'.join(f'<li><a href="{s["slug"]}.html">{html.escape(s["title"])}</a></li>' for s in specs)
    open(os.path.join(ROOT, 'docs/interactive/index.html'), 'w', encoding='utf-8').write(
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>Industry Practices in Agentic SE: interactive figures</title>'
        '<style>body{font:16px/1.6 -apple-system,"Segoe UI",Arial,sans-serif;max-width:760px;margin:40px auto;padding:0 16px;color:#22262B;background:#EEF0F2}'
        'h1{font-family:Georgia,"Times New Roman",serif;font-weight:normal;border-bottom:1px solid #C5CAD0;padding-bottom:8px}a{color:#1F3A5F}'
        '.brand{display:flex;justify-content:space-between;align-items:center;gap:16px;border-bottom:1px solid #C5CAD0;padding-bottom:12px;margin-bottom:20px}.brand img{height:42px}'
        '</style></head><body><div class="brand"><img src="../assets/mbstu-logo.png" alt="MBSTU logo"><img src="../assets/orangebd-logo.png" alt="Orangebd logo"></div>'
        f'<h1>Industry Practices in Agentic Software Engineering</h1><p>Interactive figures for the course. <a href="../">Back to the course website</a>.</p>'
        f'<ul>{items}</ul></body></html>')


if __name__ == '__main__':
    main()
