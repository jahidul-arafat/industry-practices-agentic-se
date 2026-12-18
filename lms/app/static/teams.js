/* Team seat matrix (2.2, 2.3): search and "only free" filters on every matrix; on the choosing form, the selected team and a
   refresh of seat states every 8 s. The server re-checks everything when the student presses "Confirm and join team". */
(function () {
  document.querySelectorAll('.seatgrid').forEach(function (grid) {
    var scope = grid.parentElement;
    var search = scope.querySelector('.teamsearch'), only = scope.querySelector('#onlyfree');
    function filter() {
      var q = (search && search.value || '').trim().toLowerCase(), shown = 0;
      grid.querySelectorAll('.seatrow').forEach(function (row) {
        var hit = !q || row.getAttribute('data-team').toLowerCase().indexOf(q) >= 0;
        var free = !(only && only.checked) || !(row.classList.contains('full') || row.classList.contains('lockedrow'));
        row.hidden = !(hit && free);
        if (!row.hidden) shown++;
      });
      var nm = grid.querySelector('.nomatch');
      if (nm) nm.hidden = shown > 0 || !grid.querySelector('.seatrow');
    }
    if (search) search.addEventListener('input', filter);
    if (only) only.addEventListener('change', filter);
  });

  var form = document.getElementById('seatform');
  if (!form) return;
  var out = document.getElementById('seatchoice');
  var grid = form.querySelector('.seatgrid');
  function choice() {
    var r = form.querySelector('input[name=team]:checked');
    form.querySelectorAll('label.seat').forEach(function (l) { l.classList.toggle('sel', l.contains(r)); });
    if (!r) { out.textContent = 'Selected team: none yet.'; return; }
    var row = r.closest('.seatrow');
    var free = row.querySelectorAll('label.seat').length;
    out.textContent = 'Selected team: ' + r.value + ' · ' + free + ' free place' + (free === 1 ? '' : 's') + '. Press "Confirm and join team".';
  }
  form.addEventListener('change', choice);
  function refresh() {
    if (document.hidden) return;
    fetch(grid.getAttribute('data-live'), { credentials: 'same-origin' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
      if (!d) return;
      if (d.mine || d.state !== 'open') { location.reload(); return; }
      var picked = (form.querySelector('input[name=team]:checked') || {}).value;
      d.teams.forEach(function (t) {
        var row = grid.querySelector('.seatrow[data-team="' + CSS.escape(t.name) + '"]');
        if (!row) return;
        var st = row.querySelector('.tstate');
        var label = (t.locked ? 'locked' : (t.full ? 'full' : t.free + ' free')) + (t.pending ? ' · ' + t.pending + ' invitation' + (t.pending > 1 ? 's' : '') + ' pending' : '');
        var nowFree = row.querySelectorAll('label.seat').length;
        if (nowFree === t.free && !t.locked) { st.textContent = label; return; }
        var spans = row.querySelector('.places');
        spans.innerHTML = '';
        t.places.forEach(function (p, i) {
          var el;
          if (p === 'free') {
            el = document.createElement('label'); el.className = 'seat free'; el.title = t.name + ', place ' + (i + 1) + ': free';
            var inp = document.createElement('input'); inp.type = 'radio'; inp.name = 'team'; inp.value = t.name; inp.required = true;
            inp.setAttribute('aria-label', t.name + ', place ' + (i + 1) + ', free');
            if (picked === t.name && !form.querySelector('input[name=team]:checked')) inp.checked = true;
            el.appendChild(inp);
          } else {
            el = document.createElement('span'); el.className = 'seat ' + p; el.setAttribute('role', 'img');
            el.setAttribute('aria-label', t.name + ', place ' + (i + 1) + ', ' + (p === 'locked' ? 'locked' : 'taken'));
          }
          spans.appendChild(el);
        });
        row.classList.toggle('full', t.full);
        st.textContent = label;
      });
      choice();
    }).catch(function () {});
  }
  setInterval(refresh, 8000);
  choice();
})();
