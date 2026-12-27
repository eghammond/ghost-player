# Contributing

Bug reports and small fixes are welcome. For a new feature, please open an issue first so we can agree on it
before you spend time on it. Ghost Player is meant to stay small.

## Run it

Open `about:debugging#/runtime/this-firefox`, click **Load Temporary Add-on** and pick `extension/manifest.json`.
Click **Reload** there after changes. There is no build step and there are no dependencies.

## Test it

- `node --test tests/*.test.js` checks link matching.
- `python3 tests/test_firefox.py` runs the extension in a throwaway Firefox. It takes a few minutes, needs a Mac,
  internet and Python 3.11 or later, and leaves your own Firefox alone. Not on a Mac? Say so in the pull request.
- [docs/checklist.md](docs/checklist.md) covers what the automated tests can't.

## Release it (maintainer)

1. Raise `version` in `extension/manifest.json`. Mozilla never accepts the same number twice.
2. Run `./package.sh` to build the zip.
3. Upload it to addons.mozilla.org with **On this site** selected. The listing text is in
   [docs/store-listing.md](docs/store-listing.md).

Contributions are released under the [MIT License](LICENSE).
