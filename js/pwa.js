/* Bridge PWA registration + install prompt.
 * Keeps installability (manifest + SW) and offers the native install when
 * the browser says it is available (Settings shows the link).
 */

(function () {
  'use strict';

  var deferred = null;

  window.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault();
    deferred = e;
    var hint = document.getElementById('install-hint');
    if (hint) hint.textContent = 'Install Bridge as an app:';
    var link = document.getElementById('install-app');
    if (!link) return;
    link.hidden = false;
    link.addEventListener('click', function (ev) {
      ev.preventDefault();
      if (!deferred) return;
      deferred.prompt();
      deferred.userChoice.finally(function () {
        deferred = null;
        link.hidden = true;
      });
    });
  });

  window.addEventListener('appinstalled', function () {
    deferred = null;
    var link = document.getElementById('install-app');
    if (link) link.hidden = true;
    var hint = document.getElementById('install-hint');
    if (hint) hint.textContent = 'Bridge is installed.';
  });

  if (!('serviceWorker' in navigator)) return;
  // Only register on http(s) — file:// has no SW scope.
  if (window.location.protocol !== 'http:' && window.location.protocol !== 'https:') return;
  window.addEventListener('load', function () {
    navigator.serviceWorker.register('/sw.js').catch(function () {});
  });
})();
