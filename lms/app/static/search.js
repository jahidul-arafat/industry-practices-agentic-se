/* Search and command palette (2.3): the Search button or Ctrl+K / Cmd+K opens it; results come from /search.json, which returns
   only what you may open. Arrow keys move, Enter opens, Esc closes. */
(function () {
  var btn = document.getElementById('searchbtn');
  if (!btn) return;
  if (/Mac|iPhone|iPad/.test(navigator.platform || '')) { var k = btn.querySelector('kbd'); if (k) k.textContent = '⌘K'; }
  var dlg = null, input, list, items = [], sel = 0, timer = null, opener = null;
  function render(rs) {
    items = rs; sel = 0; list.innerHTML = '';
    if (!rs.length) { var e = document.createElement('li'); e.className = 'muted small'; e.textContent = input.value ? 'Nothing found.' : 'Type to search.'; list.appendChild(e); return; }
    var g = null;
    rs.forEach(function (r, n) {
      if (r.group !== g) { g = r.group; var h = document.createElement('li'); h.className = 'cpgroup'; h.textContent = g; h.setAttribute('role', 'presentation'); list.appendChild(h); }
      var li = document.createElement('li'); li.setAttribute('role', 'option'); li.id = 'cp-' + n; li.className = 'cpitem';
      var a = document.createElement('a'); a.href = r.url; a.textContent = r.label; a.tabIndex = -1; li.appendChild(a);
      if (r.sub) { var s = document.createElement('span'); s.className = 'small muted'; s.textContent = ' ' + r.sub; li.appendChild(s); }
      li.addEventListener('mousemove', function () { mark(n); });
      list.appendChild(li);
    });
    mark(0);
  }
  function mark(n) {
    sel = n;
    list.querySelectorAll('.cpitem').forEach(function (li, k) { li.classList.toggle('on', k === n); li.setAttribute('aria-selected', k === n ? 'true' : 'false'); });
    var on = list.querySelector('.cpitem.on'); if (on) { input.setAttribute('aria-activedescendant', on.id); on.scrollIntoView({ block: 'nearest' }); }
  }
  function fetchNow() {
    fetch('/search.json?q=' + encodeURIComponent(input.value), { credentials: 'same-origin' }).then(function (r) { return r.ok ? r.json() : { results: [] }; })
      .then(function (d) { if (dlg) render(d.results || []); }).catch(function () {});
  }
  function close() { if (!dlg) return; dlg.remove(); dlg = null; if (opener && opener.focus) opener.focus(); }
  function open() {
    if (dlg) return;
    opener = document.activeElement;
    dlg = document.createElement('div'); dlg.className = 'cpback';
    dlg.innerHTML = '<div class="cpbox" role="dialog" aria-modal="true" aria-label="Search"><label for="cp-q" class="sr-only">Search courses, activities or actions</label>' +
      '<input id="cp-q" type="search" autocomplete="off" placeholder="Search courses, activities or actions…" role="combobox" aria-expanded="true" aria-controls="cp-list">' +
      '<ul id="cp-list" role="listbox"></ul><p class="small muted cphint">↑ ↓ to move · Enter to open · Esc to close</p></div>';
    document.body.appendChild(dlg);
    input = dlg.querySelector('input'); list = dlg.querySelector('ul');
    dlg.addEventListener('click', function (e) { if (e.target === dlg) close(); });
    input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(fetchNow, 120); });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { e.preventDefault(); close(); }
      else if (e.key === 'ArrowDown') { e.preventDefault(); if (items.length) mark((sel + 1) % items.length); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); if (items.length) mark((sel - 1 + items.length) % items.length); }
      else if (e.key === 'Enter') { e.preventDefault(); if (items[sel]) location.href = items[sel].url; }
      else if (e.key === 'Tab') { e.preventDefault(); }
    });
    input.focus(); fetchNow();
  }
  btn.addEventListener('click', open);
  document.addEventListener('keydown', function (e) {
    if ((e.ctrlKey || e.metaKey) && (e.key === 'k' || e.key === 'K')) { e.preventDefault(); dlg ? close() : open(); }
  });
})();
