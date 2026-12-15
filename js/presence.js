/* Bridge presence - who is nearby right now, and where a send goes.
 * Every open page checks in every 10 s; the server expires rows after 30 s,
 * so a closed tab quietly disappears. Home renders the nearby list, Send
 * renders the destination picker (window.BridgeTarget).
 */

(function () {
  'use strict';

  var TICK = 10000;
  var selectedId = ''; // '' means the computer running Bridge
  var serverName = 'This computer';

  function platformGuess() {
    var ua = navigator.userAgent || '';
    if (/Android/i.test(ua)) return 'Android';
    if (/iPhone|iPad|iPod/i.test(ua)) return 'iOS';
    if (/Windows/i.test(ua)) return 'Windows';
    if (/Mac OS X|Macintosh/i.test(ua)) return 'macOS';
    if (/Linux/i.test(ua)) return 'Linux';
    return 'Browser';
  }

  function deviceRow(name, meta, selected, onPick) {
    var li = document.createElement('li');
    li.className = 'device' + (selected ? ' is-selected' : '');
    var main = document.createElement('div');
    main.className = 'device-main';
    var metaEl = document.createElement('span');
    metaEl.className = 'device-meta';
    metaEl.textContent = meta;
    var nameEl = document.createElement('span');
    nameEl.className = 'device-name';
    nameEl.textContent = name;
    if (selected) {
      var arrow = document.createElement('span');
      arrow.setAttribute('aria-hidden', 'true');
      arrow.textContent = ' →';
      nameEl.appendChild(arrow);
    }
    main.appendChild(metaEl);
    main.appendChild(nameEl);
    li.appendChild(main);
    if (onPick) {
      li.addEventListener('click', onPick);
      li.setAttribute('tabindex', '0');
      li.setAttribute('role', 'button');
      li.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          onPick();
        }
      });
    }
    return li;
  }

  function renderNearby(peers) {
    var list = document.getElementById('nearby-list');
    if (!list) return;
    list.textContent = '';
    if (!peers.length) {
      var empty = document.createElement('li');
      empty.className = 'recent-empty';
      var title = document.createElement('span');
      title.className = 'recent-empty-title';
      var onPhone = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent || '');
      title.textContent = onPhone ? 'Not connected yet.' : 'No devices nearby yet.';
      var hint = document.createElement('a');
      hint.className = 'action-secondary';
      hint.href = 'pair.html';
      hint.innerHTML = (onPhone ? 'Connect to the computer' : 'Pair a phone') +
        ' <span aria-hidden="true">→</span>';
      empty.appendChild(title);
      empty.appendChild(hint);
      list.appendChild(empty);
      return;
    }
    peers.forEach(function (p) {
      var li = deviceRow(p.name || 'Device', p.platform || 'Device', false, null);
      var pill = document.createElement('span');
      pill.className = 'pill';
      pill.textContent = 'Online';
      li.appendChild(pill);
      list.appendChild(li);
    });
  }

  function renderTargets(peers) {
    var list = document.getElementById('target-list');
    if (!list) return;
    var options = [{ id: '', name: serverName, platform: 'Computer' }].concat(
      peers.map(function (p) {
        return { id: p.id, name: p.name || 'Device', platform: p.platform || 'Device' };
      })
    );
    if (!options.some(function (o) { return o.id === selectedId; })) selectedId = '';
    list.textContent = '';
    options.forEach(function (o) {
      list.appendChild(deviceRow(o.name, o.platform, o.id === selectedId, function () {
        selectedId = o.id;
        renderTargets(peers);
      }));
    });
  }

  function render(peers) {
    renderNearby(peers);
    renderTargets(peers);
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

  async function loadServerName() {
    try {
      var out = await window.BridgeApi.json('/v1/info');
      if (out.data && out.data.name) serverName = out.data.name;
    } catch (_) {}
  }

  window.BridgeTarget = {
    get: function () { return selectedId; },
  };

  document.addEventListener('DOMContentLoaded', function () {
    loadServerName();
    beat();
    setInterval(beat, TICK);
    document.addEventListener('visibilitychange', function () {
      if (!document.hidden) beat();
    });
  });
})();
