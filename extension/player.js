"use strict";

const ORIGIN = "https://www.youtube-nocookie.com";
const element = (id) => document.getElementById(id);
const frame = element("player");
const query = new URLSearchParams(location.search);
const video = parseVideo(watchURL({ videoId: query.get("v"), start: Number(query.get("t")) || 0 }));

let heard = false; // whether YouTube's player has answered
let position = video?.start || 0;

function fail(message, canRetry) {
  frame.remove();
  element("message").textContent = message;
  element("retry").hidden = !canRetry;
  element("retry").after(element("watch")); // the way out belongs next to the message
  element("problem").hidden = false;
}

// Messages use the protocol of YouTube's own IFrame API, which can't be loaded here because extensions
// may not run remote code.
function send(message) {
  frame.contentWindow?.postMessage(JSON.stringify({ id: 1, channel: "widget", ...message }), ORIGIN);
}

window.addEventListener("message", ({ data, origin, source }) => {
  if (origin !== ORIGIN || source !== frame.contentWindow) return;
  let message;
  try {
    message = JSON.parse(data);
  } catch {
    return;
  }
  heard = true;
  const info = message.info;
  if (info?.videoData?.title) {
    document.title = element("title").textContent = info.videoData.title;
    element("author").textContent = info.videoData.author || "";
  }
  if (info?.currentTime) position = info.currentTime;
  if (message.event !== "onError") return;
  if (info === 101 || info === 150) fail("The owner only allows this video to play on YouTube.", false);
  else if (info === 100) fail("This video was removed or is private.", false);
  else fail(`YouTube's player stopped working (error ${info}).`, true);
});

frame.addEventListener("load", () => {
  send({ event: "listening" });
  send({ event: "command", func: "addEventListener", args: ["onError"] });
  frame.focus(); // so the player's keyboard shortcuts work right away
});

element("retry").addEventListener("click", () => location.reload());
element("copy").addEventListener("click", async () => {
  await navigator.clipboard.writeText(watchURL({ videoId: video.videoId, start: 0 }));
  element("copy").textContent = "Copied";
  setTimeout(() => { element("copy").textContent = "Copy link"; }, 2000);
});
element("watch").addEventListener("click", () => {
  browser.runtime.sendMessage({ watch: watchURL({ videoId: video.videoId, start: Math.floor(position) }) });
});

if (video) {
  const options = { autoplay: 1, enablejsapi: 1, rel: 0, ...(video.start && { start: video.start }) };
  frame.src = `${ORIGIN}/embed/${video.videoId}?${new URLSearchParams(options)}`;
  setTimeout(() => { if (!heard) fail("YouTube's player didn't load. Check your connection.", true); }, 15000);
} else {
  fail("That isn't a YouTube video link.", false);
  element("copy").hidden = element("watch").hidden = true;
}
