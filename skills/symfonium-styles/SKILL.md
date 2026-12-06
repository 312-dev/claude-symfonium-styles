---
name: symfonium-styles
description: Complete reference and workflow for skinning the Symfonium Android music player (version 16 and its betas). Use when creating, editing, reviewing or debugging a Symfonium full application style, now playing style, color theme, icon pack, smart playlist (.symspl) or rich text template; when a request mentions Symfonium styles, skins, themes, styles.symfonium.app, `now.playing.page.configuration`, `overview.row`, `as-*-symfonium.json` / `nps-*-symfonium.json` exports, icon pack keys such as `playback.play`, custom fonts in Symfonium, or an import that fails with "Invalid style detected". Covers every field, enum value, range and default the 16.0.0B8 parser accepts, including options no settings screen or official page documents.
---

# Symfonium styles

Symfonium 16 has five things a skin author can ship. Know which one the request is about before
opening a reference: they are different files with different rules.

| Customization | File | Imported at | Reference |
|---|---|---|---|
| Full application style | `.json` envelope, `type: "application"` | Settings > Interface > Application style > Import | `references/app-prefs.md`, then the per-area files |
| Now playing style | `.json` envelope, `type: "nowplaying"` | Settings > Interface > Now playing screens > Now playing style > Import | `references/now-playing-shell.md`, `references/now-playing-cover-controls.md` |
| Color theme | `.json` with `schemes.light` / `schemes.dark` | Settings > Interface > Theme, icons, font and colors > Custom theme > Import | `references/app-prefs.md` section 4 |
| Icon pack | signed Android APK (resources only) | install the APK, then Theme, icons, font and colors > Icon pack | `references/icon-packs-fonts-playlists.md` section 1 |
| Smart playlist | `.symspl` | Playlists > Import > Exported smart playlist | `references/icon-packs-fonts-playlists.md` section 4 |

A full application style contains a now playing layout and may embed a color theme, name an icon
pack and name fonts. It cannot carry the icon pack APK, the font files or a smart playlist: those
are separate deliverables the style only refers to.

There is no official schema. Symfonium publishes import how-tos, a color-role mapping page and an
icon pack template; everything else here was read out of the 16.0.0B8 parsers and checked against
the 22 styles bundled inside that APK. Each reference cites the parser class per object so a claim
can be re-checked, and ends with an "Unconfirmed" section. Treat that section as the edge of what
is known: do not fill it with guesses.

## How a style file is built

A style export is JSON nested inside JSON strings, three layers deep:

```
envelope   {"name","type","id","imported","version","appVersion","style": "<string>"}
  style    {"i": {...}, "a": {...}, "d": {...}, "ci": "<base64 png>"}      (a string in the envelope)
    value  "now.playing.page.configuration": "<string holding a 150 KB JSON object>"
```

- `i` is the interface store (home rows, tabs, shortcuts, the now playing layout, icon pack id).
- `a` is the application store (color source, palette, embedded custom theme, typography).
- `d` is the dynamic store (list display modes, navigation, detail pages, lyrics).
- A now playing style has only `i`.

Never edit the packed file by hand. Unpack it, edit the tree, pack it:

```bash
python3 scripts/symstyle.py unpack mystyle.json mystyle.unpacked.json   # every layer expanded
# edit; a value that must be a string again is wrapped as {"__json__": ...}: edit inside it
python3 scripts/symstyle.py pack   mystyle.unpacked.json mystyle.json --name "My style" --new-id
python3 scripts/symstyle.py check  mystyle.json                         # same type detection as the app
python3 scripts/symstyle.py keys   mystyle.json                         # every preference key per bucket
python3 scripts/symstyle.py wrap   body.json out.json --type application --name "My style"
```

## Rules that decide whether an import works

These come from the import code and are the usual reasons a hand-made style is rejected or
silently wrong. Details and class citations are in `references/app-prefs.md` section 1.

1. **A style is total, not a patch.** On import every key in a bucket's allow-list is set from the
   file, and a key that is absent, null or invalid is reset to its default. Start from a complete
   export (or a bundled style) and change it; do not ship a file holding only the keys you care about
   unless resetting everything else is the intent.
2. **Type strictness differs by bucket.** A value of the wrong JSON type fails the whole import in
   `a` and `d`, but only resets that one key in `i`. Integers must be JSON numbers and booleans JSON
   booleans; `theme.color.seed` is a signed decimal ARGB number written as a string.
3. **Unknown keys are dropped; unknown enum strings are not forgiven.** In the now playing layout
   an unrecognized enum string fails decoding, and the validator rejects the whole layout on any
   violation. Copy enum values from the reference tables exactly, including case
   (`"SOLID"` in bucket `d` effects, `"solid"` inside the now playing layout).
4. **The now playing layout has fixed slot lists.** Each list must contain its fixed slot ids in a
   fixed order (5 cover slots, 7 main control slots, 8 control text slots, 3 cover text slots, 3
   icons per text). Hide a slot with `visible`, never by deleting it. A visible slot with action
   `none` must use `"spacer"`. `schemaVersion` must be 1.
5. **`appVersion` gates import.** A file whose `appVersion` is newer than the installed app is
   refused. Use `"16.0.0"`; a beta suffix is ignored in the comparison.
6. **Type is detected, then checked against the screen.** A top-level `schemes` object means color
   theme; otherwise `style` must be a string with `i`, `a` and `d` (application) or `type:
   "nowplaying"` with `i`. Importing through the wrong screen fails with "Selected file is X.
   Expected Y."
7. **A custom home image must travel inside the file.** `home.icon: "custom"` needs the PNG as
   `ci` (URL-safe Base64, no padding) in the style body; the `home.custom.icon` path is device
   local and is rewritten on import.
8. **An id replaces, a name does not.** Importing a style whose `id` matches a saved style of
   the same kind replaces it; the name plays no part. Use `pack --new-id` when the result should
   sit beside the original. Imported color themes always get a fresh id.
9. **Keep the misspelled keys misspelled.** `field.list.05.display.spacing.landscape`,
   `field.list6.display.columns.landscape` and `playlist.content.display.columns.spacing` are what
   the app reads.

## Dependencies a style only names

| Thing | How the style refers to it | If missing on the device |
|---|---|---|
| Icon pack | `i` / `active.icon.pack.id` = `package.name:packId` | shown as "(Unavailable)", built-in icons used |
| Font | `a` / `typography` = `"Custom"` with `typography.custom` = a Google Fonts family name; per-text `{"family":{"kind":"NAMED","name":"..."}}` | downloaded from Google Fonts through Play services at runtime; nothing is bundled and no TTF/OTF import exists |
| Smart playlist | home row id `pl:s-u:<uniqueId>` | row has nothing to show; ship the `.symspl` alongside |
| Blur and glass effects | effect kinds in `d` and in the now playing layout | need Android 13 (API 33); older devices draw a flat tint |

Say so in the style's description when it depends on any of these.

## Things only the code reveals

Worth knowing before designing, because no settings page explains them:

- Five global toggles, `np.bool.1` to `np.bool.5`, are flipped by the `*.toggle-bool-N` actions
  and read in templates as `bool1` to `bool5`. A text or button can therefore switch what another
  text shows: the basis for tap-to-swap layouts (`references/now-playing-cover-controls.md` 9.1a).
- Templates accept 237 placeholders, 40 of them in no official page, and `%icon:<key>%` draws any
  icon pack key inline at 1 em in the text color; there is no size or tint syntax in this build
  (`references/primitives.md`, String template).
- Detail page chips use their own shape table (0..5); buttons use the 0..37 shape table. They are
  not interchangeable (`references/detail-pages.md` 7.2, `references/primitives.md`).
- Some keys are dead: nothing reads `albumSubStyle`, `hide.favorite.button`,
  `header.album.thumbnail.style`, `player.additional.info` or the eight legacy lyrics keys. Leave
  them as exported; do not design around them.

## Where each thing is documented

Read only the file for the area being changed; each is large.

| Area | File | Holds |
|---|---|---|
| Envelope, import rules, every preference key | `references/app-prefs.md` | allow-lists for `i` (29 keys plus `overview.row.<rowid>`), `a` (14), `d` (187); home row, tab, shortcut and library ids; list display modes, navigation types, swipe actions; `overview.row` and `library.page.configuration` objects; the color theme format with all 49 roles and the official role-to-element mapping |
| Now playing: mini player and frame | `references/now-playing-shell.md` | root object, `compact`, `chrome`, `background`, `bars`, `auxiliary` (seek, volume, rating, lyrics), `queue`, `landscape.layout`, legacy forms |
| Now playing: cover and transport | `references/now-playing-cover-controls.md` | `cover.presentation`, gestures, button slots, text slots, `controls`, slot presentation and icon appearance, the full action catalogs (button, main, compact, cover gesture, cover swipe, text) |
| Shared value types | `references/primitives.md` | color source, action appearance (palettes, shapes 0..37), corner spec, label appearance, text style, font family, background effect, protection spec, lyrics appearance, and the rich text template language (all placeholders, operators, markup) |
| Album, artist, genre, playlist pages | `references/detail-pages.md` | shared header configuration, per-page fields, row styles, sort values, header and list button bar actions, legacy header keys |
| Icon packs, app icon, fonts, smart playlists | `references/icon-packs-fonts-playlists.md` | the icon pack APK contract and all 409 icon keys, launcher icon values, the font model, the `.symspl` format with every rule field and operator, other customization surfaces, styles.symfonium.app upload rules |

Fields are marked `seen` (present in at least one real style) or `code-only` (accepted by the
parser but exposed in no bundled or community style examined). Code-only fields work, but nothing
has exercised them in the wild: test on a device before relying on one.

## Workflow for a new skin

1. Pick a base. Export the current setup from the app (Application style > Save, then Change > the
   export button next to the saved style), or take a community style from styles.symfonium.app whose
   author permits reuse. Unpack it.
2. Decide the color story first: `a` / `theme.color.source` and either a seed color or an embedded
   `custom.material.theme` (`references/app-prefs.md` sections 3 and 4). Most surfaces take a color
   source such as `theme-primary` or `artwork-accent` rather than a literal color, so the theme
   carries through; use `custom` with `customArgb` only where a fixed color is the point.
3. Shape navigation and lists in `d`, the home screen in `i`, then the detail pages, then the now
   playing layout. Change one area at a time and import after each: a rejected import gives one
   message for the whole file.
4. Run `check`, import on a device or emulator running 16.0.0B8 or newer, and look at portrait and
   landscape, light and dark, with and without artwork.
5. To publish on styles.symfonium.app: upload the file exactly as exported by the app, with a
   screenshot, and list any icon pack, font or smart playlist it needs
   (`references/icon-packs-fonts-playlists.md` section 6).

For an icon pack, start from the official template
(https://github.com/Tolriq/symfonium-icon-pack-template): a resources-only APK exposing one service
with the `app.symfonium.intent.action.ICON_PACK` action and an `app.symfonium.iconpack.MAP` XML map.
Icons are single-color vectors because the app tints them; a partial pack is valid; `.filled` and
`.selected` keys never fall back to their base key, so map both.

## Scope and currency

Everything here describes build 16.0.0B8 (version code 127957). The format is still moving during
the 16 beta: when a newer build is in play, re-check the area being touched against a fresh export
from that build before trusting a table, and prefer what the app exports over what this skill says.
