/* Graded quiz attempt (LMS-019): restore saved answers, autosave a moment after each change, show the time left and, when the
   time limit runs out, submit the answers. The server accepts a submission up to 30 seconds late; after that it submits what
   was saved. */
(function () {
  var f = document.getElementById('quizform');
  if (!f) return;
  var url = f.getAttribute('data-save'), dl = f.getAttribute('data-deadline');
  var saved = document.getElementById('quiz-saved'), left = document.getElementById('quiz-left');
  var draft = {};
  try { draft = JSON.parse(document.getElementById('quiz-draft').textContent || '{}') || {}; } catch (e) { draft = {}; }
  Object.keys(draft).forEach(function (name) {
    var vals = (draft[name] || []).map(String);
    Array.prototype.forEach.call(f.elements, function (el) {
      if (el.name !== name) return;
      if (el.type === 'radio' || el.type === 'checkbox') el.checked = vals.indexOf(el.value) >= 0;
      else if (vals.length) el.value = vals[0];
    });
  });
  var timer = null, busy = false, again = false, done = false;
  function save() {
    if (busy) { again = true; return; }
    busy = true;
    fetch(url, { method: 'POST', body: new FormData(f), credentials: 'same-origin' }).then(function (r) { return r.json(); }).then(function (j) {
      if (saved) saved.textContent = j.saved ? 'Answers saved ' + new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })
                                             : (j.submitted ? 'This attempt is already submitted.' : 'Not saved: the time is up.');
    }).catch(function () { if (saved) saved.textContent = 'Not saved: check your connection. Keep this page open.'; })
      .then(function () { busy = false; if (again) { again = false; save(); } });
  }
  function changed() { if (done) return; clearTimeout(timer); timer = setTimeout(save, 1500); }
  f.addEventListener('change', changed);
  f.addEventListener('input', changed);
  f.addEventListener('submit', function () { done = true; clearTimeout(timer); });
  if (!dl || !left) return;
  var end = new Date(dl).getTime();
  function tick() {
    var ms = end - Date.now();
    if (ms <= 0) {
      left.textContent = '0:00';
      if (!done) { done = true; clearTimeout(timer); f.action = f.action + (f.action.indexOf('?') < 0 ? '?' : '&') + 'auto=1'; f.submit(); }
      return;
    }
    var s = Math.ceil(ms / 1000), m = Math.floor(s / 60);
    left.textContent = m + ':' + String(s % 60).padStart(2, '0');
    if (s <= 60) left.parentNode.classList.add('urgent');
    setTimeout(tick, 1000 - (ms % 1000 || 0) + 5);
  }
  tick();
})();
