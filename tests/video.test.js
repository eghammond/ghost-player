const test = require("node:test");
const assert = require("node:assert");
const { parseVideo, watchURL } = require("../extension/video.js");
const id = "jNQXAC9IVRw";

test("recognises single videos", () => {
  for (const [url, start] of [
    [`https://www.youtube.com/watch?v=${id}`, 0],
    [`http://youtube.com/watch?app=desktop&v=${id}&list=PL123`, 0],
    [`https://m.youtube.com/watch?v=${id}&t=90`, 90],
    [`https://youtu.be/${id}?si=abc&t=1h2m3s`, 3723],
    [`https://www.youtube.com/shorts/${id}`, 0],
    [`https://www.youtube.com/live/${id}?t=45s`, 45],
    [`https://www.youtube.com/watch?v=${id}#t=2m`, 120],
    [`https://www.youtube.com/watch?v=${id}&t=nonsense`, 0],
  ]) assert.deepStrictEqual(parseVideo(url), { videoId: id, start }, url);
});

test("leaves everything else alone", () => {
  for (const url of [
    "https://www.youtube.com/", "https://www.youtube.com/results?search_query=cats",
    "https://www.youtube.com/@Blender/videos", "https://www.youtube.com/playlist?list=PL123",
    "https://www.youtube.com/shorts/", "https://www.youtube.com/watch", "https://youtu.be/",
    "https://www.youtube.com/watch?v=../../etc", `https://music.youtube.com/watch?v=${id}`,
    `https://www.youtube.com/embed/${id}`, `https://youtube.com.example.com/watch?v=${id}`,
    `https://example.com/?u=https://youtu.be/${id}`, `javascript:"youtu.be/${id}"`, "not a url",
  ]) assert.strictEqual(parseVideo(url), null, url);
});

test("rebuilds a watch URL", () => {
  assert.strictEqual(watchURL({ videoId: id, start: 0 }), `https://www.youtube.com/watch?v=${id}`);
  assert.strictEqual(watchURL({ videoId: id, start: 9 }), `https://www.youtube.com/watch?v=${id}&t=9s`);
});
