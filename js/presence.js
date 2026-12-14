/* Bridge presence - who is nearby right now.
 * Every open page checks in every 10 s; the server expires rows after 30 s,
 * so a closed tab quietly disappears. Home renders the nearby device list.
 */

(function () {
  'use strict';

  var TICK = 10000;

  function platformGuess() {
    var ua = navigator.userAgent || '';
    if (/Android/i.test(ua)) return 'Android';
    if (/iPhone|iPad|iPod/i.test(ua)) return 'iOS';
    if (/Windows/i.test(ua)) return 'Windows';
    if (/Mac OS X|Macintosh/i.test(ua)) return 'macOS';
    if (/Linux/i.test(ua)) return 'Linux';
    return 'Browser';
  }

  function render(peers) {
    var list = document.getElementById('nearby-list');
    if (!list) return;
    list.textContent = '';
    if (!peers.length) {
      var empty = document.createElement('li');
      empty.className = 'recent-empty';
      var title = document.createElement('span');
      title.className = 'recent-empty-title';
      title.textContent = 'No devices nearby yet.';
      var hint = document.createElement('a');
      hint.className = 'action-secondary';
      hint.href = 'pair.html';
      hint.innerHTML = 'Pair a phone <span aria-hidden="true">→</span>';
      empty.appendChild(title);
      empty.appendChild(hint);
      list.appendChild(empty);
      return;
    }
    peers.forEach(function (p) {
      var li = document.createElement('li');
      li.className = 'device';
      var main = document.createElement('div');
      main.className = 'device-main';
      var meta = document.createElement('span');
      meta.className = 'device-meta';
      meta.textContent = p.platform || 'Device';
      var name = document.createElement('span');
      name.className = 'device-name';
      name.textContent = p.name || 'Device';
      main.appendChild(meta);
      main.appendChild(name);
      li.appendChild(main);
      var pill = document.createElement('span');
      pill.className = 'pill';
      pill.textContent = 'Online';
      li.appendChild(pill);
      list.appendChild(li);
    });
  }

  async function beat() {
    if (document.hidden) return;
    try {
      var out = await window.BridgeApi.json('/v1/presence', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ platform: platformGuess() }),
      });
      render(out.data.peers || []);
    } catch (_) {
      /* backend off: leave the last list alone */
    }
  }

  document.addEventListener('DOMContentLoaded', function () {
    beat();
    setInterval(beat, TICK);
    document.addEventListener('visibilitychange', function () {
      if (!document.hidden) beat();
    });
  });
})();
