# Symfonium 16.0.0B8: application style, now playing style and color theme preferences

Source: decompiled 16.0.0B8 APK (jadx, smali for broken methods), the 10 built-in application
styles and 12 built-in now playing styles, 15 community exports, and docs.symfonium.app. Class
names are R8-obfuscated names from this build. Status column: `seen` = present in at least one of
the 37 bundled or community files (count in brackets), `code-only` = accepted by the code but in
none of them.

Scope note: the internals of the following JSON-string values are documented by other references
and are only named here: `now.playing.page.configuration`, `album/artist/genre/playlist.page.configuration`
(codec `oq`), `list.button.bar.configuration`, `lyrics.appearance` (codec `ak6`), the color-source
object (`k72`), the action appearance object (`t9`), and the background effect object.

---

## 1. Envelope and import rules

### 1.1 Style file envelope (application style and now playing style)

Parser `i23`, model `j23`. Field table `st2.u("name","type","id","imported","version","appVersion","style")`.

| field | JSON type | allowed | default when absent | meaning | status |
|---|---|---|---|---|---|
| `name` | string | any | `"Unknown"` | display name in the style list | seen |
| `type` | string | `"application"` (also absent/blank) or `"nowplaying"`, case-insensitive | `"application"` | style kind; overwritten on import with the target type | seen |
| `id` | string | any; UUID in practice | random UUID | style id; KEPT on import when non-empty, random UUID when empty | seen |
| `imported` | bool | | `false` | forced to `true` on import (`j23.a(..., flags 0x71)`) | seen |
| `version` | int | any | `1` | stored only; never checked, no minimum | seen |
| `appVersion` | string | `X.Y.Z` with optional `B<n>` / ` TV` suffix | `""` | exporting app version; see 1.3 | seen |
| `style` | string | a JSON object serialized to a string (or the literal `"assets"` for built-ins) | null (invalid) | the style body | seen |
| `ci` | string (top-level, application only) | URL-safe Base64 (`-`/`_`), padding optional, at most 16 MiB decoded | absent | custom home icon bytes; see 2.6 | seen |

Export file name (`rb1`): `<externalFilesDir>/<as|nps>-<name>-<yyyyMMdd_HHmmss>-symfonium.json`
(`as` = application style, `nps` = now playing style; prefix from enum `n3f`).

### 1.2 Type detection (`ki8.T(json, expected y2e, appVersion)`)

1. File not parseable as JSON: result MalformedJson ("Error importing custom style!", or for a
   theme "Error importing custom theme!").
2. A top-level `schemes` object: THEME (`y2e.C`).
3. Else `style` must be a string that parses as a JSON object:
   - `type` absent, blank or `application` (ignore case) AND the style has `i`, `a`, `d` objects:
     APPLICATION_STYLE (`y2e.A`).
   - else `type` = `nowplaying` (ignore case) AND the style has an `i` object: NOW_PLAYING_STYLE (`y2e.B`).
   - otherwise UnknownType ("Invalid style detected!" / "Invalid theme detected!").
4. Detected type differs from the screen used: "Selected file is %1$s. Expected %2$s." (`custom.import.wrong.type`).

`y2e` enum: `APPLICATION_STYLE`, `NOW_PLAYING_STYLE`, `THEME`.

### 1.3 Version gate (`cb0.c`)

`appVersion` is stripped of a trailing `\s+TV` and `\s*B\d+`, then must match `(\d+)\.(\d+)\.(\d+)`.
If both the file's and the app's versions parse and the file's is newer (major, then minor, then
patch): rejected with "This file was exported by a newer Symfonium version and cannot be imported."
If the file's `appVersion` is missing or unparseable, the check is skipped and the file is accepted.
A beta suffix is ignored, so `16.0.0B9` imports into `16.0.0B8`.

### 1.4 Import pipeline (`y9e`, smali lines ~4950-5800)

1. `ki8.T` (1.2, 1.3). 2. Parse with `i23`. 3. Empty id becomes a random UUID. 4. Type overwritten,
`imported` = true. 5. `yz9.a` validation: `style` null is invalid; for APPLICATION `a` and `d` must
be objects; `i` must be an object; `now.playing.page.configuration` absent or null uses the default,
a non-string or unparseable value (`km8.l`) is invalid. 6. Icon storage (`w3f.f`). 7. Apply
(`w3f.a`; `u3f` application, `v3f` now playing). 8. Save (`okd.j`).

Result codes (`k3f`): 0 Applied, 1 ApplyFailed, 2 InvalidPayload, 3 MalformedJson, 4 NewerVersion,
5 SaveFailed, 6 UnknownType.

Saved styles and id collisions (`okd.j` -> `ikd.j` -> `wzd.n` -> `gh9.T`; backend chosen by `ljd`):
- Import **replaces by id within a family** and never leaves two visible entries with one id. In
  `saved_styles.db` (schema `nkd`: `entries.style_id` with a non-unique index `entries_style`),
  `mhb` case 3 selects `family = ? AND stage = 0 AND readable = 1 AND style_id = ?` (`jm8.W`), `jm8.K`
  moves each match to `stage = 3` (hidden; only an icon-cleanup query reads stage 3), and `tn8.l`
  inserts the new row at the end of the list (`MAX(position) + 1`). The legacy backend does the same
  in memory (`zxa` case 6 drops same-id `j23`s, then appends).
- Families are separate (`ew9`: APPLICATION, NOW_PLAYING): an application style and a now playing
  style may share an id.
- `name` is ignored on import: two files with different ids and the same name both stay. The
  in-app "Save style" path (`okd.i`, `r93`; warning "This will replace any custom style with the same
  name.") replaces by name instead (`zxa` case 5, `mhb` case 4 `name = ?`).
- Built-in styles (`internal-*`) are an in-memory list built by `r53` and never rows of the store; an
  imported style whose id is `internal-modern` becomes an ordinary saved style and does not replace
  the bundled one (no code tests the `internal-` prefix).
- An empty `id` gets `UUID.randomUUID()` (`y9e.smali` ~5444-5455).

### 1.5 Per-key semantics (all three buckets) - `ra3`

- Every key in a bucket's allow-list is processed on import (`ra3.t` -> `ra3.B`):
  valid value: set; **absent, JSON null or invalid: reset to the default**. So an empty bucket
  `{}` resets every setting of that bucket to its default. Present-but-invalid values are logged.
- Keys not in the allow-list are ignored (dropped).
- Type coercion (`ra3.y`) follows the default's type: bool needs a JSON boolean, int accepts any
  JSON number (converted to Integer), float
  accepts any number, string needs a JSON string. A wrong JSON type is "invalid".
- Pre-validation `pt2.j(list, json, jp2, mask)` decides what an invalid type does:
  - bucket `a` (`k93.a`, mask 2) and bucket `d` (`w93.e`, mask 2): **the whole import fails**
    ("Unreadable application style value" / "Unreadable dynamic style value").
  - bucket `i` (`ka3.a`, mask 0): the bad key is removed, i.e. reset to default (lenient).
- Apply order (`u13.d`, smali): `ka3.m(i)` then `k93.f(a)` then `w93.H0(d)`, then the custom theme
  step, then the icon path.

### 1.6 Now playing style specifics

- Export (`r53`): `i` = `now.playing.page.configuration` (`ka3.f`) plus the 17 lyrics keys of
  `w93.t` = `n0()` minus 8 legacy keys (`lyrics.drop.shadows`, `lyrics.font.size.new`,
  `lyrics.font.weight`, `lyrics.inactive.alpha`, `lyrics.inactive.scale`, `lyrics.letter.spacing`,
  `lyrics.line.height`, `lyrics.colors`). `type` = `"nowplaying"`, new random `id`.
- Import (`og` smali): `su9.z` applies `now.playing.page.configuration`, then `w93.J0(i)` sets or
  resets all 25 `n0()` lyrics keys ONLY IF `i` contains `lyrics.appearance`; otherwise the user's
  lyrics settings are untouched. The 12 built-in now playing styles carry only
  `now.playing.page.configuration`.
- The lyrics keys in a now playing style live in `i`, but are the same `d`-bucket preferences
  listed in 5.4.

### 1.7 Minimal valid examples

Application style (every setting reset to defaults; derived from the code paths above, the same
shape as the built-ins `as_internal-*.json`, whose envelope-less body is `{"i":{...},"a":{...},"d":{...}}`):

```json
{"name":"Minimal","type":"application","id":"","version":1,"appVersion":"16.0.0",
 "style":"{\"i\":{},\"a\":{},\"d\":{}}"}
```

Application style setting a few keys (values copied from `as_internal-modern.json`):

```json
{"name":"Modern subset","type":"application","appVersion":"16.0.0",
 "style":"{\"i\":{\"main.tabs\":\"home;library;search;settings\",\"home.icon\":\"app\",\"home.icon.size\":96},\"a\":{\"dark.mode\":\"auto\",\"theme.color.palette\":\"TonalSpot\",\"theme.color.seed\":\"-1956056\"},\"d\":{\"albums.list.display\":6,\"nav.type.portrait\":7,\"nav.type.landscape\":2}}"}
```

Now playing style (resets the now playing layout to its default, leaves lyrics alone):

```json
{"name":"Minimal NP","type":"nowplaying","appVersion":"16.0.0","style":"{\"i\":{}}"}
```

---

## 2. Bucket `i` (interface DataStore)

Registry `o37`, store `ka3`. Style allow-list `ka3.k()` (29 keys) plus one `overview.row.<rowid>`
key per home row. Backup-only keys (in `ka3.j()`, NOT imported from a style):
`explicit.badge.position`, `ignore.cut.hole`. In neither list: `settings.preview.close.message`.

### 2.1 Keys

| key | JSON type | allowed values / range | default | meaning (UI label) | registry | status; observed |
|---|---|---|---|---|---|---|
| `active.icon.pack.id` | string | icon pack id, e.g. `"com.solar.iconpack:solar"`; `""` = none | `""` | active icon pack [UI: icon.pack: "Icon pack"; picker] | o37.t | seen (8) |
| `app.icon` | string | APPICON table | `"default"` | launcher icon [UI: settings.app.logo: "Application logo"; options: default "Default", default_white "logo.white.background", default_red "logo.red.background", legacy, legacy_modern, note; list (`wk8.g`, options `l96(12).s()`)] | o37 | seen (17): default, note |
| `widget.hide.cast.button` | bool | | `true` | hide cast button in top bar | o37 [UI: settings.hide.cast.button: "Hide cast button"; switch] | seen (17) |
| `widget.hide.filter.button` | bool | | `true` | hide filter button in top bar | o37 [UI: settings.hide.top.filter.button: "Hide top filter button"; switch] | seen (17) |
| `widget.hide.home.button` | bool | | `false` | hide home button in top bar | o37 [UI: settings.hide.top.home.button: "Hide top home button"; switch] | seen (17) |
| `home.icon` | string | `"app"` (Symfonium logo, label app_name), `"custom"` (label theme_custom), or a provider id: `plex`, `jellyfin`, `emby`, `kodi`, `audiobookshelf`, `subsonic`, `onedrive`, `box`, `dropbox`, `pcloud`, `googledrive` (only offered on some builds), `webdav`, `smb` | `"app"` | home page icon (option holder `m81(1)`) [UI: settings.home.row.icon: "Home page icon"; dialog title settings.home.icon.title: "Choose icon"; list (`f9b.k`)] | o37 | seen (17): app, custom |
| `home.custom.icon` | string | absolute file path; rewritten on import when `ci` is present | `""` | custom home icon file | o37 | seen (17) |
| `home.custom.icon.banner` | bool | | `false` | show custom icon as banner | o37 [UI: settings.tint.home.banner.icon: "Banner custom icon"; settings.tint.home.banner.icon.description: "Fill the home width to show the custom icon as a banner."; switch (`s4h.I`)] | seen (17) |
| `home.icon.large` | bool | | `false` | large home icon | o37 [UI: settings.tint.home.large.icon: "Large icon"; settings.tint.home.large.icon.description: "Display a bigger icon."; switch (`s4h.I`)] | seen (17) |
| `home.icon.small` | bool | | `false` | small home icon | o37 [UI: settings.tint.home.small.icon: "Small icon"; settings.tint.home.small.icon.description: "Display a smaller icon."; switch (`s4h.I`)] | seen (17) |
| `home.icon.size` | int | 16..512 step 1 | `96` | home icon size [UI: icon.size: "Icon size"; slider; UI range 16..512 step 1; clamp at use: unconfirmed] | o37 | seen (17): 96, 128, 48, 45, 55 |
| `home.icon.left.align` | bool | | `false` | left-align home icon | o37 [UI: settings.tint.left.align.icon: "Align icon to the left"; switch (`s4h.I`)] | seen (17) |
| `tint.home.icon` | bool | | `true` | tint home icon | o37 [UI: settings.tint.home.icon: "Tint home page icon"; (string settings.tint.home.icon.description "Paint icon with primary color." exists; row passes summary 0); switch (`s4h.I`)] | seen (17) |
| `home.icon.color` | string (JSON) | color-source object `k72` (codec `u24(4)`, writer `w9.A`); e.g. `{"source":"artwork-accent"}` | `""` | home icon color | o37.w | seen (8) |
| `home.icon.appearance` | string (JSON) | action appearance object `t9` (codec `u24(5)`) | `""` | home icon appearance | o37.y | seen (8) |
| `home.rows` | string | `;`-separated row ids, ROWID table | `;`-join of the 33 default ids (2.3) | home row order | o37.D | seen (17) |
| `home.rows.hidden` | string | `;`-separated row ids | the 17 default hidden ids (2.3) | hidden home rows | o37 | seen (17) |
| `home.show.customize.button` | bool | | `true` | show "customize" button on home | o37 [UI: settings.home.show.customize.button: "Show Customize button"; switch (`yu8.f`, sid `home-show-customize-button`)] | seen (8) |
| `home.shortcuts` | string | `;`-separated SHORTCUT ids | `"songmix;albummix;decademix"` | home shortcut row 1 (row id `s:shortcut`) | o37 | seen (17) |
| `home.shortcuts2` | string | same | `"filter;mediaqueue;cast"` | shortcut row 2 (`s:shortcut2`) | o37 | seen (17) |
| `home.shortcuts3` | string | same | `""` | shortcut row 3 (`s:shortcut3`) | o37 | seen (17) |
| `home.shortcuts4` | string | same | `""` | shortcut row 4 (`s:shortcut4`) | o37 | seen (17) |
| `library.shortcuts` | string | `;`-separated LIBRARY ids (`ht9` list) | `"albums;albumartists;genres;songs;playlists;files;radios;composers;artists;compilations;years;labels"` | library page entries | o37 | seen (17) |
| `library.page.configuration` | string (JSON) | see 2.5 (codec `u24(6)`) | `""` | library page layout | o37.H | seen (17) |
| `main.tabs` | string | `;`-separated TAB ids | `"home;library;search;settings"` | main navigation tabs | o37.h | seen (17) |
| `main.tabs.landscape` | string | `;`-separated TAB ids | `""` | tabs in landscape | o37 | seen (6) |
| `main.tabs.same.in.landscape` | bool | | `true` | use same tabs in landscape | o37 [UI: settings.main.tabs.landscape.same: "Same entries in landscape"; settings.main.tabs.landscape.same.summary: "Landscape shows the main navigation entries"; switch (`yu8.f`, setter `setUseSameMainTabsInLandscape`)] | seen (6) |
| `now.playing.page.configuration` | string (JSON) | other agent | `""` (= built-in default layout) | now playing layout | o37 | seen (34) |
| `search.button.top.bar` | bool | | `false` | search button in top bar | o37 [UI: settings.search.top.bar: "Search button in top bar"; switch] | seen (17) |
| `overview.row.<rowid>` | string (JSON) | object `ki6`, see 2.4 | per-row default from `ka3.h(rowId)` | per home row layout | ka3.i/l | seen |

Keys edited through editors rather than a single row (titles by search id and string resource,
editor internals not traced per key): `main.tabs` "Main navigation entries" (`settings.main.tabs`,
dialog "Organize your navigation", sid `navigation.tabs.order`); `main.tabs.landscape` "Landscape
navigation entries" (`settings.main.tabs.landscape`, sid `navigation.tabs.landscape.order`, bound to
`ka3.L` in the `no9` reset list); `home.rows` / `home.rows.hidden` "Home page rows" (`auto.home.rows`,
sid `home.overview.order`; per-row "Show/Hide %1$s"); `home.shortcuts*` per shortcut row editor
(`settings.interface.home.row.configure` "Configure %1$s"); `library.shortcuts` "Library shortcuts"
in "Library page" > "Navigation shortcuts"; `library.page.configuration` "Library page"
(`settings.interface.library`); `home.custom.icon` is set by picking an image for `home.icon` =
`custom`; `home.icon.color` and `home.icon.appearance` belong to the home icon appearance editor.

Backup-only (ignored in a style): `explicit.badge.position` string, enum `r85`: `hidden` (Hidden),
`before` (Before title, default), `after` (After title), label "Show explicit symbols";
`ignore.cut.hole` bool default false.

`overview.row.*` import (`ka3.l`): for every id in `home.rows` union the 33 fixed ids, an absent
or null key resets that row to its default, a string is normalized through `ni6.b`, an unreadable
one is logged ("Resetting unreadable Home row import") and reset. Export (`ka3.e`) writes one key
per id in that union (ids in `yl6.a` go through `wl6`, the rest through `ra3`).

### 2.2 Vocabularies

APPICON (`l96(11)` order; Manifest activity-aliases `MainActivity.White/Red/Legacy/LegacyModern/Note`):

| value | label |
|---|---|
| `default` | Default (`l96.j`) |
| `default_white` | Default (White background) (`logo.white.background`) |
| `default_red` | Default (Red background) (`logo.red.background`) |
| `legacy` | Legacy |
| `legacy_modern` | Legacy (Modern) |
| `note` | Music note |

TAB ids for `main.tabs` / `main.tabs.landscape` (enum `in9`, map `vl8`, labels `vbb.o`). Kind 1 =
media tab, 2 = now playing, 3 = settings:

| id | label | | id | label |
|---|---|---|---|---|
| `home` | Home | | `songstyles` | Track styles |
| `library` | Library | | `albumtags` | Album tags |
| `search` | Search | | `songtags` | Song tags |
| `albums` | All albums | | `countries` | Countries |
| `realalbums` | Albums | | `artisttags` | Artist tags |
| `compilations` | Compilations | | `years` | Years |
| `artists` | Artists | | `languages` | Languages |
| `albumartists` | Album artists | | `composers` | Composers |
| `trackartists` | Track artists | | `grouping` | Album grouping |
| `compilationartists` | Compilation artists | | `occasion` | Album occasion |
| `radios` | Internet radios | | `mediatype` | Album media type |
| `genres` | Genres | | `settings` | Settings |
| `songs` | Tracks | | `nowplaying` | Now playing |
| `files` | Files | | `playlists` | Playlists |
| `moods` | Album moods | | `songmoods` | Track moods |
| `labels` | Labels | | `styles` | Album styles |

LIBRARY ids for `library.shortcuts` (`ht9.s()` default branch): `albums`, `realalbums`,
`compilations`, `albumartists`, `trackartists`, `artists`, `compilationartists`, `genres`, `songs`,
`playlists`, `files`, `moods`, `labels`, `years`, `songmoods`, `styles`, `songstyles`, `albumtags`,
`artisttags`, `composers`, `radios`, `languages`, `search`, `albumtype`, `countries`, `songtags`,
`grouping`, `occasion`, `mediatype` (labels as in the TAB table; `artists` = "All artists" here).

SHORTCUT ids for `home.shortcuts*` (`l96(3).s()` order, labels `l96.j`):

| id | label | | id | label |
|---|---|---|---|---|
| `songmix` | Mix songs (`mix_songs`) | | `radios` | Internet radios |
| `albummix` | Mix albums | | `languages` | Languages |
| `decademix` | Mix decade | | `search` | Search |
| `mediaqueue` | Select queue (`button_select_queue`) | | `library` | Library |
| `albums` | All albums | | `countries` | Countries |
| `realalbums` | Albums | | `songtags` | Song tags |
| `compilations` | Compilations | | `filter` | Filter source (`filter_source`) |
| `albumartists` | Album artists | | `cast` | Select renderer (`cast_select_renderer`) |
| `trackartists` | Track artists | | `settings` | Settings |
| `artists` | All artists | | `shuffle` | Shuffle |
| `compilationartists` | Compilation artists | | `shufflealbums` | Shuffle albums |
| `genres` | Genres | | `grouping` | Album grouping |
| `songs` | Tracks | | `occasion` | Album occasion |
| `playlists` | Playlists | | `mediatype` | Album media type |
| `files` | Files | | `appstyle` | Application style |
| `moods` | Album moods | | `appprofile` | Profile |
| `songmoods` | Track moods | | `syncmanager` | Sync manager |
| `labels` | Labels | | `syncall` | Sync all |
| `years` | Years | | `styles` | Album styles |
| `songstyles` | Track styles | | `albumtags` | Album tags |
| `artisttags` | Artist tags | | `composers` | Composers |

### 2.3 Home row ids (ROWID)

Fixed ids `o37.c` in default order (labels `r14.o`; **H** = in the default `home.rows.hidden`):

| # | id | label | | # | id | label |
|---|---|---|---|---|---|---|
| 1 | `s:icon` | Home page icon | | 18 | `q:randomalbumartists` H | Random album artists |
| 2 | `s:shortcut2` | Shortcuts (2) | | 19 | `q:resumealbums` | Continue album listening |
| 3 | `s:shortcut` | Shortcuts | | 20 | `q:mostplayedalbums` H | Most played albums |
| 4 | `q:continuelistening` | Continue listening | | 21 | `q:mostplayedsongs` | Most played tracks |
| 5 | `q:favoriteplaylists` | Favorite playlists | | 22 | `q:resumesongs` H | Continue track listening |
| 6 | `q:favoritealbums` | Favorite albums | | 23 | `q:recentsongs` H | Recently added tracks |
| 7 | `q:favoritesongs` | Favorite tracks | | 24 | `q:5starsongs` H | 5-star tracks |
| 8 | `q:favoriteartists` | Favorite artists | | 25 | `q:randomsongs` H | Random tracks |
| 9 | `q:favoriteradios` | Favorite Internet radios | | 26 | `q:rediscoversongs` H | Rediscover tracks |
| 10 | `q:recentalbums` | Recently added albums | | 27 | `q:recentreleasealbum` H | Recent albums |
| 11 | `q:rediscoveralbums` | Rediscover albums | | 28 | `q:lastplayedartists` H | Last played artists |
| 12 | `q:lastplayedalbums` | Last played albums | | 29 | `q:lastplayedalbumartists` H | Last played album artists |
| 13 | `q:randomartists` | Random artists | | 30 | `q:mostplayedartists` H | Most played artists |
| 14 | `q:randomalbums` | Random albums | | 31 | `q:mostplayedalbumartists` H | Most played album artists |
| 15 | `q:recentartists` H | Recently added artists | | 32 | `s:shortcut3` H | Shortcuts (3) |
| 16 | `q:recentalbumsartists` H | Recently added album artists | | 33 | `s:shortcut4` H | Shortcuts (4) |
| 17 | `q:lastplayedsongs` H | Last played tracks | | | | |

Shortcut rows 2-4 are labelled "Shortcuts (n)" (`r14.o`). Artist-type rows
(`sj6.a`): recentartists, recentalbumsartists, randomartists, randomalbumartists, lastplayedartists,
lastplayedalbumartists, mostplayedartists, mostplayedalbumartists, favoriteartists. Album-type rows
(`sj6.b`): recentalbums, rediscoveralbums, lastplayedalbums, mostplayedalbums, randomalbums,
favoritealbums, resumealbums, recentreleasealbum, favoriteplaylists.

Playlist rows (`ycb.o`): `pl:a-<id>` (album-shaped playlist row) and `pl:s-<id>` (song-shaped),
where `<id>` is a playlist id or `u:<uuid>` (smart playlist), optionally followed by `§§<name>`.
Seen: `pl:s-91§§On Top`, `pl:a-u:93709a41-...§§(SP) Suggested albums`. These rows exist only if
listed in `home.rows`/`home.rows.hidden` and get an `overview.row.<id>` key.

### 2.4 `overview.row.<rowid>` object

Conventions for 2.4 and 2.5:

- "reader default" = value used when the key is missing (from the reader's `if ((mask & bit) == 0)`
  block); this is also the Kotlin data-class default.
- "seen" = the path appears in the merged path index of all 37 style files (10 built-in + community styles);
  "code-only" = accepted by the parser, never observed.
- "UI range" = range of the settings slider or picker that writes the field; the parser itself
  does not clamp unless stated. "use clamp" = clamped where the value is consumed.
- Unknown keys are skipped by every reader below (`jd7.u(); jd7.v()`).

Model `ki6` (`app.symfonik.api.model.settings.HomeRowConfiguration`), reader `ii6` (68-name table),
writer `ji6` (writes all 68 keys in this order, `null` for unset nullable fields), per-row defaults
`ka3.h(String)`, load/migrate `ni6.b(rowId, json)`.

Read-time behaviour (`ni6.b`):

- Row ids in `yl6.a` (`s:shortcut`, `s:shortcut2`, `s:shortcut3`, `s:shortcut4`): parsed with `ii6`,
  passed through `cb3.m` (if `shortcuts` is null it sets `dataItemSize`=100,
  `dataItemSizeCustom`=`ki6.b()` and builds `shortcuts` from the legacy style fields via `cb3.x`),
  then re-serialized with `ji6`.
- Ids that are not `q:`/`pl:` (and `s:icon`, `s:shortcut*`): stored unchanged.
- `q:` and `pl:` ids: legacy `(dataItemStyle, dataItemSubStyle)` pairs are rewritten to the current
  sub-style ids (table "Legacy sub-style migration" below). Nothing else is migrated.
- A JSON `null` for `headerColor`, `headerLineColor`, `dataItemExtraStyle`, `overlayBlur`
  throws (`rt2.S`); the whole row then fails to construct (`gh3.k ... "Constructing
  'app.symfonik.api.model.settings.HomeRowConfiguration' failed"`, returns null).
- `{}` is a valid row: every field takes its reader default.

| # | field | JSON type | allowed values / range | reader default | meaning (app label) | seen |
|---|---|---|---|---|---|---|
| 0 | headerVisible | bool | | true | "Visible header" (`overview.header.visible`) | seen |
| 1 | headerSubtitleVisible | bool | | true | "Show subtitle" | seen |
| 2 | headerMoreButtonVisible | bool | | true | legacy: used only when `headerIcons` is null, as `more.enabled` of the synthesized icons (`au2.B`: play/shuffle/mix `gf6(63,false)`, more `gf6(62, headerMoreButtonVisible)`). No settings control reads it (only the header reset `cf6`); the UI equivalent is the "More" header icon | seen |
| 3 | headerIcons | object `kf6` or null | see nested `kf6` | null | header action icons, "Icons" (`home.shortcut.icon`) | seen |
| 4 | headerClickable | bool | | true | "Clickable header" | seen |
| 5 | headerSmallerText | bool | | false | legacy: only changes the default of `headerTextSize` (14 if true, else 24) | seen |
| 6 | headerAllCaps | bool | | false | "All-caps text" | seen |
| 7 | headerBold | bool | | true | title weight 700 vs 400 when `headerTitleTypography` is null (`kg6.c`) | seen |
| 8 | headerUnderlineStyle | int | 1 None, 2 Adaptive, 3 Full (`wq3.a`) | 1 | "Underline" | seen (1,2) |
| 9 | headerOverlineStyle | int | 1 None, 2 Adaptive, 3 Full (`wq3.a`) | 1 | "Overline" | seen (1,3) |
| 10 | headerColor | string (g72) | HOME colour palette, see enum; null rejected | "automatic" | "Title text color" | seen |
| 11 | headerLineColor | string (g72) | HOME colour palette; null rejected | "automatic" | "Line color" | seen |
| 12 | headerCustomText | string | any; "" = row name | "" | "Custom text" | seen |
| 13 | headerCustomSubtitle | string or null | | null | "Custom subtitle" | seen |
| 14 | headerTitleTypography | object `apf` or null | see nested `apf` | null | title font family/size/weight/italic/line height/letter spacing | seen |
| 15 | headerSubtitleTypography | object `apf` or null | see nested `apf` | null | subtitle typography | seen |
| 16 | headerSubtitleColor | string (g72) or null | HOME colour palette | null | "Subtitle text color" | seen |
| 17 | headerTitleCustomArgb | int or null | ARGB int (used with headerColor "custom") | null | custom title colour | seen |
| 18 | headerSubtitleCustomArgb | int or null | ARGB int | null | custom subtitle colour | code-only |
| 19 | headerLineCustomArgb | int or null | ARGB int | null | custom line colour | code-only |
| 20 | headerTextSize | int (sp) | no clamp found; seen 14..25. No control writes it: the title "Size" slider edits `headerTitleTypography` (`hg6` -> `kg6.c`, seeded from this field), slider 6..110 sp (`g6a.a`, `s42(6,110)`) | 14 if headerSmallerText else 24 | title size when no title typography (`kg6.c`) | seen |
| 21 | headerTextCentered | bool | | false | "Center text" | seen |
| 22 | headerTextVerticalPadding | int (dp) | UI range 0..32 step 1 (`mg6` smali, sid `header.vertical-padding`, writer `ld6` case 10); no parse clamp | 6 | "Vertical padding" | seen |
| 23 | headerMaxLines | int | seen 1,2. UI picker (sid `header.max-lines`, `bu4` -> `ty5.g(.., 4)`): 1..4 "n (Always)" and "n (At most)" (`d7a.c`, strings `line_count_always`/`line_count_at_most`); writer `uc5` case 23 sets headerMaxLines = n clamped 1..4 | 1 | "Lines" (`now_playing_text_lines`; at-most count when headerLines is unset) | seen |
| 24 | headerLines | int or null | `ja5.u(4, v)`: null or outside -4..4 = Inherit; 0 = Unlimited; n>0 = exactly n (clamp 1..4); n<0 = at most -n (clamp 1..4). Inherit and Unlimited both fall back to at-most `headerMaxLines` (`aw0`). The UI writes n for "Always" and null for "At most" (`uc5` case 23), never a negative value | null | exact/at-most line mode | code-only |
| 25 | headerBackground | object `xif` or null | see nested `xif` | null | header "Background" | seen |
| 26 | limitPlaybackToLayout | bool | | false | "Limit playback to row items" | seen |
| 27 | dataItemCount | int | UI range 0..96 | 15 | "Max items" | seen |
| 28 | dataItemSize | int | preset 1,2,3,4,5 or 100 = custom (see enum) | 100 | item "Size" | seen (1,2,3,100) |
| 29 | dataItemSizeCustom | int (dp) | used when dataItemSize = 100; UI range 48..640 (`c56.e`) | 144 | custom item size | seen |
| 30 | carouselSizePercent | int (%) | UI range 50..150 | 100 | carousel "Scale" (style 5 only) | seen |
| 31 | dataItemPadding | int | spacing preset (`ki6.e`) or 100 = custom | 100 | item "Spacing" | seen |
| 32 | dataItemPaddingValue | int (dp) | used when dataItemPadding = 100; UI range 0..96 | 8 | custom spacing | seen |
| 33 | dataItemGridColumn | int | UI range 1..11 (`c56.e`) | 3 | "Columns" | seen |
| 34 | dataItemGridLandscapeColumn | int | UI range 1..11 | 5 | "Columns (Landscape)" | seen |
| 35 | dataItemGridRow | int | UI range 1..8 for grid (style 3), 2..12 otherwise | 3 | "Rows" | seen |
| 36 | dataItemStyle | int | 1 Row, 2 List, 3 Grid, 4 Multiline row, 5 Carousel | 1 | "Display mode" | seen (1..5) |
| 37 | dataItemSubStyle | int | depends on dataItemStyle, see enum | 20 | "Style" | seen |
| 38 | dataItemExpressiveBackground | bool | | false | "Expressive background" | seen |
| 39 | dataItemExtraStyle | string (wn2) | HOME_TILE palette, see enum; null rejected | "default" | item tile palette (also the shortcut background source in `cb3.x`). No settings control reads it (only the media-layout reset `df6`); consumers are the legacy shortcut tile colour (`fu2.v`, `zwe.b0`, `cb3.x`), so it has no UI label in 16.0 | seen |
| 40 | useBlurOverlay | bool | | false | "Use overlay" | seen |
| 41 | overlayBlur | object `to0` | see nested `to0`; null rejected | `to0.H` (enabled true, color automatic, 68, 45, blur false, 24, MODERN) | "Overlay settings" | seen |
| 42 | dataItemAlbumShowPlayButton | bool | | true | "Show play button" (non-artist rows, `sj6.f`) | seen |
| 43 | dataItemArtistShowPlayButton | bool | | false | "Show play button" on artist rows (`sj6.a` ids) | seen |
| 44 | dataItemAlbumPlayButtonShuffle | bool | | false | "Shuffle instead of play" | seen |
| 45 | playButtonAppearance | object `t9` or null | action appearance, context `v9.HOME_PLAY_BUTTON` (other fragment) | null | play "Button settings" | seen |
| 46 | dataItemShowMoreButton | bool | | true | "Show more button" | seen |
| 47 | dataItemHideSubtitles | bool | | false | "Hide subtitles" | seen |
| 48 | dataItemTextCentered | bool | | false | "Center text" | seen |
| 49 | dataItemTopSpace | int | space preset (`ki6.i`) or 100 = custom | 100 | "Space before" (content) | seen |
| 50 | dataItemTopSpaceValue | int (dp) | when mode 100; UI range 0..96 | 8 | | seen |
| 51 | dataItemBottomSpace | int | space preset or 100 | 100 | "Space after" (content) | seen |
| 52 | dataItemBottomSpaceValue | int (dp) | when mode 100; UI range 0..96 | 32 | | seen |
| 53 | hideIfEmpty | bool | | true | "Hide if empty" | seen |
| 54 | cardTopSpace | int | space preset or 100 | 100 | card "Space before" | seen |
| 55 | cardTopSpaceValue | int (dp) | UI range 0..96 (`md6.a`) | 8 | | seen |
| 56 | cardBottomSpace | int | space preset or 100 | 100 | card "Space after" | seen |
| 57 | cardBottomSpaceValue | int (dp) | UI range 0..96 | 8 | | seen |
| 58 | cardHorizontalSpace | int | padding preset (`ki6.e`) or 100 | 100 | card "Space horizontal" | seen |
| 59 | cardHorizontalSpaceValue | int (dp) | UI range 0..96 | 8 | | seen |
| 60 | showAsCard | bool | | false | "Show as card" | seen |
| 61 | outlinedCard | bool | | false | "Outlined card" | seen |
| 62 | favoriteSortOrder | int | 0 Random, 1 Title, 2 Sort title, 3 Favorite date, 4 Last played | 4 | sort for favourites rows ("Sort by") | seen (0,3,4) |
| 63 | showFavoriteOverlay | bool | | false | "Show favorite status overlay" | seen |
| 64 | showOfflineOverlay | bool | | false | "Show offline status overlay" | seen |
| 65 | showPlaylistTypeOverlay | bool | | false | "Show smart playlist type overlay" | seen |
| 66 | shortcutAppearance | object `jk6` or null | see nested `jk6`; legacy, superseded by `shortcuts` (`cb3.x` folds it into `shortcuts.defaultStyle.appearance`) | null | shortcut row appearance | code-only |
| 67 | shortcuts | object `bl6` or null | see nested `bl6` | null | shortcut row layout + per-entry styles | seen |

When the UI edits a size/spacing it always writes mode 100 plus the value (`ld6`, `aj6`:
`dataItemSize=100, dataItemSizeCustom=v`; `dataItemPadding=100, ...Value=v`; same for every
`*Space`/`*SpaceValue` pair). Presets other than 100 are legacy values the app still reads.

#### Per-row defaults (`ka3.h`)

`ka3.h` calls the R8-trimmed default-args constructor `ki6.<init>(IIIIIIIIIIILwn2;ZLto0;ZZZIZZZIII)V`
(decoded from `ki6.smali`; script `tools/ovrow_defaults.py`, output `tools/ovrow_defaults.json`).
Fields NOT listed below are identical for every row and equal the reader default, except these
constants that the constructor hardcodes for all rows: headerSubtitleVisible true, headerClickable
true, headerBold true, headerTextSize 24, headerTextVerticalPadding 6, headerMaxLines 1,
dataItemTopSpaceValue 8, dataItemBottomSpaceValue 32, all card spaces 100/8, showOfflineOverlay
false (last ctor arg is always 15, so its parameter is ignored). `pl:a-*` / `pl:s-*` apply to any id
with that prefix; `(other)` is every other id (unknown `q:` ids included). After `ka3.h`, ids in
`yl6.a` go through `cb3.m` (see above).

T = true, F = false. Columns: hdrVis headerVisible, hdrMore headerMoreButtonVisible, limitPlay
limitPlaybackToLayout, count dataItemCount, size dataItemSize, sizeCustom dataItemSizeCustom, pad
dataItemPadding, padVal dataItemPaddingValue, gridRow dataItemGridRow, style dataItemStyle,
subStyle dataItemSubStyle, extraStyle dataItemExtraStyle, albumPlay dataItemAlbumShowPlayButton,
moreBtn dataItemShowMoreButton, hideSub dataItemHideSubtitles, centered dataItemTextCentered, topSp
dataItemTopSpace, botSp dataItemBottomSpace, hideEmpty hideIfEmpty, favSort favoriteSortOrder.

| row id | hdrVis | hdrMore | limitPlay | count | size | sizeCustom | pad | padVal | gridRow | style | subStyle | extraStyle | albumPlay | moreBtn | hideSub | centered | topSp | botSp | hideEmpty | favSort |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `q:5starsongs` | T | T | F | 20 | 100 | 340 | 100 | 2 | 3 | 4 | 10 | default | T | T | F | F | 100 | 100 | T | 4 |
| `q:continuelistening` | T | T | F | 15 | 100 | 360 | 100 | 8 | 3 | 1 | 44 | default | T | F | F | F | 100 | 100 | T | 4 |
| `q:favoritealbums` | T | T | F | 16 | 100 | 160 | 100 | 8 | 2 | 4 | 22 | default | T | T | F | F | 100 | 100 | T | 4 |
| `q:favoriteartists` | T | T | F | 15 | 100 | 240 | 100 | 8 | 3 | 1 | 33 | default | T | T | F | F | 100 | 100 | T | 3 |
| `q:favoriteplaylists` | T | T | F | 15 | 100 | 344 | 100 | 8 | 3 | 1 | 43 | default | T | T | F | F | 100 | 100 | T | 4 |
| `q:favoriteradios` | T | T | F | 15 | 100 | 240 | 100 | 8 | 3 | 1 | 32 | default | T | T | T | F | 100 | 100 | T | 4 |
| `q:favoritesongs` | T | T | F | 20 | 100 | 340 | 100 | 2 | 3 | 4 | 10 | default | T | T | F | F | 100 | 100 | T | 4 |
| `q:lastplayedalbumartists` | T | T | F | 15 | 100 | 160 | 100 | 8 | 3 | 1 | 21 | default | T | T | F | T | 100 | 100 | T | 4 |
| `q:lastplayedalbums` | T | T | F | 16 | 100 | 320 | 100 | 8 | 2 | 4 | 43 | default | T | T | T | T | 100 | 100 | T | 4 |
| `q:lastplayedartists` | T | T | F | 15 | 100 | 160 | 100 | 8 | 3 | 1 | 21 | default | T | T | F | T | 100 | 100 | T | 4 |
| `q:lastplayedsongs` | T | T | F | 20 | 100 | 340 | 100 | 2 | 3 | 4 | 10 | default | T | T | F | F | 100 | 100 | T | 4 |
| `q:mostplayedalbumartists` | T | T | F | 15 | 100 | 160 | 100 | 8 | 3 | 1 | 21 | default | T | T | F | T | 100 | 100 | T | 4 |
| `q:mostplayedalbums` | T | T | F | 15 | 100 | 144 | 100 | 8 | 3 | 1 | 20 | default | T | T | F | F | 100 | 100 | T | 4 |
| `q:mostplayedartists` | T | T | F | 15 | 100 | 160 | 100 | 8 | 3 | 1 | 21 | default | T | T | F | T | 100 | 100 | T | 4 |
| `q:mostplayedsongs` | T | T | F | 20 | 100 | 340 | 100 | 2 | 3 | 4 | 10 | default | T | T | F | F | 100 | 100 | T | 4 |
| `q:randomalbumartists` | T | T | F | 15 | 100 | 160 | 100 | 8 | 3 | 1 | 21 | default | T | T | F | T | 100 | 100 | T | 4 |
| `q:randomalbums` | T | T | F | 15 | 2 | 144 | 100 | 8 | 3 | 1 | 32 | default | T | T | F | F | 100 | 100 | F | 4 |
| `q:randomartists` | T | T | F | 15 | 100 | 160 | 100 | 8 | 3 | 1 | 21 | default | T | T | F | T | 100 | 100 | F | 4 |
| `q:randomsongs` | T | T | F | 20 | 100 | 340 | 100 | 2 | 3 | 4 | 10 | default | T | T | F | F | 100 | 100 | T | 4 |
| `q:recentalbums` | T | T | F | 16 | 100 | 144 | 100 | 8 | 2 | 4 | 20 | default | F | T | F | F | 100 | 100 | F | 4 |
| `q:recentalbumsartists` | T | T | F | 15 | 100 | 144 | 100 | 8 | 3 | 1 | 21 | default | T | T | F | T | 100 | 100 | F | 4 |
| `q:recentartists` | T | T | F | 15 | 100 | 144 | 100 | 8 | 3 | 1 | 21 | default | T | T | F | T | 100 | 100 | F | 4 |
| `q:recentreleasealbum` | T | T | F | 15 | 100 | 144 | 100 | 8 | 3 | 1 | 20 | default | T | T | F | F | 100 | 100 | T | 4 |
| `q:recentsongs` | T | T | F | 9 | 100 | 144 | 100 | 8 | 3 | 2 | 11 | default | T | T | F | F | 100 | 100 | F | 4 |
| `q:rediscoveralbums` | T | T | F | 9 | 100 | 144 | 100 | 8 | 3 | 5 | 42 | default | F | T | F | F | 100 | 100 | F | 4 |
| `q:rediscoversongs` | T | T | F | 20 | 100 | 340 | 100 | 2 | 3 | 4 | 10 | default | T | T | F | F | 100 | 100 | T | 4 |
| `q:resumealbums` | T | T | F | 15 | 100 | 96 | 100 | 8 | 3 | 1 | 22 | default | T | T | F | F | 100 | 100 | T | 4 |
| `q:resumesongs` | T | T | F | 20 | 100 | 340 | 100 | 2 | 3 | 4 | 10 | default | T | T | F | F | 100 | 100 | T | 4 |
| `s:icon` | F | T | F | 15 | 100 | 144 | 100 | 8 | 3 | 1 | 1 | default | T | T | F | F | 100 | 100 | T | 4 |
| `s:shortcut` | F | F | F | 15 | 100 | 144 | 2 | 8 | 3 | 3 | 7 | legacy-primary | T | T | F | F | 2 | 4 | T | 4 |
| `s:shortcut2` | F | F | F | 15 | 100 | 144 | 2 | 8 | 3 | 3 | 6 | none | T | T | F | F | 2 | 0 | T | 4 |
| `s:shortcut3` | F | F | F | 15 | 100 | 144 | 2 | 8 | 3 | 3 | 6 | none | T | T | F | F | 2 | 0 | T | 4 |
| `s:shortcut4` | F | F | F | 15 | 100 | 144 | 2 | 8 | 3 | 3 | 6 | none | T | T | F | F | 2 | 0 | T | 4 |
| `pl:a-*` | T | T | T | 20 | 100 | 340 | 100 | 2 | 3 | 4 | 10 | default | F | F | F | F | 100 | 100 | T | 4 |
| `pl:s-*` | T | T | F | 15 | 100 | 144 | 100 | 8 | 3 | 1 | 20 | default | T | T | F | F | 100 | 100 | T | 4 |
| `(other)` | T | T | T | 20 | 100 | 340 | 100 | 2 | 3 | 4 | 10 | default | T | T | F | F | 100 | 100 | T | 4 |

Check on the decoder: `pl:s-*` passes masks -1/-1 (everything defaulted) and its row equals the
`ii6` reader defaults in every column.

#### Row ids

The 33 fixed ids (`ka3.h`, labels from `r14.o`):

| id | label | id | label |
|---|---|---|---|
| q:5starsongs | 5-star tracks | q:randomalbumartists | Random album artists |
| q:continuelistening | Continue listening | q:randomalbums | Random albums |
| q:favoritealbums | Favorite albums | q:randomartists | Random artists |
| q:favoriteartists | Favorite artists | q:randomsongs | Random tracks |
| q:favoriteplaylists | Favorite playlists | q:recentalbums | Recently added albums |
| q:favoriteradios | Favorite Internet radios | q:recentalbumsartists | Recently added album artists |
| q:favoritesongs | Favorite tracks | q:recentartists | Recently added artists |
| q:lastplayedalbumartists | Last played album artists | q:recentreleasealbum | Recent albums |
| q:lastplayedalbums | Last played albums | q:recentsongs | Recently added tracks |
| q:lastplayedartists | Last played artists | q:rediscoveralbums | Rediscover albums |
| q:lastplayedsongs | Last played tracks | q:rediscoversongs | Rediscover tracks |
| q:mostplayedalbumartists | Most played album artists | q:resumealbums | Continue album listening |
| q:mostplayedalbums | Most played albums | q:resumesongs | Continue track listening |
| q:mostplayedartists | Most played artists | s:icon | Home page icon |
| q:mostplayedsongs | Most played tracks | s:shortcut | Shortcuts |
| s:shortcut2 / s:shortcut3 / s:shortcut4 | Shortcuts (2) / (3) / (4) (`settings_home_row_shortcuts_number` "Shortcuts (%1$d)" with 2, 3, 4) | | |

Related label (not part of this object): `app.icon` (`o37.u`, default "default") values and
labels from `l96.j`: default "Default", default_white "Default (White background)", default_red
"Default (Red background)", legacy "Legacy", legacy_modern "Legacy (Modern)", note "Music note";
any other value is labelled "None".

Playlist-row ids (parser `ycb.o`; all seen in community styles):

| form | meaning |
|---|---|
| `pl:a-<id>` | playlist row whose playlist media type is Album (`u49.Album`) |
| `pl:s-<id>` | playlist row whose playlist media type is Song (`u49.Song`) |
| `<id>` plain | `wcb.Legacy`: if numeric, matched to the local playlist row id (`arb.A`); otherwise matched to the playlist unique id (`arb.d0`) |
| `<id>` = `u:<uid>` | `wcb.UniqueId`: matched to the playlist unique id `arb.d0` |
| `...§§<name>` suffix | optional; text after `§§` (two U+00A7) is the stored display name; the part before it is the id. Empty id = invalid row |

Row-id sets that change behaviour: `sj6.a` (9 artist `q:` ids: play button uses
`dataItemArtistShowPlayButton`), `sj6.b` (album/playlist ids), `ni6.b` set (artist ids: legacy
migration picks the Round sub-style), `ni6.a`/`sj6.e` (`s:icon`, `s:shortcut*` are not data rows).

#### Nested types

#### `kf6` headerIcons (reader `jf6`, writer `dr3` case 10)

| field | type | default when missing | meaning | seen |
|---|---|---|---|---|
| play | object `gf6` (null rejected) | `gf6(63,false)`: enabled false | "Play" header icon | seen |
| shuffle | `gf6` | enabled false | "Shuffle" | seen |
| mix | `gf6` | enabled false | "Mix" | seen |
| more | `gf6` | `gf6(62,true)`: enabled true | "More" | seen |

#### `gf6` header icon (reader `ff6`, via `w9` case 3; writer `dr3` case 9)

`w9` case 3 pre-pass (`it2.F`): if `showLabel` is true and `appearance` has no `labelAppearance`
but has `iconOpacityPercent` != 100 (clamped 0..100), it injects
`appearance.labelAppearance.legacyOpacity.normal` = that opacity.

| field | type | range / values | default | meaning | seen |
|---|---|---|---|---|---|
| enabled | bool | | false | show this icon | seen |
| sizeDp | int | UI slider 12..96 step 1 "Icon size" (`qf6` smali; display value clamped 12..96; writer `y55` case 25 -> `ld6` case 7); no parse clamp | 24 | icon size | seen |
| appearance | object `t9` (null rejected) | action appearance, context `v9.HOME` (other fragment) | `gf6.G` | icon look | seen |
| showIcon | bool | | true | with showLabel: `ba` C icon only (showLabel false), D icon+label, E label only (showIcon false) | seen |
| showLabel | bool | | false | | seen |
| labelPosition | string or null | "start", "end", "above", "below"; other string = "end"; non-string throws (`eb.b(.., gb.END)`) | null | label side | code-only |

#### `apf` typography (reader `zof` via `f3f.c`, writer `po0.k`; "TextTypography")

Used by headerTitleTypography, headerSubtitleTypography, shortcut `text.typography`.

| field | type | range | default | meaning | seen |
|---|---|---|---|---|---|
| fontFamilyRole | int | 0 Body, 1 Heading (`oh8` picker); other values replaced by the base role at merge (`apf.b`) | 0 | font family | seen |
| fontSizeSp | float | use clamp 6..110 (`ia6.j`) | 14.0 | size | seen |
| fontWeight | int | use clamp 100..900, rounded to nearest 100 (`ia6.k`) | 400 | weight | seen |
| italic | bool | | false | italic | seen |
| lineHeightPercent | int or null | 50..250, out of range = null (`apf.G`) | null | line height | code-only here |
| letterSpacingPercent | int or null | -25..50, out of range = null (`apf.H`) | null | letter spacing | code-only here |

Header title fallback when null: `apf(fontFamilyRole 1, fontSizeSp headerTextSize, fontWeight 700 if
headerBold else 400)` (`kg6.c`). Shortcut text base: `hm6.I` = role 0, 14 sp, weight 500.

#### `xif` headerBackground (reader `vif`, writer `wif`; "TextBackground")

| field | type | default | meaning | seen |
|---|---|---|---|---|
| appearance | object `v1a` (null rejected) | `new v1a(0,null,0,0,null,2046)`: treatment 0 (off), palette "current", shape 0, containerOpacityPercent 100 | background container look | seen |
| padding | object `u5a` | horizontalDp 8, verticalDp 4 | padding | seen |

`u5a` (reader `t5a`, writer `p69.p`): `horizontalDp` int, `verticalDp` int; `u5a.c()` clamps both to
0..64. Both seen.

`v1a` (reader `u1a`, writer `u9` case 4, shared with the now playing text background; ranges
belong to that fragment). Background is shown only when treatment is 1, 2 or 3 (`xif.b`).

`palette` allowed set: `u1a` reads it with `u9.k` (byte 9), whose `a` case (smali
`u9.smali` `:pswitch_3`) calls `g3f.b(reader, po7.D)`, the OVERLAY_PALETTE. Allowed strings
(`bo2.D` = `iy7.A()` + current): current, automatic-tonal, automatic-strong, neutral-tonal,
neutral-strong, primary-tonal, primary-strong, secondary-tonal, secondary-strong, tertiary-tonal,
tertiary-strong, artwork-accent-tonal, artwork-accent-strong, artwork-background, custom; any other
string = "current". Legacy number index (`po7.D` list order): 0 current, 1 automatic-tonal, 2
neutral-tonal, 3 primary-tonal, 4 secondary-tonal, 5 tertiary-tonal, 6 custom, 7
artwork-accent-tonal, 8 artwork-background, 9 automatic-strong, 10 neutral-strong, 11
primary-strong, 12 secondary-strong, 13 tertiary-strong, 14 artwork-accent-strong.

| field | type | default when key missing | seen |
|---|---|---|---|
| treatment | int (0..3, else 0) | 1 | seen |
| palette | string (wn2) | "current" | seen |
| shape | int | 0 | seen |
| containerOpacityPercent | int | 100 | seen |
| borderColor | object `{source, customArgb}` or null (FOREGROUND palette, `w9.A`) | null | seen |
| borderOpacityPercent | int (written only if != 100) | 100 | seen |
| customContainerArgb | int or null | null | code-only |
| customCorners | object `{topStartPercent, topEndPercent, bottomEndPercent, bottomStartPercent}` or null | null | code-only |
| enabledTreatment | int | treatment if 1..3, else 1 | seen |
| containerColor | object `{source, customArgb}` or null | null | code-only |
| borderThicknessPercent | int (written only if != 50) | 50 | code-only |

#### `to0` overlayBlur (reader `so0` via `w9.f`, writer `po0.c`; "ArtworkOverlayRegion")

Pre-pass `bj6.prepareForDecode` (`l83` case 15, verified in `l83.smali` about lines
1170-1630; key tables in `bj6` `<clinit>`):

1. If the object holds any of `strengthDp`, `coveragePercent`, `tintArgb` (`bj6.c`), it is
   rebuilt: every other key is copied (the three legacy keys are dropped); `enabled` and
   `blurEnabled` are set to true when missing or null; `strengthDp` -> `blurRadiusDp` and
   `coveragePercent` -> `fadeExtentPercent` (`bj6.b`), each only when the new key is absent;
   `tintArgb`, if a number and `color` is absent, becomes `color: {"source":"custom",
   "customArgb": n}`.
2. Otherwise the object is used as is.
3. In both cases the result is merged over `{"blurEnabled": true}` (`hp8.M`: putAll), so a
   missing `blurEnabled` reads as true.

| field | type | range / values | default (key missing) | seen |
|---|---|---|---|---|
| enabled | bool | | false (row default `to0.H` has true) | seen |
| color | object `{source, customArgb}` (k72), null rejected | source from DETAIL palette (`no7.G`): automatic, custom, theme-surface, theme-surface-container-low, theme-inverse-surface, theme-primary, theme-secondary, theme-tertiary, theme-primary-container, theme-secondary-container, theme-tertiary-container, artwork-background, artwork-accent, artwork-complement, artwork-primary, artwork-secondary, app-surface-foreground, neutral, artwork-foreground, page-theme, page-background; other = automatic | `{source:"automatic", customArgb:null}` | seen (source) |
| opacityPercent | int | UI slider 0..100 step 1, "Tint opacity" or "Opacity" by editor variant (`lua.smali`, `aya.c`); display value clamped 0..100; no parse clamp | 68 | seen |
| fadeExtentPercent | int | UI slider 0..100 step 1, "Coverage" (`detail.header.overlay.coverage`); `to0.c()` clamps 0..100 | 45 | seen |
| blurEnabled | bool | switch "Blur" (`settings.player.background.overlay.blur`) | true (via pre-pass) | seen |
| blurRadiusDp | int | UI slider 0..80 step 1, "Blur strength" (`kd5.d`); display value clamped 0..80 | 24 | seen |
| metadataProfile | string | "MODERN", "LEGACY_LINEAR", "LEGACY_GRADIENT" (`oo0`; anything else throws) | "MODERN" | seen |

#### `t9` action appearance

`playButtonAppearance` (context `v9.HOME_PLAY_BUTTON`), `headerIcons.*.appearance` (`v9.HOME`),
`shortcuts...appearance.icon.action` (`v9.HOME`): internals documented in the t9 fragment.
Defaults: `gf6.G` for header icons, `hl6.C` (palette primary-tonal, padding 8/8) for shortcut icons.

#### `jk6` shortcutAppearance / shortcut style appearance (reader `ik6` via `w9.g`, writer inline in `ji6` and `po0.d`)

| field | type | default | seen |
|---|---|---|---|
| tile | object `nm6` | `new nm6()` | seen |
| icon | object `hl6` | `new hl6()` = sizeDp null, action `hl6.C` | seen |
| text | object `hm6` | `new hm6()` | seen |
| list | object `rl6` | `new rl6()` | seen |

`nm6` tile (reader `mm6`, writer `w9` case 12, post-pass `tk5` case 24 drops `treatment` outside 0..3):

| field | type | range | default | seen |
|---|---|---|---|---|
| backgroundCustomArgb | int or null | legacy ARGB (migrated to backgroundColor by `bm6.e` when background "custom") | null | code-only |
| backgroundColor | `{source, customArgb}` or null (HOME palette, `w9.D`) | | null | seen |
| opacityPercent | int | use clamp 0..100 (`nm6.b`) | 100 | seen |
| outline | bool | | false | seen |
| treatment | int or null | 0..3 else null | null | seen |
| borderColor | `{source, customArgb}` or null (HOME palette) | | null | seen |
| borderOpacityPercent | int (written only if != 100) | | 100 | seen |
| shape | int or null | 0..37 else null (`nm6.d`); ids shared with action shapes (t9 fragment) | null | seen |
| customCorners | `{topStartPercent, topEndPercent, bottomEndPercent, bottomStartPercent}` or null (`nr2.b`) | default corners `nm6.K` = 20 each | null | seen |
| paddingDp | int or null | use clamp 0..32 (`nm6.c`) | null | seen |

`hl6` icon (reader `gl6` via `w9` case 8 with pre-pass `yk6.prepareIcon`, writer `po0.e`):

| field | type | range | default | seen |
|---|---|---|---|---|
| sizeDp | int or null | use clamp 12..96 | null | seen |
| action | `t9` (null rejected) | t9 fragment | `hl6.C` | seen |

Pre-pass (`l83` case 16): when `action` is absent and any legacy key is present, `color`/`customArgb`
become `action.iconColor`, `container`->`treatment`, `containerShape`->`shape`,
`containerCorners`->`customCorners`, `containerBackground`->`palette`,
`containerCustomArgb`->`customContainerArgb`, `containerOpacityPercent` kept, `containerPaddingDp`
-> `innerPaddingHorizontalDp` and `innerPaddingVerticalDp` (`kl6`).

`hm6` text (reader `gm6`, writer `po0.h`):

| field | type | default | seen |
|---|---|---|---|
| typography | `apf` or null | null (base `hm6.I`) | code-only |
| color | string g72 (HOME palette, `w9.C`) | "automatic" | seen |
| customArgb | int or null | null | code-only |
| maxLines | int or null | null | seen |
| lines | int or null | null | seen |

Lines (`ja5.n`): `lines` decoded by `ja5.u(3, lines)` (n>0 exactly n, n<0 at most -n, both
clamped 1..3; 0, null or outside -4..4 = not set); if not set, `maxLines` clamped 1..3, else the
presentation default `pl6.C` (VERTICAL 2, VERTICAL_COMPACT 1, HORIZONTAL 2, HORIZONTAL_COMPACT 2,
ICON 1, ICON_SMALL 1, TEXT 2, LIST 1), shown as at-most for LIST and exact otherwise. UI picker
(sid `text.max-lines`, `im6` -> `ty5.g(.., 3)`): 1..3 Always / At most. Writer `dh6` case 9:
choosing the presentation default stores both null; otherwise `maxLines` = n and `lines` = n
(Always) or -n (At most) (`jof.getEncoded`).
| allCaps | bool | false | seen |
| useDefaultFont | bool or null | null | code-only |
| opacityPercent | int or null | null | code-only |

`rl6` list (reader `ql6`, writer `po0.f`; used when presentation is LIST):

| field | type | values | default | seen |
|---|---|---|---|---|
| showIcon | bool | | true | seen |
| showChevron | bool | | true | seen |
| verticalPaddingDp | int | | 12 | seen |
| horizontalMarginDp | int | | 16 | seen |
| separator | int | 0 None, 1 Under the label, 2 Full width (`km6.b`); outside 0..2 = 0 (`rl6.b`) | 0 | seen |
| separatorColor | string g72 | | "automatic" | seen |
| separatorCustomArgb | int or null | | null | code-only |

#### `bl6` shortcuts (reader `zk6` via `w9.h`, writer `al6`)

| field | type | default | seen |
|---|---|---|---|
| defaultStyle | object `bm6` (null rejected) | `bm6(63)`: VERTICAL, showIcon true, showLabel true, background "default", appearance `new jk6()`, labelPosition null | seen |
| entries | object: shortcut id -> `fl6` | `{}` | seen |

`fl6` entry (reader `el6`, writer `dr3` case 11, post-pass `mi6` case 2 trims `customName`, blank
= null): `style` (`bm6` or null, falls back to defaultStyle; seen), `customName` (string or null;
code-only).

Entry keys (shortcut ids, `l96` list and labels): songmix Track mix, albummix Album mix, decademix
Decade mix, mediaqueue Queues, albums All albums, realalbums Albums, compilations, albumartists
Album artists, trackartists, artists All artists, compilationartists, genres, songs Tracks,
playlists, files, moods Album moods, songmoods Track moods, labels Record labels, years, styles
Album styles, songstyles Track styles, albumtags, artisttags, composers, radios Internet radios,
languages, search, library, countries, songtags Track tags, filter Source filter, cast Play on,
settings, shuffle, shufflealbums Shuffle albums, grouping Album grouping, occasion Album occasion,
mediatype Album media type, appstyle Application style, appprofile Profile, syncmanager Sync
manager, syncall Sync all. Observed: 16 of these.

`bm6` style (reader `zl6`, writer `po0.g`; normalizer `bm6.c`: if showIcon and showLabel are both
false, showLabel becomes true; `bm6.e`: background "custom" moves the legacy tile ARGB into
`tile.backgroundColor` and resets background to "default"):

| field | type | values | default | seen |
|---|---|---|---|---|
| presentation | string | VERTICAL, VERTICAL_COMPACT, HORIZONTAL, HORIZONTAL_COMPACT, ICON, ICON_SMALL, TEXT, LIST (`ol6`; unknown throws) | VERTICAL | seen |
| showIcon | bool | | true | seen |
| showLabel | bool | | true | seen |
| background | string wn2 (null rejected) | HOME_TILE palette (same set as dataItemExtraStyle) | "default" | seen |
| appearance | `jk6` (null rejected) | | `new jk6()` | seen |
| labelPosition | string or null | start/end/above/below | null | code-only |

Presentation labels (`home.shortcut.presentation.*`): VERTICAL Vertical, VERTICAL_COMPACT Compact
vertical, HORIZONTAL Horizontal, HORIZONTAL_COMPACT Compact horizontal, ICON Large icon, ICON_SMALL
Small icon, TEXT Text, LIST: "List" (label key not confirmed).

#### Enums

#### dataItemStyle (`yya.a`)

| value | label |
|---|---|
| 1 | Row |
| 2 | List |
| 3 | Grid |
| 4 | Multiline row |
| 5 | Carousel |

#### dataItemSubStyle (`yya.b` labels; option list per style `yya.d`)

| value | label | offered for style |
|---|---|---|
| 10 | List | 2, 4 |
| 11 | Single line | 2, 4 |
| 12 | Text only | 2, 4 |
| 20 | Grid | 1, 3, 4 |
| 21 | Round grid | 1, 3, 4 |
| 22 | Image grid | 1, 3, 4, 5 |
| 23 | Round image grid | 1, 3, 4 |
| 30 | Landscape grid | 1, 3, 4 |
| 31 | Landscape grid (Round) | 1, 3, 4 |
| 32 | Landscape background grid | 1, 3, 4 |
| 33 | Landscape background grid (Round) | 1, 3, 4 |
| 40 | Card grid | 1, 3, 4 |
| 41 | Round card grid | 1, 3, 4 |
| 42 | Overlay grid | 1, 3, 4, 5 |
| 43 | Landscape overlay | 1, 3, 4, 5 |
| 44 | Landscape background overlay | 1, 3, 4 |
| 45 | Landscape background overlay (Round) | 1, 3, 4 |
| 46 | Vertical overlay | 1, 3, 4, 5 |

Labels are from `yya.b`. The style 2 picker (`yya.e`) shows 10 as "Default"; the style 4 picker
(`yya.c`) shows 11 as "Single line list" and 12 as "Text only list".
Valid sets used by migration (`ni6`): style 1 and 3 -> {20..23, 30..33, 40..46}; 2 -> {10,11,12};
4 -> both; 5 -> {22, 42, 43, 46}.

Shortcut rows (`s:shortcut*`) use different sub-style codes, read by `fu2.u` into a presentation:
style 2 -> LIST; style 3 with sub 6 -> ICON_SMALL; otherwise sub 2 HORIZONTAL, 3 ICON, 4
HORIZONTAL_COMPACT, 5 TEXT, 7 VERTICAL_COMPACT, else VERTICAL. The legacy picker encoded them as
style*100+sub (`wq3`): 200 List; 301 Grid (Vertical), 307 Grid (Vertical compact), 302 Grid
(Horizontal), 304 Grid (Horizontal compact), 303 Grid (Icon), 306 Grid (Small icon), 305 Grid
(Text); 101 Row (Vertical), 107 Row (Vertical compact), 102 Row (Horizontal), 104 Row (Horizontal
compact), 103 Row (Icon), 105 Row (Text). `s:icon` uses style 1, sub 1 (meaning unconfirmed;
`s:icon` is the "Home page icon" row, `sj6.e` excludes it from data rows, and no reader of
its sub-style was found).

#### Legacy sub-style migration (`ni6.a`, `ni6.f`, applied to q:/pl: rows)

| legacy (style, sub) | new sub | artist ids (`ni6.b` set) |
|---|---|---|
| (2,0), (2,1) | 11 | 11 |
| (1,1), (3,1) | 20 Grid | 21 Round grid |
| (1,3), (3,2) | 22 Image | 23 |
| (1,2), (3,3) | 30 Landscape | 31 |
| (1,4), (3,4) | 32 Landscape background | 33 |

#### dataItemSize presets

UI computation (`if6`, rows of style 1 or 4; "landscape" = sub-style 30..33, `ki6.g`):

| value | dp (normal / landscape sub-style) |
|---|---|
| 1 | 96 / 168 |
| 2 (and any other value) | 144 / 240 |
| 3 | 192 / 336 |
| 4 | 240 / 480 |
| 5 | 80 / 144 |
| 100 | dataItemSizeCustom |

`ki6.b()` (shortcut-row migration, from smali) uses the same table except 5 -> 64 normal, and its
"wide" flag is `shortcuts == null && sub in {2,4,5}`. Preset labels: none exist. The 16.0
editor offers only the dp slider (`c56.e` size 48..640, writes mode 100), and `res/values/strings.xml`
has no small/medium/large item-size strings for home rows, so presets 1..5 are unlabeled legacy values.

#### Spacing presets

| value | `ki6.e` (dataItemPadding, cardHorizontalSpace) dp | `ki6.i` (dataItem/card Top/Bottom space) dp |
|---|---|---|
| 0 | 0 | 0 |
| 1 | 4 | 4 |
| 2 (and any unlisted) | 8 | 8 |
| 3 | 16 | 16 |
| 4 | 24 | 24 |
| 5 | 2 | 2 |
| 6 | 8 | 32 |
| 7 | 8 | 48 |
| 8 | 12 | 8 |
| 100 | the matching *Value field | the matching *Value field |

#### headerUnderlineStyle / headerOverlineStyle (`wq3.a`, picker `og6`)

Binding traced in `mg6.smali`: sid `header.underline` -> `og6(.., overview.header.underline,
ki6.I, yf6(2))` -> `ld6` case 8 = headerUnderlineStyle; sid `header.overline` -> `og6(..,
overview.header.overline, ki6.J, yf6(3))` -> `ld6` case 9 = headerOverlineStyle.

| value | label |
|---|---|
| 1 | None |
| 2 | Adaptive |
| 3 | Full |

#### favoriteSortOrder (`if6` picker)

| value | label |
|---|---|
| 0 | Random |
| 1 | Title |
| 2 | Sort title |
| 3 | Favorite date |
| 4 | Last played |

#### HOME colour palette (g72; headerColor, headerLineColor, headerSubtitleColor, list separatorColor, text color, tile colours)

Allowed strings (`u82.D` = automatic, custom, primary, fixed-tertiary-container + `gt2.l()`):
automatic, custom, primary, fixed-tertiary-container, theme-primary, theme-secondary,
theme-tertiary, theme-primary-container, theme-secondary-container, theme-tertiary-container,
app-surface-foreground, neutral, artwork-accent, artwork-complement, artwork-primary,
artwork-secondary, artwork-background, artwork-foreground. Any other string (including other g72
names such as "player-primary") reads as "automatic". A JSON number is a legacy index
(`no7.D`): 0 automatic, 1 primary, 2 fixed-tertiary-container, 3 theme-secondary, 4
theme-tertiary, 5 theme-primary-container, 6 theme-secondary-container, 7
app-surface-foreground, 8 neutral, 9 custom, 10 theme-primary, 11 theme-tertiary-container, 12
artwork-accent, 13 artwork-primary, 14 artwork-secondary, 15 artwork-background, 16
artwork-foreground; other numbers = automatic. (`g3f.c`.)

#### HOME_TILE palette (wn2; dataItemExtraStyle, shortcut `background`)

Allowed (`bo2.E`): default, legacy-primary, none, neutral-tonal, neutral-strong, primary-tonal,
primary-strong, secondary-tonal, secondary-strong, tertiary-tonal, tertiary-strong,
artwork-accent-tonal, artwork-accent-strong, artwork-background, custom. Other strings = "default".
Legacy number index (`po7.C`): 0 default, 1 legacy-primary, 2 none, 3 neutral-tonal, 4
neutral-strong, 5 primary-tonal, 6 primary-strong, 7 secondary-tonal, 8 secondary-strong, 9
tertiary-tonal, 10 tertiary-strong, 11 artwork-accent-tonal, 12 artwork-accent-strong, 13
artwork-background, 14 custom. (`g3f.b`.)

#### Minimal examples (from `as_internal-adventurous.json`, abridged keys)

```json
"overview.row.q:recentsongs": "{\"headerVisible\":true,\"dataItemStyle\":2,\"dataItemSubStyle\":11,\"dataItemCount\":9,\"dataItemSize\":2,\"headerColor\":\"automatic\"}"
```

The built-in rows carry 58 keys; the 16.0 writer `ji6` emits all 68. `"{}"` is also valid.

### 2.5 `library.page.configuration`

Preference `o37.H`, codec `u24((byte)6)` (load `u24.f`: empty string -> `new tq7()`, else parse;
parse error -> `new tq7()` and a log line; save `u24.h` via writer `sq7`). Model `tq7`
("LibraryPageConfiguration"), reader `rq7`, render mapping `ir7.b`, setters `aj6` cases 15..18
validated by `nv1` against `qr7`.

| field | type | range / values | default | meaning | seen |
|---|---|---|---|---|---|
| gridColumns | int | setter rejects outside 1..11 (`qr7.a` = `c56.d.c`); render clamps 1..11 (`ir7.c`) | 3 | portrait columns | seen |
| gridLandscapeColumns | int | same | 5 | landscape columns | seen |
| padding | int | preset: 1 -> 2 dp, 2 (and 0, other) -> 4, 3 -> 8, 4 -> 12, 5 -> 1, 100 -> paddingValue (`tq7.a`) | 100 | spacing | seen (2,3,4,100) |
| paddingValue | int (dp) | setter 0..64 (`qr7.c`); render clamps 0..64 (`ir7.d`) | 4 | custom spacing | seen |
| buttonStyle | int | 1 Grid, 2 Horizontal, 3 List (`yq7` via `ir7.b`; other values render as Grid); setter accepts only {1,2,3}. Picker "Style" (sid `library.layout.style`, `nq7` -> `oq7` -> `sr7.a`): 1 "Grid (Default)", 2 "Grid (Landscape)", 3 "List" | 1 | entry layout | seen (1,2,3) |
| showIcon | bool | `ba`: showLabel false -> icon only; both true -> icon+label; showIcon false -> label only | true | show icon | seen |
| showLabel | bool | | true | show label | seen |
| labelAppearance | object `qa` or null | ActionLabelAppearance (reader `oa`, writer `pa`): `typography` (`jpf`, t9 fragment; default `jpf(63)`), `customColorArgb` int or null, `opacityPercent` int (default 100), `legacyOpacity` `{normal, active, playing}` or null; null -> `qa.E` at render | null | label look | seen (typography.fontSizeSp, typography.italic, opacityPercent) |
| centerLabel | bool | | false | center label | seen |
| labelPosition | string or null | start/end/above/below (`fb(0)`, unknown string = end); render default: BELOW for Grid, END otherwise (`cmg`) | null | label side | code-only |

Note: `tq7` defaults (`new tq7()` = 3, 5, 100, 4, 1, true, true, null, false, null) mean a
missing `padding` gives custom spacing 4 dp.

Example (built-in, adventurous): `{"gridColumns":3,"gridLandscapeColumns":5,"padding":2,"paddingValue":4,"buttonStyle":3,"showIcon":true,"showLabel":true,"centerLabel":false}`.

### 2.6 Custom home icon (`ci`)

- Export (`kz1` cases 23/24, `gk8.H`): only when `i["home.icon"] == "custom"`; the file at
  `home.custom.icon` (16 MiB max) becomes top-level `ci` = URL-safe Base64 without padding.
- Import (`gk8.o`): whitespace stripped, trailing `=` stripped then re-padded, decoded with
  `Base64.getUrlDecoder` (standard `+` and `/` FAIL), 16 MiB limit. Bytes are written to
  `<files>/cached_thumbnail/ic-custom_<uuid>.png` and `home.custom.icon` is set to that path. The
  bytes are not checked to be PNG.
- If `home.icon` is `"custom"` and `ci` is missing or invalid: "Ignoring application style ... with
  an unreadable custom icon" and the apply fails (ApplyFailed).

---

## 3. Bucket `a` (application DataStore)

Registry `nc0`, store `k93`. Style allow-list `k93.e()` = 14 keys. Backup-only keys (ignored in a
style): `hide.status.bar` (false), `lock.orientation` ("off"), `internal.display.mode` ("default"),
`external.display.mode` ("default"), `saved.custom.material.theme` (""), `overscan` (0). In neither
list: `first.run`.

Import (`k93.a` then `k93.f`): legacy `theme.corner.size` (0,1,2,3 -> 0,4,8,16) migrated into
`theme.corner.size.custom` when that is absent (`qh5.y`); legacy now playing style values mapped
(`in0.f`, `vbe.H`: `themed`/`material` -> `automatic`). If `theme.color.source` = `custom`, the
embedded `custom.material.theme` is also upserted by id into `saved.custom.material.theme` unless
it is a non-imported built-in with id `Symfonium` or `Solarized` (`jid.a`).

| key | JSON type | allowed values / range | default | meaning (UI label) | registry | status; observed |
|---|---|---|---|---|---|---|
| `theme.color.seed` | string | signed decimal 32-bit ARGB int as a string (codec `u24(1)`: `c2f.M(10, s)`; non-decimal -> "Not an ARGB color value") | `"FFE22728"` (see note) | seed color for "Custom color" source [UI: theme.custom.color.seed: "Seed color"; color (sid `theme.color.seed`)] | nc0.g | seen (17): "-1956056", "-65536", "-1", "-16777216" |
| `custom.material.theme` | string (JSON) | a color theme object (section 4, model `g23`, codec `u24(2)`); `""` = built-in Symfonium theme (`xbf.a`) | `""` | custom theme [UI: theme.custom.theme: "Custom theme"; shown when settings.interface.theme.condition.custom "Custom theme is selected"; picker (sid `theme.custom.selection`)] | nc0 | seen (17) |
| `dark.mode` | string | DARK table | `"auto"` | Theme mode [UI: theme.mode: "Theme mode"; picker (sid `theme.mode`)] | nc0 | seen (17): auto, black, on |
| `disable.color.animations` | bool | | `true` | Instant color updates | nc0 [UI: theme.color.disable.animations: "Instant color updates"; switch (sid `theme.now-playing.disable-animation`)] | seen (17) |
| `theme.color.contrast` | string | CONTRAST table | `"normal"` | contrast level [UI: theme.color.contrast: "Contrast"; picker] | nc0 | seen (17) |
| `theme.color.now.playing.style` | string | NPSTYLE table | `"disabled"` | now playing color behavior [UI: theme.color.now.playing: "Now playing color source"; section settings.interface.theme.section.player.colors "Player-derived colors"; picker (sid `theme.now-playing.source`)] | nc0 | seen (17) |
| `theme.color.np.surface` | bool | | `false` | Ignore background and surfaces | nc0 [UI: theme.color.no.surface: "Ignore background and surfaces"; switch (sid `theme.now-playing.no-surface`)] | seen (17) |
| `theme.color.palette` | string | PALETTE table | `"TonalSpot"` | palette style [UI: theme.color.palette: "Palette style"; picker] | nc0 | seen (17) |
| `theme.color.spec` | string | `SPEC_2021`, `SPEC_2025`, `SPEC_2026` (enum `v72`; unknown -> SPEC_2021 via `tv7.T`; labels "2021", "2025", "2026") | `"SPEC_2021"` | Material color spec [UI: theme.color.spec: "Color spec version"; picker] | nc0 | seen (17) |
| `theme.color.source` | string | SOURCE table | `"system"` on Android 12+ (`zp3.f()` = `SDK_INT >= 31`, `zp3.java:75-77`), else `"custom"` | Default color source [UI: theme.color.source.default: "Default color source"; picker (sid `theme.color.source`)] | nc0 | seen (17): system, custom |
| `theme.color.eink.inverted` | bool | | `false` | "Use black backgrounds with white text." (E-ink) | nc0 [UI: invert.colors: "Inverted colors"; shown when settings.interface.theme.condition.eink "E-ink is selected"; switch (sid `theme.color.eink.inverted`)] | seen (8) |
| `typography` | string | TYPO table | `"Symfonium"` | font [UI: settings.interface.theme.typography.family: "Font family"; section typography "Typography"; picker (sid `theme.typography.family`)] | nc0 | seen (17) |
| `typography.custom` | string | exact, case-sensitive Google Fonts family name (docs) | `"Pacifico"` | custom font (used when `typography` = `Custom`) [UI: typography.custom: "Custom font"; shown when settings.interface.theme.condition.custom.font "Font family is set to Custom"; picker (sid `theme.typography.custom`)] | nc0 | seen (17): Pacifico, Murecho, Outfit, Courier Prime |
| `theme.corner.size.custom` | int | 0..128 step 1 | `8` | Rounded corner size [UI: settings.corners.size: "Rounded corner size"; slider (sid `advanced.corner-size`); UI range 0..128 step 1; clamp at use: unconfirmed] | nc0 | seen (17): 8, 12 |

Note on `theme.color.seed`: the built-ins store `"-1956056"` = 0xFFE22728 as a signed int. The
registry default string `"FFE22728"` is not base-10; `km2.a0` returns 0 for it. Write decimal.

DARK (`dark.mode`, labels `dqf`):

| value | label |
|---|---|
| `auto` | System Light/Dark |
| `off` | Light |
| `on` | Dark |
| `black` | Black |
| `auto_black` | System Light/Black |

SOURCE (`theme.color.source`):

| value | label |
|---|---|
| `system` | System default (Android dynamic color) |
| `color` | Custom color (uses `theme.color.seed`) |
| `custom` | Custom theme (uses `custom.material.theme`) |
| `eink` | E-ink |

PALETTE (`theme.color.palette`, label = value; `a4b.a` throws on an unknown name, so an unknown
value is a crash risk, not a reset): `TonalSpot`, `Neutral`, `Vibrant`, `Expressive`, `Rainbow`,
`FruitSalad`, `Monochrome`, `Fidelity`, `Content`, `Cmf`.

CONTRAST (`theme.color.contrast`, used in `yf8.P`; unknown -> 0.0):

| value | contrast level |
|---|---|
| `very.low` | -1.0 |
| `low` | -0.5 |
| `normal` | 0.0 (label "Default") |
| `high` | 0.5 |
| `very.high` | 1.0 |

NPSTYLE (`theme.color.now.playing.style`, labels `lu8` case 11, handling `vbe.J`; unknown -> automatic):
`disabled` (Disabled), `automatic` (Automatic), `vibrant` (Vibrant), `light.vibrant` (Light vibrant),
`dark.vibrant` (Dark vibrant), `muted` (Muted), `light.muted` (Light muted), `dark.muted` (Dark muted),
`dominant` (Dominant), legacy `themed` and `material` ("legacy, uses Automatic").

TYPO (`typography`, list `lv8` case 11): `Symfonium`, `Bitter / Rubik`, `Inter`, `Lato`, `Material`,
`Nunito`, `Roboto Slab`, `Lexend Deca`, `Bebas Neue`, `Castoro Titling`, `System` (System default),
`Custom` (Custom; uses `typography.custom`).

---

## 4. Color theme format

Standalone theme file and the value of `a["custom.material.theme"]`. Parser `e23`, model
`g23(name, id, imported, appVersion, seed, schemes)`. Schemes parser `cq8` -> `eq8(light, dark)`;
role parser `aq8`.

| field | JSON type | allowed | default | meaning | status |
|---|---|---|---|---|---|
| `name` | string | | `"Unknown"` | theme name | seen |
| `id` | string | | random UUID when absent (`e23.java:62-64`) | the file-import path then replaces it with a NEW random UUID: `fg3.smali:8636-8665` calls `UUID.randomUUID()` and `g23.a(g23, ..., 0x39)`; so importing the same theme twice yields two themes | seen |
| `imported` | bool | | | forced true on import | seen |
| `appVersion` | string | as 1.3 | | version gate as 1.3 | seen |
| `seed` | string | nullable | null | seed color (stored) | seen |
| `schemes` | object | keys `light`, `dark` | | presence of this object makes the file a THEME | seen |
| `schemes.light` / `schemes.dark` | object | 49 roles below | missing scheme -> Material defaults (`j72.c`/`j72.f`) | | seen |

Import of a theme file (`fg3`): content URI, file URI or http(s), 1 MiB read limit; `ki8.T(json,
THEME)`, then `e23`. Material Theme Builder "Material Theme (JSON)" exports are accepted (extra keys
skipped).

Color values (`c3a.f0`): `0x`/`0X` replaced by `#`, then Android `Color.parseColor`: `#RRGGBB`,
`#AARRGGBB`, or a named color (`red`, `blue`, ...). Invalid -> logged "Error converting color" and
becomes -1 (opaque white). Built-in "Symfonium" (`xbf.a`) uses `#` form, "Solarized" (`dqe.a`) uses
`0xFF...` form.

Roles (order of `aq8`) with the default used when a role is missing (`aq8.b`, M3 baseline DARK
values, applied to light AND dark). `shadow` is parsed but not used by `c3a.J`/`c3a.K`.

| role | default | role | default |
|---|---|---|---|
| primary | #D0BCFE | surfaceTint | #D0BCFF |
| onPrimary | #381E72 | primaryContainer | #4F378B |
| onPrimaryContainer | #EADDFF | secondary | #CCC2DC |
| onSecondary | #332D41 | secondaryContainer | #4A4458 |
| onSecondaryContainer | #E8DEF8 | tertiary | #EFB8C8 |
| onTertiary | #492532 | tertiaryContainer | #633B48 |
| onTertiaryContainer | #FFD8E4 | error | #F2B8B5 |
| onError | #601410 | errorContainer | #8C1D18 |
| onErrorContainer | #F9DEDC | background | #141218 |
| onBackground | #E6E0E9 | surface | #141218 |
| onSurface | #E6E0E9 | surfaceVariant | #49454F |
| onSurfaceVariant | #CAC4D0 | outline | #938F99 |
| outlineVariant | #49454F | shadow (unused) | #000000 |
| scrim | #000000 | inverseSurface | #E6E0E9 |
| inverseOnSurface | #322F35 | inversePrimary | #6750A4 |
| primaryFixed | #EADDFF | onPrimaryFixed | #21005D |
| primaryFixedDim | #D0BCFF | onPrimaryFixedVariant | #4F378B |
| secondaryFixed | #E8DEF8 | onSecondaryFixed | #1D192B |
| secondaryFixedDim | #CCC2DC | onSecondaryFixedVariant | #4A4458 |
| tertiaryFixed | #FFD8E4 | onTertiaryFixed | #31111D |
| tertiaryFixedDim | #EFB8C8 | onTertiaryFixedVariant | #633B48 |
| surfaceDim | #141218 | surfaceBright | #3B383E |
| surfaceContainerLowest | #0F0D13 | surfaceContainerLow | #1D1B20 |
| surfaceContainer | #211F26 | surfaceContainerHigh | #2B2930 |
| surfaceContainerHighest | #36343B | | |

Where roles show up (official docs, "Theme colors documentation"): surface = default background;
surfaceContainer = navigation bars, compact player, drag-and-drop bar, dropdown box; 
surfaceContainerHigh = dialogs, bottom-sheet headers, cards, top bar, play overlay background;
surfaceContainerHighest = snackbars/notifications, dropdown background, switch off background;
surfaceContainerLow = shortcuts, placeholder images, filtered libraries; surfaceContainerLowest =
bottom-sheet background; outlineVariant = active row (with alpha); onSurfaceVariant = subtitles,
navigation icons/labels, chip text; primary = category headings, home icon, chip icon, shortcut
icon, high-importance buttons, selection, switch on; onPrimary = text/icons on primary;
secondaryContainer / onSecondaryContainer = selected chip, selected navigation indicator, search
bar; tertiaryContainer / onTertiaryContainer = drag-and-drop buttons; secondary = default
separator, play overlay icon; outline = chip, low-importance button and switch borders;
onSurface = default text, top bar icons, placeholder icon, three-dots menu. Text input colors are
"Not documented".

Minimal valid theme (roles not given fall back to the defaults above):

```json
{"name":"Minimal theme","appVersion":"16.0.0",
 "schemes":{"light":{"primary":"#65558F","onPrimary":"#FFFFFF","surface":"#FEF7FF","onSurface":"#1D1B20"},
            "dark":{"primary":"#D0BCFE","onPrimary":"#381E72","surface":"#141218","onSurface":"#E6E0E9"}}}
```

(`#65558F`, `#FFFFFF` light values are from the theme embedded in `as_internal-modern.json`; the
other values are the documented defaults.)

---

## 5. Bucket `d` (dynamic DataStore)

Registry `v34` (462 prefs; parsed by `tools/prefparse.py`), store `w93`. Style allow-list =
`w93.B0()` (162) + `w93.n0()` (25 lyrics) = **187 keys**: 112 named keys below + 75
`field.list.<n>.*` keys (5.3). Import (`w93.H0`): `w93.e` preprocess (migrations `xkh.U`, `kb8.b`,
`of8.x`, `in0.h`; `pt2` mask-2 type check; `xkh.P`), `z9c.F` (copies `v34.a0` into `v34.b0` if
absent), `xkh.S` (artist page info), then every key is set or reset.

### 5.1 Keys

All 187 style keys, in `w93.B0()` + `n0()` order. "UI title; control" is the settings row that edits the key
(string resource: English text), found by tracing the row's search id, title resource and `ra3` holder field
in the settings screens (Java and smali; evidence per row in the round-2 fragments listed in 7). "UI range" is
the slider's `k27(min, max, step)`. The import path never clamps (`ra3.t`/`ra3.B`); "clamp at use" is where
the consumer bounds the value, so an out-of-range value in a hand-written style is stored as written.

| key | JSON type | allowed values / UI range | default | UI title; control | clamp at use | store | status; observed |
|---|---|---|---|---|---|---|---|
| `album.page.configuration` | string | JSON string (codec oq; other reference) | "" | settings.interface.album: "Album page"; page editor |  | w93.l0 | seen (17); obs:  |
| `albums.list.display` | int | DM-A (DM) | 6 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.R2 | seen (17); obs: 6, 3, 1 |
| `albums.list.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.S2 | seen (17); obs: 3, 2, 4 |
| `albums.list.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.T2 | seen (17); obs: 5 |
| `albums.list.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.U2 | seen (17); obs: 4, 3, 8, 9 |
| `albums.list.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.V2 | seen (17); obs: 4, 5, 9 |
| `always.show.filter` | bool |  | false | settings.always.show.filter.bar: "Always show filter bar in lists"; switch |  | w93.i0 | seen (17); obs: false |
| `artist.page.configuration` | string | JSON string (codec oq; other reference) | "" | settings.interface.artist: "Artist page"; page editor |  | w93.m0 | seen (17); obs:  |
| `artists.list.display` | int | DM-A + 7 (DM) | 5 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.g3 | seen (17); obs: 5, 1, 14, 3 |
| `artists.list.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.h3 | seen (17); obs: 3, 4, 2 |
| `artists.list.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.i3 | seen (17); obs: 5 |
| `artists.list.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.j3 | seen (17); obs: 4, 3, 8, 5 |
| `artists.list.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.k3 | seen (17); obs: 4 |
| `navigation.background.effect` | string | JSON string, background effect (other reference) | "" | section header surface.effect.navigation: "Navigation background"; effect picker (sid `navigation.background.effect`) |  | w93.D6 | seen (8); obs:  |
| `top.bar.background.effect` | string | JSON string, background effect (other reference) | "" | section header surface.effect.top.bar: "Top bar background"; effect picker (sid `advanced.top-bar.effect`) |  | w93.B6 | seen (8); obs:  |
| `top.bar.transparency` | int | UI 0..100 step 1 | 25 | surface.effect.top.bar.transparency: "Top bar transparency"; slider (Lg byte 8, sid `advanced.top-bar.transparency`) | yes: `w5b.P` opacity = `1 - fu2.k(t, 0, 100)/100` (callers au8:2217 via `cvf.c`, wt2:2163) | w93.C6 | seen (8); obs: 25, 0 |
| `navigation.active.color` | string | color-source k72 (other reference) | "" | settings.navigation.active.color: "Active color"; color |  | w93.E6 | seen (7); obs: "" |
| `navigation.inactive.color` | string | color-source k72 (other reference) | "" | settings.navigation.inactive.color: "Inactive color"; color |  | w93.F6 | seen (7); obs: "" |
| `navigation.indicator.color` | string | color-source k72 (other reference) | "" | settings.navigation.indicator.color: "Active indicator color"; color |  | w93.G6 | seen (8); obs: "" |
| `navigation.indicator.pill` | bool | true "Pill", false "Circle" | false | settings.navigation.indicator.shape: "Active indicator shape"; value labels from formatter `m93(11)`: true = appearance.shape.pill "Pill", false = icon.shape.round "Circle"; list (bool, options from `w23(22)`) |  | w93.H6 | seen (8); obs: false, true |
| `navigation.indicator.transparency` | int | UI 0..100 step 1 | 0 | settings.navigation.indicator.transparency: "Active indicator transparency"; value label `m93(13)` = "<n>%"; slider | yes: alpha = `fu2.j(1 - k/100f, 0, 1)` (cb3.java:587, `cj8.k`) | w93.I6 | seen (8); obs: 0, 20 |
| `bottom.navigation.compact` | bool |  | false | settings.navigation.compact: "Compact height"; switch |  | w93.J6 | seen (8); obs: false |
| `navigation.system.buttons.background` | bool |  | false | settings.navigation.system.buttons.background: "Navigation buttons background"; settings.navigation.system.buttons.background.summary: "Fill the area behind the Android navigation buttons with the theme color when the app bottom bar is hidden."; switch |  | w93.K6 | seen (6); obs: false, true |
| `bottom.navigation.transparency` | int | UI 0..100 step 1 | 5 | compact.background.transparency: "Background transparency" (inside "Navigation background"); value label `m93(14)` = "<n>%"; slider (Lg byte 8, sid `navigation.bar.transparency`) | yes: alpha = `fu2.j(1 - (f/100f), 0, 1)` (cb3.java:582, `cj8.f` "bottomTransparency") | w93.L6 | seen (17); obs: 0, 33, 8 |
| `floating.toolbar.full.width` | bool |  | false | full.width: "Full width"; switch |  | w93.M6 | seen (10); obs: false, true |
| `floating.toolbar.horizontal.padding` | int | UI 0..64 step 1 | 16 | horizontal.padding: "Horizontal padding"; value label `m93(15)` = number; slider | unconfirmed (see Unconfirmed) | w93.O6 | seen (10); obs: 16, 24, 8, 25 |
| `floating.toolbar.button.spacing` | int | UI 0..32 step 1 | 16 | settings.navigation.button.spacing: "Button spacing"; value label `m93(16)`; slider | yes: `fu2.k(spacing, 0, 32)` in `lk8.c(List, yn9, ba, I, ...)` (lk8.smali ~7523, p3) | w93.P6 | seen (7); obs: 16, 28 |
| `floating.toolbar.bottom.padding` | int | UI 0..64 step 1 | 16 | bottom.padding: "Bottom padding"; value label `m93(17)`; slider | yes: `fu2.k(zm5.a(), 0, 64)` (an4.java:156) | w93.Q6 | seen (8); obs: 16, 8, 0 |
| `floating.toolbar.protection` | bool |  | false | settings.interface.navigation.floating.protection: "Background protection"; switch |  | w93.N6 | seen (8); obs: false, true |
| `collapsed.artist.albums` | bool |  | false | -; none in settings; section collapse state toggled on the artist page |  | w93.W1 | seen (17); obs: false |
| `collapsed.artist.songs` | bool |  | false | -; none in settings; artist page section toggle |  | w93.X1 | seen (17); obs: false |
| `collapsed.genre.albums` | bool |  | false | -; none in settings; genre page section toggles |  | w93.Y1 | seen (17); obs: false |
| `collapsed.genre.artists` | bool |  | false | -; none in settings; genre page section toggles |  | w93.Z1 | seen (17); obs: false |
| `collapsed.genre.album.artists` | bool |  | false | -; none in settings; genre page section toggles |  | w93.a2 | seen (6); obs: false |
| `collapsed.genre.songs` | bool |  | false | -; none in settings; genre page section toggle |  | w93.b2 | seen (17); obs: false |
| `field.list.0.display` | int | DM-A (DM) | 1 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.P7 | seen (17); obs: 8, 1 |
| `field.list.0.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.Q7 | seen (17); obs: 2, 3 |
| `field.list.0.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.R7 | seen (17); obs: 4, 5, 3 |
| `field.list.0.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.S7 | seen (17); obs: 4 |
| `field.list.0.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.T7 | seen (17); obs: 4 |
| `field.list.1.display` | int | DM-A (DM) | 1 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.U7 | seen (17); obs: 1 |
| `field.list.1.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.V7 | seen (17); obs: 3 |
| `field.list.1.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.W7 | seen (17); obs: 5 |
| `field.list.1.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.X7 | seen (17); obs: 4 |
| `field.list.1.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.Y7 | seen (17); obs: 4 |
| `field.list.2.display` | int | DM-A (DM) | 1 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.Z7 | seen (17); obs: 8, 1 |
| `field.list.2.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.a8 | seen (17); obs: 2, 3 |
| `field.list.2.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.b8 | seen (17); obs: 4, 5, 3 |
| `field.list.2.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.c8 | seen (17); obs: 4 |
| `field.list.2.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.d8 | seen (17); obs: 4 |
| `field.list.3.display` | int | DM-A (DM) | 1 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.e8 | seen (17); obs: 1 |
| `field.list.3.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.f8 | seen (17); obs: 3, 2 |
| `field.list.3.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.g8 | seen (17); obs: 5, 3 |
| `field.list.3.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.h8 | seen (17); obs: 4 |
| `field.list.3.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.i8 | seen (17); obs: 4 |
| `field.list.4.display` | int | DM-A (DM) | 1 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.j8 | seen (17); obs: 1 |
| `field.list.4.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.k8 | seen (17); obs: 3, 2 |
| `field.list.4.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.l8 | seen (17); obs: 5, 3 |
| `field.list.4.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.m8 | seen (17); obs: 4 |
| `field.list.4.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.n8 | seen (17); obs: 4 |
| `field.list.5.display` | int | DM-A (DM) | 1 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.o8 | seen (17); obs: 8, 1 |
| `field.list.5.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.p8 | seen (17); obs: 2, 3 |
| `field.list.5.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.q8 | seen (17); obs: 4, 5, 3 |
| `field.list.5.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.r8 | seen (17); obs: 4, 5, 8 |
| `field.list.05.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.s8 | seen (17); obs: 4 |
| `field.list.6.display` | int | DM-A (DM) | 1 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.t8 | seen (17); obs: 8, 1 |
| `field.list.6.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.u8 | seen (17); obs: 2, 3 |
| `field.list6.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.v8 | seen (17); obs: 4, 5, 3 |
| `field.list.6.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.w8 | seen (17); obs: 4 |
| `field.list.6.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.x8 | seen (17); obs: 4 |
| `field.list.7.display` | int | DM-A (DM) | 1 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.y8 | seen (17); obs: 8, 1, 14 |
| `field.list.7.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.z8 | seen (17); obs: 3, 2 |
| `field.list.7.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.A8 | seen (17); obs: 4, 5, 7, 3 |
| `field.list.7.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.B8 | seen (17); obs: 4 |
| `field.list.7.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.C8 | seen (17); obs: 4 |
| `field.list.8.display` | int | DM-A (DM) | 1 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.D8 | seen (17); obs: 8, 1 |
| `field.list.8.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.E8 | seen (17); obs: 2, 3 |
| `field.list.8.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.F8 | seen (17); obs: 4, 5, 3 |
| `field.list.8.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.G8 | seen (17); obs: 4 |
| `field.list.8.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.H8 | seen (17); obs: 4 |
| `field.list.9.display` | int | DM-A (DM) | 1 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.I8 | seen (17); obs: 1 |
| `field.list.9.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.J8 | seen (17); obs: 3, 2 |
| `field.list.9.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.K8 | seen (17); obs: 5, 3 |
| `field.list.9.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.L8 | seen (17); obs: 4 |
| `field.list.9.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.M8 | seen (17); obs: 4 |
| `field.list.10.display` | int | DM-A (DM) | 1 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.N8 | seen (17); obs: 1 |
| `field.list.10.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.O8 | seen (17); obs: 3 |
| `field.list.10.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.P8 | seen (17); obs: 5 |
| `field.list.10.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.Q8 | seen (17); obs: 4 |
| `field.list.10.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.R8 | seen (17); obs: 4 |
| `field.list.11.display` | int | DM-A (DM) | 1 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.S8 | seen (17); obs: 1 |
| `field.list.11.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.T8 | seen (17); obs: 3 |
| `field.list.11.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.U8 | seen (17); obs: 5 |
| `field.list.11.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.V8 | seen (17); obs: 4 |
| `field.list.11.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.W8 | seen (17); obs: 4 |
| `field.list.12.display` | int | DM-A (DM) | 1 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.X8 | seen (17); obs: 1 |
| `field.list.12.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.Y8 | seen (17); obs: 3 |
| `field.list.12.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.Z8 | seen (17); obs: 5 |
| `field.list.12.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.a9 | seen (17); obs: 4 |
| `field.list.12.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.b9 | seen (17); obs: 4 |
| `field.list.13.display` | int | DM-A (DM) | 1 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.c9 | seen (10); obs: 1 |
| `field.list.13.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.d9 | seen (10); obs: 3 |
| `field.list.13.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.e9 | seen (10); obs: 5 |
| `field.list.13.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.f9 | seen (10); obs: 4 |
| `field.list.13.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.g9 | seen (10); obs: 4 |
| `field.list.14.display` | int | DM-A (DM) | 1 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.h9 | seen (10); obs: 1 |
| `field.list.14.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.i9 | seen (10); obs: 3 |
| `field.list.14.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.j9 | seen (10); obs: 5 |
| `field.list.14.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.k9 | seen (10); obs: 4 |
| `field.list.14.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.l9 | seen (10); obs: 4 |
| `genre.page.configuration` | string | JSON string (codec oq; other reference) | "" | settings.interface.genre: "Genre page"; page editor |  | w93.n0 | seen (17); obs:  |
| `genres.list.display` | int | DM-A (DM) | 5 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.L4 | seen (17); obs: 9, 1, 6 |
| `genres.list.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.M4 | seen (17); obs: 2, 3, 1 |
| `genres.list.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.N4 | seen (17); obs: 4, 5, 3 |
| `genres.list.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.O4 | seen (17); obs: 4, 6 |
| `genres.list.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.P4 | seen (17); obs: 4, 5 |
| `header.album.thumbnail.style` | int | THUMB 0-2 | 0 | -; none: no class but w93 references w93.b3 (the album page builder passes no thumbnail-style pref) | no reader | w93.b3 | seen (17); obs: 0, 1 |
| `header.artist.thumbnail.style` | int | THUMB 0-2 | 0 | page editor title settings.interface.artist: "Artist page"; thumbnail-style pref of the Artist page editor (reset entry "resetThumbnail"); edit UI not traced |  | w93.d3 | seen (17); obs: 0 |
| `header.genre.thumbnail.style` | int | THUMB 0-2 | 1 | settings.interface.genre: "Genre page"; same, Genre page editor |  | w93.e3 | seen (17); obs: 1, 2 |
| `header.playlist.thumbnail.style` | int | THUMB 0-2 | 1 | settings.interface.playlist: "Playlist page"; same, Playlist page editor |  | w93.f3 | seen (17); obs: 1, 0 |
| `hide.back.button.in.lists` | bool |  | false | settings.hide.back.in.list: "Hide back button in lists"; switch |  | w93.P | seen (17); obs: false, true |
| `hide.favorite.button` | bool |  | false | -; none: no class but w93 references w93.v2 | no reader | w93.v2 | seen (17); obs: false |
| `internet.radio.display` | int | DM-A (DM) | 1 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.B4 | seen (17); obs: 1, 9, 3 |
| `internet.radio.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.C4 | seen (17); obs: 3, 2 |
| `internet.radio.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.D4 | seen (17); obs: 5 |
| `internet.radio.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.E4 | seen (17); obs: 4, 3 |
| `internet.radio.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.F4 | seen (17); obs: 4 |
| `inverted.sort.arrows` | bool |  | true | settings.inverted.sort.arrows: "Inverted sort arrows"; switch |  | w93.c2 | seen (17); obs: true, false |
| `list.button.bar.configuration` | string | JSON string (other reference) | "" | settings.list.button.bar: "Top button row"; row opening an editor (sid media.chrome.button-bar) |  | w93.A3 | seen (17); obs:  |
| `list.grid.center` | bool |  | true | center.text.grid.square: "Center text in square grids"; switch |  | w93.B3 | seen (17); obs: true, false |
| `list.text.only.single.line` | bool |  | false | single.line.text.only: "Make the text-only style single-line"; switch |  | w93.C3 | seen (17); obs: false, true |
| `list.track.swipe.left.action` | int | SWIPE 0-6 | 2 | settings.track.left.swipe.action: "Track swipe left action" (label swaps with the right one when flag ck.B is true); picker row (sid media.gesture.swipe.left) |  | w93.x3 | seen (17); obs: 2, 1 |
| `list.track.swipe.right.action` | int | SWIPE 0-6 | 1 | settings.track.right.swipe.action: "Track swipe right action" (swaps with left when ck.B); picker row (sid media.gesture.swipe.right) |  | w93.y3 | seen (17); obs: 1, 2 |
| `navigation.inverted.position` | bool |  | false | settings.inverted.navigation: "Display left menu navigation on the right"; switch |  | w93.W3 | seen (17); obs: false, true |
| `nav.type.landscape` | int | NAV 1-19 | 2 | settings.library.tabs.landscape.style: "Landscape navigation style"; list (`w93.Z3` = `vbb(11)`) |  | w93.X3 | seen (17); obs: 2, 3, 4, 12 |
| `nav.type.portrait` | int | NAV 1-19 | 7 | settings.library.tabs.portrait.style: "Portrait navigation style"; list (`w93.Z3` = `vbb(11)`) |  | w93.Y3 | seen (17); obs: 7, 8, 15, 1 |
| `player.additional.info` | int | 0..8 (cycle action wraps 8 -> 0); see 5.2; UI 0..8 step 1 (cycle) | 0 | none found; no settings row found; changed from the now playing screen by the action CYCLE_ADDITIONAL_INFO (l5a ordinal 28), which steps 0,1,...,8,0 | wraps 8 -> 0 in the cycle (ijb.java:82-85) | w93.b4 | seen (17); obs: 0, 5, 4 |
| `player.show.remaining` | bool |  | false | none found; no settings row found; flipped in place (`!value`) by a tap handler |  | w93.c4 | seen (17); obs: false |
| `player.show.track.number` | bool |  | false | settings.player.show.track.number: "Show track number"; settings.player.show.track.number.description: "Show track numbers in now playing screens"; switch (sid advanced.show-track-number) |  | w93.e4 | seen (17); obs: false |
| `playlist.content.display` | int | DM-A (DM) | 1 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.J2 | seen (17); obs: 1 |
| `playlist.content.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.K2 | seen (17); obs: 3 |
| `playlist.content.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.L2 | seen (17); obs: 5 |
| `playlist.content.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.M2 | seen (17); obs: 4 |
| `playlist.content.display.columns.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.N2 | seen (17); obs: 4 |
| `playlist.list.display` | int | DM-A (DM) | 6 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.B2 | seen (17); obs: 8, 6, 1, 17 |
| `playlist.list.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.C2 | seen (17); obs: 3, 2, 1 |
| `playlist.list.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.D2 | seen (17); obs: 5, 2 |
| `playlist.list.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.E2 | seen (17); obs: 4, 2, 3, 10 |
| `playlist.list.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; slider in Display mode sheet (grid modes only; edits current orientation) | none found | w93.F2 | seen (17); obs: 4, 10 |
| `playlist.page.configuration` | string | JSON string (codec oq; other reference) | "" | settings.interface.playlist: "Playlist page"; page editor |  | w93.o0 | seen (17); obs:  |
| `show.item.count` | bool |  | false | settings.show.item.count: "Show media item counts"; switch (sid media.chrome.item-count) |  | w93.L5 | seen (17); obs: false, true |
| `show.current.row.background` | bool |  | true | settings.show.current.row.background: "Show current track background"; switch |  | w93.M5 | seen (6); obs: true |
| `show.favorite.overlay` | bool |  | true | settings.show.favorite.overlay: "Show favorite status overlay"; switch |  | w93.N5 | seen (17); obs: true, false |
| `show.offline.overlay` | bool |  | false | settings.show.offline.overlay: "Show offline status overlay"; switch |  | w93.O5 | seen (17); obs: false |
| `show.smart.filters.chips` | bool |  | true | settings.show.smart.filters.chips: "Show smart filters as filter chips"; switch |  | w93.P5 | seen (17); obs: true, false |
| `song.additional.info` | int | INFO 1-11 | 1 | settings.song.additional.info: "Additional track information in lists"; picker (option holder w93.y4) sid media.item.additional-info.primary |  | w93.x4 | seen (17); obs: 1, 3 |
| `song.additional.info2` | int | INFO 1-11 | 3 | settings.song.additional.info2: "Second additional track information in lists"; picker (options w93.A4 = ou2(12); sid media.item.additional-info.secondary) |  | w93.z4 | seen (17); obs: 3, 2, 1, 5 |
| `songs.list.display` | int | 1, 10, 11 (DM) | 1 | display.mode: "Display mode"; Display mode sheet: mode radio list |  | w93.T4 | seen (17); obs: 1 |
| `songs.list.display.columns` | int | UI 1..11 step 1 | 3 | overview.mode.grid.title: "Columns"; none reachable (songs offer only list modes, so the sliders never show) | none found | w93.U4 | seen (17); obs: 3 |
| `songs.list.display.columns.landscape` | int | UI 1..11 step 1 | 5 | overview.mode.grid.title: "Columns"; none reachable (songs offer only list modes, so the sliders never show) | none found | w93.V4 | seen (17); obs: 5 |
| `songs.list.display.spacing` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; none reachable (songs offer only list modes, so the sliders never show) | none found | w93.W4 | seen (17); obs: 4 |
| `songs.list.display.spacing.landscape` | int | UI 0..16 step 1 | 4 | spacing.title: "Spacing"; none reachable (songs offer only list modes, so the sliders never show) | none found | w93.X4 | seen (17); obs: 4 |
| `lyrics.center.text` | bool |  | false | lyrics.center.text: "Center text"; switch (Lyrics settings > lyrics-general) |  | w93.e6 | seen (17); obs: false, true |
| `lyrics.drop.shadows` | bool |  | false | -; none | no reader | w93.f6 | seen (9); obs: false |
| `lyrics.font.size.new` | int |  | 38 | -; none (no settings row) | no reader | w93.Q5 | seen (9); obs: 38 |
| `lyrics.font.weight` | int |  | 500 | -; none | no reader | w93.R5 | seen (9); obs: 500 |
| `lyrics.hide.background.voice` | bool |  | false | lyrics.hide.background.voices: "Hide background voices"; switch (lyrics-general) |  | w93.b6 | seen (17); obs: false |
| `lyrics.hide.voice.color.indicator` | bool |  | true | lyrics.voice.indicator: "Show voice color indicator"; switch (lyrics-general) |  | w93.c6 | seen (17); obs: true, false |
| `lyrics.hide.translations` | bool |  | false | lyrics.hide.translations: "Hide translations"; switch (lyrics-general) |  | w93.d6 | seen (17); obs: false |
| `lyrics.inactive.alpha` | int |  | 45 | -; none | no reader | w93.S5 | seen (9); obs: 45 |
| `lyrics.inactive.scale` | int |  | 85 | -; none | no reader | w93.T5 | seen (9); obs: 85 |
| `lyrics.karaoke.enabled` | bool |  | true | lyrics.karaoke.mode: "Karaoke mode (If lyrics support it)"; switch (lyrics-general) |  | w93.a6 | seen (17); obs: true |
| `lyrics.letter.spacing` | number (float) |  | 0.0 | -; none | no reader | w93.V5 | seen (9); obs: 0 |
| `lyrics.line.height` | int |  | 43 | -; none | no reader | w93.U5 | seen (9); obs: 43 |
| `lyrics.lyrics.spacing` | int | UI 2..48 step 1 | 18 | lyrics.line.spacing: "Lyrics spacing"; slider (Lyrics settings > lyrics-spacing) | none found: yn6.java:1372 wraps it as `new v1((byte)10, n)`, ki8.java:550 reads it as float; mt2.java:5347 / du2.java:303 pass it on | w93.W5 | seen (17); obs: 18, 10, 28, 33 |
| `lyrics.show.close.button` | bool |  | true | lyrics.show.close.button: "Show close button"; switch (Page settings) |  | w93.Y5 | seen (17); obs: true, false |
| `lyrics.show.control` | bool |  | true | lyrics.show.mini.player: "Show mini player"; switch (Lyrics settings > Page settings) |  | w93.i2 | seen (17); obs: false, true |
| `lyrics.show.progress` | bool |  | true | lyrics.show.progress.bar: "Show progress bar"; switch (Page settings) |  | w93.j2 | seen (17); obs: false, true |
| `lyrics.show.settings.button` | bool |  | true | lyrics.show.settings.button: "Show settings button"; switch (Page settings) |  | w93.Z5 | seen (7); obs: true |
| `lyrics.show.song.details` | bool |  | true | lyrics.show.song.details: "Show track name and artist"; switch (Page settings) |  | w93.g6 | seen (17); obs: false, true |
| `lyrics.show.song.thumbnail.portrait` | bool |  | true | lyrics.thumbnail: "Track thumbnail"; picker (Page settings), 3 choices |  | w93.i6 | seen (17); obs: false, true |
| `lyrics.show.sync.buttons.bar` | bool |  | true | lyrics.show.sync.buttons.bar: "Show sync buttons bar"; switch (Page settings) |  | w93.h6 | seen (17); obs: true |
| `lyrics.show.time.int` | int | 0 off, 1 time position, 2 time at end of line; UI 0..2 step - | 0 | lyrics.show.time: "Show lyrics time position"; child lyrics.show.time.end: "Time at end of line"; two switches (lyrics-general): "Show lyrics time position" on when value > 0; child switch "Time at end of line" shown only when value is 1 or 2, on when value == 2 | none found (mt2.java:5349, du2.java:304 pass it through) | w93.X5 | seen (17); obs: 0, 1 |
| `lyrics.translations.cue` | bool |  | true | lyrics.translations.cue: "Word sync translations"; switch (lyrics-general) |  | w93.m6 | seen (17); obs: true, false |
| `lyrics.colors` | string | legacy string; nothing reads it | "" | -; none | no reader: nothing reads it except reset h85.smali:2566-2574 ("lyricsColors") and the w93 pref lists | w93.k6 | code-only; obs:  |
| `lyrics.appearance` | string | JSON string (codec ak6; other reference) | "" | lyrics.appearance.title: "Appearance"; row opening the appearance editor (internals: other fragment) |  | w93.j6 | seen (17); obs:  |
| `lyrics.translations.colors` | bool |  | true | lyrics.translations.color: "Color translations"; switch (lyrics-general) |  | w93.l6 | seen (17); obs: true, false |

### 5.2 Integer enums

DM (display mode, labels `w93.a0`). Allowed list per key (from the option lists next to each
`ra3` in `w93`): DM-A = `1, 10, 11, 6, 5, 3, 14, 15, 2, 4, 8, 12, 9, 13, 17, 18, 16, 19` for
playlist.list, playlist.content, albums, internet.radio, genres and every field.list; artists =
DM-A plus `7`; songs = `1, 10, 11`.

| value | label | value | label |
|---|---|---|---|
| 1 | List | 11 | Text only list |
| 2 | Image grid | 12 | Landscape grid (Round) |
| 3 | Card grid | 13 | Landscape background grid (Round) |
| 4 | Round image grid | 14 | Round card grid |
| 5 | Round grid | 15 | Overlay grid |
| 6 | Grid | 16 | Landscape overlay |
| 7 | Fanart grid (artists only) | 17 | Landscape background overlay |
| 8 | Landscape grid | 18 | Landscape background overlay (Round) |
| 9 | Landscape background grid | 19 | Vertical overlay |
| 10 | Single line list | | |

NAV (`nav.type.portrait` default 7, `nav.type.landscape` default 2; holder `vbb(11)`, option order
1-14, 16, 18, 15, 17, 19; other value label "Disabled"):

| value | label | value | label |
|---|---|---|---|
| 1 | Left navigation rail | 11 | Bottom tabs |
| 2 | Left navigation rail (No labels) | 12 | Bottom tabs (No icons) |
| 3 | Left navigation rail (Only selected label) | 13 | Bottom docked toolbar |
| 4 | Left navigation drawer | 14 | Bottom floating toolbar |
| 5 | Left navigation drawer (No icons) | 15 | Bottom floating toolbar + FAB |
| 6 | Bottom navigation bar | 16 | Bottom floating toolbar (With labels) |
| 7 | Bottom navigation bar (No labels) | 17 | Bottom floating toolbar + FAB (With labels) |
| 8 | Bottom navigation bar (Only selected label) | 18 | Bottom floating toolbar (No icons) |
| 9 | Bottom compact tabs | 19 | Bottom floating toolbar + FAB (No icons) |
| 10 | Bottom compact tabs (No labels) | | |

SWIPE (`list.track.swipe.left.action` default 2, `.right.action` default 1; holder `ht9(11)`, option
order 0, 1, 2, 3, 6, 4, 5; labels "Track swipe left/right action"):

| value | label |
|---|---|
| 0 | Disabled |
| 1 | Queue |
| 2 | Play next |
| 3 | Add to playlist |
| 4 | Toggle favorite |
| 5 | Rate |
| 6 | Add to permanent cache |

INFO (`song.additional.info` default 1, `song.additional.info2` default 3; holder `ou2(12)`, option
order 1, 2, 3, 4, 6, 7, 5, 8, 9, 10, 11):

| value | label | value | label |
|---|---|---|---|
| 1 | Duration | 7 | Play count |
| 2 | Favorite | 8 | Codec |
| 3 | User rating | 9 | Bitrate/quality |
| 4 | Rating | 10 | Codec and bitrate/quality |
| 5 | None | 11 | BPM |
| 6 | Offline cached | | |

`player.additional.info` (default 0): no settings row and no option holder. It is changed only by
the now playing action CYCLE_ADDITIONAL_INFO (`l5a` ordinal 28), which steps 0, 1, ..., 8 and wraps
to 0 (`uqb.java:1397-1402` writes `w93.b4` via `ijb(17)`; `ijb.java:82-85`). Valid values are
therefore 0..8. In this build the value reaches the now playing text model only as `g7a.a`
(`additionalInfoType`), which nothing reads except `equals`/`hashCode`/`toString` (`Lg7a;->a:I` occurs
only in `g7a.smali`), so no per-value label or rendering exists to document; the separate
OPEN_ADDITIONAL_INFO_CONTEXT action branches on 1-2 / 3-4 / 5 / 6 / other (`uqb.java:1410-1435`).

THUMB (`header.album/artist.thumbnail.style` default 0, `header.genre/playlist.thumbnail.style`
default 1): the label formatter attached to all four prefs in the `w93` constructor (`l93` cases
15-18 -> `w93.c3` = `r14(11)`) gives 0 "Default", 1 "Small" (`small`), 2 "Hidden"
(`design.thumbnail.hidden`). The artist, genre and playlist values feed their page builders
(`jb2.java:973`, `vk3.java:447`, `vg8.java:2636`); `header.album.thumbnail.style` and
`hide.favorite.button` have no reader at all in this build (only `w93.smali` references `w93.b3` /
`w93.v2`), so they are stored and exported but have no effect. No dedicated settings row edits
these four; only the page editors' "reset thumbnail" entry touches them (`mg4.java`, `j24.java`).

### 5.3 `field.list.<n>.*` (75 keys)

For each index n = 0..14 there are five int keys (UI: the same "Display mode" sheet as the other lists, Columns 1..11 and Spacing 0..16, step 1, sliders shown only for grid modes, `zt3`): `field.list.<n>.display` (DM, default 1, allowed
DM-A), `.display.columns` (default 3), `.display.columns.landscape` (default 5), `.display.spacing`
(default 4), `.display.spacing.landscape` (default 4). Registry fields `v34.u3` (n=0) onward, store
fields `w93.P7` ... `w93.l9`. All 75 are seen.

Index meaning (from `juc(n)` per destination in `vl8`, `oi0`, and the `vq7` enum; picked in `bl8`):

| n | list | n | list |
|---|---|---|---|
| 0 | Album moods (`moods`) | 8 | Countries |
| 1 | Labels | 9 | Song tags |
| 2 | Album styles (`styles`) | 10 | Album grouping |
| 3 | Album tags | 11 | Album occasion |
| 4 | Artist tags | 12 | Album media type |
| 5 | Years | 13 | Track moods (`songmoods`) |
| 6 | Languages | 14 | Track styles (`songstyles`) |
| 7 | Album type (`albumtype`) | | |

Misspelled keys, confirmed verbatim in `v34` and in the `w93.B0()` list: `field.list.05.display.spacing.landscape`
(stands for n=5 spacing.landscape, `w93.s8`), `field.list6.display.columns.landscape` (n=6
columns.landscape, `w93.v8`), and `playlist.content.display.columns.spacing` (stands for
playlist.content spacing.landscape, `w93.N2`). Write them exactly as spelled; the "correct"
spellings are not in the allow-list and are dropped. All three are seen in built-ins (value 4).

### 5.4 Lyrics keys (`n0()`, 25)

Included in the table above (keys `lyrics.*`). In a now playing style the 17 non-legacy ones plus
`lyrics.appearance` appear under `i` (1.6). Eight keys (`lyrics.font.size.new`, `lyrics.font.weight`,
`lyrics.line.height`, `lyrics.letter.spacing`, `lyrics.inactive.alpha`, `lyrics.inactive.scale`,
`lyrics.drop.shadows`, `lyrics.colors`) have no settings row and no reader: only the `w93`
constructor, the `w93` lists and the lyrics page reset (`h85.smali` ~2089-2587) touch them; their
look is now carried by `lyrics.appearance`. `lyrics.colors` is the only code-only key in bucket d
(legacy string, superseded by `lyrics.appearance`). Newer lyrics keys in `di8`
(`lyrics.line-spacing` etc.) are not in any style list.

---

## 6. Checks against the built-ins

Defaults vs `as_internal-modern.json` (value and JSON type match the registry default):
`i.main.tabs` "home;library;search;settings"; `i.home.icon` "app"; `i.home.icon.size` 96 (int);
`i.app.icon` "default"; `i.tint.home.icon` true; `i.home.shortcuts` "songmix;albummix;decademix";
`i.home.shortcuts2` "filter;mediaqueue;cast"; `a.dark.mode` "auto"; `a.theme.color.palette`
"TonalSpot"; `a.theme.color.spec` "SPEC_2021"; `a.theme.corner.size.custom` 8; `a.typography`
"Symfonium"; `a.theme.color.contrast` "normal"; `a.theme.color.seed` "-1956056" (= 0xFFE22728);
`d.albums.list.display` 6; `d.artists.list.display` 5; `d.songs.list.display` 1;
`d.nav.type.portrait` 7; `d.nav.type.landscape` 2; `d.list.track.swipe.left.action` 2;
`.right.action` 1; `d.song.additional.info` 1; `.info2` 3; `d.inverted.sort.arrows` true;
`d.lyrics.font.size.new` 38; `d.albums.list.display.columns` 3; `d.header.genre.thumbnail.style` 1.
Differences: `d.lyrics.letter.spacing` is int 0 in the built-in vs float default 0.0 (accepted,
`ra3.y` converts any number); `d.field.list6.display.columns.landscape` is 4 in modern vs default 5
(a style choice, not a mismatch).

Allow-list sizes vs built-ins:

| bucket | code allow-list | built-ins | explanation |
|---|---|---|---|
| i | 29 keys + 33 `overview.row.*` = 62 | 56 (modern etc.: 23 + 33), 60 (androidTV: 27 + 33) | modern lacks `active.icon.pack.id`, `home.icon.color`, `home.icon.appearance`, `home.show.customize.button`, `main.tabs.landscape`, `main.tabs.same.in.landscape` (absent = default); androidTV lacks the two `main.tabs.*landscape` keys. Playlist rows add keys beyond 33 in community styles. |
| a | 14 | 13 (all but androidTV), 14 (androidTV) | `theme.color.eink.inverted` missing in 9 built-ins |
| d | 187 | 160 (adventurous, classic, large-tablet, medium-tablet, old, single, universal), 172 (modern, floating, androidTV) | older built-ins lack the newer navigation/top-bar/floating-toolbar keys; 8 code keys are in no built-in: `navigation.active.color`, `navigation.inactive.color`, `navigation.system.buttons.background`, `floating.toolbar.button.spacing`, `collapsed.genre.album.artists`, `show.current.row.background`, `lyrics.show.settings.button`, `lyrics.colors` (all but `lyrics.colors` appear in community exports). Built-ins except androidTV also carry 2 legacy keys not in the allow-list, `list.button.row.style` and `list.hidden.button` (dropped on import; presumably consumed by a migration). |

Code-only count: bucket i 0 of 29 named keys, bucket a 0 of 14, bucket d 1 of 187
(`lyrics.colors`); backup-only keys (`explicit.badge.position`, `ignore.cut.hole`, the six `a`
backup keys) are not accepted from a style at all. 

`overview.row` path coverage:

`tools/ovrow_cover.py` (verified to flag a removed pattern): 1168 raw observed keys contain
`overview.row.`, which collapse to 975 distinct paths below `overview.row.<rowid>` (after merging
the `/i` and `/style/i` prefixes and `__json__`). 766 of those are under `shortcuts/entries/<id>/...`
for 16 entry ids, so normalizing entry ids and header icon names leaves 232 distinct shapes.
Classification: top-level 64, headerIcons 20, t9 internals 97 (other fragment), apf 8, xif 12, to0
8, bl6 766. Unexplained: none. Top-level fields never observed: headerSubtitleCustomArgb,
headerLineCustomArgb, headerLines, shortcutAppearance.

Code-only nested fields: `gf6.labelPosition`, `apf.lineHeightPercent`/`letterSpacingPercent` (in
rows), `v1a.customContainerArgb`/`customCorners`/`containerColor`/`borderThicknessPercent`,
`to0.color.customArgb`, `nm6.backgroundCustomArgb`, `hm6.typography`/`customArgb`/`useDefaultFont`/
`opacityPercent`, `rl6.separatorCustomArgb`, `bm6.labelPosition`, `fl6.customName`;
`library.page.configuration.labelPosition`.

---

## 7. Unconfirmed / could not determine

Closed since the first pass (evidence in the sections above): saved-style id collisions (1.4),
slider ranges and titles for every numeric and boolean key (2.1, 3, 5.1), `player.additional.info`
(5.2), `lyrics.show.time.int` values, header thumbnail labels, shortcut row and `app.icon` labels,
the `overview.row` overline binding, ranges, `v1a.palette` and `to0` legacy rewrite.

Still open:

- Clamps at use not found (the UI range is the only bound; an imported value outside it is stored
  as written): `home.icon.size` (followed to `j9a` state), `theme.corner.size.custom` (followed to
  `yi1`), `floating.toolbar.horizontal.padding` (followed to `ea` case 8), list columns/spacing (the
  grid layout below `a26`, `le8.b`, not read), `lyrics.lyrics.spacing`. Clamped at use:
  the three transparencies (`fu2.k(.., 0, 100)` in `w5b.P`, `cb3`), `floating.toolbar.button.spacing`
  (0..32, `lk8.c`), `floating.toolbar.bottom.padding` (0..64, `an4:156`).
- Row-to-pref bindings inferred from the search id / state snapshot names rather than a traced
  setter: `home.show.customize.button` (`nm3`), `active.icon.pack.id` (`dqf`/`wie`), the bucket `a`
  pickers (`wie` sids + `oqf` snapshot names). The `a` value sets themselves come from code (3).
- `player.show.remaining`: no settings row; toggled in place by a tap handler (`pm0.java:970-983`,
  `k38`); which gesture was not traced.
- `list.button.bar.configuration` row (`pi.java:323-339`) navigation target not traced; its
  internals belong to the list-button-bar reference. What the legacy `list.button.row.style` /
  `list.hidden.button` keys migrate into is also owned there.
- The swipe-action rows swap their left/right titles when `ck.B` is true; the meaning of that flag
  (perhaps right-to-left layout) was not traced.
- `collapsed.*` keys are in-page section toggles on the artist and genre pages (`cmg`, `vq`,
  `cj0`, `gx5`); the section labels shown there were not resolved.
- The lyrics screen's settings button (`lyrics.show.settings.button`) presumably opens the same
  "Lyrics settings" workspace; target not traced.
- `top.bar.background.effect` / `navigation.background.effect`: the effect row has no title of its
  own; the given title is the section header.
- `home.icon` value `googledrive` is in only one of `m81`'s two option lists (flag `B`); which
  builds show it was not determined.
- `a.theme.color.seed` default `"FFE22728"` does not parse as base-10 (`km2.a0` gives 0); the
  effective color after a reset was not traced.
- `theme.color.palette` with an unknown name: `a4b.a` throws; whether the caller catches it was
  not traced.
- overview.row / library.page.configuration:
  - Meaning of `s:icon` sub-style 1: no reader of that row's sub-style found.
  - headerTextSize has no UI control and no clamp; only the typography slider (6..110) bounds what
    the UI can produce in `headerTitleTypography.fontSizeSp`.
  - No parse-time clamp exists for the slider-bound ints (vertical padding, sizeDp, overlay values);
    values outside the UI ranges are accepted by the readers and only clamped where noted.
  - `nm6.treatment` and `nm6.shape` value labels: shared with the t9 action appearance enums.
