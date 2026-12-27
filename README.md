# Kanji Tagger v2

A community-maintained Anki desktop add-on that finds kanji used in review
vocabulary and applies tags to matching kanji notes. It is adapted from
**Kanji Unlock Addon**, but deliberately avoids automatic suspend/unsuspend
operations so that you can decide which cards to study.

## What it does

1. Select a vocabulary deck, a kanji deck, and the appropriate fields under
   **Tools > Kanji Tagger > Configure vocabulary/kanji decks**.
2. Choose **Tag kanji from review vocabulary**.
3. Review a preview of vocabulary and matching kanji, then confirm.
4. The add-on applies `kanjisearched` to review vocabulary notes and
   `kanjitagged` to matched kanji notes, including optional components.

**It never suspends/unsuspends cards or changes scheduling.** Tagging is an
explicit, undoable operation. Cards and notes are matched with the user's
chosen deck and field settings. The add-on works on note tags, not individual
card tags, so a note with several card templates is still tagged once.

## Requirements and installation

Designed for Anki desktop 26.09.3, Python 3.13, Qt 6. Integration testing in a
live Anki instance is still pending for this packaged release.

1. Back up your collection and old add-on directory.
2. Run `python scripts/build_ankiaddon.py` to build the `.ankiaddon` package.
3. From Anki, use **Tools > Add-ons > Install from file**, select the package,
   and restart Anki. If you already have a differently named local version,
   disable the older copy before running the replacement.
4. Choose decks/fields and run on a small sample before full use.

Saved deck/field preferences are stored in the Anki collection, not in this
GitHub repository. The add-on intentionally does not ship the author's
private collection metadata or sample note data.

## Review and safety

- Preview is read-only until confirmation.
- Uses background collection work and Anki collection operations for tagging.
- Tagging both note groups is grouped in a single undo action.
- A first run can touch many notes; back up the collection before testing.
- No scheduling or suspend status changes are performed.
- Prior scraper scripts, CSVs, spreadsheets, debug files, and bytecode were
  removed from this distribution.

## Credits and licensing

**nico** created the original
[Kanji Unlock Addon](https://github.com/pons-deluxe/kanji-unlock-addon)
(2020; GPLv3). **Shigeyuki (Shige)** subsequently adapted the add-on for newer
Anki releases, documented in
[Kanji Unlock, fixed by Shige](https://shigeyukey.github.io/shige-addons-wiki/kanji_unlocked.html)
(2024; AGPLv3-or-later notice in the inherited source).
**Zachary Hoeffner** adapted it into this tag-first version and contributed
further compatibility, performance and undo handling changes (2026).

This combined derivative retains GPL-covered original portions and
AGPL-covered additions under their respective terms. See
[LICENSES.md](LICENSES.md), [COPYING.GPL-3.0](COPYING.GPL-3.0), and
[COPYING.AGPL-3.0](COPYING.AGPL-3.0). Section 13 of GPLv3 and AGPLv3 permits
such a combination; no claim is made that the original GPL code has been
relicensed. The upstream authors do not endorse this derivative.

## Developer checks

`python -m compileall -q .` checks syntax without Anki, and
`python -m unittest discover -s tests -v` runs isolated logic tests with mock
collection objects. The add-on's actual Anki hooks and background operations
still require a live Anki installation for complete verification. See [CHANGELOG.md](CHANGELOG.md) for modernization history.
