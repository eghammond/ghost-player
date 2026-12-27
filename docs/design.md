# Quiet Player: design

**Why:** a clean way to watch YouTube videos that anyone can add to Firefox. It is the simpler sibling of Open in
Duck Player, which needs a Mac, the DuckDuckGo browser and a helper program.

**How it works**
- The background script cancels top-level video navigations and opens `player.html` in the same tab.
- That page holds YouTube's embedded player, and listens to its messages for the title, position and errors.
- YouTube's site swaps pages in place, so `content.js` turns clicks on videos there into real navigations.
- The embedded player refuses to run without a Referer, and extension pages send none, so one is added for the
  player on our page only.
- Tabs already on a video (reloaded or restored) stay on YouTube.

**Not in version 1:** playlists, picture-in-picture extras, watch history, themes, Android.

**Known test limit:** in the automated Firefox, embedded playback stops at about 45 seconds and won't start past
one minute. Both worked in a normal Firefox on 27 December 2026. The likely cause is YouTube limiting automated
browsers. The tests do not try to hide from that; long playback is checked by hand.

**Decide before a public listing:** whether Mozilla wants a data declaration. The manifest says none, because the
video ID only goes to YouTube, where the user was already heading.
