# Detail pages: album, artist, genre, playlist, list button bar

Symfonium 16.0.0B8, full application style, bucket `d`. Keys covered:
`album.page.configuration`, `artist.page.configuration`, `genre.page.configuration`,
`playlist.page.configuration`, `list.button.bar.configuration`. Each value is a JSON string
(`__json__` in the decoded styles). `search.page.configuration` is not covered here.

Column legend for every field table: `field | JSON type | allowed values/range | default | meaning |
parser class | seen/code-only`. "default" is the value the parser uses when the key is missing
(the static `b(...)` / missing-branch default), unless a cell says otherwise. "seen" means the key
occurs in observed_all.json at that path; "code-only" means it is only in the parser/writer.

Owned by another agent and only named here: color source `{source, customArgb}` (k72, parser w9.z),
action/button appearance (t9, parser x9; `treatment`, `palette`, `shape`, `customCorners`, paddings,
`labelAppearance`), typography (jpf), surface effect (n8f/p8f/a8f), overlay/protection layer (to0),
chip appearance v1a, artwork outline lo0. Where they occur, the call-site default is given.

## 1. Load pipeline (all four pages)

Prefs: `v34` lines 683-698 register `new bhf(io0.E(key), ...)` for F2 (`list.button.bar.configuration`)
and Q2..T2 (album, artist, genre, playlist). `w93` wires Q2..T2 to `ra3(..., new oq(0..3))` and F2 to
`u24(8)`.

Loader `oq` (smali only), per page:

1. Empty pref string: default factory (album `ub(14)` -> `bu2.f()`, artist `ub(24)` -> `u5d.j()`,
   genre `b34(26)` -> `new xx5()`, playlist `b7b(15)` -> `new vvb()`), then step 5.
2. Parse with the page parser (album lq, artist yk0, genre vx5, playlist tvb).
3. If `oq.f` (an xkb migration) is set and the raw JSON lacks `headerConfiguration`, apply it.
   Playlist: `xkb(14)` sets `headerConfiguration = k1b(-1, -1, null)` (so the default playlist-specific
   header is only used when the whole page config is missing).
4. Raw-map hook `hu5`: album `wp(1)` -> `ha6.w(nq, map)`: if the raw JSON has no `showSimilarAlbums`
   key and `slotOrder` lacks `"similar"`, append `"similar"` to `slotOrder`. Others `ea3(4)` = identity.
5. `oq.i()`:
   - landscape header: `am3.q(lo3.headerConfiguration, rawLandscapeHeaderMap)`;
   - page normalizer (album `s0(16)`, artist `hj0(11)`, genre `tk5(8)`, playlist `md2(26)` identity);
   - portrait header: `am3.p`, `am3.o`, `am3.q` with the raw header map, then `am3.m(header, r().e())`;
   - `appearanceConfiguration` through `ux5.G` (null becomes a default gn3);
   - `mo3.a`: `landscapeHeaderWidthPercent` clamped to 25..75; `landscapeHeaderPosition` kept only if 1,
     else 0; `landscapeHeader` materialized from the portrait header via the model's `r()` when null,
     then `lo3.k()` (playAction 0..4 else 1; `am3.m(header, k86)`; `k86.b()`).

Writers: album mq, artist zk0, genre wx5, playlist uvb, header j1b, landscape ko3. Writers omit null
values (genre `headerPlayAction` is null by default and absent in every built-in style).

Artist migration (`xkh.R/S/T`, xkh.java ~717-790): legacy pref `artist.page.play.action` (int) is
folded into `headerPlayAction` (0..4 kept, else 1) and copied to `landscapeHeader.playAction` when that
is null.

Hand verification (catalog vs built-in): for album (48 keys), artist (49 keys incl. 1 null-omitted),
genre (25 of 26, `headerPlayAction` omitted), playlist (9) and the header (65 written keys) the key
order in `as_internal-modern.json` and `as_internal-adventurous.json` equals the parser/writer field
order, and JSON types match (ints, bools, float `titleSize`, strings, arrays, objects).

## 2. Shared header: `headerConfiguration` (k1b "PageHeaderConfiguration")

Parser h1b (smali only), writer j1b. Present on all four pages, and again inside `landscapeHeader`.
Defaults come from the constructor `k1b(int mask, int mask2, List slotOrder)`; the call site decides
three values:

| page | constructor | slotOrder default | secondaryInfoPosition | secondaryInfoCustomString |
|---|---|---|---|---|
| album | `k1b(-0x10000001, -1, wu8.t())` | `k1b.N0` | 2 | "" |
| artist | `k1b(-0x10000001, -1, wu8.s())` | `k1b.O0` | 2 | "" |
| genre | `k1b(-1, -1, null)` | `k1b.P0` | 2 | "" |
| playlist | `k1b(-2097153, -1025, null)` (factory); `k1b(-1,-1,null)` when the key is missing in an existing config (xkb(14)) | `k1b.P0` | 4 | "%description%" |
| landscapeHeader (missing) | `k1b(-1, -1, null)` | `k1b.P0` | 2 | "" |

Rule: slotOrder = P0 if `(mask & 0x10000000)` else the list argument; secondaryInfoPosition = 2 if
`(mask & 0x200000)` else 4 (parser missing default is 2); secondaryInfoCustomString = "%description%"
if mask2 == -1025 else "".

Header slot ids: `title`, `secondarytitle`, `rating`, `subtitle`, `secondaryinfo`, `artists`,
`buttons`, `secondarybuttons`.
- N0 (album) = title, secondarytitle, rating, subtitle, secondaryinfo, artists, buttons, secondarybuttons
- O0 (artist) = title, rating, subtitle, secondaryinfo, buttons, secondarybuttons
- P0 (genre, playlist) = title, subtitle, secondaryinfo, buttons, secondarybuttons

All 66 fields are seen in at least one built-in style (nullable ones such as `imageCornerPercent`,
`textColors`, `imageCustomCorners` are omitted by the writer when null).

| field | JSON type | allowed values/range | default | meaning | parser class | seen/code-only |
|---|---|---|---|---|---|---|
| size | int | HeaderSize -1, 0, 1, 2, 3 (sec. 9); others -> 128 dp | 3 | header height preset (`k1b.c()`); the UI writes only -1 | h1b | seen |
| sizeManual | int | dp; "Header size" slider 0..1024 step 1 (c1b, `k27(0,1024,1)`); no parse-time clamp | 256 | height when size = -1 | h1b | seen |
| background | int | enum HeaderBackground (sec. 9) | 3 | header background source | h1b | seen |
| backgroundProtection | int | 0..6 (legacy, no UI picker; sec. 9 BackgroundProtection) | 6 | legacy protection mode; converted to overlayConfiguration by am3.m when that is null | h1b | seen |
| backgroundProtectionTransparency | int | percent 0..100 | 32 | legacy protection transparency (opacity = 100 - value) | h1b | seen |
| backgroundBlurLevel | int | "Blur level" slider 0..256 step 1 (oa1.a, `oa1.a = k27(0,256,1)`, value clamped into it for display); no parse-time clamp | 96 | blur amount for background = 1 | h1b | seen |
| imageSize | int | HeaderSize coding (`k1b.b()`) | -1 | artwork size preset; the UI writes only -1 | h1b | seen |
| imageSizeManual | int | dp; "Image size" slider 0..1024 step 1 (c1b) | 0 | artwork size when imageSize = -1 | h1b | seen |
| imagePosition | int | 0 Start, 1 Center | 0 | artwork alignment | h1b | seen |
| imageHorizontalMargin | int | dp | 16 | | h1b | seen |
| imageTopMargin | int | dp | 8 | | h1b | seen |
| imageBottomMargin | int | dp | 8 | | h1b | seen |
| imagePadding | object fm3 | sec. 7 | fm3 all null `{}` | artwork padding | em3 | seen |
| roundedImage | bool | | false | | h1b | seen |
| imageCornerPercent | int or null | percent | null | artwork corner radius | h1b | seen |
| imageNoCrop | bool | | false | do not crop artwork | h1b | seen |
| titlePosition | int | Position enum | 3 | | h1b | seen |
| titleBold | bool | | true | | h1b | seen |
| titleSize | number (float) | scale factor | 1.25 | | h1b | seen |
| secondaryTitlePosition | int | Position enum | 4 | | h1b | seen |
| subtitlePosition | int | Position enum | 4 | | h1b | seen |
| secondaryInfoPosition | int | Position enum | 2 (playlist factory 4) | | h1b | seen |
| buttonPosition | int | Position enum | 4 | main button bar position | h1b | seen |
| buttonAlignment | int or null | Alignment 0 Start, 1 Center, 2 End; null or other -> derived (sec. 9) | null | main button bar alignment (slot "buttons", vq.H) | h1b | seen |
| secondaryButtonBar | object zl3 | sec. 6.3 | `zl3()` | second button bar | xl3 | seen |
| artistPosition | int | Position enum | 4 | | h1b | seen |
| showMoreButton | bool | | false | legacy | h1b | seen |
| showFavoriteButton | bool | | false | legacy | h1b | seen |
| slotOrder | array of string | header slot ids above | per page | header element order | sc7 | seen |
| buttonType | int | legacy ButtonType 0, 1, 2, 3 (sec. 9); no UI picker | 2 | legacy button style, applied only when actions are built from legacy fields (am3.d/g/p) | h1b | seen |
| hideBackButton | bool | | false | | h1b | seen |
| backButtonSurface | object n8f | other agent (surface effect) | `n8f(null,null,null,0,15)` = kind p8f.B | back button surface | l8f | seen |
| favoriteAsButton | bool | | true | legacy | h1b | seen |
| composerAsButton | bool | | true | legacy | h1b | seen |
| moreAsButton | bool | | true | legacy | h1b | seen |
| hiddenButtons | array of string | legacy ids: play, shuffle, resume, queue.next, queue.last, personal.mix | [] (e84.A) | legacy hidden buttons | sc7 | seen |
| userRatingBarPosition | int | Position enum | 2 | rating bar | h1b | seen |
| splitButtons | bool | | true | | h1b | seen |
| spaceButtonsEvenly | bool | | false | | h1b | seen |
| scrollButtonsOnOverflow | bool | | false | | h1b | seen |
| subtitleCustomString | string | template, e.g. `%description%` | "" | | h1b | seen |
| subtitleSize | number | scale | 1.0 | | h1b | seen |
| secondaryInfoCustomString | string | template | "" (playlist factory "%description%") | | h1b | seen |
| secondaryInfoSize | number | scale | 1.0 | | h1b | seen |
| secondaryTitleBold | bool | | false | | h1b | seen |
| secondaryTitleSize | number | scale | 1.0 | | h1b | seen |
| artistSize | number | scale | 1.0 | | h1b | seen |
| titleAppearance | object lm3 | sec. 7 | lm3 default | | jm3 (via u9.d) | seen |
| secondaryTitleAppearance | object lm3 | | lm3 default | | jm3 | seen |
| subtitleAppearance | object lm3 | | lm3 default | | jm3 | seen |
| secondaryInfoAppearance | object lm3 | | lm3 default | | jm3 | seen |
| artistAppearance | object lm3 | | lm3 default | | jm3 | seen |
| ratingAppearance | object xxc | sec. 7 | `xxc(26,null,0,fm3(15),46)` = sizeDp 26 | rating stars | vxc | seen |
| titleBackground | object xif | sec. 7 | `xif(null,3)` | chip behind title | vif | seen |
| secondaryTitleBackground | object xif | | `xif(null,3)` | | vif | seen |
| subtitleBackground | object xif | | `xif(null,3)` | | vif | seen |
| secondaryInfoBackground | object xif | | `xif(null,3)` | | vif | seen |
| artistBackground | object xif | | `xif(null,3)` | | vif | seen |
| ratingBackground | object xif | | `xif(null,3)` | | vif | seen |
| textColors | object rm3 or null | sec. 7 | null; set to `am3.b` (primary/secondary/accent source "page-theme") by `am3.q` when the raw header has none of textColors, actionsConfiguration, overlayConfiguration | | qm3 | seen |
| overlayConfiguration | object dm3 or null | sec. 7 | null; built from backgroundProtection by `am3.m` | | bm3 | seen |
| actionsConfiguration | object bl3 or null | sec. 6 | null; built by `am3.f`/`am3.l` from legacy fields | header actions | zk3 | seen |
| imageCornersUseTheme | bool or null | | null | use theme corner radius | h1b | seen |
| imageCustomCorners | object or2 or null | sec. 7 | null | | nr2 | seen |
| imageOutline | object lo0 | sec. 7.1 | `lo0()` = `{}` | artwork outline | ko0 | seen (object), inner fields code-only |

Position enum (`d96.a`; title, subtitle, secondaryInfo, buttons, artists, rating bar, secondary
title): 0 Above, 1 Below, 2 Hidden. Legacy defaults 3 and 4 display as Above and Below; observed
values 0, 1, 2, 3, 4.

### 2.1 Legacy header keys still accepted (am3, smali only)

Run by the loader in the order `am3.p`, `am3.o`, `am3.q` (each gets the raw header JSON map), then
`am3.m(header, k86)`. Each step only fires when the modern key is absent, so a style that writes the
modern keys is never rewritten.

| legacy input (raw key or field) | condition | becomes | class |
|---|---|---|---|
| `ratingAppearance.protection` (bool), `ratingAppearance.protectionColor` (`{source, customArgb}`; source may be a legacy int via `no7.G` or a string via `g72.B`), `ratingAppearance.protectionTransparencyPercent` (int) | raw header has no `ratingBackground` and `protection` is true | `ratingBackground` = xif(v1a(treatment 1, palette from the color source (g72 ordinal -> wn2; customArgb present -> wn2.H custom with `customContainerArgb = customArgb | 0xFF000000`), shape 2, containerOpacityPercent = clamp(100 - protectionTransparencyPercent, 0, 100)), padding u5a(8, 8)), then `v1a.e()` | am3.o |
| `buttonType`, `hiddenButtons`, `showMoreButton`, `showFavoriteButton`, `hideBackButton`, `favoriteAsButton`, `composerAsButton`, `moreAsButton`, `splitButtons` | parsed `actionsConfiguration` is null and the raw header has neither `actionsConfiguration` nor `scrollButtonsOnOverflow` | `actionsConfiguration` built by `am3.f` (bar.* overrides from the legacy flags; legacy hiddenButtons ids play, shuffle, resume, queue.next, queue.last, personal.mix map to bar.play ... bar.personal.mix; title slots title.composer, title.favorite, title.more; nav.back), `defaults` and the ok3.c overrides restyled by `am3.d(buttonType)`, `barMargins` derived from buttonType; copy also sets `scrollButtonsOnOverflow` | am3.p, am3.f, am3.d |
| absence of `textColors`, `actionsConfiguration` and `overlayConfiguration` | all three keys missing from the raw header | `textColors` = am3.b = primary/secondary/accent all `{source: "page-theme"}` (g72.a0) | am3.q |
| `textColors` (rm3) | textColors non-null | titleAppearance color <- primary; secondaryTitle/subtitle/secondaryInfo appearance colors <- secondary; artistAppearance color <- accent if the k86 chip treatment is 2, else primary; applied only when the chip treatment is 0 or that color resolves to page-theme; ratingAppearance color/outlineColor <- primary when automatic (am3.a); if header size > 0 or buttonPosition is 0/1, actions are recolored by `am3.l`; same for `secondaryButtonBar` via `x95.F` + `am3.f` + `am3.l` (all via `am3.j`) | am3.m |
| `backgroundProtection` + `backgroundProtectionTransparency` | `overlayConfiguration` is null | `overlayConfiguration` per sec. 9 BackgroundProtection | am3.m |
| `backButtonSurface.kind` NONE (p8f.A) | always | kind SOLID (p8f.B) | am3.m |

Per-flag branches inside `am3.f` (which flag yields which override value) and whether `am3.m` clears
`textColors` after folding were not decoded; see sec. 11.

## 3. `landscapeHeader` (lo3 "DetailPageHeaderProfile")

Parser jo3, writer ko3. Present on all four pages. Null on parse; always materialized by `mo3.a`
from the page model's `r()` (portrait header copy plus page-specific fields).

| field | JSON type | allowed values/range | default | meaning | parser class | seen/code-only |
|---|---|---|---|---|---|---|
| headerConfiguration | object k1b | sec. 2 | `k1b(-1,-1,null)` | landscape header | h1b | seen |
| animatedArtworkEnabled | bool | | false | | jo3 | seen |
| animatedBackgroundArtworkEnabled | bool | | true | | jo3 | seen |
| showAlbumQuality | bool | | true | album: copied from page `showAlbumQuality` | jo3 | seen |
| headerArtistValueSettings | object k86 | sec. 5; JSON null is an error | default k86 | album: copied from page | i86 | seen |
| preferFanart | bool | | true | artist: copied from page | jo3 | seen |
| artistFanartHeaderBackground | int or null | HeaderBackground enum | null | artist: copied from page `fanartHeaderBackground` | jo3 | seen |
| hideImageWithFanart | bool | | false | artist: copied from page | jo3 | seen |
| playAction | int | PlayAction (sec. 9): artist 0..4, genre 1 or 4; album/playlist have no picker; other values -> 1 (`lo3.k()`) | 1 | header Play button action; artist: from page `headerPlayAction` | jo3 | seen |

## 4. Per-page top-level fields

Fields common to all four pages (same type, default and meaning on each; listed once here and
marked "common" in the per-page tables):

| field | JSON type | allowed values/range | default | meaning |
|---|---|---|---|---|
| headerConfiguration | object k1b | sec. 2 | per page | portrait header |
| landscapeHeader | object lo3 or null | sec. 3 | null (materialized) | landscape header profile |
| twoPaneLandscape | bool | | false | two-pane layout in landscape |
| landscapeHeaderWidthPercent | int | clamped 25..75 by mo3.a | 40 | header pane width |
| landscapeHeaderPosition | int | 0 Start, 1 End (others -> 0) | 0 | header pane side |
| animatedArtworkEnabled | bool | | false | |
| animatedBackgroundArtworkEnabled | bool | | true | |
| dynamicColors | string | DynamicColors enum (sec. 9) | "disabled" | artwork color extraction |
| appearanceConfiguration | object gn3 or null | sec. 5 | null, replaced by default gn3 (ux5.G) | page colors and section headings |

### 4.1 album.page.configuration (nq "AlbumPageConfiguration")

Parser lq (smali), writer mq, default factory `ub(14)` -> `bu2.f()`, normalizer `s0(16)`.
48 fields, all seen.

| field | JSON type | allowed values/range | default | meaning | parser class | seen/code-only |
|---|---|---|---|---|---|---|
| showMoreFromArtist | bool | | true | "More from artist" section | lq | seen |
| moreAlbumSort | int | AlbumSort 1..9 | 1 | sort of more-from-artist | lq | seen |
| albumStyle | int | legacy, no picker: 1 -> Row, 3 -> List, any other -> Grid (zt2.l) | 1 | legacy, only read to build moreFromArtistStyle when that is null | lq | seen |
| albumSubStyle | int | legacy, no picker and no reader: only parsed, written and copied (nq, mq, vq); any int is kept, nothing interprets it | 1 | legacy, inert | lq | seen |
| dataItemSize | int | legacy, no picker: 1 -> 128 dp, 3 -> 192, 4 -> 240, 5 -> 96, 10 -> dataItemSizeCustom, any other -> 144 (nq.z); result clamped 32..480 (bp3.R) | 10 | legacy | lq | seen |
| centerText | bool | | true | legacy | lq | seen |
| dataItemSpacing | int | dp (doubled on migration) | 4 | legacy | lq | seen |
| dataItemSizeCustom | int | dp | 160 | legacy | lq | seen |
| albumGridColumns | int | | 3 | legacy | lq | seen |
| albumGridLandscapeColumns | int | | 5 | legacy | lq | seen |
| showAboutSection | bool | | true | | lq | seen |
| showAboutTitle | bool | | true | | lq | seen |
| showAboutLabels | bool | | true | | lq | seen |
| alwaysShowArtistName | bool | | false | track rows | lq | seen |
| onlyShowDifferentArtistName | bool | | false | track rows | lq | seen |
| showComposer | bool | | true | | lq | seen |
| showTrackThumbnails | bool | | false | | lq | seen |
| multilineSongTitle | bool | | false | | lq | seen |
| showTrackNumber | bool | | true | | lq | seen |
| hideTrackMenuButtons | bool | | false | | lq | seen |
| hideTrackControls | bool | | false | | lq | seen |
| showAlbumQuality | bool | | true | | lq | seen |
| sectionRows | array of string | album about-row ids (below) | nq.x0 | enabled about rows | sc7 | seen |
| sectionRowsOrder | array of string | album about-row ids | nq.x0 | about row order | sc7 | seen |
| headerConfiguration | object | common | `k1b(-0x10000001,-1,N0)` | | h1b | seen |
| landscapeHeader | object | common | null | | jo3 | seen |
| twoPaneLandscape | bool | common | false | | lq | seen |
| landscapeHeaderWidthPercent | int | common | 40 | | lq | seen |
| landscapeHeaderPosition | int | common | 0 | | lq | seen |
| animatedArtworkEnabled | bool | common | false | | lq | seen |
| animatedBackgroundArtworkEnabled | bool | common | true | | lq | seen |
| artistsStyle | int | legacy 0 chip neutral-tonal, 1 current-palette chip, else default (vl0.r) | 2 | legacy, feeds headerArtistValueSettings | lq | seen |
| dynamicColors | string | common | "disabled" | | lq | seen |
| slotOrder | array of string | album slot ids: tracks, albums, about, similar | nq.w0 = [tracks, albums, about, similar] | page section order | sc7 | seen |
| aboutButtonStyle | int | legacy 0, 1 chip styles, else plain (qj6.D) | 2 | legacy, feeds aboutValueSettings | lq | seen |
| aboutButtonsSingleLine | bool | | true | | lq | seen |
| aboutSectionCard | bool | | false | about section in a card | lq | seen |
| aboutValueSettings | object u1 or null | sec. 5 | null; materialized `qj6.D(aboutButtonStyle)` then `.b()` | | r1 | seen |
| headerArtistValueSettings | object k86 or null | sec. 5 | null; materialized `vl0.r(artistsStyle)` then `.b()` | | i86 | seen |
| groupByWork | bool | | false | group tracks by work | lq | seen |
| useMovementName | bool | | true | | lq | seen |
| groupHeaderButton | int | GroupHeaderButton enum | 0 | button on work group headers | lq | seen |
| appearanceConfiguration | object | common | null | | en3 | seen |
| showSimilarAlbums | bool | | false | | lq | seen |
| similarAlbumsCount | int | 1..50: clamped with `nq.y0 = k27(1,50,1)` at every use (fl0 ~2438, hi ~1986, d1 slider) | 10 | | lq | seen |
| moreFromArtistStyle | object bp3 or null | sec. 5 | null; materialized `zt2.l(albumStyle, size, spacing, cols, landCols, centerText)` | row style | ap3 | seen |
| similarAlbumsStyle | object bp3 or null | sec. 5 | null; materialized = moreFromArtistStyle | | ap3 | seen |
| aboutInHeaderPane | bool | | false | about in landscape header pane | lq | seen |

Album about-row ids (`nq.x0`, 25): version, rating, userrating, genre, desc, label, year, mood,
country, style, tag, language, type, track_artists, composers, playcount, lastplayed, daterelease,
dateoriginal, dateadded, occasion, grouping, mediatype, releasestatus, provider.

Landscape profile from `nq.r()`: copies showAlbumQuality and headerArtistValueSettings.

### 4.2 artist.page.configuration (al0)

Parser yk0 (smali), writer zk0, default factory `ub(24)` -> `u5d.j()`, normalizer `hj0(11)`.
49 fields, all seen (fanartHeaderBackground in non-modern styles).

| field | JSON type | allowed values/range | default | meaning | parser class | seen/code-only |
|---|---|---|---|---|---|---|
| showAlbums | bool | | true | | yk0 | seen |
| albumSort | int | AlbumSort 1..9 | 1 | | yk0 | seen |
| albumStyle | int | legacy, no picker: as album (zt2.l) | 2 | legacy, only read to build albumsStyle when that is null | yk0 | seen |
| albumSubStyle | int | legacy, no picker and no reader (al0, zk0, fl0 copy only) | 1 | legacy, inert | yk0 | seen |
| dataItemSize | int | legacy, no picker: as album (al0.y) | 10 | legacy | yk0 | seen |
| centerText | bool | | true | legacy | yk0 | seen |
| dataItemSpacing | int | dp | 4 | legacy | yk0 | seen |
| dataItemSizeCustom | int | dp | 160 | legacy | yk0 | seen |
| groupAlbumsByReleaseType | bool | | true | | yk0 | seen |
| albumGridColumns | int | | 3 | legacy | yk0 | seen |
| albumGridLandscapeColumns | int | | 5 | legacy | yk0 | seen |
| showAppearsOn | bool | | true | | yk0 | seen |
| showAdditionalCredits | bool | | false | | yk0 | seen |
| automaticallyEnableComposerFilter | bool | | true | | yk0 | seen |
| showTopTracks | bool | | true | | yk0 | seen |
| hideAlbumsShortcut | bool | | false | | yk0 | seen |
| hideTracksShortcut | bool | | false | | yk0 | seen |
| emphasizeShortcutButtons | bool | | true | | yk0 | seen |
| topTracksCount | int | "Limit" slider 1..30 (d1, `k27(1,30,1)`); no parse-time clamp | 15 | | yk0 | seen |
| topTracksMode | int | TopTracksMode enum | 0 | | yk0 | seen |
| showAboutSection | bool | | true | | yk0 | seen |
| showAboutTitle | bool | | true | | yk0 | seen |
| showAboutLabels | bool | | true | | yk0 | seen |
| sectionRows | array of string | artist about-row ids | al0.z0 | | sc7 | seen |
| sectionRowsOrder | array of string | artist about-row ids | al0.z0 | | sc7 | seen |
| headerConfiguration | object | common | `k1b(-0x10000001,-1,O0)` | | h1b | seen |
| preferFanart | bool | | true | use fanart in header | yk0 | seen |
| fanartHeaderBackground | int or null | HeaderBackground enum (em2 labels) | null | background when fanart shown | yk0 | seen |
| hideImageWithFanart | bool | | false | | yk0 | seen |
| landscapeHeader | object | common | null | | jo3 | seen |
| twoPaneLandscape | bool | common | false | | yk0 | seen |
| landscapeHeaderWidthPercent | int | common | 40 | | yk0 | seen |
| landscapeHeaderPosition | int | common | 0 | | yk0 | seen |
| headerPlayAction | int or null | PlayAction 0..4 (sec. 9), else 1 | null (factory and xkh migration set 1) | "Play button action" | yk0 | seen |
| animatedArtworkEnabled | bool | common | false | | yk0 | seen |
| animatedBackgroundArtworkEnabled | bool | common | true | | yk0 | seen |
| dynamicColors | string | common | "disabled" | | yk0 | seen |
| slotOrder | array of string | artist slot ids: albums, tracks, playlists, about | al0.x0 = [albums, tracks, playlists, about] | | sc7 | seen |
| aboutButtonStyle | int | legacy | 2 | | yk0 | seen |
| aboutButtonsSingleLine | bool | | true | | yk0 | seen |
| aboutSectionCard | bool | | false | | yk0 | seen |
| aboutValueSettings | object u1 or null | sec. 5 | null (factory `u1(0,0,null,null,16383)`); normalized `d()` | | r1 | seen |
| appearanceConfiguration | object | common | null | | en3 | seen |
| albumsStyle | object bp3 or null | sec. 5 | null; materialized by `al0.y()` from legacy album fields | | ap3 | seen |
| topTracksStyle | object bp3 | sec. 5 | bp3.X (List) | | ap3 | seen |
| aboutInHeaderPane | bool | | false | | yk0 | seen |
| showPlaylists | bool | | true | | yk0 | seen |
| playlistSort | int | PlaylistSort 1, -1, 4, -4, 17, -17 (sec. 9) | -4 | "Playlists sort" | yk0 | seen |
| playlistsStyle | object bp3 | sec. 5 | al0.B0 = bp3(1,20,0,0,false,0,0,4092) (Row, Grid) | | ap3 | seen |

Artist about-row ids (`al0.z0`): genre, bio, userrating, style, mood, gender, instrument,
artist.type, tag, provider. `al0.A0 = {1, 4, 17}` validates playlistSort in `al0.z()`: |value| must be in A0, else -4.
Landscape profile from `al0.r()`: preferFanart, artistFanartHeaderBackground (= fanartHeaderBackground),
hideImageWithFanart, playAction (= headerPlayAction).

### 4.3 genre.page.configuration (xx5 "GenrePageConfiguration")

Parser vx5 (jadx), writer wx5, default `new xx5()` via `b34(26)`, normalizer `tk5(8)` (runs
`bp3.b()` on all four styles). 26 fields; 1 code-only.

| field | JSON type | allowed values/range | default | meaning | parser class | seen/code-only |
|---|---|---|---|---|---|---|
| showArtists | bool | | true | | vx5 | seen |
| showAlbumArtists | bool | | false | | vx5 | seen |
| showAlbums | bool | | true | | vx5 | seen |
| albumSort | int | AlbumSort 1..9, else 1 (`xx5.c()`) | 1 | | vx5 | seen |
| showTopTracks | bool | | true | | vx5 | seen |
| hideAlbumsShortcut | bool | | false | | vx5 | seen |
| hideArtistsShortcut | bool | | false | | vx5 | seen |
| hideTracksShortcut | bool | | false | | vx5 | seen |
| emphasizeShortcutButtons | bool | | true | | vx5 | seen |
| topTracksCount | int | "Limit" slider 1..30 (sa4, `k27(1,30,1)`); no parse-time clamp | 15 | | vx5 | seen |
| topTracksMode | int | TopTracksMode enum | 0 | | vx5 | seen |
| headerConfiguration | object | common | `k1b(-1,-1,null)` | | h1b | seen |
| landscapeHeader | object | common | null | | jo3 | seen |
| twoPaneLandscape | bool | common | false | | vx5 | seen |
| landscapeHeaderWidthPercent | int | common | 40 | | vx5 | seen |
| landscapeHeaderPosition | int | common | 0 | | vx5 | seen |
| animatedArtworkEnabled | bool | common | false | | vx5 | seen |
| animatedBackgroundArtworkEnabled | bool | common | true | | vx5 | seen |
| dynamicColors | string | common | "disabled" | | vx5 | seen |
| slotOrder | array of string | genre slot ids: artists, album_artists, albums, tracks | xx5.a0 = [artists, album_artists, albums, tracks] | | sc7 | seen |
| appearanceConfiguration | object | common | null | | en3 | seen |
| artistsStyle | object bp3 | sec. 5 (note: object here, int on album) | xx5.b0 = bp3(0,21,128,8,true,0,0,4065) | | ap3 | seen |
| albumArtistsStyle | object bp3 | sec. 5 | xx5.b0 | | ap3 | seen |
| albumsStyle | object bp3 | sec. 5 | xx5.c0 = bp3(0,0,120,8,false,0,0,4067) | | ap3 | seen |
| topTracksStyle | object bp3 | sec. 5 | bp3.X | | ap3 | seen |
| headerPlayAction | int or null | same coding as artist; the genre page picker (ay5.C) offers only 1 Default and 4 Top tracks; the picker reads the header profile value `r().playAction` (h83) | null | | vx5 | code-only |

### 4.4 playlist.page.configuration (vvb "PlaylistPageConfiguration")

Parser tvb, writer uvb, default `new vvb()` via `b7b(15)`, normalizer `md2(26)` (identity).
9 fields, all seen. Only the common fields exist on this page.

| field | JSON type | allowed values/range | default | meaning | parser class | seen/code-only |
|---|---|---|---|---|---|---|
| headerConfiguration | object | common | missing in parser: `k1b(-2097153,-1025,null)`; replaced by `k1b(-1,-1,null)` by xkb(14) when the key is absent from a stored config | | h1b | seen |
| landscapeHeader | object | common | null | | jo3 | seen |
| twoPaneLandscape | bool | common | false | | tvb | seen |
| landscapeHeaderWidthPercent | int | common | 40 | | tvb | seen |
| landscapeHeaderPosition | int | common | 0 | | tvb | seen |
| animatedArtworkEnabled | bool | common | false | | tvb | seen |
| animatedBackgroundArtworkEnabled | bool | common | true | | tvb | seen |
| dynamicColors | string | common | "disabled" | | tvb | seen |
| appearanceConfiguration | object | common | null | | en3 | seen |

### 4.5 Which field exists on which page

| field | album | artist | genre | playlist |
|---|---|---|---|---|
| headerConfiguration, landscapeHeader, twoPaneLandscape, landscapeHeaderWidthPercent, landscapeHeaderPosition, animatedArtworkEnabled, animatedBackgroundArtworkEnabled, dynamicColors, appearanceConfiguration | yes | yes | yes | yes |
| slotOrder | yes | yes | yes | no |
| showAlbums, albumSort | no | yes | yes | no |
| showTopTracks, hideAlbumsShortcut, hideTracksShortcut, emphasizeShortcutButtons, topTracksCount, topTracksMode, topTracksStyle, albumsStyle, headerPlayAction | no | yes | yes (headerPlayAction code-only) | no |
| showAboutSection, showAboutTitle, showAboutLabels, sectionRows, sectionRowsOrder, aboutButtonStyle, aboutButtonsSingleLine, aboutSectionCard, aboutValueSettings, aboutInHeaderPane | yes | yes | no | no |
| albumStyle, albumSubStyle, dataItemSize, centerText, dataItemSpacing, dataItemSizeCustom, albumGridColumns, albumGridLandscapeColumns | yes | yes | no | no |
| artistsStyle | yes (int, legacy) | no | yes (bp3 object) | no |
| showMoreFromArtist, moreAlbumSort, alwaysShowArtistName, onlyShowDifferentArtistName, showComposer, showTrackThumbnails, multilineSongTitle, showTrackNumber, hideTrackMenuButtons, hideTrackControls, showAlbumQuality, headerArtistValueSettings, groupByWork, useMovementName, groupHeaderButton, showSimilarAlbums, similarAlbumsCount, moreFromArtistStyle, similarAlbumsStyle | yes | no | no | no |
| groupAlbumsByReleaseType, showAppearsOn, showAdditionalCredits, automaticallyEnableComposerFilter, preferFanart, fanartHeaderBackground, hideImageWithFanart, showPlaylists, playlistSort, playlistsStyle | no | yes | no | no |
| showArtists, showAlbumArtists, hideArtistsShortcut, albumArtistsStyle | no | no | yes | no |

## 5. Page-level nested objects

### 5.1 aboutValueSettings (u1 "AboutValueSettings")

Parser r1, writer s1, normalizer `u1.b()`. Album and artist. 14 fields, all seen.

| field | JSON type | allowed values/range | default | meaning | parser class | seen/code-only |
|---|---|---|---|---|---|---|
| shape | int | AboutShape 0..2, else 0 (sec. 9); not the 0..37 action shape table | 0 | legacy chip style, used only when `background` is null (`u1.c()` -> `qj6.V`) | r1 | seen |
| color | int | AboutColor 0..2, else 0 (sec. 9) | 0 | legacy text color, used only when `textAppearance` is null (`u1.d()`) | r1 | seen |
| typography | int | AboutTypography 0..2, else 0 (sec. 9) | 0 | legacy text style, used only when `textAppearance` is null (`u1.d()`) | r1 | seen |
| separator | int | AboutSeparator 0..3, else 1 | 1 | | r1 | seen |
| textAppearance | object lm3 or null | sec. 7 | null | | jm3 | seen |
| background | object xif or null | sec. 7 | null; derived `qj6.V(shape)`: treatment 0 if shape 0 else 1, chip shape 3 if shape 2 else 2, padding u1.O = u5a(12,6) | | vif | seen |
| showArtistImages | bool | | true | | r1 | seen |
| artistImage | object yj0 | sec. 7 | yj0(null,7) | | wj0 | seen |
| underlineLinks | bool | | false | | r1 | seen |
| clickableTextColor | object k72 or null | color source (other agent) | null | | w9.z | seen |
| margins | object fm3 | each 0..128 | `{}` | | em3 | seen |
| alignment | int | Alignment 0 Start, 1 Center, 2 End, else 0 (picker rc0.c via na4) | 0 | | r1 | seen |
| rating | object xxc | sec. 7; opacity 0..100 | xxc(18,null,0,null,62): sizeDp 18 | | vxc | seen |
| longTextAlignment | int or null | null "Same as alignment", 0 Start, 1 Center, 2 End (picker qj6 ~4371) | null | "Long text alignment" | r1 | seen |

Legacy `qj6.D(aboutButtonStyle)`: 0 and 1 give chip styles (neutral-tonal); other values give
`u1(0, 1, ...)`.

### 5.2 headerArtistValueSettings (k86 "HeaderArtistValueSettings")

Parser i86, writer j86, normalizer `k86.b()`. Album page and every landscapeHeader. 6 fields, all seen.

| field | JSON type | allowed values/range | default | meaning | parser class | seen/code-only |
|---|---|---|---|---|---|---|
| background | object xif | sec. 7 | k86.G = xif(u1.O = u5a(12,6), 1) | artist chip | vif | seen |
| separator | int | ArtistSeparator 0..2, else 1 | 1 | | i86 | seen |
| showArtistImages | bool | | false | | i86 | seen |
| artistImage | object yj0 | sec. 7 | yj0(null,7) | | wj0 | seen |
| singleLine | bool | | true | | i86 | seen |
| underlineLinks | bool | | false | | i86 | seen |

Legacy `vl0.r(artistsStyle)`: 0 -> v1a(2, NEUTRAL_TONAL, 3, ...) padding u5a(8,4); 1 -> v1a(1,
CURRENT, 2) padding u5a(12,4), artist image end padding 12; else default.

### 5.3 appearanceConfiguration (gn3 "DetailPageAppearanceConfiguration")

Parser en3, defaulted by `ux5.G`. All pages. 9 fields, all seen.

| field | JSON type | allowed values/range | default | meaning | parser class | seen/code-only |
|---|---|---|---|---|---|---|
| pageBackground | object k72 | color source | automatic | | w9.z | seen |
| bodyHeading | object k72 | | automatic | | w9.z | seen |
| primaryText | object k72 | | automatic | | w9.z | seen |
| secondaryText | object k72 | | automatic | | w9.z | seen |
| divider | object k72 | | automatic | | w9.z | seen |
| accent | object k72 | | automatic | | w9.z | seen |
| contentHeader | object ep3 | below | ep3 default | section heading style | cp3 | seen |
| aboutLabel | object ep3 | below | ep3 default | about label style | cp3 | seen |
| pageOverlay | object wo3 | below | enabled false, automatic, 50 | page tint overlay | vo3 | seen |

ep3 (cp3): appearance lm3 (default), margins fm3 `{}`, showTrailingChevron bool true, background xif
or null (null). All 4 seen.
wo3 (vo3): enabled bool false, color k72 automatic, opacityPercent int 50. All 3 seen.

### 5.4 Row/section style (bp3), parser ap3, normalizer `bp3.b()`

Used by album moreFromArtistStyle, similarAlbumsStyle; artist albumsStyle, topTracksStyle,
playlistsStyle; genre artistsStyle, albumArtistsStyle, albumsStyle, topTracksStyle. 12 fields, all seen.

| field | JSON type | allowed values/range | default | meaning | parser class | seen/code-only |
|---|---|---|---|---|---|---|
| style | int | RowStyle 1..5, else 1 | 1 | | ap3 | seen |
| subStyle | int | SubStyle, validated per style, else zt2.i(style) (2->10, 5->42, else 20) | 20 | | ap3 | seen |
| itemSize | int | 32..480 dp | 160 | | ap3 | seen |
| itemSpacing | int | 0..128 dp | 4 | | ap3 | seen |
| textCentered | bool | | false | | ap3 | seen |
| gridColumns | int | 1..11 | 3 | | ap3 | seen |
| gridLandscapeColumns | int | 1..11 | 5 | | ap3 | seen |
| rows | int | 2..12 | 2 | multiline row count | ap3 | seen |
| carouselSizePercent | int | 50..150 | 100 | | ap3 | seen |
| showMoreButton | bool | | true | | ap3 | seen |
| useOverlay | bool | | false | | ap3 | seen |
| overlay | object to0 | other agent (protection layer) | to0.H (built-ins: enabled true, automatic, 68, 45, blur false, 24, MODERN) | overlay sub-style | so0 | seen |

Constructor note: `bp3(..., mask)` uses the defaults above for every set mask bit, so
`xx5.b0 = bp3(0,21,128,8,true,0,0,4065)` means style 1 (bit 0 set), subStyle 21, itemSize 128,
itemSpacing 8, textCentered true, rest default.

Allowed subStyle per style: 1 Row and 3 Grid -> V = {20,21,22,23,30,31,32,33,40,41,42,43,44,45,46};
2 List -> U = {10,11,12}; 4 Multiline row -> U and V; 5 Carousel -> W = {22,42,43,46}.

Pickers (detail-page editor nl0 calls `yya.c` for the style and `yya.d(style)` for the sub style;
labels from strings.xml). Style picker order: List 2, Grid 3, Row 1, Multiline row 4, Carousel 5.
Sub style picker per style, in picker order:

| style | sub style options (value label) | list |
|---|---|---|
| 1 Row, 3 Grid | 20 Grid, 21 Round grid, 40 Card grid, 41 Round card grid, 42 Overlay grid, 22 Image grid, 23 Round image grid, 30 Landscape grid, 31 Landscape grid (Round), 32 Landscape background grid, 33 Landscape background grid (Round), 44 Landscape background overlay, 45 Landscape background overlay (Round), 43 Landscape overlay, 46 Vertical overlay | yya.d |
| 2 List | 10 Default, 11 Single line, 12 Text only | yya.e |
| 4 Multiline row | 10 List, 11 Single line list, 12 Text only list, then the 15 options of Row/Grid | yya.c |
| 5 Carousel | 42 Overlay grid, 22 Image grid, 43 Landscape overlay, 46 Vertical overlay | yya.b |

The current-value text uses `yya.b(value)` (10 "List", 11 "Single line", 12 "Text only", others as
the table in sec. 9). Legacy migration ranges: size clamped 32..480 (bp3.R), spacing 0..64 (bp3.S)
before `zt2.l` doubles it.

Legacy migration `zt2.l(albumStyle, size, spacing, cols, landCols, centerText)`: albumStyle 1 ->
style 1 Row, 3 -> 2 List, else 3 Grid; spacing doubled; size from dataItemSize (sec. 4.1).

## 6. Actions (header buttons and list button bar)

### 6.1 actionsConfiguration (bl3), parser zk3

In `headerConfiguration.actionsConfiguration`, `secondaryButtonBar.actionsConfiguration` and
`list.button.bar.configuration.actions`. 5 fields, all seen.

| field | JSON type | allowed values/range | default | meaning | parser class | seen/code-only |
|---|---|---|---|---|---|---|
| defaults | object rj3 | sec. 6.2 | header: rj3(null,0,127) via u9.c; secondary bar: rj3(null,0,125) | appearance for every action | qj3 | seen |
| overrides | array of qk3 | below | [] | per-action settings | pk3 | seen |
| order | array of string | action ids (6.4) | ok3.f = nav.back, title.*, bar.* | action order | sc7 | seen |
| titleSlots | array of cn3 or null | below | null | actions next to title | bn3 | seen |
| barMargins | object fm3 | sec. 7 | `{}` | button bar margins | em3 | seen |

qk3 override (pk3), all 5 seen:

| field | JSON type | allowed values/range | default | meaning | parser class | seen/code-only |
|---|---|---|---|---|---|---|
| occurrenceId | string | action id, required | none | | pk3 | seen |
| visible | bool or null | | null -> `bl3.e`: false for bar.add.to.playlist, bar.instant.mix, bar.radio.mix, bar.offline.download; true otherwise | | pk3 | seen |
| appearance | object rj3 or null | | null (use defaults) | | qj3 | seen |
| position | int or null | 0 Left, 1 Right ("Position" picker l9; `bl3.g` maps anything but 1 to 0). The bar renders the side-0 group and the side-1 group separately (vl0 ~1740); "space buttons evenly" needs all buttons on one side | null -> 1 (Right) for bar.composer, bar.favorite, bar.more (ok3.d); else 0 (Left) | side of the button bar | pk3 | seen |
| activeAppearance | object rj3 or null | | null; used only for bar.favorite (ok3.g) | appearance when active | qj3 | seen |

cn3 titleSlot (bn3), both seen: actionId string, default "disabled"; appearance rj3, required,
default rj3(null,0,125) (label false).

### 6.2 Action appearance (rj3 "DetailHeaderActionAppearance"), parser qj3, writer w1 case 22

| field | JSON type | allowed values/range | default | meaning | parser class | seen/code-only |
|---|---|---|---|---|---|---|
| action | object t9 | other agent; parsed with context `v9.DETAIL` | rj3.H = t9(0, AUTOMATIC_STRONG, ...) | button look | x9 | seen |
| label | bool or null | | null | show text label | qj3 | seen |
| icon | bool or null | | null | show icon | qj3 | code-only |
| labelPosition | string | "start", "end", "above", "below" (gb enum via eb; unknown -> END) | null | | eb | code-only |
| glyphSizeDp | int | dp | 24 | | qj3 | seen |
| containerSizeDp | int | dp | 48 (list button bar 56) | | qj3 | seen |
| fillWidth | bool | | false | | qj3 | seen |

`u9.h` applies custom-palette handling. `rj3.d()/f()` map a combined legacy style 0..7:
0 treatment 0 label null; 1 t0 label false; 2 t1 true; 3 t2 true; 4 t1 false; 5 t2 false;
6 t3 false; 7 t3 true.

### 6.3 secondaryButtonBar (zl3 "DetailHeaderButtonBarConfiguration"), parser xl3

| field | JSON type | allowed values/range | default | meaning | parser class | seen/code-only |
|---|---|---|---|---|---|---|
| position | int | Position enum | 2 (Hidden) | | xl3 | seen |
| alignment | int or null | Alignment 0 Start, 1 Center, 2 End; null -> derived (slot "secondarybuttons", vq.H) | null | | xl3 | seen |
| playAction | int | PlayAction (sec. 9), same per-page picker as the main bar (h83 with flag F reads `secondaryButtonBar.playAction`) | 1 | Play button action of the secondary bar | xl3 | seen |
| spaceButtonsEvenly | bool | | false | | xl3 | seen |
| scrollButtonsOnOverflow | bool | | false | | xl3 | seen |
| actionsConfiguration | object bl3 | 6.1 | bl3 with defaults rj3(null,0,125) | | zk3 | seen |

### 6.4 Action id catalog (ok3)

| id | group | label (strings.xml) | icon key | notes |
|---|---|---|---|---|
| nav.back | 0 nav | (back) | | |
| title.composer | 1 title slot | Composer | | |
| title.favorite | 1 title slot | Favorite | | |
| title.more | 1 title slot | More actions | | |
| bar.play | 2 bar | Play | playback.play | |
| bar.resume | 2 bar | Resume | | |
| bar.shuffle | 2 bar | Shuffle | | |
| bar.queue.next | 2 bar | Play next (menu_queue_next) | | |
| bar.queue.last | 2 bar | Queue | queue | |
| bar.personal.mix | 2 bar | Personal mix | | |
| bar.instant.mix | 2 bar | Instant mix | playback.personal.mix | only when available; hidden by default |
| bar.radio.mix | 2 bar | Radio mix | playback.radio.mix | only when available; hidden by default |
| bar.add.to.playlist | 2 bar | Add to playlist | | only when available; hidden by default |
| bar.offline.download | 2 bar | Download to offline cache | | only when available; hidden by default |
| bar.composer | 2 bar | Composer | | default position 1 |
| bar.favorite | 2 bar | Favorite | | default position 1; uses activeAppearance |
| bar.more | 2 bar | More actions | | default position 1 |
| bar.reconnect | extra (ok3.e) | | | not in default order |
| bar.spacer | extra (ok3.e) | | | not in default order |

`titleSlots[].actionId` uses "disabled" for an empty slot. Labels from vl0 ~line 1630 and wzd ~3669.

### 6.5 list.button.bar.configuration (iw8)

Parser gw8 (smali), writer hw8, normalizer `iw8.b()` (combined style 0 becomes 1). Empty string ->
`iw8(false, null, 15)` then `.b()`. Button bar above track lists. 4 fields, all seen.

| field | JSON type | allowed values/range | default | meaning | parser class | seen/code-only |
|---|---|---|---|---|---|---|
| visible | bool | | true | | gw8 | seen |
| actions | object bl3 | 6.1 | `jb2.M(1, emptySet)`: overrides for fw8.a = bar.play, bar.shuffle, bar.queue.next, bar.queue.last, bar.personal.mix; glyph 24, container 56 | | zk3 | seen |
| spaceButtonsEvenly | bool | | true | | gw8 | seen |
| alignment | int | Alignment 0 Start, 1 Center, 2 End (picker rc0.c in hi8) | 1 | | gw8 | seen |

## 7. Small shared objects (detail-page side)

| object (class, parser) | field | JSON type | allowed values/range | default | seen/code-only |
|---|---|---|---|---|---|
| fm3 padding/margins (em3) | start, top, end, bottom | int or null | dp (u1.margins 0..128) | null each (`{}`) | seen |
| or2 corners (nr2) | topStartPercent, topEndPercent, bottomStartPercent, bottomEndPercent | int | percent | 50 each | seen |
| yj0 artistImage (wj0) | cornerPercent | int | percent | 50 | seen |
| | padding | object fm3 | | `{}` | seen |
| | corners | object or2 or null | | null | seen |
| lm3 text appearance (jm3) | typography | object jpf | other agent (fontFamilyRole, fontSizeSp, fontWeight, italic, lineHeightPercent, letterSpacingPercent) | default | seen |
| | color | object k72 | color source | automatic | seen |
| | opacityPercent | int | 0..100 | 100 | seen |
| | padding | object fm3 | | `{}` | seen |
| | layout | object um3 | below | um3 default | seen |
| um3 layout "DetailHeaderTextLayout" (tm3) | lines | int or null | -4..4: null/out of range Inherit, 0 Unlimited, n>0 Exact(n), n<0 AtMost(-n) | null | seen |
| | alignment | int or null | Alignment 0 Start (po6.START), 1 Center, 2 End; null -> derived (vq.H for header slots) | null | seen |
| | overflow | int or null | 0 Ellipsis, 1 Clip, 2 Marquee (Unlimited lines forces Ellipsis) | null | seen |
| | clickToExpand | bool | | true | seen |
| | collapseLongText | bool | | false | seen |
| xxc rating (vxc) | sizeDp | int or null | dp | null (header 26, about 18) | seen |
| | color | object k72 | | automatic | seen |
| | opacityPercent | int | 0..100 | 100 | seen |
| | alignment | int or null | Alignment 0 Start, 1 Center, 2 End; null -> derived (header slot "rating", vq.H) | null | seen |
| | padding | object fm3 or null | | null | seen |
| | outlineColor | object k72 or null | | null | code-only |
| xif chip background (vif) | appearance | object v1a | other agent; missing default v1a(0,null,0,0,null,2046) | | seen |
| | padding | object u5a: horizontalDp, verticalDp (t5a) | dp | 8, 4 | seen |
| dm3 overlayConfiguration (bm3) | full, top, bottom, underSlots | object to0 each | other agent | to0(null,0,0,127): disabled, k72(), 68, 45 | seen |
| rm3 textColors (qm3) | primary, secondary, accent | object k72 each | | am3.b = "page-theme" | seen |

### 7.1 imageOutline (lo0 "ArtworkOutlineConfiguration")

Codec ko0 (a bc7 descriptor codec: names `enabled, color, opacityPercent, thicknessPercent`, type
string `d,DD`), missing defaults from `ko0.e`. The bc7 writer (`bc7.b`) omits every field whose value
equals the default, which is why every built-in writes `{}`. Rendered in ht2 (~1173).

| field | JSON type | allowed values/range | default | meaning | parser class | seen/code-only |
|---|---|---|---|---|---|---|
| enabled | bool | | false | "Outline" toggle (p1b) | ko0 | code-only |
| color | object k72 | color source (other agent; ko0.c sets the w9.A codec) | `k72()` automatic | outline color | w9 | code-only |
| opacityPercent | int | "Border opacity" slider 0..100 (p1b -> ci8.g, `k27(0,100,1)`); clamped 0..100 at use (ht2) | 100 | | ko0 | code-only |
| thicknessPercent | int | "Border thickness" slider 0..100 (p1b -> ci8.g, `k27(0,100,1)`); used as-is in ht2 | 50 | | ko0 | code-only |

### 7.2 Chip appearance v1a

v1a fields (other agent, listed for completeness): treatment 1, palette wn2.CURRENT, shape 0,
containerOpacityPercent 100, borderColor null, borderOpacityPercent 100, customContainerArgb null
(code-only), customCorners null, enabledTreatment (treatment if 0..3 else 0), containerColor null
(code-only), borderThicknessPercent 50 (code-only).

Chip shape (`v1a.shape`; labels `c3a.c0`, rendering `an4.y`; out of 0..5 -> 0). This table is
separate from the 0..37 action shape table in primitives.md:

| value | label | rendering |
|---|---|---|
| 0 | Current | 8 dp rounded corners |
| 1 | Rectangle | no rounding |
| 2 | Rounded rectangle | 8 dp rounded corners |
| 3 | Pill | 50 % corners |
| 4 | Custom rounded corners | `customCorners` (or2) |
| 5 | System rounded corner | theme corner radius |

## 8. Search/settings keys (UI cross-reference)

Settings search-index keys: r0 (album: more.*, similar.*, tracks.*, about.*, content.slot-order),
el0 (artist: albums.sort, playlists.sort, top-tracks.source, ...), ay5 (genre). Docs page
`docs_symfonium_app_wiki_settings_settings_interface_album_page.txt` was read for high-level wording.

## 9. Enums

HeaderBackground (`background`, `fanartHeaderBackground`, `artistFanartHeaderBackground`; labels d96.b / em2):

| value | label |
|---|---|
| 0 | Empty |
| 1 | Blur |
| 2 | Primary color (displayed, not offered) |
| 3 | Image |
| 4 | Animated glow (only offered when zp3.g()) |

Position (d96.a): 0 Above, 1 Below, 2 Hidden, 3 legacy (shown as Above), 4 legacy (shown as Below).

imagePosition (d96.d): 0 Start, 1 Center. landscapeHeaderPosition: 0 Start, 1 End.

HeaderSize (`size` via k1b.c, `imageSize` via k1b.b). No preset labels exist: the editor (c1b) shows
only the "Header size" / "Image size" slider (0..1024 dp) seeded with the effective dp, and every
slider change writes size = -1 plus the manual value (sc8 cases 23 and 24). Presets 0..3 come only
from defaults and older styles:

| value | effective dp |
|---|---|
| -1 | sizeManual / imageSizeManual |
| 0 | 0 (no header / no image) |
| 1 | 128 |
| 2 | 192 |
| 3 | 256 |
| other | 128 |

BackgroundProtection (`backgroundProtection`, k1b field D). No UI label exists: the field has no
picker in 16.0.0B8 (its only readers are am3, k1b, j1b and the mg4 copy) and strings.xml holds no
protection-mode labels. Meaning, from the am3.m packed-switch (runs only when overlayConfiguration is
null; opacity = clamp(100 - backgroundProtectionTransparency, 0, 100); each layer = `am3.b(opacity,
fade)` = to0 enabled, color source g72.a0 "page-theme"; dm3 argument order full, top, bottom,
underSlots, default-mask bit set = layer left disabled):

| value | resulting overlayConfiguration | dm3 mask |
|---|---|---|
| 0, 7+ or negative | all four layers disabled (`dm3(...,0xf)`) | 0xf |
| 1 | `full` layer, fade 45 | 0xe |
| 2 | `top` layer, fade 45 | 0xd |
| 3 | `bottom` layer, fade 45 | 0xb |
| 4 | `top` and `bottom` layers, fade 45 | 0x9 |
| 5 | `underSlots` layer, fade 45, metadataProfile LEGACY_LINEAR | 0x7 |
| 6 | `underSlots` layer, fade 55, metadataProfile LEGACY_GRADIENT | 0x7 |

Layers are built by `am3.b(opacity, fade)` = to0 with color source `g72.a0`; qo0 metadataProfile
values: MODERN, LEGACY_LINEAR, LEGACY_GRADIENT.

DynamicColors (`dynamicColors`; parser normalizes via vbe.H, labels lu8):

| value | label |
|---|---|
| disabled | Disabled |
| automatic | (automatic) |
| dominant | Dominant |
| vibrant | Vibrant |
| light.vibrant | Light vibrant |
| dark.vibrant | Dark vibrant |
| muted | Muted |
| light.muted | Light muted |
| dark.muted | Dark muted |
| themed (legacy) | Themed (legacy, uses Automatic) -> automatic |
| material (legacy) | Material (legacy, uses Automatic) -> automatic |

Observed: disabled, automatic, muted, vibrant.

AlbumSort (zr6.g; album moreAlbumSort, artist albumSort, genre albumSort):

| value | label |
|---|---|
| 1 | Year (Descending) |
| 2 | Year (Ascending) |
| 3 | Title |
| 4 | Sort title |
| 5 | Original release date (Descending) |
| 6 | Original release date (Ascending) |
| 7 | Release date (Descending) |
| 8 | Release date (Ascending) |
| 9 | Random |

Complete: `zr6.g` builds exactly these nine options (picker order 1, 2, 5, 6, 7, 8, 3, 4, 9) and
`xx5.c()` maps anything outside 1..9 to 1.

PlaylistSort (artist `playlistSort`; picker nl0 "Playlists sort"). The picker pairs three fields
(Title 1, Last played 4, Last modified 17) with a direction: positive = Ascending, negated =
Descending, labelled "%1$s (%2$s)" (`sort.field.direction`). Exactly six options:

| value | label |
|---|---|
| 1 | Title (Ascending) |
| -1 | Title (Descending) |
| 4 | Last played (Ascending) |
| -4 | Last played (Descending) (default) |
| 17 | Last modified (Ascending) |
| -17 | Last modified (Descending) |

PlayAction (`headerPlayAction`, `landscapeHeader.playAction`, `secondaryButtonBar.playAction`;
"Play button action", settings key `header.play-action` / `header.secondary-buttons.play-action`).
Options come from the page editor's `mg4.C`; h83 shows no picker when the list is empty.

| value | label | offered on |
|---|---|---|
| 0 | Default | artist |
| 1 | Albums in sort order (artist) / Default (genre) | artist, genre |
| 2 | Tracks in chronological order | artist |
| 3 | Tracks in reverse chronological order | artist |
| 4 | Top tracks | artist, genre |

Artist labels: `f09.o` with byte 11 (`w93.N0`, created next to pref `artist.page.play.action`), value
set `f09.s()` = 0..4. Genre: `ay5.C` = [1 "Default", 4 "Top tracks"]. Album and playlist: `mg4.C`
returns an empty list (no picker; value stays 1). Normalization: `lo3.k()` and `xkh.R` keep 0..4,
else 1.

Alignment (rc0.c picker: 0 "Start", 1 "Center", 2 "End"; renderer po6 START/CENTER/END). Used by
`buttonAlignment`, `secondaryButtonBar.alignment`, every `layout.alignment` (um3), `ratingAppearance.alignment`
(xxc), `aboutValueSettings.alignment`, `list.button.bar.configuration.alignment`. For header slots a
null or out-of-range value is derived by `vq.H`: if the slot position (of5.w) is 3 or 4 -> 1 Center,
else 0 Start.

ButtonType (`headerConfiguration.buttonType`, k1b field d0). No UI label exists (no picker; readers
am3.d, am3.g, am3.p and the mg4 copy only). Effect when actions are built from legacy fields (t9 int order K..R = iconOpacity, containerOpacity, innerH, innerV, outerStart, outerEnd, outerTop, outerBottom, from `t9.a`/`t9.toString`):

| value | effect on action appearance (am3.d) |
|---|---|
| 0 | glyphSizeDp 24 for bar.play, 18 otherwise; t9 innerPaddingHorizontalDp 24, innerPaddingVerticalDp 8 (bar.play) or 10, outerPaddingStartDp 4, outerPaddingEndDp 4 |
| 1 | t9 outerPaddingStartDp 6, outerPaddingEndDp 6 |
| 2 | unchanged (default) |
| 3 | glyphSizeDp 18; t9 innerPaddingHorizontalDp 12, innerPaddingVerticalDp 6, outerPaddingStartDp 4, outerPaddingEndDp 4; am3.g also branches on 3 for the ok3.c actions |
| other | unchanged |

barMargins per ButtonType (am3.p; only start and end are set, top and bottom keep the am3.f value;
`fm3.a(..., mask 0xa)`). am3.p picks a pair (g, w) per type, then start = s - g/2 and end = w - g/2,
where s = w (s = 16 for type 3), and s = g when legacy hiddenButtons contains "play":

| buttonType | pair (g, w) | start | end | start when "play" hidden |
|---|---|---|---|---|
| 0 | (8, 16) | 12 | 12 | 4 |
| 1 | (12, 8) | 2 | 2 | 6 |
| 3 | (8, 8) | 12 | 4 | 4 |
| 2 and other | (0, 8) | 8 | 8 | 0 |

AboutShape (`aboutValueSettings.shape`; legacy, no picker; read by `u1.c()` -> `qj6.V` only when
`background` is null). These are not the 0..37 action/icon shapes of primitives.md, and the chip
shape they produce is the v1a chip-shape table (sec. 7.2), not the action shape table either:

| value | resulting background |
|---|---|
| 0 | no chip (v1a treatment 0, chip shape 2), padding u1.O = 12/6 |
| 1 | chip (v1a treatment 1), chip shape 2 Rounded rectangle |
| 2 | chip (v1a treatment 1), chip shape 3 Pill |

AboutColor (`aboutValueSettings.color`; legacy, no picker; used by `u1.d()` only when `textAppearance`
is null): 0 g72.AUTOMATIC, 1 g72.THEME_SECONDARY, 2 g72.THEME_TERTIARY.

AboutTypography (`aboutValueSettings.typography`; legacy, no picker; `u1.d()`): builds jpf(fontFamilyRole,
fontSizeSp, fontWeight): 0 -> (0, 14, 500); 1 -> (0, 14, 400); 2 -> (1, 16, 500).

TopTracksMode (vf): 0 Default, 1 Favorites, 2 Most played.

GroupHeaderButton (fe; album groupHeaderButton): 0 More actions, 1 Play, 2 Shuffle, 3 Personal mix, 4 None.

AboutSeparator (qa4; aboutValueSettings.separator): 0 None, 1 Bullet at start, 2 New line, 3 Bullet at end.

ArtistSeparator (fe; headerArtistValueSettings.separator): 0 None, 1 Bullet, 2 New line.

RowStyle (yya; bp3.style): 1 Row, 2 List, 3 Grid, 4 Multiline row, 5 Carousel.

SubStyle (bp3.subStyle):

| value | label |
|---|---|
| 10 | List |
| 11 | Single line list |
| 12 | Text only list |
| 20 | Grid |
| 21 | Round grid |
| 22 | Image grid |
| 23 | Round image grid |
| 30 | Landscape grid |
| 31 | Landscape grid (Round) |
| 32 | Landscape background grid |
| 33 | Landscape background grid (Round) |
| 40 | Card grid |
| 41 | Round card grid |
| 42 | Overlay grid |
| 43 | Landscape overlay |
| 44 | Landscape background overlay |
| 45 | Landscape background overlay (Round) |
| 46 | Vertical overlay |

labelPosition (gb via eb): "start", "end", "above", "below"; unknown -> end.

Legacy combined action style (rj3.d/f): see 6.2.

Slot ids: album tracks, albums, about, similar; artist albums, tracks, playlists, about; genre
artists, album_artists, albums, tracks; header see sec. 2.

## 10. Examples (from builtin/decoded/as_internal-modern.json, trimmed)

Trimmed: nested objects deeper than the stated depth are shown as "{...}", long arrays are cut with a
"...(+k more)" marker. Strip those markers to get valid JSON; every remaining key/value is verbatim.

#### album.page.configuration (nested objects shown as {...})

```json
{
 "showMoreFromArtist": true,
 "moreAlbumSort": 1,
 "albumStyle": 1,
 "albumSubStyle": 1,
 "dataItemSize": 10,
 "centerText": true,
 "dataItemSpacing": 4,
 "dataItemSizeCustom": 160,
 "albumGridColumns": 3,
 "albumGridLandscapeColumns": 5,
 "showAboutSection": true,
 "showAboutTitle": true,
 "showAboutLabels": true,
 "alwaysShowArtistName": false,
 "onlyShowDifferentArtistName": false,
 "showComposer": true,
 "showTrackThumbnails": false,
 "multilineSongTitle": false,
 "showTrackNumber": true,
 "hideTrackMenuButtons": false,
 "hideTrackControls": false,
 "showAlbumQuality": true,
 "sectionRows": [
  "version",
  "rating",
  "userrating",
  "genre",
  "...(+21 more)"
 ],
 "sectionRowsOrder": [
  "version",
  "rating",
  "userrating",
  "genre",
  "...(+21 more)"
 ],
 "headerConfiguration": "{...}",
 "landscapeHeader": "{...}",
 "twoPaneLandscape": false,
 "landscapeHeaderWidthPercent": 40,
 "landscapeHeaderPosition": 0,
 "animatedArtworkEnabled": false,
 "animatedBackgroundArtworkEnabled": true,
 "artistsStyle": 2,
 "dynamicColors": "disabled",
 "slotOrder": [
  "tracks",
  "albums",
  "about",
  "similar"
 ],
 "aboutButtonStyle": 2,
 "aboutButtonsSingleLine": true,
 "aboutSectionCard": false,
 "aboutValueSettings": "{...}",
 "headerArtistValueSettings": "{...}",
 "groupByWork": false,
 "useMovementName": true,
 "groupHeaderButton": 0,
 "appearanceConfiguration": "{...}",
 "showSimilarAlbums": false,
 "similarAlbumsCount": 10,
 "moreFromArtistStyle": "{...}",
 "similarAlbumsStyle": "{...}",
 "aboutInHeaderPane": false
}
```

#### artist.page.configuration (nested objects shown as {...})

```json
{
 "showAlbums": true,
 "albumSort": 1,
 "albumStyle": 2,
 "albumSubStyle": 1,
 "dataItemSize": 10,
 "centerText": true,
 "dataItemSpacing": 4,
 "dataItemSizeCustom": 160,
 "groupAlbumsByReleaseType": true,
 "albumGridColumns": 3,
 "albumGridLandscapeColumns": 5,
 "showAppearsOn": true,
 "showAdditionalCredits": false,
 "automaticallyEnableComposerFilter": true,
 "showTopTracks": true,
 "hideAlbumsShortcut": false,
 "hideTracksShortcut": false,
 "emphasizeShortcutButtons": true,
 "topTracksCount": 15,
 "topTracksMode": 0,
 "showAboutSection": true,
 "showAboutTitle": true,
 "showAboutLabels": true,
 "sectionRows": [
  "genre",
  "bio",
  "userrating",
  "style",
  "...(+6 more)"
 ],
 "sectionRowsOrder": [
  "genre",
  "bio",
  "userrating",
  "style",
  "...(+6 more)"
 ],
 "headerConfiguration": "{...}",
 "preferFanart": true,
 "hideImageWithFanart": false,
 "landscapeHeader": "{...}",
 "twoPaneLandscape": false,
 "landscapeHeaderWidthPercent": 40,
 "landscapeHeaderPosition": 0,
 "headerPlayAction": 1,
 "animatedArtworkEnabled": false,
 "animatedBackgroundArtworkEnabled": true,
 "dynamicColors": "disabled",
 "slotOrder": [
  "albums",
  "tracks",
  "about"
 ],
 "aboutButtonStyle": 2,
 "aboutButtonsSingleLine": true,
 "aboutSectionCard": false,
 "aboutValueSettings": "{...}",
 "appearanceConfiguration": "{...}",
 "albumsStyle": "{...}",
 "topTracksStyle": "{...}",
 "aboutInHeaderPane": false,
 "showPlaylists": true,
 "playlistSort": -4,
 "playlistsStyle": "{...}"
}
```

#### genre.page.configuration (nested objects shown as {...})

```json
{
 "showArtists": true,
 "showAlbumArtists": false,
 "showAlbums": true,
 "albumSort": 1,
 "showTopTracks": true,
 "hideAlbumsShortcut": false,
 "hideArtistsShortcut": false,
 "hideTracksShortcut": false,
 "emphasizeShortcutButtons": true,
 "topTracksCount": 15,
 "topTracksMode": 0,
 "headerConfiguration": "{...}",
 "landscapeHeader": "{...}",
 "twoPaneLandscape": false,
 "landscapeHeaderWidthPercent": 40,
 "landscapeHeaderPosition": 0,
 "animatedArtworkEnabled": false,
 "animatedBackgroundArtworkEnabled": true,
 "dynamicColors": "disabled",
 "slotOrder": [
  "artists",
  "album_artists",
  "albums",
  "tracks"
 ],
 "appearanceConfiguration": "{...}",
 "artistsStyle": "{...}",
 "albumArtistsStyle": "{...}",
 "albumsStyle": "{...}",
 "topTracksStyle": "{...}"
}
```

#### playlist.page.configuration (nested objects shown as {...})

```json
{
 "headerConfiguration": "{...}",
 "landscapeHeader": "{...}",
 "twoPaneLandscape": false,
 "landscapeHeaderWidthPercent": 40,
 "landscapeHeaderPosition": 0,
 "animatedArtworkEnabled": false,
 "animatedBackgroundArtworkEnabled": true,
 "dynamicColors": "disabled",
 "appearanceConfiguration": "{...}"
}
```

#### album headerConfiguration (k1b), depth 1

```json
{
 "size": 3,
 "sizeManual": 256,
 "background": 3,
 "backgroundProtection": 6,
 "backgroundProtectionTransparency": 32,
 "backgroundBlurLevel": 96,
 "imageSize": -1,
 "imageSizeManual": 0,
 "imagePosition": 0,
 "imageHorizontalMargin": 16,
 "imageTopMargin": 8,
 "imageBottomMargin": 8,
 "imagePadding": "{...}",
 "roundedImage": false,
 "imageNoCrop": false,
 "titlePosition": 0,
 "titleBold": true,
 "titleSize": 1.25,
 "secondaryTitlePosition": 1,
 "subtitlePosition": 1,
 "secondaryInfoPosition": 2,
 "buttonPosition": 1,
 "buttonAlignment": 1,
 "secondaryButtonBar": "{...}",
 "artistPosition": 1,
 "showMoreButton": false,
 "showFavoriteButton": false,
 "slotOrder": [
  "title",
  "secondarytitle",
  "rating",
  "subtitle",
  "...(+2 more)"
 ],
 "buttonType": 2,
 "hideBackButton": false,
 "backButtonSurface": "{...}",
 "favoriteAsButton": true,
 "composerAsButton": true,
 "moreAsButton": true,
 "hiddenButtons": [],
 "userRatingBarPosition": 2,
 "splitButtons": true,
 "spaceButtonsEvenly": false,
 "scrollButtonsOnOverflow": false,
 "subtitleCustomString": "",
 "subtitleSize": 1.0,
 "secondaryInfoCustomString": "",
 "secondaryInfoSize": 1.0,
 "secondaryTitleBold": false,
 "secondaryTitleSize": 1.0,
 "artistSize": 1.0,
 "titleAppearance": "{...}",
 "secondaryTitleAppearance": "{...}",
 "subtitleAppearance": "{...}",
 "secondaryInfoAppearance": "{...}",
 "artistAppearance": "{...}",
 "ratingAppearance": "{...}",
 "titleBackground": "{...}",
 "secondaryTitleBackground": "{...}",
 "subtitleBackground": "{...}",
 "secondaryInfoBackground": "{...}",
 "artistBackground": "{...}",
 "ratingBackground": "{...}",
 "overlayConfiguration": "{...}",
 "actionsConfiguration": "{...}",
 "imageCornersUseTheme": true,
 "imageOutline": "{...}"
}
```

#### album headerConfiguration.secondaryButtonBar (zl3), actions elided

```json
{
 "position": 2,
 "alignment": 0,
 "playAction": 1,
 "spaceButtonsEvenly": false,
 "scrollButtonsOnOverflow": false,
 "actionsConfiguration": "{...}"
}
```

#### album headerConfiguration.actionsConfiguration (bl3), trimmed

```json
{
 "defaults": {
  "action": {
   "treatment": 0,
   "palette": "automatic-strong",
   "iconColor": {
    "source": "automatic"
   },
   "containerColor": {
    "source": "automatic"
   },
   "shape": 0,
   "iconOpacityPercent": 100,
   "containerOpacityPercent": 100,
   "innerPaddingHorizontalDp": 0,
   "innerPaddingVerticalDp": 0,
   "outerPaddingStartDp": 0,
   "outerPaddingEndDp": 0,
   "outerPaddingTopDp": 2,
   "outerPaddingBottomDp": 2
  },
  "label": false,
  "glyphSizeDp": 24,
  "containerSizeDp": 48,
  "fillWidth": false
 },
 "overrides": [
  {
   "occurrenceId": "nav.back",
   "visible": true,
   "appearance": {
    "action": {
     "treatment": 0,
     "palette": "automatic-strong",
     "iconColor": {
      "source": "page-theme"
     },
     "containerColor": {
      "source": "automatic"
     },
     "shape": 0,
     "iconOpacityPercent": 100,
     "containerOpacityPercent": 100,
     "innerPaddingHorizontalDp": 0,
     "innerPaddingVerticalDp": 0,
     "outerPaddingStartDp": 0,
     "outerPaddingEndDp": 0,
     "outerPaddingTopDp": 0,
     "outerPaddingBottomDp": 0
    },
    "label": false,
    "glyphSizeDp": 24,
    "containerSizeDp": 48,
    "fillWidth": false
   }
  },
  {
   "occurrenceId": "title.composer",
   "visible": true,
   "appearance": {
    "action": {
     "treatment": 0,
     "palette": "automatic-strong",
     "iconColor": {
      "source": "automatic"
     },
     "containerColor": {
      "source": "automatic"
     },
     "shape": 0,
     "iconOpacityPercent": 100,
     "containerOpacityPercent": 100,
     "innerPaddingHorizontalDp": 0,
     "innerPaddingVerticalDp": 0,
     "outerPaddingStartDp": 0,
     "outerPaddingEndDp": 0,
     "outerPaddingTopDp": 0,
     "outerPaddingBottomDp": 0
    },
    "label": false,
    "glyphSizeDp": 24,
    "containerSizeDp": 48,
    "fillWidth": false
   }
  }
 ],
 "order": [
  "nav.back",
  "title.composer",
  "title.favorite",
  "title.more",
  "...(+13 more)"
 ],
 "titleSlots": [
  {
   "actionId": "disabled",
   "appearance": {
    "action": {
     "treatment": 0,
     "palette": "automatic-strong",
     "iconColor": {
      "source": "automatic"
     },
     "containerColor": {
      "source": "automatic"
     },
     "shape": 0,
     "iconOpacityPercent": 100,
     "containerOpacityPercent": 100,
     "innerPaddingHorizontalDp": 0,
     "innerPaddingVerticalDp": 0,
     "outerPaddingStartDp": 0,
     "outerPaddingEndDp": 0,
     "outerPaddingTopDp": 0,
     "outerPaddingBottomDp": 0
    },
    "label": false,
    "glyphSizeDp": 24,
    "containerSizeDp": 48,
    "fillWidth": false
   }
  }
 ],
 "barMargins": {}
}
```

#### album headerConfiguration.titleAppearance (lm3)

```json
{
 "typography": {
  "italic": false
 },
 "color": {
  "source": "automatic"
 },
 "opacityPercent": 100,
 "padding": {},
 "layout": {
  "alignment": 1,
  "clickToExpand": true,
  "collapseLongText": false
 }
}
```

#### album headerConfiguration.titleBackground (xif)

```json
{
 "appearance": {
  "treatment": 0,
  "palette": "current",
  "shape": 0,
  "containerOpacityPercent": 100,
  "enabledTreatment": 1
 },
 "padding": {
  "horizontalDp": 8,
  "verticalDp": 4
 }
}
```

#### album headerConfiguration.ratingAppearance (xxc)

```json
{
 "sizeDp": 26,
 "color": {
  "source": "automatic"
 },
 "opacityPercent": 100,
 "alignment": 0,
 "padding": {}
}
```

#### album headerConfiguration.overlayConfiguration (dm3)

```json
{
 "full": {
  "enabled": false,
  "color": {
   "source": "automatic"
  },
  "opacityPercent": 68,
  "fadeExtentPercent": 45,
  "blurEnabled": false,
  "blurRadiusDp": 24,
  "metadataProfile": "MODERN"
 },
 "top": {
  "enabled": false,
  "color": {
   "source": "automatic"
  },
  "opacityPercent": 68,
  "fadeExtentPercent": 45,
  "blurEnabled": false,
  "blurRadiusDp": 24,
  "metadataProfile": "MODERN"
 },
 "bottom": {
  "enabled": false,
  "color": {
   "source": "automatic"
  },
  "opacityPercent": 68,
  "fadeExtentPercent": 45,
  "blurEnabled": false,
  "blurRadiusDp": 24,
  "metadataProfile": "MODERN"
 },
 "underSlots": {
  "enabled": true,
  "color": {
   "source": "page-theme"
  },
  "opacityPercent": 68,
  "fadeExtentPercent": 55,
  "blurEnabled": false,
  "blurRadiusDp": 24,
  "metadataProfile": "LEGACY_GRADIENT"
 }
}
```

#### album landscapeHeader (lo3), header elided

```json
{
 "headerConfiguration": "{...}",
 "animatedArtworkEnabled": false,
 "animatedBackgroundArtworkEnabled": true,
 "showAlbumQuality": true,
 "headerArtistValueSettings": {
  "background": {
   "appearance": {
    "treatment": 0,
    "palette": "current",
    "shape": 0,
    "containerOpacityPercent": 100,
    "enabledTreatment": 1
   },
   "padding": {
    "horizontalDp": 12,
    "verticalDp": 6
   }
  },
  "separator": 1,
  "showArtistImages": false,
  "artistImage": {
   "cornerPercent": 50,
   "padding": {}
  },
  "singleLine": true,
  "underlineLinks": false
 },
 "preferFanart": true,
 "hideImageWithFanart": false,
 "playAction": 1
}
```

#### album aboutValueSettings (u1)

```json
{
 "shape": 0,
 "color": 0,
 "typography": 0,
 "separator": 1,
 "showArtistImages": false,
 "artistImage": {
  "cornerPercent": 50,
  "padding": {}
 },
 "underlineLinks": false,
 "margins": {},
 "alignment": 0,
 "rating": {
  "sizeDp": 18,
  "color": {
   "source": "automatic"
  },
  "opacityPercent": 100
 }
}
```

#### album headerArtistValueSettings (k86)

```json
{
 "background": {
  "appearance": {
   "treatment": 0,
   "palette": "current",
   "shape": 0,
   "containerOpacityPercent": 100,
   "enabledTreatment": 1
  },
  "padding": {
   "horizontalDp": 12,
   "verticalDp": 6
  }
 },
 "separator": 1,
 "showArtistImages": false,
 "artistImage": {
  "cornerPercent": 50,
  "padding": {}
 },
 "singleLine": true,
 "underlineLinks": false
}
```

#### album appearanceConfiguration (gn3)

```json
{
 "pageBackground": {
  "source": "automatic"
 },
 "bodyHeading": {
  "source": "automatic"
 },
 "primaryText": {
  "source": "automatic"
 },
 "secondaryText": {
  "source": "automatic"
 },
 "divider": {
  "source": "automatic"
 },
 "accent": {
  "source": "automatic"
 },
 "contentHeader": {
  "appearance": {
   "typography": {
    "italic": false
   },
   "color": {
    "source": "automatic"
   },
   "opacityPercent": 100,
   "padding": {},
   "layout": {
    "clickToExpand": true,
    "collapseLongText": false
   }
  },
  "margins": {},
  "showTrailingChevron": true
 },
 "aboutLabel": {
  "appearance": {
   "typography": {
    "italic": false
   },
   "color": {
    "source": "automatic"
   },
   "opacityPercent": 100,
   "padding": {},
   "layout": {
    "clickToExpand": true,
    "collapseLongText": false
   }
  },
  "margins": {},
  "showTrailingChevron": true
 },
 "pageOverlay": {
  "enabled": false,
  "color": {
   "source": "automatic"
  },
  "opacityPercent": 50
 }
}
```

#### album moreFromArtistStyle (bp3)

```json
{
 "style": 1,
 "subStyle": 20,
 "itemSize": 152,
 "itemSpacing": 8,
 "textCentered": true,
 "gridColumns": 3,
 "gridLandscapeColumns": 5,
 "rows": 2,
 "carouselSizePercent": 100,
 "showMoreButton": true,
 "useOverlay": false,
 "overlay": {
  "enabled": true,
  "color": {
   "source": "automatic"
  },
  "opacityPercent": 68,
  "fadeExtentPercent": 45,
  "blurEnabled": false,
  "blurRadiusDp": 24,
  "metadataProfile": "MODERN"
 }
}
```

#### list.button.bar.configuration (iw8), overrides trimmed to 1

```json
{
 "visible": true,
 "actions": {
  "defaults": {
   "action": {
    "treatment": 0,
    "palette": "automatic-strong",
    "iconColor": {
     "source": "automatic"
    },
    "containerColor": {
     "source": "automatic"
    },
    "shape": 0,
    "iconOpacityPercent": 100,
    "containerOpacityPercent": 100,
    "innerPaddingHorizontalDp": 12,
    "innerPaddingVerticalDp": 10,
    "outerPaddingStartDp": 4,
    "outerPaddingEndDp": 4,
    "outerPaddingTopDp": 0,
    "outerPaddingBottomDp": 0
   },
   "label": false,
   "glyphSizeDp": 24,
   "containerSizeDp": 56,
   "fillWidth": false
  },
  "overrides": [
   {
    "occurrenceId": "bar.play",
    "visible": true,
    "appearance": {
     "action": {
      "treatment": 0,
      "palette": "primary-strong",
      "iconColor": null,
      "containerColor": "{...}",
      "shape": 0,
      "iconOpacityPercent": 100,
      "containerOpacityPercent": 100,
      "innerPaddingHorizontalDp": 12,
      "innerPaddingVerticalDp": 10,
      "outerPaddingStartDp": 4,
      "outerPaddingEndDp": 4,
      "outerPaddingTopDp": 0,
      "outerPaddingBottomDp": 0
     },
     "label": false,
     "glyphSizeDp": 24,
     "containerSizeDp": 56,
     "fillWidth": false
    }
   }
  ],
  "order": [
   "bar.play",
   "bar.shuffle",
   "bar.queue.next",
   "bar.queue.last",
   "...(+1 more)"
  ],
  "barMargins": {}
 },
 "spaceButtonsEvenly": true,
 "alignment": 1
}
```


## 11. Unconfirmed / could not determine

Closed in revision 3: bp3 style and sub style pickers per style (yya, nl0), legacy albumStyle /
albumSubStyle / dataItemSize (no picker; albumSubStyle has no reader at all), header size presets
(no labels; slider only) and the sizeManual/imageSizeManual range 0..1024, backgroundBlurLevel 0..256,
similarAlbumsCount 1..50, topTracksCount 1..30, qk3.position (0 Left, 1 Right), al0.A0 (playlistSort
validation), imageOutline picker labels and ranges, barMargins per buttonType.

Values with no UI label in 16.0.0B8 (no picker reads them; effects documented from code instead):
`buttonType` (am3.d/p), `backgroundProtection` (am3.m), `aboutValueSettings.shape/color/typography`
(qj6.V, u1.d), header `size`/`imageSize` presets 0..3 (k1b.c/b), legacy `albumStyle`, `albumSubStyle`,
`dataItemSize` (nq.z, al0.y, zt2.l).

Still open:
- `am3.f`: which legacy flag (showMoreButton, showFavoriteButton, favoriteAsButton, composerAsButton,
  moreAsButton, splitButtons, hideBackButton, hiddenButtons) sets which override field was not decoded
  branch by branch; inputs and outputs are in sec. 2.1.
- `am3.m`: whether `textColors` is cleared after folding (k1b.a copy mask not decoded) and the exact
  color passed to `am3.l` when actions are recolored.
- Ranges with no check anywhere in the code I read: `landscapeHeaderWidthPercent` outside 25..75 is
  clamped (mo3.a), but `imageHorizontalMargin`, `imageTopMargin`, `imageBottomMargin`, `titleSize`,
  `subtitleSize`, `secondaryInfoSize`, `secondaryTitleSize`, `artistSize`, `dataItemSpacing`,
  `dataItemSizeCustom`, `albumGridColumns`, `albumGridLandscapeColumns`, `glyphSizeDp` and
  `containerSizeDp` were not traced to an editor slider, so their UI ranges are not stated.
- Contents of objects owned by the other agent (k72, t9/x9, jpf, n8f, to0, v1a beyond sec. 7.2).
- Code-only fields (11): genre.headerPlayAction, rj3.icon, rj3.labelPosition, xxc.outlineColor,
  lo0.enabled/color/opacityPercent/thicknessPercent (omitted because they equal defaults),
  v1a.customContainerArgb, v1a.containerColor, v1a.borderThicknessPercent (other agent's object).
