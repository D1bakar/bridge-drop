/* First run - point a new user at pairing until a phone has connected. */

(function () {
  'use strict';

  async function init() {
    var section = document.getElementById('onboarding');
    if (!section) return;
    try {
      var out = await window.BridgeApi.json('/v1/devices');
      if ((out.data.devices || []).length) return;
    } catch (_) {
      return; // backend off: the normal offline state is enough
    }
    section.hidden = false;
  }

  document.addEventListener('DOMContentLoaded', init);
})();
