/* Analytics: apply a choice as soon as it changes (the Show button stays for keyboard and no-script use). */
(function () {
  var f = document.querySelector('form.an-controls');
  if (!f) return;
  f.querySelectorAll('select').forEach(function (s) { s.addEventListener('change', function () { f.submit(); }); });
})();
