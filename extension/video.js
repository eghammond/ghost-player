"use strict";

// Returns { videoId, start } if the URL is a single YouTube video, otherwise null.
// `start` is in seconds; 0 means from the beginning.
function parseVideo(href) {
  let url;
  try {
    url = new URL(href);
  } catch {
    return null;
  }
  if (url.protocol !== "https:" && url.protocol !== "http:") return null;

  const path = url.pathname.split("/").filter(Boolean);
  let videoId = null;
  if (url.hostname === "youtu.be") {
    videoId = path[0];
  } else if (["youtube.com", "www.youtube.com", "m.youtube.com"].includes(url.hostname)) {
    if (path[0] === "watch") videoId = url.searchParams.get("v");
    else if (path[0] === "shorts" || path[0] === "live") videoId = path[1];
  }
  if (!/^[A-Za-z0-9_-]{11}$/.test(videoId || "")) return null;

  const hashTime = new URLSearchParams(url.hash.slice(1)).get("t");
  const time = url.searchParams.get("t") || url.searchParams.get("start") || hashTime;
  return { videoId, start: parseTime(time) };
}

// Accepts "90", "90s" and "1h2m3s".
function parseTime(text) {
  const match = /^(?:(\d{1,4})h)?(?:(\d{1,5})m)?(?:(\d{1,6})s?)?$/.exec(text || "");
  if (!match) return 0;
  const [, hours, minutes, seconds] = match.map((part) => Number(part || 0));
  return hours * 3600 + minutes * 60 + seconds;
}

function watchURL({ videoId, start }) {
  return `https://www.youtube.com/watch?v=${videoId}${start ? `&t=${start}s` : ""}`;
}

if (typeof module !== "undefined") module.exports = { parseVideo, watchURL };
