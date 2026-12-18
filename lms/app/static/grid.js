/* Admin > Live system grid: polls /admin/system/grid.json every 4 s; line width and pulse speed follow the traffic; a click on a
   node opens its recent events. Under prefers-reduced-motion nothing moves (colours and numbers still update). */
(function () {
  var svg = document.getElementById('grid');
  if (!svg) return;
  var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var panel = document.getElementById('gridpanel');
  function esc(s) { var d = document.createElement('div'); d.textContent = s == null ? '' : String(s); return d.innerHTML.replace(/"/g, '&quot;').replace(/'/g, '&#39;'); }
  var STATES = ['healthy', 'degraded', 'down', 'unknown'];
  function state(s) { return STATES.indexOf(s) >= 0 ? s : 'unknown'; }
  var opener = null, timer = null, stopped = false;
  function wires(edges) {
    edges.forEach(function (e) {
      var sel = '[data-from="' + e.from + '"][data-to="' + e.to + '"]';
      svg.querySelectorAll(sel).forEach(function (p) {
        var idle = !e.flow;
        p.classList.toggle('idle', idle);
        if (p.classList.contains('pulse')) {
          p.style.strokeWidth = (2 + 6 * e.flow).toFixed(1);
          p.style.animationDuration = still || idle ? '0s' : (3.2 - 2.6 * e.flow).toFixed(2) + 's';
        } else {
          p.style.strokeWidth = (3 + 5 * e.flow).toFixed(1);
        }
      });
    });
  }
  function nodes(list) {
    list.forEach(function (n) {
      var g = svg.querySelector('.gnode[data-id="' + n.id + '"]');
      if (g) {
        g.setAttribute('class', 'gnode s-' + state(n.status));
        g.setAttribute('aria-label', n.label + ': ' + n.status + '. ' + n.activity);
        var a = g.querySelector('[data-k="activity"]'); if (a) a.textContent = String(n.activity).slice(0, 32);
        var m = g.querySelector('[data-k="metrics"]');
        if (m) m.textContent = (n.cpu != null ? 'CPU ' + n.cpu + '%' : '') + (n.mem_pct != null ? ' · mem ' + n.mem_pct + '%' : '');
      }
      var tr = document.querySelector('#gridtable tr[data-id="' + n.id + '"]');
      if (tr) {
        var c = tr.children;
        var b = document.createElement('span'); b.className = 'badge s-' + state(n.status); b.textContent = state(n.status);
        c[1].textContent = ''; c[1].appendChild(b);
        c[2].textContent = n.activity;
        c[3].textContent = n.cpu != null ? n.cpu + '%' : '–';
        c[4].textContent = n.mem || '–';
        c[5].textContent = n.uptime_s ? Math.floor(n.uptime_s / 3600) + ' h' : '–';
      }
    });
  }
  function poll() {
    if (stopped) return;
    if (document.hidden) { timer = setTimeout(poll, 4000); return; }          // no polling in a hidden tab
    fetch('/admin/system/grid.json', { credentials: 'same-origin', cache: 'no-store', redirect: 'error' }).then(function (r) {
      if (!r.ok) { stopped = true; throw new Error('stopped'); }               // signed out or no longer an admin: stop
      return r.json();
    }).then(function (d) {
      wires(d.edges); nodes(d.nodes);
      var at = document.getElementById('grid-at'); if (at) at.textContent = 'Data from ' + d.at;
    }).catch(function () { if (!stopped) stopped = false; }).then(function () { if (!stopped) timer = setTimeout(poll, 4000); });
  }
  function close() { panel.hidden = true; if (opener) opener.focus(); }
  function open(id, label) {
    opener = svg.querySelector('.gnode[data-id="' + id + '"]');
    panel.hidden = false;
    panel.focus();
    if (window.innerWidth < 700 && panel.scrollIntoView) panel.scrollIntoView({ block: 'nearest' });
    document.getElementById('gp-title').textContent = label;
    var g = svg.querySelector('.gnode[data-id="' + id + '"]');
    document.getElementById('gp-status').textContent = g ? g.getAttribute('aria-label') : '';
    var ol = document.getElementById('gp-events'); ol.innerHTML = '<li>Loading…</li>';
    fetch('/admin/system/grid/' + id + '.json', { credentials: 'same-origin', cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (d) {
      ol.innerHTML = d.events.length ? d.events.map(function (e) { return '<li><b>' + esc(e.at) + '</b> ' + esc(e.text) + '</li>'; }).join('') : '<li>No recent events.</li>';
    }).catch(function () { ol.innerHTML = '<li>Could not load events.</li>'; });
  }
  svg.querySelectorAll('.gnode[data-id]').forEach(function (g) {
    var label = g.querySelector('.nt').textContent;
    g.addEventListener('click', function () { open(g.getAttribute('data-id'), label); });
    g.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(g.getAttribute('data-id'), label); } });
  });
  document.getElementById('gridclose').addEventListener('click', close);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !panel.hidden) close(); });
  wires(Array.prototype.map.call(svg.querySelectorAll('.pulse'), function (p) {
    return { from: p.getAttribute('data-from'), to: p.getAttribute('data-to'), flow: parseFloat(p.getAttribute('data-flow')) || 0 };
  }));
  setTimeout(poll, 4000);
})();
