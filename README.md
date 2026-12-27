# Ghost Player for YouTube

A Firefox extension that plays YouTube videos on a clean page of their own: no comments, sidebar or
recommendations around them. It uses YouTube's own privacy-enhanced embedded player, so there is no other
service involved and nothing else to install.

Not made by or affiliated with YouTube, Google or Mozilla.

## Use

Video, Shorts and live links open in Ghost Player. YouTube's other pages work as usual, and video tabs that you
reload or that Firefox restores stay on YouTube.

- **Watch on YouTube:** opens the video on YouTube at the point you'd reached.
- **Toolbar button:** turn it on or off, or pause it for an hour.
- **Right-click a video link:** choose Open in Ghost Player or Open on YouTube Instead.
- **Right-click a video page:** choose Open This Video in Ghost Player.

## Known limits

- Some owners only allow their videos to play on YouTube. Ghost Player says so and offers a button to go there.
- It is not an ad blocker. YouTube decides whether its embedded player shows ads.
- Playlists open as single videos.
- It depends on YouTube continuing to allow embedded playback.
- Don't run it alongside another extension that redirects YouTube videos.

## Develop

Load `extension/manifest.json` from `about:debugging#/runtime/this-firefox`, and click **Reload** there after
changes.

- `node --test tests/*.test.js` checks link matching.
- `python3 tests/test_firefox.py` runs the extension in a throwaway Firefox. It takes a few minutes, needs a Mac,
  internet and Python 3.11 or later, and leaves your own Firefox alone.
- [docs/checklist.md](docs/checklist.md) covers what the automated tests can't.
- `./package.sh` builds the zip for Mozilla. Raise `version` in the manifest first.

[Privacy](PRIVACY.md) · [MIT License](LICENSE)
