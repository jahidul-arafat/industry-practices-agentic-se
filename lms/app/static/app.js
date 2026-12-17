/* Reload the page while a local AI job is still working (marked with data-ai-pending), for up to about 4 minutes. */
(function () {
  if (!document.querySelector('[data-ai-pending]')) { sessionStorage.removeItem('aiReloads'); return; }
  var n = +(sessionStorage.getItem('aiReloads') || 0);
  if (n > 60) return;
  setTimeout(function () { sessionStorage.setItem('aiReloads', n + 1); location.reload(); }, 4000);
})();
