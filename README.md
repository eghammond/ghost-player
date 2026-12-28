# Ghost Player for YouTube

A Firefox extension that plays YouTube videos on a clean page of their own: no comments, sidebar or
recommendations around them. It uses YouTube's own privacy-enhanced embedded player, so there is no other
service involved and nothing else to install.

**Coming to the Firefox store:** it's waiting for Mozilla's review. Until then, you can
[run it from the source](CONTRIBUTING.md#run-it) in desktop Firefox 140 or later.

![A video playing in Ghost Player, with its title, a Copy link button and a Watch on YouTube button](docs/screenshots/player.png)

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

## Help out

Found a problem? [Open an issue](https://github.com/eghammond/ghost-player/issues). To change the code, see
[CONTRIBUTING.md](CONTRIBUTING.md).

[Privacy](PRIVACY.md) · [Design](docs/design.md) · [MIT License](LICENSE)

Not made by or affiliated with YouTube, Google or Mozilla. The screenshot shows
[Big Buck Bunny](https://peach.blender.org/), © Blender Foundation, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
