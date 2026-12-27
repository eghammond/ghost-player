"use strict";

// YouTube swaps pages in place when you click a video, so Firefox never makes a request the background
// script could catch. Turn those clicks into ordinary navigations. Clicks that open a new tab already are.
let state = null;
loadState().then((loaded) => { state = loaded; });
onStateChanged((changed) => { state = changed; });

window.addEventListener("click", (event) => {
  if (!state || !isActive(state) || !event.isTrusted || event.button !== 0) return;
  if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  const link = event.composedPath().find((node) => node.localName === "a" && node.href);
  if (!link || !parseVideo(link.href)) return;
  // Leave timestamps and chapters of the video already on this page alone.
  if (parseVideo(link.href).videoId === parseVideo(location.href)?.videoId) return;
  event.preventDefault();
  event.stopImmediatePropagation();
  location.assign(link.href);
}, true);
