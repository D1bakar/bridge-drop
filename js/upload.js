/* M0 upload — drop file → POST /v1/files with progress label.
 * Design: label swaps to heading-sm on dragover (CSS); text updates only.
 * Backend down → "Bridge is offline — is it running?" Mock list untouched (c4 refreshes it).
 * Single-terminal mode (:8000) uses same origin; Live Server mode uses :8000 on same host.
 */

const API_BASE = (() => {
  // One source of truth for the backend origin (same-origin on :8000, hosted
  // https origin, or LAN host:8000) lives in js/api.js.
  try {
    if (window.BridgeApi && window.BridgeApi.base) return window.BridgeApi.base();
  } catch (_) {}
  const raw = window.location.hostname || "localhost";
  const host = raw === "localhost" ? "127.0.0.1" : raw;
  return `http://${host}:8000`;
})();

function setDropLabel(text) {
  const label = document.querySelector("#dropzone .dropzone-label");
  if (label) label.textContent = text;
}

function setTx(frac) {
  // Drives the pulse journey across the bridge mark (R3 transfer motion).
  const zone = document.getElementById("dropzone");
  if (zone) zone.style.setProperty("--tx", Math.max(0, Math.min(1, frac || 0)));
}

function flashDone() {
  const zone = document.getElementById("dropzone");
  if (!zone) return;
  setTx(1);
  zone.classList.add("is-done");
  setTimeout(() => {
    zone.classList.remove("is-done");
    setTx(0);
  }, 1400);
}

function setLoading(on) {
  // Bridge mark breathes while bytes move; null-safe off Home.
  const mark = document.querySelector(".bridge-mark") || document.querySelector(".glyph");
  if (mark) mark.classList.toggle("is-loading", !!on);
  try {
    document.body.classList.toggle("is-transferring", !!on);
  } catch (_) {}
}

function uploadFile(file) {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open("POST", `${API_BASE}/v1/files`);
    try {
      const tok = window.BridgeApi && window.BridgeApi.token ? window.BridgeApi.token() : "";
      if (tok) xhr.setRequestHeader("X-Device-Token", tok);
    } catch (_) {}
    xhr.upload.addEventListener("progress", (e) => {
      if (e.lengthComputable) {
        setDropLabel(`Uploading ${Math.round((e.loaded / e.total) * 100)}%`);
        setTx(e.total ? e.loaded / e.total : 0);
      } else {
        setDropLabel("Uploading…");
      }
    });
    xhr.addEventListener("load", () => {
      setLoading(false);
      if (xhr.status === 201) {
        setDropLabel("Received →");
        flashDone();
        resolve(JSON.parse(xhr.responseText));
      } else {
        let why = `Failed (${xhr.status}) — try again`;
        try {
          const j = JSON.parse(xhr.responseText);
          if (j && j.detail) why = String(j.detail);
        } catch (_) {}
        setDropLabel(why);
        setTx(0);
        reject(new Error(`upload ${xhr.status}`));
      }
    });
    xhr.addEventListener("error", () => {
      setLoading(false);
      setDropLabel("Bridge is offline — is it running?");
      setTx(0);
      reject(new Error("network"));
    });
    const form = new FormData();
    form.append("file", file, file.name);
    setDropLabel("Uploading 0%");
    setLoading(true);
    xhr.send(form);
  });
}

function initUpload() {
  const zone = document.getElementById("dropzone");
  if (!zone) return;
  let uploadGen = 0;
  // Every dropped/picked file goes, one after another; the old code silently
  // sent only the first file of a multi-file drop.
  const sendAll = async (files) => {
    if (!files || files.length === 0) return;
    const gen = ++uploadGen;
    const list = Array.from(files);
    for (let i = 0; i < list.length; i++) {
      try {
        if (list.length > 1) setDropLabel(`Uploading ${i + 1}/${list.length}…`);
        await uploadFile(list[i]);
      } catch (_) {
        /* keep sending the rest */
      }
    }
    if (window.BridgeRecent) window.BridgeRecent.refresh();
    // Return to the resting label unless a new drop started meanwhile.
    setTimeout(() => {
      if (gen === uploadGen) {
        setDropLabel("Drop files here");
        setTx(0);
      }
    }, 2000);
  };
  zone.addEventListener("drop", (e) => {
    sendAll(e.dataTransfer && e.dataTransfer.files);
  });
  // Phone path: no drag-drop on touch — native picker via the label.
  const picker = document.getElementById("file-input");
  if (picker) {
    picker.addEventListener("change", () => {
      sendAll(picker.files);
      picker.value = ""; // allow re-picking the same file
    });
  }
}

document.addEventListener("DOMContentLoaded", initUpload);

window.BridgeUpload = { API_BASE, uploadFile };
window.BridgeSpin = setLoading;
