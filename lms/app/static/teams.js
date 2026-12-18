/* Team seat matrix: show the chosen team, hide full teams on request, and refresh seat states every 8 s.
   The server re-checks everything when the student presses "Confirm and join team"; this script only keeps the view fresh. */
(function () {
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
  var only = document.getElementById('onlyfree');
  if (only) only.addEventListener('change', function () { grid.classList.toggle('onlyfree', only.checked); });
  function refresh() {
    if (document.hidden) return;
    fetch(grid.getAttribute('data-live'), { credentials: 'same-origin' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
      if (!d) return;
      if (d.mine || d.state !== 'open') { location.reload(); return; }
      var picked = (form.querySelector('input[name=team]:checked') || {}).value;
      d.teams.forEach(function (t) {
        var row = grid.querySelector('.seatrow[data-team="' + CSS.escape(t.name) + '"]');
        if (!row) return;
        var nowFree = row.querySelectorAll('label.seat').length;
        if (nowFree === t.free && !t.locked) return;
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
        row.querySelector('.tstate').textContent = t.locked ? 'locked' : (t.full ? 'full' : t.free + ' free');
      });
      choice();
    }).catch(function () {});
  }
  setInterval(refresh, 8000);
  choice();
})();
