/* Live progress for the one-click AI Assessment: polls the status endpoint, ticks the elapsed clock every second. */
(function () {
  var box = document.querySelector('.ai-batch[data-status]');
  if (!box) return;
  var url = box.getAttribute('data-status'), started = null, state = null, C = 326.7;
  function $(sel) { return box.querySelector(sel); }
  function mmss(s) { s = Math.max(0, Math.floor(s)); return String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0'); }
  function tick() { if (started && (state === 'running' || state === 'queued')) $('[data-elapsed]').textContent = mmss(Date.now() / 1000 - started); }
  function render(st) {
    state = st.state; started = st.started || started;
    $('[data-state]').textContent = st.state;
    $('[data-current]').textContent = st.current || '';
    $('[data-step]').textContent = st.step || '';
    $('[data-pct]').textContent = (st.percent || 0) + '%';
    $('[data-ring]').setAttribute('stroke-dashoffset', String(C * (1 - (st.percent || 0) / 100)));
    $('[data-count]').textContent = (st.done || 0) + ' of ' + (st.total || 0) + ' items';
    $('[data-eta]').textContent = st.eta ? 'about ' + Math.max(1, Math.round(st.eta / 60)) + ' min left' : '';
    if (st.elapsed !== undefined && !(state === 'running' || state === 'queued')) $('[data-elapsed]').textContent = mmss(st.elapsed);
    var log = $('[data-log]');
    if (log && st.log) { log.innerHTML = ''; st.log.slice().reverse().forEach(function (l) { var li = document.createElement('li'); li.textContent = l; log.appendChild(li); }); }
    var fl = $('[data-failed]');
    if (fl) fl.textContent = (st.failed && st.failed.length) ? 'Failed: ' + st.failed.map(function (f) { return f.who + ' (' + f.error + ')'; }).join('; ') : '';
    var done = !(state === 'running' || state === 'queued');
    var rev = $('[data-review]'); if (rev) rev.hidden = !done;
    var cancel = $('[data-cancel]'); if (cancel && done) cancel.hidden = true;
    var start = box.querySelector('.ai-orange'); if (start && done) start.disabled = false;
    return done;
  }
  function poll() {
    fetch(url, {credentials: 'same-origin', cache: 'no-store'}).then(function (r) { return r.json(); }).then(function (st) {
      var done = render(st);
      if (!done) setTimeout(poll, 1500); else if (st.state === 'done' && !box.hasAttribute('data-reloaded')) { box.setAttribute('data-reloaded', '1'); }
    }).catch(function () { setTimeout(poll, 4000); });
  }
  setInterval(tick, 1000);
  poll();
})();
