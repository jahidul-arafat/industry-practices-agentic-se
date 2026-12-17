/* Weekly journey: a spiral roadmap with one card at a time. Shared by every week.
   Data: window.JOURNEY (from weeks/week-NN/journey.json, links already resolved by portal/server.py).
   Progress is kept in this browser only (localStorage). Plain JS, no libraries. */
(function () {
  'use strict';
  var J = window.JOURNEY, M = J.milestones, N = M.length;
  var root = document.getElementById('journey');
  if (!root || !N) return;
  var KEY = 'agentic-se-journey-week-' + J.week;
  var SVGNS = 'http://www.w3.org/2000/svg';
  // Paul Tol "muted" palette: colour-blind safe, no orange. [fill, text on fill]
  var COLORS = [['#332288', '#FFFFFF'], ['#88CCEE', '#1A1A1A'], ['#44AA99', '#1A1A1A'], ['#117733', '#FFFFFF'],
                ['#999933', '#1A1A1A'], ['#DDCC77', '#1A1A1A'], ['#CC6677', '#1A1A1A'], ['#882255', '#FFFFFF'],
                ['#AA4499', '#FFFFFF'], ['#6699CC', '#1A1A1A']];
  var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)');
  function still() { return reduced && reduced.matches; }

  // ---------- progress ----------
  var done = {};
  try { (JSON.parse(localStorage.getItem(KEY) || '[]') || []).forEach(function (id) { done[id] = true; }); } catch (e) { done = {}; }
  function save() {
    try { localStorage.setItem(KEY, JSON.stringify(M.filter(function (m) { return done[m.id]; }).map(function (m) { return m.id; }))); } catch (e) { /* private mode: progress lasts this visit only */ }
  }
  function current() { for (var i = 0; i < N; i++) if (!done[M[i].id]) return i; return N; }
  function doneCount() { return M.filter(function (m) { return done[m.id]; }).length; }
  function state(i) { return done[M[i].id] ? 'done' : (i === current() ? 'now' : 'up'); }
  var STATE_TEXT = {done: 'done', now: 'do this now', up: 'coming up'};

  // ---------- elements ----------
  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    for (var k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return e;
  }
  function svg(tag, attrs) { var e = document.createElementNS(SVGNS, tag); for (var k in attrs || {}) e.setAttribute(k, attrs[k]); return e; }

  var top = el('div', {'class': 'jy-top'});
  var count = el('span', {'class': 'jy-count', 'aria-live': 'polite'});
  var bar = el('div', {'class': 'jy-bar', 'aria-hidden': 'true'}); var fill = el('span'); bar.appendChild(fill);
  var reset = el('button', {'class': 'jy-reset', type: 'button'}, 'Reset my progress');
  top.appendChild(count); top.appendChild(bar); top.appendChild(reset);
  var grid = el('div', {'class': 'jy-grid'});
  var map = el('div', {'class': 'jy-map'});
  var card = el('section', {'class': 'jy-card', 'aria-label': 'Step card'});
  grid.appendChild(map); grid.appendChild(card);
  root.appendChild(top); root.appendChild(grid);

  // ---------- spiral ----------
  var S = 640, C = S / 2, R0 = 250, R1 = 78, TURNS = 1.2, A0 = Math.PI;   // outside in, starting on the left
  function at(t) { var r = R0 - (R0 - R1) * t, a = A0 + TURNS * 2 * Math.PI * t; return [C + r * Math.cos(a), C + r * Math.sin(a), a]; }
  var pts = [], lens = [0], STEPS = 480;
  for (var s = 0; s <= STEPS; s++) pts.push(at(s / STEPS));
  for (s = 1; s <= STEPS; s++) lens.push(lens[s - 1] + Math.hypot(pts[s][0] - pts[s - 1][0], pts[s][1] - pts[s - 1][1]));
  var TOTAL = lens[STEPS];
  function pointAtLen(L) {   // point on the spiral at arc length L
    var lo = 0, hi = STEPS;
    while (hi - lo > 1) { var mid = (lo + hi) >> 1; if (lens[mid] < L) lo = mid; else hi = mid; }
    var f = (L - lens[lo]) / ((lens[hi] - lens[lo]) || 1);
    return [pts[lo][0] + f * (pts[hi][0] - pts[lo][0]), pts[lo][1] + f * (pts[hi][1] - pts[lo][1]), pts[lo][2]];
  }
  var d = 'M' + pts.map(function (p) { return p[0].toFixed(1) + ' ' + p[1].toFixed(1); }).join(' L');
  // milestone i sits at arc length posLen[i]; the finish star sits at the centre end
  var posLen = M.map(function (_, i) { return TOTAL * (0.02 + 0.98 * i / N); });
  var FINISH = TOTAL;

  var g = svg('svg', {viewBox: '0 0 ' + S + ' ' + S, role: 'group', 'aria-label': J.title + ': ' + N + ' steps on a spiral path, from the outside in'});
  g.appendChild(svg('path', {d: d, fill: 'none', stroke: '#D3D8DE', 'stroke-width': 16, 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}));
  var prog = svg('path', {d: d, fill: 'none', stroke: '#1F3A5F', 'stroke-width': 6, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'stroke-dasharray': '0 ' + (TOTAL + 10)});
  g.appendChild(prog);
  // finish star in the centre
  var fin = svg('g', {transform: 'translate(' + pointAtLen(FINISH)[0].toFixed(1) + ' ' + pointAtLen(FINISH)[1].toFixed(1) + ')', 'aria-hidden': 'true'});
  var star = []; for (var k = 0; k < 10; k++) { var rr = k % 2 ? 11 : 26, aa = -Math.PI / 2 + k * Math.PI / 5; star.push((rr * Math.cos(aa)).toFixed(1) + ',' + (rr * Math.sin(aa)).toFixed(1)); }
  var finStar = svg('polygon', {points: star.join(' '), fill: '#FFFFFF', stroke: '#1F3A5F', 'stroke-width': 2.5});
  fin.appendChild(finStar);
  g.appendChild(fin);
  var mover = svg('circle', {r: 9, fill: '#1F3A5F', stroke: '#FFFFFF', 'stroke-width': 3, opacity: 0, 'aria-hidden': 'true'});

  var nodes = M.map(function (m, i) {
    var p = pointAtLen(posLen[i]), col = COLORS[i % COLORS.length];
    var node = svg('g', {'class': 'jy-m', transform: 'translate(' + p[0].toFixed(1) + ' ' + p[1].toFixed(1) + ')', tabindex: 0, role: 'button'});
    var shape;
    if (m.kind === 'submission') {   // a badge (rotated square) with a small flag: something you hand in
      shape = svg('rect', {'class': 'jy-shape', x: -24, y: -24, width: 48, height: 48, rx: 6, transform: 'rotate(45)', 'stroke-width': 3});
    } else {
      shape = svg('circle', {'class': 'jy-shape', r: 27, 'stroke-width': 3});
    }
    var ring = svg('circle', {'class': 'jy-ring', r: 36, stroke: col[0]});
    var focus = svg('circle', {'class': 'jy-focus', r: 42});
    var num = svg('text', {'class': 'jy-num', 'text-anchor': 'middle', y: 7});
    node.appendChild(ring); node.appendChild(shape); node.appendChild(num); node.appendChild(focus);
    if (m.kind === 'submission') {
      var flag = svg('g', {transform: 'translate(20 -40)', 'aria-hidden': 'true'});
      flag.appendChild(svg('line', {x1: 0, y1: 0, x2: 0, y2: 24, stroke: '#1A1A1A', 'stroke-width': 2.5}));
      flag.appendChild(svg('path', {d: 'M1 1 L19 6 L1 12 Z', fill: col[0], stroke: '#1A1A1A', 'stroke-width': 1.5}));
      node.appendChild(flag);
    }
    // label toward the centre, in the gap between the rings
    // label on the outer side of the marker; offset so its box clears the marker
    var dx = p[0] - C, dy = p[1] - C, dist = Math.hypot(dx, dy) || 1, ux = dx / dist, uy = dy / dist;
    var w = m.label.length * 12.2, off = 38 + Math.abs(ux) * w / 2 + Math.abs(uy) * 12;
    var lx = ux * off, ly = uy * off + 7;
    var label = svg('text', {'class': 'jy-label', 'text-anchor': 'middle', x: lx.toFixed(1), y: ly.toFixed(1)});
    label.textContent = m.label;
    node.appendChild(label);
    node.addEventListener('click', function () { open(i, true); });
    node.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(i, true); }
      else if (e.key === 'ArrowRight' || e.key === 'ArrowDown') { e.preventDefault(); nodes[Math.min(N - 1, i + 1)].g.focus(); }
      else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') { e.preventDefault(); nodes[Math.max(0, i - 1)].g.focus(); }
    });
    g.appendChild(node);
    return {g: node, shape: shape, ring: ring, num: num, col: col};
  });
  g.appendChild(mover);
  map.appendChild(g);
  try {   // fit the picture to its content (labels stick out of the outer ring)
    var bb = g.getBBox(), pad = 12;
    g.setAttribute('viewBox', [bb.x - pad, bb.y - pad, bb.width + 2 * pad, bb.height + 2 * pad].map(function (v) { return v.toFixed(0); }).join(' '));
  } catch (e) { /* keep the default box */ }
  var legend = el('div', {'class': 'jy-legend', 'aria-hidden': 'true'});
  legend.innerHTML = '<span><svg viewBox="0 0 16 16"><circle cx="8" cy="8" r="6.5" fill="#fff" stroke="#1F3A5F" stroke-width="2"/></svg>Step</span>' +
    '<span><svg viewBox="0 0 16 16"><rect x="3" y="3" width="10" height="10" transform="rotate(45 8 8)" fill="#fff" stroke="#1F3A5F" stroke-width="2"/></svg>Hand in (submission)</span>' +
    '<span>&#10003; done</span><span>Glowing ring: do this now</span>';
  map.appendChild(legend);

  var openIdx = -1;
  function paint() {
    var cur = current(), n = doneCount();
    nodes.forEach(function (nd, i) {
      var st = state(i), m = M[i];
      nd.g.setAttribute('class', 'jy-m ' + st + (i === openIdx ? ' open' : ''));
      nd.shape.setAttribute('fill', st === 'up' ? '#FFFFFF' : nd.col[0]);
      nd.shape.setAttribute('stroke', st === 'up' ? nd.col[0] : '#1A1A1A');
      nd.num.setAttribute('fill', st === 'up' ? '#1A1A1A' : nd.col[1]);
      nd.num.textContent = st === 'done' ? '✓' : String(i + 1);
      nd.ring.style.display = st === 'now' ? '' : 'none';
      nd.g.setAttribute('aria-label', 'Step ' + (i + 1) + ' of ' + N + ': ' + m.title + (m.kind === 'submission' ? ' (hand in)' : '') + ', ' + STATE_TEXT[st]);
      if (i === openIdx) nd.g.setAttribute('aria-current', 'step'); else nd.g.removeAttribute('aria-current');
    });
    var upto = cur >= N ? FINISH : posLen[cur];
    prog.setAttribute('stroke-dasharray', upto.toFixed(1) + ' ' + (TOTAL + 10));
    finStar.setAttribute('fill', cur >= N ? '#DDCC77' : '#FFFFFF');
    count.textContent = n + ' of ' + N + ' steps done';
    fill.style.width = (100 * n / N) + '%';
  }

  // ---------- card ----------
  function section(title, child) { var f = document.createDocumentFragment(); f.appendChild(el('h3', {}, title)); f.appendChild(child); return f; }
  function list(tag, items, cls) { var l = el(tag, cls ? {'class': cls} : {}); items.forEach(function (t) { l.appendChild(el('li', {}, t)); }); return l; }
  function link(ln) { var a = el('a', {href: ln.url}, ln.text); if (/^https?:/.test(ln.url) && ln.url.indexOf(location.host) < 0) a.setAttribute('rel', 'noopener'); return a; }

  function osGuess(tabs) {
    var ua = navigator.userAgent || '', want = /Win/.test(ua) ? 'windows' : /Mac/.test(ua) ? 'mac' : 'linux';
    for (var i = 0; i < tabs.length; i++) if (tabs[i].text.toLowerCase().indexOf(want) >= 0) return i;
    return 0;
  }
  function tabsBox(tabs, m) {
    var box = el('div', {'class': 'jy-tabs'}), bar = el('div', {role: 'tablist', 'aria-label': 'Choose your computer'});
    var panel = el('div', {role: 'tabpanel', id: 'jy-tabpanel-' + m.id});
    var buttons = tabs.map(function (t, i) {
      var b = el('button', {type: 'button', role: 'tab', id: 'jy-tab-' + m.id + '-' + i, 'aria-controls': panel.id}, t.text);
      b.addEventListener('click', function () { pick(i); });
      b.addEventListener('keydown', function (e) {
        var j = e.key === 'ArrowRight' ? (i + 1) % tabs.length : e.key === 'ArrowLeft' ? (i + tabs.length - 1) % tabs.length : -1;
        if (j >= 0) { e.preventDefault(); pick(j); buttons[j].focus(); }
      });
      bar.appendChild(b); return b;
    });
    function pick(i) {
      buttons.forEach(function (b, j) { b.setAttribute('aria-selected', String(i === j)); b.tabIndex = i === j ? 0 : -1; });
      panel.setAttribute('aria-labelledby', buttons[i].id);
      panel.textContent = '';
      panel.appendChild(document.createTextNode('Open the '));
      panel.appendChild(link({url: tabs[i].url, text: tabs[i].text + ' setup guide'}));
      panel.appendChild(document.createTextNode(' and follow it step by step.'));
    }
    pick(osGuess(tabs));
    box.appendChild(bar); box.appendChild(panel);
    return box;
  }

  function fillCard(i) {
    card.textContent = '';
    if (i >= N) {   // finish
      card.style.setProperty('--jy-c', '#DDCC77');
      var f = el('div', {'class': 'jy-finish'});
      var h = el('h2', {tabindex: -1}, J.week_done || ('Week ' + J.week + ' done. Well done!'));
      f.appendChild(h);
      f.appendChild(el('p', {}, 'You finished every step. Check the LMS shows your hand-ins, then rest before the next class.'));
      if (J.next) { var p = el('p'); p.appendChild(link(J.next)); f.appendChild(p); }
      card.appendChild(f);
      return h;
    }
    var m = M[i], col = COLORS[i % COLORS.length], st = state(i);
    card.style.setProperty('--jy-c', col[0]);
    card.setAttribute('aria-label', 'Step ' + (i + 1) + ': ' + m.title);
    var meta = el('div', {'class': 'jy-meta'});
    meta.appendChild(el('span', {}, 'Step ' + (i + 1) + ' of ' + N));
    meta.appendChild(el('span', {'class': 'jy-chip'}, 'about ' + m.minutes + ' min'));
    if (m.kind === 'submission') meta.appendChild(el('span', {'class': 'jy-chip sub'}, '⚑ Hand in'));
    meta.appendChild(el('span', {'class': 'jy-chip'}, st === 'done' ? '✓ Done' : st === 'now' ? 'Do this now' : 'Coming up'));
    card.appendChild(meta);
    var h2 = el('h2', {tabindex: -1}, m.title);
    card.appendChild(h2);
    var why = el('p', {'class': 'jy-why'}); why.appendChild(el('b', {}, 'Why? ')); why.appendChild(document.createTextNode(m.why));
    card.appendChild(why);
    card.appendChild(section('Do this', list('ol', m['do'])));
    if (m.dont && m.dont.length) card.appendChild(section("Don't", list('ul', m.dont, 'jy-dont')));
    if (m.submit) {
      var sb = el('div', {'class': 'jy-submit'});
      sb.appendChild(el('b', {}, 'Hand in: ')); sb.appendChild(document.createTextNode(m.submit.what));
      sb.appendChild(el('br'));
      sb.appendChild(el('b', {}, 'Where: ')); sb.appendChild(document.createTextNode(m.submit.where));
      card.appendChild(sb);
    }
    var dw = el('div', {'class': 'jy-donewhen'}); dw.appendChild(el('b', {}, "You're done when: ")); dw.appendChild(document.createTextNode(m.done_when));
    card.appendChild(dw);
    if (m.tabs && m.tabs.length) card.appendChild(tabsBox(m.tabs, m));
    if (m.links && m.links.length) {
      var ls = el('div', {'class': 'jy-links'}); ls.appendChild(el('span', {'class': 'muted'}, 'Help:'));
      m.links.forEach(function (ln, k) { if (k) ls.appendChild(document.createTextNode('·')); ls.appendChild(link(ln)); });
      card.appendChild(ls);
    }
    var act = el('div', {'class': 'jy-actions'});
    if (st === 'now') {
      var b = el('button', {'class': 'btn', type: 'button'}, i === N - 1 ? 'Mark done → Finish' : 'Mark done → Next');
      b.addEventListener('click', function () { markDone(i); });
      act.appendChild(b);
    } else if (st === 'done') {
      act.appendChild(el('span', {'class': 'jy-state'}, '✓ You did this step.'));
      var u = el('button', {'class': 'btn secondary', type: 'button'}, 'Mark not done');
      u.addEventListener('click', function () { delete done[m.id]; save(); paint(); open(i, false); });
      act.appendChild(u);
      var cur = current();
      if (cur !== i) {
        var go = el('button', {'class': 'btn secondary', type: 'button'}, cur >= N ? 'See the finish' : 'Go to step ' + (cur + 1));
        go.addEventListener('click', function () { open(cur, true); });
        act.appendChild(go);
      }
    } else {
      var c2 = current();
      act.appendChild(el('span', {}, 'Finish step ' + (c2 + 1) + ' first.'));
      var g2 = el('button', {'class': 'btn secondary', type: 'button'}, 'Go to step ' + (c2 + 1));
      g2.addEventListener('click', function () { open(c2, true); });
      act.appendChild(g2);
    }
    card.appendChild(act);
    return h2;
  }

  function open(i, moveFocus) {
    openIdx = i;
    root.classList.toggle('jy-still', !!still());   // no fades, slides or pulsing
    paint();
    var show = function () {
      var h = fillCard(i);
      if (still()) { card.classList.add('show'); }
      else { card.classList.remove('show'); void card.offsetWidth; card.classList.add('show'); }
      if (moveFocus) {
        h.focus({preventScroll: true});
        var r = card.getBoundingClientRect();
        if (r.top < 0 || r.top > window.innerHeight * 0.6) card.scrollIntoView({behavior: still() ? 'auto' : 'smooth', block: 'start'});
      }
    };
    if (still() || !card.classList.contains('show')) show();
    else { card.classList.remove('show'); setTimeout(show, 160); }
  }

  function markDone(i) {
    done[M[i].id] = true; save();
    var from = posLen[i], to = i + 1 < N ? posLen[i + 1] : FINISH;
    if (still()) { paint(); open(i + 1, true); return; }
    var t0 = null, dur = 750;
    mover.setAttribute('opacity', 1);
    function step(ts) {
      if (t0 === null) t0 = ts;
      var k = Math.min(1, (ts - t0) / dur), e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2, L = from + (to - from) * e, p = pointAtLen(L);
      mover.setAttribute('cx', p[0].toFixed(1)); mover.setAttribute('cy', p[1].toFixed(1));
      prog.setAttribute('stroke-dasharray', L.toFixed(1) + ' ' + (TOTAL + 10));
      if (k < 1) requestAnimationFrame(step);
      else { mover.setAttribute('opacity', 0); open(i + 1, true); }
    }
    requestAnimationFrame(step);
  }

  reset.addEventListener('click', function () {
    if (!window.confirm('Start Week ' + J.week + ' again? This clears your ticks in this browser only.')) return;
    done = {}; save(); open(0, true);
  });

  open(current(), false);
})();
