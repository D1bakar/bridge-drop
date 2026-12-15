/* Bridge pair page — QR code, short code, claim, trusted devices.
 * PRD FR-2/FR-3: scan → open ?code= → claim → token stored → trusted.
 */

(function () {
  'use strict';

  function el(id) { return document.getElementById(id); }

  function link(text) {
    var a = document.createElement('a');
    a.className = 'action-secondary';
    a.href = '#';
    a.innerHTML = text + ' <span aria-hidden="true">→</span>';
    return a;
  }

  function pill(text, attention) {
    var s = document.createElement('span');
    s.className = 'pill' + (attention ? ' pill-attention' : '');
    s.textContent = text;
    return s;
  }

  function queryCode() {
    var m = /[?&]code=(\d{6})/.exec(window.location.search || '');
    return m ? m[1] : '';
  }

  var currentCode = '';
  var chosenHost = '';

  function qrSrc(code) {
    var q = '/v1/pair/qr?code=' + encodeURIComponent(code);
    if (chosenHost) q += '&host=' + encodeURIComponent(chosenHost);
    return window.BridgeApi.base() + q;
  }

  async function showCode(code) {
    currentCode = code;
    el('pair-code').textContent = code.split('').join(' ');
    const img = el('pair-qr');
    img.style.display = 'none';
    img.onload = () => { img.style.display = ''; };
    img.src = qrSrc(code);
    el('pair-hint').textContent = 'Scan with the phone camera. Expires in 5 minutes, one use.';
  }

  function renderAddresses(info) {
    // A PC can be on several networks (home Wi-Fi + phone hotspot). List every
    // address the phone might reach; tapping one points the QR at it.
    var box = el('lan-url');
    if (!box) return;
    box.textContent = '';
    var urls = info && info.lan_urls && info.lan_urls.length
      ? info.lan_urls
      : (info && info.lan_url ? [info.lan_url] : []);
    urls.forEach(function (u, i) {
      var a = document.createElement('a');
      a.className = 'action-secondary';
      a.href = '#';
      a.textContent = (i === 0 ? 'Phone opens ' : 'or ') + u;
      a.addEventListener('click', function (e) {
        e.preventDefault();
        try { chosenHost = new URL(u).hostname; } catch (_) { chosenHost = ''; }
        if (currentCode) showCode(currentCode);
        el('pair-hint').textContent = 'QR points at ' + u + '. Expires in 5 minutes, one use.';
      });
      box.appendChild(a);
      if (i < urls.length - 1) box.appendChild(document.createElement('br'));
    });
  }

  async function newCode() {
    try {
      var out = await window.BridgeApi.json('/v1/pair/code', { method: 'POST' });
      chosenHost = '';
      showCode(out.data.code);
      var info = await window.BridgeApi.json('/v1/info').catch(function () { return null; });
      renderAddresses(info && info.data);
    } catch (e) {
      if (e && e.status === 401) {
        // Not the computer: this device can only enter a code. Give the exact
        // loopback URL the QR lives on so there is nothing to guess.
        var port = window.location.port || (window.location.protocol === 'https:' ? '443' : '80');
        showClaim('', 'This device cannot show a code. On the computer, open ' +
          'http://127.0.0.1:' + port + '/pair.html - it shows the QR and code - ' +
          'then enter the code here.');
      } else {
        window.BridgeApi.toast('Pairing offline — check that Bridge is running.');
      }
    }
  }

  function claimCode() {
    return (el('claim-code-input').value || '').replace(/\D/g, '').slice(0, 6);
  }

  function showClaim(code, hint) {
    el('show-block').style.display = 'none';
    el('claim-block').style.display = '';
    if (code) el('claim-code-input').value = code;
    var line = el('claim-hint');
    if (line) {
      line.textContent = hint || '';
      line.hidden = !hint;
    }
    el('claim-go').onclick = function (e) {
      e.preventDefault();
      claim();
    };
  }

  async function claim(code) {
    code = code || claimCode();
    var name = el('pair-name').value.trim() || 'Guest phone';
    var err = el('pair-error');
    if (!/^\d{6}$/.test(code)) {
      if (err) err.textContent = 'Enter the 6-digit code from the computer.';
      return;
    }
    try {
      var out = await window.BridgeApi.json('/v1/pair/claim', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code: code, name: name, platform: browserPlatform() }),
      });
      window.BridgeApi.saveToken(out.data.deviceToken);
      el('claim-block').style.display = 'none';
      var done = el('paired-block');
      done.style.display = '';
      el('pair-fingerprint').textContent = out.data.fingerprint;
    } catch (e) {
      if (err) err.textContent = e.status === 403 ? 'Wrong or expired code - ask for a new one.' : 'Could not pair - try again.';
    }
  }

  function browserPlatform() {
    var ua = navigator.userAgent || '';
    if (/Android/i.test(ua)) return 'Android';
    if (/iPhone|iPad|iPod/i.test(ua)) return 'iOS';
    return 'Browser';
  }

  async function loadDevices() {
    var list = el('devices-list');
    if (!list) return;
    list.textContent = '';
    try {
      var out = await window.BridgeApi.json('/v1/devices');
      if (!out.data.devices.length) {
        var li = document.createElement('li');
        li.className = 'recent-empty';
        var t = document.createElement('span');
        t.className = 'recent-empty-title';
        t.textContent = 'No paired devices yet.';
        li.appendChild(t);
        list.appendChild(li);
        return;
      }
      out.data.devices.forEach(function (d) {
        var li = document.createElement('li');
        li.className = 'device';
        var main = document.createElement('div');
        main.className = 'device-main';
        var meta = document.createElement('span');
        meta.className = 'device-meta';
        meta.textContent = (d.platform || 'Device') + ' · ' + (d.fingerprint || '');
        var name = document.createElement('span');
        name.className = 'device-name';
        name.textContent = d.name;
        main.appendChild(meta);
        main.appendChild(name);
        li.appendChild(main);
        var side = document.createElement('div');
        side.className = 'recent-side';
        side.appendChild(pill('Paired'));
        var revoke = link('Remove');
        revoke.addEventListener('click', function (e) {
          e.preventDefault();
          if (revoke.dataset.armed) {
            revokeDevice(d.id);
          } else {
            revoke.dataset.armed = '1';
            revoke.innerHTML = 'Sure? <span aria-hidden="true">→</span>';
          }
        });
        side.appendChild(revoke);
        li.appendChild(side);
        list.appendChild(li);
      });
    } catch (e) {
      if (!(e && e.status === 401)) {
        window.BridgeApi.toast('Devices offline — check that Bridge is running.');
      }
    }
  }

  async function revokeDevice(id) {
    try {
      await window.BridgeApi.json('/v1/devices/' + encodeURIComponent(id), { method: 'DELETE' });
      loadDevices();
      window.BridgeApi.toast('Revoked →');
    } catch (e) {
      window.BridgeApi.toast('Revoke failed — try again.');
    }
  }

  function init() {
    var code = queryCode();
    if (code && !window.BridgeApi.token()) {
      showClaim(code, 'Scan the QR on the computer, or enter its code below.');
      el('paired-home').addEventListener('click', function () {
        window.location.href = '/';
      });
    } else {
      newCode();
      el('new-code').addEventListener('click', function (e) {
        e.preventDefault();
        newCode();
      });
    }
    loadDevices();
  }

  document.addEventListener('DOMContentLoaded', init);
})();
