"""2.6.3: the low-level design DIAGRAMS of each subsystem, drawn as inline SVG (no external service, CSP-safe: classes only).

Three kinds per subsystem:
  component(spec)  layered boxes (actors/pages -> routes -> logic -> data -> external) with labelled arrows
  sequence(spec)   participants, lifelines and numbered messages (solid = call, dashed = reply/async), notes and alt blocks
  er(tables)       the subsystem's tables with their real columns and foreign keys, read from the SQLAlchemy models
"""
from html import escape
from itertools import count

_ids = count(1)

W = 1180


def _t(x, y, text, cls='dt', anchor='middle'):
    return f'<text x="{x:.0f}" y="{y:.0f}" class="{cls}" text-anchor="{anchor}">{escape(str(text))}</text>'


def _wrap(text, width, lines):
    """Split text into at most `lines` lines of about `width` characters; the last line ends with … if cut."""
    words, out, cur = str(text).split(), [], ''
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= width:
            cur = f'{cur} {w}' if cur else w
        else:
            if cur:
                out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    if len(out) > lines:
        out = out[:lines]
        out[-1] = out[-1][:max(1, width - 1)].rstrip() + '…'
    return [o if len(o) <= width else o[:width - 1] + '…' for o in out]


def component(spec):
    """spec: {'lanes': [(lane title, [(id, title, subtitle), ...]), ...], 'edges': [(from_id, to_id, label, 'solid'|'dash'), ...]}"""
    lanes = spec['lanes']
    lh, top, bh = 124, 20, 70
    pos, boxes_svg, lane_svg, spans = {}, [], [], []
    for li, (title, boxes) in enumerate(lanes):
        y = top + li * lh
        lane_svg.append(f'<rect x="4" y="{y - 6}" width="{W - 8}" height="{lh - 10}" rx="10" class="dlane"/>')
        lane_svg.append(_t(16, y + 12, title.upper(), 'dlanet', 'start'))
        n = len(boxes)
        bw = min(250, (W - 160) / n - 22)
        gap = (W - 150 - n * bw) / (n + 1)
        spans.append([(140 + gap * (i + 1) + bw * i - 8, 140 + gap * (i + 1) + bw * (i + 1) + 8) for i in range(n)])
        for bi, (bid, btitle, sub) in enumerate(boxes):
            x = 140 + gap * (bi + 1) + bw * bi
            by = y + 18
            pos[bid] = (x + bw / 2, by, by + bh, bw / 2, li)
            boxes_svg.append(f'<rect x="{x:.0f}" y="{by}" width="{bw:.0f}" height="{bh}" rx="9" class="dbox"/>')
            tl = _wrap(btitle, int(bw / 7.4), 2)
            sl = _wrap(sub, int(bw / 6.0), 1) if sub else []
            ty = by + (bh - 16 * len(tl) - 14 * len(sl)) / 2 + 13
            for k, line in enumerate(tl):
                boxes_svg.append(_t(x + bw / 2, ty + 16 * k, line, 'dbt'))
            for line in sl:
                boxes_svg.append(_t(x + bw / 2, ty + 16 * len(tl) + 1, line, 'dbs'))
    def free_x(lo, hi, want):
        """An x clear of every box in lanes lo..hi (exclusive), nearest to want."""
        best = None
        for cand in sorted(range(150, W - 20, 6), key=lambda c: abs(c - want)):
            if all(not (a <= cand <= b) for ln in range(lo + 1, hi) for a, b in spans[ln]):
                best = cand
                break
        return want if best is None else best

    lines, labels, placed = [], [], []
    for a, b, label, style in spec.get('edges', []):
        if a not in pos or b not in pos:
            continue
        xa, ta, ba, ha, la = pos[a]
        xb, tb, bb, hb, lb = pos[b]
        cls = 'dline' if style == 'solid' else 'dline dd'
        if la == lb:                                 # same lane: side to side, ending at the box edge
            right = xb > xa
            x1, x2 = xa + (ha if right else -ha), xb - (hb if right else -hb)
            y1 = y2 = ta + bh / 2
            d = f'M{x1:.0f},{y1:.0f} L{x2:.0f},{y2:.0f}'
            lx, ly = (x1 + x2) / 2, y1 - 10
            if label and len(label) * 6.1 + 18 > abs(x2 - x1):      # too narrow between the boxes: above them
                ly = ta - 8
        else:
            down = lb > la
            y1, y2 = (ba, tb) if down else (ta, bb)
            sgn = 1 if down else -1
            if abs(lb - la) == 1:
                d = f'M{xa:.0f},{y1:.0f} C{xa:.0f},{(y1 + y2) / 2:.0f} {xb:.0f},{(y1 + y2) / 2:.0f} {xb:.0f},{y2:.0f}'
                lx = xa + (xb - xa) * 0.22
            else:                                    # skips lanes: run down a gap that no box occupies
                gx = free_x(min(la, lb), max(la, lb), (xa + xb) / 2)
                ya, yb = y1 + sgn * 26, y2 - sgn * 26
                d = (f'M{xa:.0f},{y1:.0f} C{xa:.0f},{ya:.0f} {gx:.0f},{y1:.0f} {gx:.0f},{ya:.0f} '
                     f'L{gx:.0f},{yb:.0f} C{gx:.0f},{y2:.0f} {xb:.0f},{yb:.0f} {xb:.0f},{y2:.0f}')
                lx = xa + (gx - xa) * 0.5
            ly = y1 + sgn * 17
        lines.append(f'<path d="{d}" class="{cls}" marker-end="url(#da)"/>')
        if label:                                   # in the gap just past the source box; slid sideways until it overlaps no other label
            wl = len(label) * 6.1 + 10
            for shift in (0, 1, -1, 2, -2, 3, -3, 4, -4):
                cx = lx + shift * (wl / 2 + 6)
                if all(abs(cx - px) > (wl + pw) / 2 + 4 or abs(ly - py) > 18 for px, py, pw in placed):
                    lx = cx
                    break
            placed.append((lx, ly, wl))
            labels.append(f'<rect x="{lx - wl / 2:.0f}" y="{ly - 9:.0f}" width="{wl:.0f}" height="16" rx="4" class="dlbg"/>')
            labels.append(_t(lx, ly + 3, label, 'dll'))
    h = top + len(lanes) * lh
    return _svg(h, ''.join(lane_svg) + ''.join(lines) + ''.join(boxes_svg) + ''.join(labels), spec.get('title', 'Component diagram'))


def sequence(spec):
    """spec: {'participants': [(id, label)], 'steps': [('msg', a, b, text) | ('reply', a, b, text) | ('note', a, b, text) | ('alt', text)]}"""
    ps = spec['participants']
    n = len(ps)
    colw = (W - 40) / n
    x = {pid: 20 + colw * i + colw / 2 for i, (pid, _) in enumerate(ps)}
    out, y = [], 66
    for pid, label in ps:
        out.append(f'<rect x="{x[pid] - min(78, colw / 2 - 6):.0f}" y="14" width="{min(156, colw - 12):.0f}" height="34" rx="8" class="dbox"/>')
        out.append(_t(x[pid], 36, label, 'dbt'))
    body, k = [], 0
    for st in spec['steps']:
        kind = st[0]
        if kind == 'alt':
            body.append(f'<rect x="12" y="{y - 12}" width="{W - 24}" height="20" rx="4" class="dalt"/>')
            body.append(_t(22, y + 2, st[1], 'dalttext', 'start'))
            y += 26
            continue
        a, b, text = st[1], st[2], st[3]
        if kind == 'note':
            x1, x2 = min(x[a], x[b]) - 70, max(x[a], x[b]) + 70
            body.append(f'<rect x="{x1:.0f}" y="{y - 13}" width="{x2 - x1:.0f}" height="22" rx="4" class="dnote"/>')
            body.append(_t((x1 + x2) / 2, y + 2, text, 'dnt'))
            y += 30
            continue
        k += 1
        cls = 'dline' if kind == 'msg' else 'dline dd'
        if a == b:
            body.append(f'<path d="M{x[a]:.0f},{y - 6} h36 v16 h-36" class="{cls}" marker-end="url(#da)"/>')
            body.append(_t(x[a] + 44, y + 4, f'{k}. {text}', 'dml', 'start'))
            y += 32
            continue
        body.append(f'<path d="M{x[a]:.0f},{y} L{x[b]:.0f},{y}" class="{cls}" marker-end="url(#da)"/>')
        body.append(_t((x[a] + x[b]) / 2, y - 6, f'{k}. {text}', 'dml'))
        y += 32
    life = ''.join(f'<path d="M{x[p]:.0f},48 L{x[p]:.0f},{y}" class="dlife"/>' for p, _ in ps)
    return _svg(y + 12, ''.join(out) + life + ''.join(body), spec.get('title', 'Sequence diagram'))


def er(tables, metadata):
    """The tables, with columns and foreign keys from the models (cannot drift from the code)."""
    ts = [metadata.tables[t] for t in tables if t in metadata.tables]
    cols = 4
    bw, rowh = (W - 40) / cols - 24, 15
    pos, out, heights = {}, [], []
    grid = []
    for i, t in enumerate(ts):
        c, r = i % cols, i // cols
        shown = [col for col in t.columns][:12]
        grid.append((t, c, r, shown))
    rowtops, y = {}, 16
    for r in sorted({g[2] for g in grid}):
        rowtops[r] = y
        y += max(28 + rowh * len(g[3]) + (rowh if len(g[0].columns) > 12 else 0) for g in grid if g[2] == r) + 40
    for t, c, r, shown in grid:
        x0, y0 = 20 + c * (bw + 24), rowtops[r]
        h = 28 + rowh * len(shown) + (rowh if len(t.columns) > 12 else 0)
        pos[t.name] = (x0, y0, bw, h)
        out.append(f'<rect x="{x0:.0f}" y="{y0}" width="{bw:.0f}" height="{h}" rx="7" class="dbox"/>')
        out.append(f'<rect x="{x0:.0f}" y="{y0}" width="{bw:.0f}" height="22" rx="7" class="dhead"/>')
        out.append(_t(x0 + 10, y0 + 15, t.name, 'dht', 'start'))
        for j, col in enumerate(shown):
            mark = 'PK ' if col.primary_key else ('FK ' if col.foreign_keys else '')
            ref = f' → {next(iter(col.foreign_keys)).column.table.name}' if col.foreign_keys else ''
            out.append(_t(x0 + 10, y0 + 38 + rowh * j, f'{mark}{col.name}{ref}', 'dcol' + (' dfk' if mark == 'FK ' else ''), 'start'))
            out.append(_t(x0 + bw - 8, y0 + 38 + rowh * j, str(col.type).split('(')[0].lower()[:12], 'dctype', 'end'))
        if len(t.columns) > 12:
            out.append(_t(x0 + 10, y0 + 38 + rowh * len(shown), f'… {len(t.columns) - 12} more columns', 'dctype', 'start'))
    links = []
    for t, c, r, shown in grid:
        for fk in t.foreign_keys:
            tgt = fk.column.table.name
            if tgt in pos and tgt != t.name:
                xa, ya, wa, ha = pos[t.name]
                xb, yb, wb, hb = pos[tgt]
                links.append(f'<path d="M{xa + wa / 2:.0f},{ya + 11} C{xa + wa / 2:.0f},{ya - 18} {xb + wb / 2:.0f},{yb + hb + 18} {xb + wb / 2:.0f},{yb + hb}" class="dline dfkline" marker-end="url(#da)"/>'
                             if yb < ya else
                             f'<path d="M{xa + (wa if xb > xa else 0):.0f},{ya + 11} L{xb + (0 if xb > xa else wb):.0f},{yb + 11}" class="dline dfkline" marker-end="url(#da)"/>')
    return _svg(y, ''.join(links) + ''.join(out), 'Data diagram (tables and foreign keys, from the models)')


def _svg(h, inner, title):
    mid = f'da{next(_ids)}'                      # one arrow marker per drawing: ids stay unique on a page with many drawings
    return (f'<svg class="dg" viewBox="0 0 {W} {h:.0f}" role="img" aria-label="{escape(title)}" xmlns="http://www.w3.org/2000/svg">'
            f'<title>{escape(title)}</title>'
            f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10 z" class="darr"/></marker></defs>' + inner.replace('url(#da)', f'url(#{mid})') + '</svg>')


def render(section_id, metadata):
    """[(kind, caption, svg)] for one section, in reading order: components, the main flow, then the data."""
    from .specs import S
    spec = S.get(section_id)
    if not spec:
        return []
    out = []
    if 'component' in spec:
        out.append(('component', spec['component'].get('title', 'Components'), component(spec['component'])))
    if 'sequence' in spec:
        out.append(('sequence', spec['sequence'].get('title', 'Main flow'), sequence(spec['sequence'])))
    if spec.get('tables'):
        out.append(('data', 'Data: ' + ', '.join(spec['tables']), er(spec['tables'], metadata)))
    return out


def standalone(svg, css):
    """The drawing as a file of its own (docs/architecture/lld/*.svg): the diagram rules of style.css embedded, white background."""
    rules = ''.join(r + '}' for r in css.split('}') if r.strip().startswith('svg.dg'))
    rules = rules.replace('svg.dg ', '').replace('svg.dg{', 'svg{')
    head, rest = svg.split('>', 1)
    return head + '><style>' + rules + ' text{font-family:system-ui,-apple-system,Segoe UI,sans-serif}</style><rect width="100%" height="100%" fill="#fff"/>' + rest
