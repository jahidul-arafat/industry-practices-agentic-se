/* Reflection and document pages: live word counts and autosave (15 s after the last change, and when leaving the page).
   The server keeps a version number: for team documents an older version is refused instead of overwriting a teammate. */
(function () {
  var f = document.getElementById('formfill');
  if (!f) return;
  var state = document.getElementById('savestate');
  function count(t) { var n = (t.value.match(/\w+/g) || []).length; var c = t.parentNode.querySelector('.wc'); if (c) c.textContent = n + ' words'; }
  f.querySelectorAll('textarea[data-words]').forEach(function (t) { t.addEventListener('input', function () { count(t); }); });
  if (f.getAttribute('data-autosave') !== '1') return;
  var timer = null, dirty = false, busy = false;
  function save() {
    if (!dirty || busy) return;
    busy = true; dirty = false;
    var data = new FormData(f); data.delete('submit');
    state.textContent = 'Saving…';
    fetch(f.action, { method: 'POST', body: data, credentials: 'same-origin', headers: { 'X-Autosave': '1' } })
      .then(function (r) { return r.json().catch(function () { return { ok: false, error: 'Could not save.' }; }); })
      .then(function (d) {
        busy = false;
        if (d.ok) { f.querySelector('input[name=version]').value = d.version; state.textContent = 'Saved ' + d.saved + '.'; }
        else { state.textContent = d.error || 'Could not save. Your text is still on this page; try Save draft.'; if (!d.stale) dirty = true; }
      }).catch(function () { busy = false; dirty = true; state.textContent = 'Offline: not saved yet. Your text is still on this page.'; });
  }
  f.addEventListener('input', function () { dirty = true; state.textContent = 'Unsaved changes…'; clearTimeout(timer); timer = setTimeout(save, 15000); });
  document.addEventListener('visibilitychange', function () { if (document.hidden) save(); });
  window.addEventListener('beforeunload', function (e) { if (dirty && !f.submitting) { save(); } });
  f.addEventListener('submit', function () { f.submitting = true; clearTimeout(timer); });
})();
