"use strict";

// The on/off switch and pause live in storage, so every part of the extension sees the same thing.
const DEFAULT_STATE = { enabled: true, pausedUntil: 0 };

function isActive(state) {
  return state.enabled && Date.now() >= state.pausedUntil;
}

function loadState() {
  return browser.storage.local.get(DEFAULT_STATE);
}

function onStateChanged(callback) {
  browser.storage.onChanged.addListener(async () => callback(await loadState()));
}
