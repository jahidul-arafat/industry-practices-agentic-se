// Admin › Architecture: show the chosen part as soon as a drop-down changes (the Show button stays for keyboard and no-script use).
(function () {
  var f = document.getElementById('archpick');
  if (!f) return;
  var s = document.getElementById('arch-s'), v = document.getElementById('arch-v');
  s.addEventListener('change', function () { v.disabled = s.value === 'facts'; f.submit(); });
  v.addEventListener('change', function () { f.submit(); });
})();
