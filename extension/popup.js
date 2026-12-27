"use strict";

const HOUR = 60 * 60 * 1000;
const element = (id) => document.getElementById(id);

function render(state) {
  const active = isActive(state);
  const until = new Date(state.pausedUntil).toLocaleTimeString([], { hour: "numeric", minute: "2-digit" });
  element("enabled").checked = state.enabled;
  element("status").textContent = active ? "Videos play in Quiet Player."
    : state.enabled ? `Paused until ${until}.` : "Videos open on YouTube.";
  element("pause").textContent = state.enabled && !active ? "Resume now" : "Pause for 1 hour";
  element("pause").disabled = !state.enabled;
}

element("enabled").addEventListener("change", (event) => {
  browser.storage.local.set({ enabled: event.target.checked, pausedUntil: 0 });
});
element("pause").addEventListener("click", async () => {
  const active = isActive(await loadState());
  await browser.storage.local.set({ pausedUntil: active ? Date.now() + HOUR : 0 });
});

loadState().then(render);
onStateChanged(render);
