"use strict";

const PLAYER = browser.runtime.getURL("player.html");
const allowed = new Map(); // tab ID -> video ID the user chose to watch on YouTube

let state;
const ready = loadState().then(applyState);
onStateChanged(applyState);

function applyState(newState) {
  state = newState;
  const active = isActive(state);
  browser.browserAction.setIcon({ path: `icons/${active ? "on" : "off"}.svg` });
  const label = active ? "on" : state.enabled ? "paused" : "off";
  browser.browserAction.setTitle({ title: `Quiet Player: ${label}` });
  // Refresh the button when a pause runs out.
  if (label === "paused") browser.alarms.create("resume", { when: state.pausedUntil });
  else browser.alarms.clear("resume");
}

browser.alarms.onAlarm.addListener(() => applyState(state));

function playerURL({ videoId, start }) {
  return `${PLAYER}?${new URLSearchParams({ v: videoId, ...(start && { t: start }) })}`;
}

browser.webRequest.onBeforeRequest.addListener(async (request) => {
  await ready;
  const video = parseVideo(request.url);
  if (!isActive(state) || !video || request.method !== "GET" || request.tabId < 0) return {};
  if (allowed.get(request.tabId) === video.videoId) return {};

  // The tab is already on this video, so this is a reload or a tab Firefox is restoring.
  const tab = await browser.tabs.get(request.tabId).catch(() => null);
  if (tab && parseVideo(tab.url)?.videoId === video.videoId) return {};

  browser.tabs.update(request.tabId, { url: playerURL(video) });
  return { cancel: true };
}, { urls: ["*://*.youtube.com/*", "*://youtu.be/*"], types: ["main_frame"] }, ["blocking"]);

// YouTube's embedded player won't run without a Referer, and Firefox sends none from extension pages.
// This only touches the player on our own page, not videos embedded in other sites.
browser.webRequest.onBeforeSendHeaders.addListener((request) => {
  if (!request.documentUrl?.startsWith(PLAYER)) return {};
  const requestHeaders = request.requestHeaders.filter((header) => header.name.toLowerCase() !== "referer");
  requestHeaders.push({ name: "Referer", value: "https://quiet-player.example/" });
  return { requestHeaders };
}, { urls: ["https://www.youtube-nocookie.com/embed/*"], types: ["sub_frame"] }, ["blocking", "requestHeaders"]);

async function openOnYouTube(url, video, tab) {
  allowed.set(tab.id, video.videoId);
  await browser.tabs.update(tab.id, { url });
}

const VIDEO_PAGES = ["watch*", "shorts/*", "live/*"].flatMap((path) =>
  ["*://youtube.com/", "*://www.youtube.com/", "*://m.youtube.com/"].map((site) => site + path));
const VIDEO_LINKS = [...VIDEO_PAGES, "*://youtu.be/*"];
browser.menus.create({
  id: "player", title: "Open in Quiet Player", contexts: ["link"], targetUrlPatterns: VIDEO_LINKS,
});
browser.menus.create({
  id: "youtube", title: "Open on YouTube Instead", contexts: ["link"], targetUrlPatterns: VIDEO_LINKS,
});
browser.menus.create({
  id: "player-page", title: "Open This Video in Quiet Player", contexts: ["page", "video"],
  documentUrlPatterns: VIDEO_PAGES,
});

browser.menus.onClicked.addListener(async (info, tab) => {
  const url = info.menuItemId === "player-page" ? info.pageUrl : info.linkUrl;
  const video = parseVideo(url);
  if (!video) return;
  if (info.menuItemId === "player-page") {
    await browser.tabs.update(tab.id, { url: playerURL(video) });
  } else if (info.menuItemId === "player") {
    await browser.tabs.create({ openerTabId: tab?.id, url: playerURL(video) });
  } else {
    // Create the tab empty so the video can be allowed there before it starts loading.
    await openOnYouTube(url, video, await browser.tabs.create({ openerTabId: tab?.id }));
  }
});

browser.tabs.onRemoved.addListener((tabId) => allowed.delete(tabId));

// Sent by the player page's Watch on YouTube button.
browser.runtime.onMessage.addListener(async (message, sender) => {
  const video = parseVideo(message.watch);
  if (video && sender.tab && sender.url.startsWith(PLAYER)) await openOnYouTube(watchURL(video), video, sender.tab);
});
