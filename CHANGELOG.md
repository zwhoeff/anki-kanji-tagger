# Kanji Tagger modernization

- Preserved tag-only behavior: `kanjisearched` for vocabulary notes in review, `kanjitagged` for matching kanji notes. No card suspension or scheduler changes.
- Replaced per-note `flush()` calls with Anki-native `col.tags.bulk_add()` under `CollectionOp`, with a single custom undo entry that combines both tag groups.
- Moved read-only collection scanning to a background `QueryOp` with progress.
- Indexed the kanji deck once rather than repeating a collection search for every kanji.
- Deduplicated by note ID and handled cycles in component references.
- Retained the user-confirmation preview before any tags are added.
- Removed unrelated car scraper scripts, CSVs, experimental files, and spreadsheets; removed Python bytecode caches.
- Renamed user-facing workflow from old suspension terminology to Kanji Tagger.

## Compatibility/limitations

This code is designed for Anki 26.09.3 and uses current Anki `QueryOp`, `CollectionOp`, `tags.bulk_add`, and collection undo APIs. It has been syntax checked and algorithmically tested in isolation, but not run in a live Anki installation. Backup your collection before first use.

The word and component matching retain the original kanji Unicode range. Kanji notes must contain a single kanji in the configured kanji field (after HTML stripping). The scan includes child decks according to Anki deck search semantics.

## Attribution

Credit added to the top of `__init__.py` for nico (pons-deluxe), original author of Kanji Unlock Addon, and Shigeyuki (Shige), maintainer of the later Anki-compatible version. The original copyright and license header is retained.

## License clarification (2026-10-23)
- Preserved the inherited AGPL-3.0-or-later notice while identifying original GPL-3.0 covered material.
- Added LICENSES.md and full original GPLv3 license text.
- No behavioral changes.
