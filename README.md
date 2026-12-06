# claude-symfonium-styles

A Claude Code skill for skinning [Symfonium](https://symfonium.app), the Android music player.
It gives Claude a complete reference for every customization format Symfonium 16 imports, and a
small tool for unpacking and repacking style files.

Unofficial. Not affiliated with or endorsed by Symfonium or its developer.

## Why it exists

Symfonium 16 lets you restyle nearly the whole app and share the result as a file, but it publishes
no schema for those files. The official material is a set of import how-tos, one page mapping
color roles to interface elements, and an icon pack template. A full application style is about
half a megabyte of JSON nested inside JSON strings, with hundreds of options that no settings
screen names in one place.

This skill documents the formats field by field, as read from the parsers of the 16.0.0B8 beta
and checked against the styles that ship inside it.

## What it covers

| Format | Coverage |
|---|---|
| Full application style | envelope and import rules; every key of the three preference stores (29 interface keys plus per-row home configuration, 14 appearance keys, 187 display keys) |
| Now playing style | the whole layout: mini player, bars, cover, gestures, transport controls, text slots, seek, volume, rating, queue, landscape layout, and every action id |
| Detail pages | album, artist, genre and playlist pages, the shared header, row styles, the list button bar |
| Color theme | all 49 color roles, accepted color syntaxes, the Material Theme Builder import path, the official role-to-element mapping |
| Shared types | color sources, button appearance (palettes, shapes), typography and fonts, blur and glass effects, protection, lyrics appearance |
| Rich text templates | every placeholder, operator and markup marker |
| Icon packs | the APK contract and all 409 icon keys |
| Smart playlists | the `.symspl` format: every rule field and operator |

Fields the parser accepts but that appear in no bundled or community style are marked
`code-only`, so you can tell documented behaviour from options that exist only in code.

## Install

As a plugin:

```
/plugin marketplace add 312-dev/claude-symfonium-styles
/plugin install symfonium-styles@claude-symfonium-styles
```

Or copy `skills/symfonium-styles` into `~/.claude/skills/`.

## The tool

`skills/symfonium-styles/scripts/symstyle.py` needs only Python 3.

```bash
python3 symstyle.py unpack style.json style.unpacked.json   # expand every nested JSON string
python3 symstyle.py pack   style.unpacked.json style.json   # fold it back for import
python3 symstyle.py check  style.json                       # the app's own type detection, plus nesting checks
python3 symstyle.py keys   style.json                       # list every preference key
python3 symstyle.py wrap   body.json style.json --type application --name "My style"
```

## How the reference was made

The reference describes one build, Symfonium 16.0.0B8 (version code 127957), taken from the
developer's public beta feed. Field names, enum values, ranges and defaults were read from that
build's import code; each table cites the class it came from so a claim can be checked again.
Every key found in 37 real style files (22 bundled with the app, 15 public community styles) was
then checked for presence in the reference.

No Symfonium code and no complete style file is included in this repository; the references quote short excerpts of bundled styles as examples.

The format is still changing during the 16 beta. Where this reference and a file exported by your
copy of the app disagree, the app is right.

## Limits

- Each reference file ends with an "Unconfirmed" section listing what could not be determined.
- `code-only` options were not exercised on a device.
- Icon pack keys and their descriptions follow the official
  [icon pack template](https://github.com/Tolriq/symfonium-icon-pack-template) (MIT).

## License

MIT. Symfonium is a trademark of its owner.
