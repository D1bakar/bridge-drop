/* Connect gate - an unpaired device gets one clear screen, not a broken app.
 * Probes /v1/devices (the PC answers 200 over loopback, a phone without a
 * device token gets 401) and only then shows the pairing panel.
 */

(function () {
  'use strict';

  var panel = null;

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  }

  function field(id, placeholder, attrs) {
    var input = el('input', 'field-input');
    input.id = id;
    input.placeholder = placeholder;
    Object.keys(attrs || {}).forEach(function (k) { input.setAttribute(k, attrs[k]); });
    return input;
  }

  function build() {
    panel = el('div', 'takeover');
    panel.setAttribute('role', 'dialog');
    panel.setAttribute('aria-modal', 'true');
    panel.setAttribute('aria-labelledby', 'connect-title');

    panel.appendChild(el('p', 'eyebrow', 'Bridge'));
    var title = el('h1', 'takeover-title', 'Connect to your computer.');
    title.id = 'connect-title';
    panel.appendChild(title);
    panel.appendChild(el('p', 'recent-meta',
      'On the computer open Bridge - Pair shows a 6-digit code. Type it here.'))

    var code = field('connect-code', '123456', {
      inputmode: 'numeric', maxlength: '6', autocomplete: 'one-time-code',
      'aria-label': 'Code shown on the computer',
    });
    var name = field('connect-name', 'My phone', {
      maxlength: '60', autocomplete: 'off', 'aria-label': 'This device is called',
    });
    var err = el('span', 'field-error');
    panel.appendChild(code);
    panel.appendChild(name);
    panel.appendChild(err);

    var go = el('a', 'action-primary', 'Connect ');
    var arrow = el('span', '', '→');
    arrow.setAttribute('aria-hidden', 'true');
    go.appendChild(arrow);
    go.href = '#';
    go.addEventListener('click', async function (e) {
      e.preventDefault();
      var value = (code.value || '').replace(/\D/g, '').slice(0, 6);
      if (value.length !== 6) {
        err.textContent = 'Enter the 6-digit code.';
        return;
      }
      try {
        var out = await window.BridgeApi.json('/v1/pair/claim', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            code: value,
            name: name.value.trim() || 'My phone',
            platform: 'Browser',
          }),
        });
        window.BridgeApi.saveToken(out.data.deviceToken);
        window.location.reload();
      } catch (ex) {
        err.textContent = ex && ex.status === 403
          ? 'Wrong or expired code - get a new one on the computer.'
          : 'Could not connect - try again.';
      }
    });
    panel.appendChild(go);

    document.body.appendChild(panel);
    code.focus();
  }

  async function check() {
    if (panel || document.hidden) return;
    try {
      await window.BridgeApi.json('/v1/devices');
    } catch (e) {
      if (e && e.status === 401) build();
    }
  }

  document.addEventListener('DOMContentLoaded', check);
  document.addEventListener('visibilitychange', function () {
    if (!document.hidden) check();
  });
})();
