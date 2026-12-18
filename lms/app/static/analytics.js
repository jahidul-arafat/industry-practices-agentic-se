/* Analytics: apply a choice as soon as it changes (the Show button stays for keyboard and no-script use); the student
   finder narrows the student list as you type (name or student ID). */
(function () {
  var f = document.querySelector('form.an-controls');
  if (!f) return;
  f.querySelectorAll('select').forEach(function (s) { s.addEventListener('change', function () { f.submit(); }); });
  var find = document.getElementById('an-find'), sel = document.getElementById('an-student');
  if (find && sel) {
    find.addEventListener('input', function () {
      var q = find.value.trim().toLowerCase(), first = null;
      Array.prototype.forEach.call(sel.options, function (o, i) {
        if (!i) return;
        var hit = !q || o.text.toLowerCase().indexOf(q) >= 0;
        o.hidden = !hit;
        if (hit && !first) first = o;
      });
    });
    find.addEventListener('keydown', function (e) {
      if (e.key !== 'Enter') return;
      e.preventDefault();
      var o = Array.prototype.find.call(sel.options, function (x, i) { return i && !x.hidden; });
      if (o) { sel.value = o.value; f.submit(); }
    });
  }
})();
