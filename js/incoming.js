/* Bridge incoming - full-canvas accept sheet for transfers aimed at this device.
 * Polls /v1/pending (the server already scopes it to this device) and shows
 * one request at a time, AirDrop-style. Accept finalizes; decline discards.
 */

(function () {
  'use strict';

  var POLL = 4000;
  var overlay = null;
  var current = null;

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }

  function close() {
    if (overlay) overlay.remove();
    overlay = null;
    current = null;
  }

  function act(action) {
    if (!current) return;
    var item = current;
    close();
    window.BridgeApi.json('/v1/feed/' + action + '/' + encodeURIComponent(item.id), {
      method: 'POST',
    }).then(function () {
      window.BridgeApi.toast(action === 'accept' ? 'Received →' : 'Declined →');
      if (window.BridgeRecent) window.BridgeRecent.refresh();
      if (window.BridgeFeed) window.BridgeFeed.load('');
    }).catch(function () {
      window.BridgeApi.toast('That transfer is gone.', { sticky: true });
    }).finally(poll);
  }

  function show(item) {
    current = item;
    overlay = el('div', 'takeover');
    overlay.setAttribute('role', 'dialog');
    overlay.setAttribute('aria-modal', 'true');
    overlay.setAttribute('aria-labelledby', 'incoming-title');

    overlay.appendChild(el('p', 'eyebrow', 'Incoming'));
    var title = el('h1', 'takeover-title', (item.sender || 'A device') + ' sent you a file.');
    title.id = 'incoming-title';
    overlay.appendChild(title);
    overlay.appendChild(el('p', 'recent-meta',
      item.name + ' · ' + window.BridgeApi.fmtSize(item.size || 0)));

    var accept = el('a', 'action-primary', 'Accept ');
    accept.href = '#';
    var acceptArrow = el('span', '', '→');
    acceptArrow.setAttribute('aria-hidden', 'true');
    accept.appendChild(acceptArrow);
    accept.addEventListener('click', function (e) {
      e.preventDefault();
      act('accept');
    });
    overlay.appendChild(accept);

    var decline = el('a', 'action-secondary', 'Decline ');
    decline.href = '#';
    var declineArrow = el('span', '', '→');
    declineArrow.setAttribute('aria-hidden', 'true');
    decline.appendChild(declineArrow);
    decline.addEventListener('click', function (e) {
      e.preventDefault();
      act('decline');
    });
    overlay.appendChild(decline);

    document.body.appendChild(overlay);
    accept.focus();
  }

  async function poll() {
    if (document.hidden || overlay) return;
    try {
      var out = await window.BridgeApi.json('/v1/pending');
      var items = out.data.items || [];
      if (items.length) show(items[0]);
    } catch (_) {
      /* backend off */
    }
  }

  document.addEventListener('DOMContentLoaded', function () {
    poll();
    setInterval(poll, POLL);
    document.addEventListener('visibilitychange', function () {
      if (!document.hidden) poll();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && overlay) close();
    });
  });
})();
