# Now playing: `cover` and `controls` subtrees (Symfonium 16.0.0B8)

Scope: inside the value of preference `now.playing.page.configuration` (bucket `i`, a JSON string),
the objects `portrait.cover`, `portrait.controls`, `landscape.expanded.cover`,
`landscape.expanded.controls` (both orientations share one shape), plus every enum and action id
they use. Top level, `compact`, `chrome`, `background`, `bars`, `auxiliary` and `landscape.layout`
are documented elsewhere; the iconAppearance object, color-source object, typography object and
surface/effect object are documented in the shared-primitives reference (named here, not repeated).

All class names are R8-obfuscated names in the jadx output of the APK for this exact
build. "Wire" class = JSON codec; "model" = the Kotlin data class it builds.

## 1. How this format is parsed (applies to every object below)

The now playing config does NOT use the `st2.u(...)` + `switch` parsers of the rest of the app. Each
object is a descriptor subclass of `bc7` built as
`new X("NowPlayingWire<Name>", "field1\u0001field2...", null, "<type codes>", <tag>)`:

- Field order in the descriptor = the canonical key order the app writes.
- One type-code char per field; `code - 0x20` is a bit set: `1` = JSON `null` accepted,
  `2` = **required** (missing key -> "Required value ... missing" -> the whole document fails),
  `4` = omitted on export when equal to its default, `8` = explicit `null` is an error.
  Bits `>>4` pick a primitive: 1 string, 2 int, 3 long, 4 bool, 5 double, 6 float.
  Fields with no primitive use a child codec (object, list or enum).
- Missing optional fields take the default from the descriptor's `e()` factory. Several defaults
  are not constants but are copied from the built-in default document `rca.a()` (built by
  `mt2.v(false)`); note that this is the **portrait** default even when parsing
  `landscape.expanded`.
- Unknown keys are skipped silently (`bc7.a`: `iS < 0 -> u(); v()`).
- String enums are strict: an unknown string is a decode error (`pd7.a` / `s1a.a` -> `ot2.G`).
  Some `pd7` enums accept extra alias names on read (noted per enum).
- Polymorphic objects (`lines`, icon `sizing`) carry a discriminator key `mode`; it may appear
  anywhere in the object (`rt2.J` peeks ahead).
- After decoding, the whole document goes through the validator `nka.v(tca)` (cover:
  `nka.f` lines ~308-352, controls lines ~356-380, helpers `nka.g/h/k/l/m/n/o/p/q/r`). Any
  violation returns an error and the import is rejected (callers `fha`, `ht9`, `cb3`, `wr9`...;
  on failure the default document `rca.a()` is used with an error code). Ranges below marked
  "validated" come from there; they are hard limits, not clamps.
- Integers are JSON numbers (`jd7.i()`); floats accept any JSON number.

Proof of reading: a script (`cc_check.py` (not included))
walked every `cover` / `controls` object in all 34 files that contain this preference (12 now
playing built-ins, 10 application built-ins, 12 community exports; portrait and landscape) and
checked each object's keys against the descriptor field list: 0 unknown keys and 0 ordering
violations across 68 cover, 68 controls, 3060 button slots, 748 text slots and 2244 text action
slots. Value types match the type codes (e.g. `fontSizeSp` float, `blurRadiusDp` int,
`playingScalePercent` int, `skipAmountSeconds` int). By hand: `cover.presentation`
(`fca`), `cover.interaction` (`xba`) and the button slot (`w9a`) in `nps_internal-modern.json`
have exactly the parser's key order.

`seen` = key appears in at least one of the 37 bundled/community files; `code-only` = parser
accepts it but no file uses it.

## 2. `cover` - wire `tba` NowPlayingWireCover (model `vjd`)

| field | JSON type | allowed values / range | default if missing | meaning | status |
|---|---|---|---|---|---|
| `presentation` | object `CoverPresentation` | see 3 | **required** | artwork look | seen |
| `interaction` | object `CoverInteraction` | see 5 | portrait default interaction from `rca.a()` | gestures on the artwork | seen |
| `slots` | array of `ButtonSlot` | exactly 5, identities in this order: `cover.top-start`, `cover.top-end`, `cover.bottom-end`, `cover.bottom-start`, `cover.center-play` (validated, `nka.c`) | portrait default slots | overlay buttons on the artwork | seen |
| `textSlots` | array of `TextSlot` | exactly 3: `cover-text.1`, `cover-text.2`, `cover-text.3` in order (validated, `nka.f`) | portrait default cover texts | texts drawn over the artwork | seen |

Parser `tba` (list reader `sc7(w9a.k)`, `sc7(hja.k)`), migration pre-pass `fha` (rewrites legacy
`textSlots[].actionSlots[].slot.presentation.iconAppearance.geometry.sizing.mode`
`"released-text-action-scale-percent"` to `"layout-scale-percent"`, `x0a` case 10).

## 3. `cover.presentation` - wire `fca` NowPlayingWireCoverPresentation (model `gca`)

| field | JSON type | allowed values / range | default | meaning (app label) | status |
|---|---|---|---|---|---|
| `layout` | object `CoverLayout` (4.1) | | **required** | style, vertical position, margins | seen |
| `shape` | object `CoverShape` (4.2) | | portrait default: both `{"source":"custom","customCorners":6/6/6/6}` | artwork corner shape when idle / playing ("Cover Art Rounded Percent") | seen |
| `preferAnimated` | bool | | `true` | "Prefer animated artwork" | seen |
| `lyricsProtectionPercent` | int | 0..100 (validated) | `0` | "Lyrics over cover protection" | seen |
| `rotation` | enum `CoverRotation` | see 10.1 | `"disabled"` | "Rotation animation when playing" | seen |
| `noCrop` | bool | | `false` | "Do not crop cover art" | seen |
| `dropShadow` | bool | | `false` | "Show drop shadow" | seen |
| `changeAnimation` | bool | | `true` | "Transition effect on track change" | seen |
| `overlay` | object `CoverOverlayRegions` (4.3) | | all four regions at region defaults | color/blur gradient overlays on the artwork | seen (community only) |
| `sideOverlay` | object `CoverSideRegions` (4.4) | each region's `metadataProfile` must be `"MODERN"` (validated) | both regions at defaults | left/right edge overlays | **code-only** |
| `playingScalePercent` | int | 50..150 (validated) | `100` | "Scale when playing" (artwork scale while playing) | seen (community only) |
| `imageVerticalAlignment` | enum `VerticalAlignment` | `top`, `center`, `bottom` | `"center"` | "Image vertical alignment" (image placement inside the cover box) | seen (community only) |
| `outline` | object `ArtworkOutline` (4.5) | | `{"enabled":false,...}` | artwork outline stroke | **code-only** |

Codecs: `layout` `yba.k`, `shape` `jca.k`, `rotation` `hca.f`, `overlay` `zba.a` (wraps `cca.k`),
`sideOverlay` `kca.a` (wraps `lca`), `imageVerticalAlignment` `oka.f`, `outline` `ko0.k`.
Validation also checks `layout.margins` (0..128 each), both shapes' `customCorners` (0..50 each,
`eu2.x` -> `eu2.t`), `outline.color` source in the FOREGROUND subset, `outline.opacityPercent` and
`outline.thicknessPercent` 0..100.

## 4. Children of `cover.presentation`

### 4.1 `layout` - wire `yba` NowPlayingWireCoverLayout (model `rq8`)

| field | type | values / range | default | meaning | status |
|---|---|---|---|---|---|
| `style` | enum `CoverStyle` (10.2) | `hidden`, `visible`, `fill-size` | `"visible"` | "Cover art style" | seen |
| `position` | enum `CoverPosition` (10.3) | `top`, `bottom`, `center` | `"top"` | "Cover art vertical alignment" | seen |
| `margins` | object `Margins` | | **required** | space around the artwork ("Cover Art Margin(s)") | seen |

### 4.1a `Margins` - wire `yfa` NowPlayingWireMargins (model `zfa`), used by cover layout, text layouts, controls layout, main controls

| field | type | range | default | status |
|---|---|---|---|---|
| `horizontalDp` | int | 0..128 (validated `nka.h`) | **required** | seen |
| `topDp` | int | 0..128 | **required** | seen |
| `bottomDp` | int | 0..128 | **required** | seen |

### 4.2 `shape` - wire `jca` NowPlayingWireCoverShape (model `bhf`)

| field | type | default | meaning | status |
|---|---|---|---|---|
| `idle` | `IconShape` | portrait default | artwork shape while paused | seen |
| `playing` | `IconShape` | portrait default | artwork shape while playing | seen |

`IconShape` = wire `yda` NowPlayingWireIconShape `{ "source": <ShapeSource>, "customCorners": <Corners or null> }`;
`source` **required** (enum 10.20, 38 values; seen for cover: `custom`, `round`, `square`,
`material-cookie-12`); `customCorners` nullable, wire `sba`
`{topStartPercent, topEndPercent, bottomEndPercent, bottomStartPercent}` ints, each default 6,
each 0..50 (validated). Shared type; the shared-primitives reference documents rendering.

### 4.3 `overlay` - wire `cca` NowPlayingWireCoverOverlayRegions (model `dm3`)

| field | type | label | status |
|---|---|---|---|
| `full` | `CoverOverlayRegion` | whole artwork | seen |
| `top` | `CoverOverlayRegion` | top gradient | seen |
| `bottom` | `CoverOverlayRegion` | bottom gradient | seen |
| `underSlots` | `CoverOverlayRegion` | "Under metadata" (behind cover texts/buttons) | seen |

### 4.3a `CoverOverlayRegion` - wire `aca` NowPlayingWireCoverOverlayRegion (model `bca`, resolved `to0`)

| field | type | range | default | meaning | status |
|---|---|---|---|---|---|
| `enabled` | bool | | `false` | region on/off | seen |
| `color` | color-source object (codec `iaa.e`) | source must be in the DETAIL subset (`u82.I`, validated `fo4.C`); also accepts legacy numeric color ids (`no7.G`) | `{"source":"automatic"}` | overlay color | seen |
| `opacityPercent` | int | 0..100 | `68` | | seen |
| `fadeExtentPercent` | int | 0..100 | `45` | "Coverage" | seen |
| `blurEnabled` | bool | | `false` | | seen |
| `blurRadiusDp` | int | 0..80 (validated) | `24` | "Blur strength" | seen |
| `metadataProfile` | enum `MetadataProfile` (10.5): `MODERN`, `LEGACY_LINEAR`, `LEGACY_GRADIENT` (upper case) | read by `oo0.b` | `"MODERN"` | gradient profile; must be `MODERN` under `sideOverlay` | **code-only** |

DETAIL subset (`u82.I`, color sources): `automatic`, `custom`, `theme-surface`,
`theme-surface-container-low`, `theme-inverse-surface`, `theme-primary`, `theme-secondary`,
`theme-tertiary`, `theme-primary-container`, `theme-secondary-container`,
`theme-tertiary-container`, `artwork-background`, `artwork-accent`, `artwork-complement`,
`artwork-primary`, `artwork-secondary`, `app-surface-foreground`, `neutral`,
`artwork-foreground`, `page-theme`, `page-background`.

### 4.4 `sideOverlay` - wire `lca` NowPlayingWireCoverSideRegions (model `lp0`) - code-only

| field | type | default | status |
|---|---|---|---|
| `left` | `CoverOverlayRegion` | region defaults | code-only |
| `right` | `CoverOverlayRegion` | region defaults | code-only |

### 4.5 `outline` - wire `ko0` ArtworkOutlineConfiguration (model `lo0`) - code-only

| field | type | range | default | status |
|---|---|---|---|---|
| `enabled` | bool | | `false` | code-only |
| `color` | color-source object (codec `w9.A`) | FOREGROUND subset (validated) | `{"source":"automatic"}` | code-only |
| `opacityPercent` | int | 0..100 | `100` | code-only |
| `thicknessPercent` | int | 0..100 | `50` | code-only |

All four are omitted on export when default.

## 5. `cover.interaction` - wire `xba` NowPlayingWireCoverInteraction (model `kyf`)

| field | type | values | default | label | status |
|---|---|---|---|---|---|
| `horizontalSwipe` | enum `CoverSwipe` (10.6, codec `pca.e`) | `cover-swipe.none`, `cover-swipe.change-track` | `"cover-swipe.change-track"` | "Horizontal gesture" | seen |
| `tap` | enum `CoverGesture` (10.7, codec `wba.e`) | 21 ids | `"cover-gesture.play-pause"` | "Tap action" | seen |
| `doubleTap` | enum `CoverGesture` | 21 ids | `"cover-gesture.forward-30"` | "Double tap action" | seen |
| `longPress` | enum `CoverGesture` | 21 ids | `"cover-gesture.seek-start"` | "Long press action" | seen |

All four are type code `(` = explicit `null` is an error. Any gesture id is accepted on any of
the three gesture keys.

## 6. Button slot - wire `w9a` NowPlayingWireButtonSlot (model `x9a`)

Used by: `cover.slots[]`, `controls.main.slots[].slot`, `cover/controls.textSlots[].actionSlots[].slot`,
and (other agent's areas) `bars.bottom.slots[]` (`u9a` -> `sc7(w9a.k)`), `bars.top.slots[].slot`
(`rja` -> `kka` `{slot, side}`), compact text lines `actionSlots` (`hba` -> `oia`). The compact
player's controls use a different class (`cba`, integer identity, see 9.4).

| field | type | values | default | meaning | status |
|---|---|---|---|---|---|
| `identity` | string, slot id (codec `fda.e`, list `wx9.a`) | one of the slot ids in 9.1; must equal the expected id for its array position | **required**, non-null | which slot this is | seen |
| `action` | string, action id (codec `fia.e` = `nu9` + `i1a` + `wu9`) | see placement rules below and 9.2 | **required**, non-null | what the button does | seen |
| `presentation` | object `SlotPresentation` | | **required** | | seen |
| `visibility` | enum `Visibility` (10.8) | `visible`, `hidden`, `when-available` | **required** | | seen |
| `useAvailableSpace` | bool | `true` only allowed on `main.*` and `bottom.*` slots (validated) | `false` (omitted when false) | "Use available space": slot grows to fill free width | seen (main slots in community) |

Placement rules (validator `nka.g`):

- `cover.center-play` action must be exactly `main.play-pause`.
- `main.1`..`main.7`: action must be a `main.*` id (enum `i1a`).
- every other slot (`cover.*` corners, `*-text.N.icon.M`, `top.N`, `bottom.N`): action must be a
  `button.*` id (enum `nu9`). `compact.*` ids parse but fail validation here.
- `actionPresentation` (10.9) rules (`w5b.g`/`w5b.J`, `nka.l`):
  `"queue-chevron"` only with `button.queue`; `"spacer"` only with an action ending in `.none`;
  a `visible` slot whose action is `button.none`/`main.none` MUST use `"spacer"`; `"spacer"` is
  only allowed with `visibility: "visible"`. So: an unused slot is `{"action":"button.none",
  "visibility":"hidden"}`, a reserved empty gap is `{"action":"button.none",
  "visibility":"visible", "actionPresentation":"spacer"}`.
- Icon sizing per slot kind (`presentation.iconAppearance.geometry.sizing`, a polymorphic object
  on key `mode`, reader `cea`): see 6.2.

### 6.1 `SlotPresentation` - wire `gia` NowPlayingWireSlotPresentation (model `hia`)

| field | type | values | default | status |
|---|---|---|---|---|
| `actionPresentation` | enum (10.9) | `default`, `queue-chevron`, `spacer`; alias `primary` -> `default` on read | `"default"` | seen (`default`, `spacer`) |
| `iconAppearance` | iconAppearance object (wire `jda` NowPlayingWireIconAppearance, full spec in section 8A) | | **required** | seen |

`iconAppearance` is validated with a context (`eu2.u(kda, path, rea)`): `cover.center-play` ->
`rea.STATIC_LOGICAL`; other `cover.*` slots -> `rea.COVER_CORNER`; all main, text-icon and bar
slots -> `rea.ACTION_LOGICAL`. The same context is used when the migration pass rewrites it
(`ov5.e`). The shared-primitives reference owns what each context allows.

### 6.2 Icon sizing allowed per slot kind (validator `nka.g`, reader `cea`)

`sizing` modes (wire classes): `fixed` (`fea`, no fields), `target-dp` (`mea`: `dp` int
required, `explicitPadding` bool default false), `main` (`kea`: `source` enum 10.19 required,
`customDp` int default 28, `releasedProtectedPaint` bool default false, `explicitPadding` bool
default false), `layout-scale-percent` (`iea`: `percent` int default 90), `layout-dp` (`gea`:
`dp` int required), `bar-scale-percent` (`dea`: `percent` int required).

| slot kind | allowed `mode` | range (validated) | seen |
|---|---|---|---|
| `cover.center-play` | `fixed` only | - | `fixed` |
| `cover.top-start/top-end/bottom-end/bottom-start` | `target-dp` only, `explicitPadding` must be false | `dp` 24..64 | `target-dp`, dp 48 |
| `main.1`..`main.7` | `main` only | `customDp` 16..256 (checked whatever `source` is) | `main` |
| `control-text.N.icon.M`, `cover-text.N.icon.M` | `layout-scale-percent` only | `percent` 50..500 | `layout-scale-percent` |
| `top.N`, `bottom.N` (other agent) | `fixed` or `bar-scale-percent` | `percent` 50..150 | |
| compact slots (other agent) | `target-dp` | 24..128 (min 12 with `explicitPadding`) | |

For `target-dp` with `explicitPadding: true` the lower bound drops to 12 (`nka.b`), but cover
corners reject `explicitPadding: true` outright.

## 7. `controls` - wire `oba` NowPlayingWireControls (model `gh9`)

| field | type | values | default | status |
|---|---|---|---|---|
| `layout` | `ControlsLayout` (7.1) | | **required** | seen |
| `main` | `MainControls` (7.2) | | portrait default main controls | seen |
| `textSlots` | array of `TextSlot` (8) | exactly 8: `control-text.1`..`control-text.8` in order (validated) | portrait default texts | seen |

### 7.1 `controls.layout` - wire `pba` NowPlayingWireControlsLayout (model `eg7`)

| field | type | values / range | default | label | status |
|---|---|---|---|---|---|
| `hidden` | bool | | `false` | "Hide controls and information" | seen |
| `order` | array of `ControlsRow` strings (10.18, codec `mba.f`) | any subset of the 15 row ids, **no duplicates** (validated). A row id left out is simply not placed (built-ins omit e.g. `audiobook-progress`, `top-bar`) | **required** | "Row order" | seen |
| `margins` | `Margins` | 0..128 each | **required** | "Controls Margin(s)" | seen |
| `rowAlignment` | enum `RowAlignment` (10.17) | `top`, `bottom`, `center`, `space-between`, `space-evenly` | **required** | "Row vertical alignment" | seen |
| `surface` | surface/effect object (codec `lia.d`; shared-primitives reference; seen shapes `{"kind":"none","transparencyPercent":35}` and `kind` `blur`/`glass`/`solid` with `settings`) | | portrait default (`n8f` kind none, transparency 35) | "Controls and information overlay" | seen |

Keys seen under `controls.layout.surface` (all belong to the shared surface/effect object,
listed only so the path is accounted for): `kind`, `transparencyPercent`, `settings`,
`settings.cornerRadiusDp`, `settings.blur.{appearance, grainPercent}`,
`settings.glass.{appearance, preset, depthPercent, dispersionPercent, edgeSoftnessDp,
highlightsPercent, refractionPercent}`, `appearance.{blurRadiusDp, saturationPercent,
transparencyPercent, tint.{colorSource, customArgb, opacityMode, opacityPercent}}`.
Top bar slots wrap a button slot as `{slot, side}` (`kka`; `side` is a `HorizontalAlignment`,
other agent).

The `fha` migration pass also rewrites a legacy flat `controls.layout` background into `surface`
(`f(kydVar, str + ".controls.layout", set2)`); owned by the shared-primitives reference.

### 7.2 `controls.main` - wire `rfa` NowPlayingWireMainControls (model `a50`)

| field | type | values / range | default | label | status |
|---|---|---|---|---|---|
| `style` | enum `MainStyle` (10.15) | `hidden`, `visible` | `"visible"` | "Control button bar style" | seen |
| `margins` | `Margins` | 0..128 each | `{8,8,8}` | "Control button margin(s)" | seen |
| `alignment` | enum `HorizontalAlignment` (10.12) | only `center`, `start`, `end` pass validation (`space-evenly`, `space-between` parse but are rejected) | `"center"` | "Icon Horizontal Alignment" | seen (`center`) |
| `spacing` | enum `MainSpacing` (10.16) | 6 values | `"size-weighted-packed"` | "Icon Spacing" | seen (3 of 6) |
| `verticalFillSpace` | bool | | `true` | "Center in remaining space" | seen |
| `slots` | array of `MainSlot` | exactly 7: `main.1`..`main.7` in order (validated) | portrait default (`skip-previous, replay-10, play-pause, forward-30, skip-next, none, none`) | "Icons" | seen |

### 7.3 `MainSlot` - wire `wfa` NowPlayingWireMainSlot (model `xfa`)

| field | type | range | default | meaning | status |
|---|---|---|---|---|---|
| `slot` | `ButtonSlot` (6) | action must be `main.*`; sizing mode `main` | **required** | the button | seen |
| `skipAmountSeconds` | int | not validated on import; editor offers 1..300 (`j22`, `k27(1,300)`) | `30` | "Icon N skip amount": seconds jumped by `main.rewind` ("Back (X s)") and `main.forward` ("Forward (X s)"); the editor shows it only for those two actions | seen (10, 30) |

Play button options live in the slot's `iconAppearance.geometry.sizing` with `mode: "main"`:
`source` (10.19, e.g. `extra-large` on the built-in play button) and `customDp` (16..256, used
when `source` is `custom`), plus the general iconAppearance fields (shared reference).

## 8. Text slot - wire `hja` NowPlayingWireTextSlot (model `ija`)

Used by `cover.textSlots[]` and `controls.textSlots[]`.

| field | type | values | default | status |
|---|---|---|---|---|
| `identity` | string (codec `kja.e` = `nv9` + `dw9`) | `control-text.1..8` or `cover-text.1..3`, matching array position | **required**, non-null | seen |
| `text` | `Text` (8.1) | | **required** | seen |
| `actionSlots` | array of `TextActionSlot` (8.8) | exactly 3, identities `<textSlot>.icon.1`, `.icon.2`, `.icon.3` in order (validated `nka.r`) | **required** | seen |

### 8.1 `Text` - wire `mia` NowPlayingWireText (model `nia`)

| field | type | values | default | label | status |
|---|---|---|---|---|---|
| `source` | enum `TextSource` (10.13) | 24 values | **required** | "Displayed text" / "Text N" | seen (10 of 24) |
| `content` | `TextContent` (8.2) | | **required** | | seen |
| `typography` | typography object (wire `nja` NowPlayingWireTextTypography: `fontFamilyRole` req, `fontSizeSp` float req, `fontWeight` int req, `italic`, `lineHeightPercent` nullable, `letterSpacingPercent` nullable; shared-primitives reference) | validated `nka.t`: size 6..110, weight 100..900 multiple of 100 | **required** | "Text N font ..." | seen |
| `layout` | `TextLayout` (8.4) | | **required** | | seen |
| `appearance` | `TextAppearance` (8.6) | | color automatic, opacity 100 | "Text appearance" | seen |
| `background` | `TextBackground` (8.7) | | treatment disabled, palette current, shape rounded, container 65 %, padding 8/4 (`sia.c`) | "Text N overlay" / "Text background" | seen |

### 8.2 `TextContent` - wire `via` NowPlayingWireTextContent (model `wia`)

| field | type | values | default | label | status |
|---|---|---|---|---|---|
| `customText` | string | Symfonium string template (see below) | **required** (may be `""`) | "String Template" | seen |
| `clickAction` | enum `TextAction` (10.11, codec `n5a.e`) | 52 ids minus 2 forbidden | `"text.none"` | tap action | seen |
| `longClickAction` | enum `TextAction` | same | `"text.none"` | long press action | seen |
| `lyrics` | `LyricTextOptions` (8.3) | | `{animate:false, hold:false, upcomingColor:automatic}` (omitted when default) | "Lyrics appearance" | seen |
| `itemActions` | array of `TextItemActions` or `null` | controls text only (cover text: must be absent/null, validated `nka.i`) | `null` | per-split "Tap action (N)" / "Long press action (N)" | seen |
| `usePerSplitActions` | bool or `null` | controls text only (cover text: must be absent/null) | `null` | "Use per-split actions" | seen |

- `clickAction`, `longClickAction` and every `itemActions[]` action must NOT be
  `text.cycle-additional-info` or `text.open-additional-info-context` (validated `nka.o`, set
  `nka.j`).
- `customText` holds a Symfonium custom string template (documented in the template reference).
  Real values from the built-ins: `"%title%"`, `"%album% {(%year%)}"`,
  `"{(%composer|composer!=artist%)\\n}%artist%"` (JSON-escaped), and
  `"%player.position%\\t%format%\\t%player.duration%"`. The editor shows the template only when
  `source` is `custom` (`bf1`, `jb2.X`); built-ins keep stale templates on other sources.
- Per-split actions: when `source` is `custom` and `usePerSplitActions` is `true`, the template is
  split on the literal two-character sequence `\t` (JSON `"\\t"`) outside `{...}` blocks
  (`ahf.h`/`ahf.g`, regex `\{([^{}]+)\}`, separator `"\\t"`); split part `i` uses
  `itemActions[i]` (`iw4.J/k/d0`). `wia.b()` returns the list only when `usePerSplitActions` is
  true; a missing list then means "no item actions".

### 8.3 `lyrics` - wire `ofa` NowPlayingWireLyricTextOptions (model `pfa`)

| field | type | default | label | status |
|---|---|---|---|---|
| `animate` | bool | `false` | "Animate words and syllables" | seen |
| `hold` | bool | `false` | "Keep during gaps" | seen |
| `upcomingColor` | color-source object (codec `kaa.e`, FOREGROUND subset, validated) | `{"source":"automatic"}` | "Upcoming text color" | seen |

Meaningful for the `lyrics-current*` sources and lyrics template fields.

### 8.3a `TextItemActions` - wire `k6a` NowPlayingTextItemActions (model `l6a`)

| field | type | default | status |
|---|---|---|---|
| `clickAction` | `TextAction` | **required** | seen |
| `longClickAction` | `TextAction` | **required** | seen |

### 8.4 `TextLayout` - wire `zia` NowPlayingWireTextLayout (model `aja`)

| field | type | values / range | default | label | status |
|---|---|---|---|---|---|
| `horizontalAlignment` | enum (10.12) | `center`, `start`, `end`, `space-evenly`, `space-between` (all allowed) | **required** | "Text N horizontal alignment" (`space-*` spread `\t` split parts) | seen (all 5) |
| `verticalAlignment` | enum (10.4) | `top`, `center`, `bottom` | `"top"` | "Text N vertical alignment" | seen |
| `margins` | `Margins` | 0..128 each | **required** | "Margins" | seen |
| `overflow` | enum `TextOverflow` (10.14) | `clip`, `ellipsis`, `marquee`, `scroll`; `scroll` is rejected in cover text slots (validated `nka.n`, `z=false`) | **required** | "Overflow" / "Text N ellipsis" | seen (all 4) |
| `lines` | `TextLines` (8.5) | | **required** | "Lines" | seen |

### 8.5 `TextLines` - polymorphic on `mode` (reader `bja.c`, writer `p69.r`, model `dja`)

| `mode` | class | fields | label |
|---|---|---|---|
| `"exact"` | `eja` NowPlayingWireTextLines.Exact | `count` int **required** | "N (Always)" |
| `"at-most"` | `cja` NowPlayingWireTextLines.AtMost | `count` int **required** | "N (At most)" |

`count` 1..4 (validated `nka.n`). Example: `{"mode":"exact","count":1}`. Both seen.

### 8.6 `TextAppearance` - wire `qia` NowPlayingWireTextAppearance (model `o90`)

| field | type | range | default | label | status |
|---|---|---|---|---|---|
| `color` | color-source object (codec `kaa.e`) | FOREGROUND subset, `customArgb` must be fully opaque (alpha 255) | `{"source":"automatic"}` | "Text N color" | seen |
| `opacityPercent` | int | 0..100 | `100` | "Text N opacity" (paused) | seen |
| `playingOpacityPercent` | int or null | 0..100 | `null` (= `opacityPercent`) | "Text N opacity when playing" | seen |
| `playingFadePercent` | int or null | 0..100 | `null` (= min(playing/paused, 1)) | fade factor while playing (`km2.R`) | seen |

FOREGROUND subset (`u82.C`): `automatic`, `custom`, `primary`, `contrasted-with-surface`,
`fixed-tertiary-container`, `theme-primary`, `theme-secondary`, `theme-tertiary`,
`theme-primary-container`, `theme-secondary-container`, `theme-tertiary-container`,
`app-surface-foreground`, `neutral`, `artwork-accent`, `artwork-complement`, `artwork-primary`,
`artwork-secondary`, `artwork-background`, `artwork-foreground`. The `kaa` reader also accepts the
legacy names `secondary` -> `theme-secondary`, `tertiary` -> `theme-tertiary` (`laa.a`).

### 8.7 `TextBackground` - wire `ria` NowPlayingWireTextBackground (model `sia`)

| field | type | default | status |
|---|---|---|---|
| `appearance` | overlay appearance object (wire `cga` NowPlayingWireOverlayAppearance, model `dga`) | **required** | seen |
| `padding` | wire `tia` `{horizontalDp: int default 8, verticalDp: int required}`, each 0..64 (validated `nka.q`) | **required** | seen |

`cga` fields (shared type; listed so the call site is complete): `treatment` **required** (10.21),
`palette` `{source (bo2.OVERLAY palette subset, default "current"), customContainerArgb}` (wire
`ega`), `shape` **required** `{source (10.22), customCorners}` (wire `gga`),
`containerOpacityPercent` int default 65, `containerColor` nullable color (FOREGROUND),
`borderColor` nullable color (FOREGROUND), `borderOpacityPercent` default 100,
`borderThicknessPercent` default 50 (**code-only**), `enabledTreatment` default = `treatment`
or `filled` when `treatment` is `disabled`; `enabledTreatment` must not be `disabled`
(validated `eu2.w`). All percents 0..100.

### 8.8 `TextActionSlot` - wire `oia` NowPlayingWireTextActionSlot (model `pia`)

| field | type | values | default | label | status |
|---|---|---|---|---|---|
| `slot` | `ButtonSlot` | action `button.*`; sizing `layout-scale-percent` 50..500 | **required** | "Text N icon M action" | seen |
| `alignment` | enum (10.12) | only `start` or `end` pass validation | `"end"` | "Text N icon M position" | seen |

## 8A. Slot presentation and `iconAppearance` (NowPlayingWire button appearance)

This is the now playing form of a button's appearance. It is a different object from the
bucket-`d` action appearance (`x9`). It appears as:

| JSON path | context passed to validator `eu2.u` / normalizer `vea.a` |
|---|---|
| `cover.slots[i].presentation.iconAppearance` for `cover.center-play` | `rea.STATIC_LOGICAL` |
| `cover.slots[i].presentation.iconAppearance` for the 4 corners | `rea.COVER_CORNER` |
| `controls.main.slots[].slot.presentation.iconAppearance` | `rea.ACTION_LOGICAL` |
| `cover/controls.textSlots[].actionSlots[].slot.presentation.iconAppearance` | `rea.ACTION_LOGICAL` |
| `bars.top.slots[].slot...`, `bars.bottom.slots[]...` (other agent) | `rea.ACTION_LOGICAL` |
| `compact.controls.slots[].presentation.iconAppearance` (other agent) | `rea.ACTION_LOGICAL` (`nka.v`) |
| `compact.text.title/subtitle.actionSlots[].slot...` (other agent) | `rea.ACTION_LOGICAL` |
| `compact.artwork.playIconAppearance` (other agent; bare iconAppearance, no `presentation` wrapper) | `rea.STATIC_LOGICAL` (`fha` line 137, `rea.A`) |

The `presentation` wrapper is `SlotPresentation` (6.1): `{actionPresentation, iconAppearance}`.
The whole document is checked per slot by `nka.l` (actionPresentation rules) and then by
`eu2.u(kda, path, context)`. Slot-kind sizing limits from 6.2 apply on top of the general ones
below.

### 8A.1 `iconAppearance` - wire `jda` NowPlayingWireIconAppearance (model `kda`)

| field | JSON type | allowed values / range | default if missing | meaning (label) | status |
|---|---|---|---|---|---|
| `active` | object `ActiveIconAppearance` (8A.2) | | all fields `null` | "Active appearance": overrides used while a stateful action is on (list in 9.2) | seen |
| `activeStateMarker` | bool | | `true` | state marker drawn for the active (on) state | seen |
| `inactiveStateMarker` | bool | | `false` | state marker drawn for the inactive (off) state | seen |
| `iconColor` | color-source object or `null` (codec `gaa.e`) | ICON subset (below); `customArgb` set if and only if `source` is `custom` (`du2.t`); `customArgb` opaque | `null` (= take the color from `palette`) | icon color override | seen |
| `containerColor` | color-source object or `null` (codec `haa.e`) | ACTIVE_ICON subset (below), same custom rule | `null` | container color override | seen |
| `treatment` | enum `IconTreatment` (10.21 values: `disabled`, `filled`, `outline`, `filled-outline`) | | **required** | "Container": no container, filled, outline, filled + outline | seen (all 4 across files) |
| `palette` | object `IconPalette` (8A.3) | | **required** | "Color palette" | seen |
| `geometry` | object `IconGeometry` (8A.4) | | **required** | shape, paddings, size | seen |
| `opacity` | object `IconOpacity` (8A.6) | | **required** | paused opacities | seen |
| `borderColor` | color-source object or `null` (codec `kaa.e`) | FOREGROUND subset (8.6) | `null` (omitted) | "Border color" (used by outline treatments) | seen |
| `borderOpacityPercent` | int | 0..100 | `100` (omitted when default) | "Border opacity" | seen |
| `borderThicknessPercent` | int | 0..100 | `50` (omitted when default) | "Border thickness" | **code-only** |
| `content` | enum `IconContent` (8A.8) | `icon`, `icon-label`, `label` | `"icon"` (omitted when default) | "Content": icon only, "Icon + label", "Label only" | seen (`icon-label` in bottom bar, `label` in main controls) |
| `labelPosition` | enum `LabelPosition` (8A.8) or `null` | `start`, `end`, `above`, `below` | `null` (layout default) | "Label position" | **code-only** |
| `playing` | object `IconPlayback` (8A.7) | shape depends on context | `{}` | appearance while playing | seen |
| `labelAppearance` | object `LabelAppearance` (8A.9) | | derived: when `content` is `icon` the empty default (`qa.E`), else computed from opacities (`ja5.w`) | label text style | seen (main controls) |

Color subsets (`u82`, color-source object itself is documented in the shared reference):

- ACTIVE_ICON (`u82.E`, used by `containerColor`, `active.containerColor`; fallback
  `player-primary`): `player-primary`, `custom`, `theme-primary`, `theme-secondary`,
  `theme-tertiary`, `theme-primary-container`, `theme-secondary-container`,
  `theme-tertiary-container`, `app-surface-foreground`, `neutral`, `artwork-accent`,
  `artwork-complement`, `artwork-primary`, `artwork-secondary`, `artwork-background`,
  `artwork-foreground`.
- ICON (`u82.F`, used by `iconColor`, `active.iconColor`): ACTIVE_ICON plus `cutout`
  ("Cutout": the icon is punched out of the container).
- Read aliases: `theme-neutral` -> `app-surface-foreground` (`laa.b`); the `active.*` colors
  (codecs `baa`/`caa`, `laa.c`) also accept `automatic`, which must have `customArgb: null`
  (`du2.u`).

### 8A.2 `active` - wire `f9a` NowPlayingWireActiveIconAppearance (model `q14`)

Every field is nullable; `null` = same as the inactive appearance ("Same as inactive").

| field | type | range | status |
|---|---|---|---|
| `treatment` | `IconTreatment` or null | | seen (`filled-outline`) |
| `palette` | `IconPalette` or null | ICON palette subset | seen |
| `iconColor` | color or null (codec `baa.e`) | ICON subset or `automatic` | seen |
| `containerColor` | color or null (codec `caa.e`) | ACTIVE_ICON subset or `automatic` | seen |
| `shape` | `IconShape` (4.2) or null | corners 0..50 | seen |
| `iconOpacityPercent` | int or null | 0..100 | seen (null) |
| `containerOpacityPercent` | int or null | 0..100 | seen (null) |
| `borderColor` | color or null (`kaa.e`) | FOREGROUND subset | seen |
| `borderOpacityPercent` | int or null | 0..100 | seen |
| `borderThicknessPercent` | int or null | 0..100 | **code-only** |

`borderColor`, `borderOpacityPercent`, `borderThicknessPercent` are omitted on export when null.

### 8A.3 `palette` - wire `oda` NowPlayingWireIconPaletteSelection (model `pda`)

| field | type | range | default | status |
|---|---|---|---|---|
| `source` | string, palette id (codec `qda.d` over `bo2.ICON`) | ICON palette subset below | **required**, non-null | seen |
| `customIconArgb` | int or null | opaque ARGB (alpha 255, `nka.j`) | `null` | seen |
| `customContainerArgb` | int or null | opaque ARGB | `null` | seen |

ICON palette subset (`bo2.ICON`, enum `wn2`; default `automatic-tonal`): `neutral-tonal`,
`neutral-strong`, `primary-tonal`, `primary-strong`, `secondary-tonal`, `secondary-strong`,
`tertiary-tonal`, `tertiary-strong`, `artwork-accent-tonal`, `artwork-accent-strong`,
`artwork-background`, `custom` (uses the two custom ARGB fields), `automatic-tonal`,
`automatic-strong`, `player-primary`, `protection`, `legacy-tertiary`, `monochrome`. The other
`wn2` constants (`current`, `default`, `legacy-primary`, `none`) are not accepted here.

### 8A.4 `geometry` - wire `lda` NowPlayingWireIconGeometry (model `mda`)

| field | type | range (validated `eu2.u`) | default | meaning (label) | status |
|---|---|---|---|---|---|
| `shape` | `IconShape` (4.2: `source` enum 10.20 + nullable `customCorners`) | corners 0..50 | `{"source":"round"}` | container shape | seen |
| `visualPadding` | `VisualPadding` (8A.5) | 0..128 each | **required**, non-null | "Outer start/end padding" or "Outer horizontal/vertical padding" | seen |
| `shapePaddingHorizontalDp` | int | 0..128 | **required** | "Padding" between icon and container edge | seen |
| `shapePaddingVerticalDp` | int | 0..128 | **required** | same, vertical | seen |
| `sizing` | `IconSizing`, polymorphic on `mode` (reader `cea`, writer `p69.q`) | see 6.2 and below | **required** | "Icon size" / "Icon scale" | seen |

General sizing limits (any slot; 6.2 narrows them per slot kind):

| `mode` | wire class | fields | general range |
|---|---|---|---|
| `fixed` | (`fea`, no fields) | - | - |
| `target-dp` | `mea` TargetDp | `dp` int required; `explicitPadding` bool default false | `dp` 16..256 (12..256 with `explicitPadding`) |
| `layout-dp` | `gea` LayoutDp | `dp` int required | 16..256 (code-only mode) |
| `main` | `kea` Main | `source` (10.19) required; `customDp` int default 28; `releasedProtectedPaint` bool default false; `explicitPadding` bool default false | `customDp` 16..256; `releasedProtectedPaint` and `explicitPadding` may not both be true |
| `layout-scale-percent` | `iea` LayoutScalePercent | `percent` int default 90 | 10..500 |
| `bar-scale-percent` | `dea` BarScalePercent | `percent` int required | 50..150 |

Seen modes: `fixed`, `target-dp`, `main`, `layout-scale-percent`, `bar-scale-percent`.
Seen sizing fields: `dp`, `explicitPadding`, `percent`, `source`, `customDp`,
`releasedProtectedPaint`.

### 8A.5 `visualPadding` - codec `w9.y` (reads keys `startDp`, `endDp`, `horizontalDp`, `verticalDp`; models `tea` / `sea`)

Two mutually exclusive forms, chosen by which keys are present (if `horizontalDp` or
`verticalDp` is present the second form is used and both are required; otherwise `startDp`
and `endDp` are both required):

| form | keys | where allowed (validated) | status |
|---|---|---|---|
| start/end | `{"startDp": int, "endDp": int}` | every context except `COVER_CORNER` | seen |
| horizontal/vertical | `{"horizontalDp": int, "verticalDp": int}` | `COVER_CORNER` only (the 4 cover corner slots) | seen |

Each value 0..128. Meaning: outer padding outside the container (start/end for row items,
symmetric for cover corners).

### 8A.6 `opacity` - wire `nda` NowPlayingWireIconOpacity (model `qvc`)

| field | type | range | default | label | status |
|---|---|---|---|---|---|
| `iconPercent` | int | 0..100 | **required** | icon opacity (paused) | seen |
| `containerPercent` | int | 0..100 | **required** | "Background opacity when paused" | seen |

### 8A.7 `playing` - codec `xda.a` (reads as `tda`; models `vda` / `sda` / `uda`)

Read always as `{iconOpacityPercent?, containerOpacityPercent?, shape?}` (all nullable,
NowPlayingWireIconPlayback.CoverCorner `tda`); the context-aware normalizer `vea.a` then keeps
only what the context supports and the writer emits:

| context | written form | fields | status |
|---|---|---|---|
| `STATIC_LOGICAL` (center play, compact artwork play) | `{}` (`vda`), usually omitted | none | seen (omitted) |
| `ACTION_LOGICAL` (main, text icons, bars, compact) | `{"shape": IconShape or null}` (`sda`, wire `rda` ActionMutable) | `shape`: container shape while playing ("Custom corners when playing") | seen |
| `COVER_CORNER` (4 cover corners) | `{"iconOpacityPercent", "containerOpacityPercent", "shape"}` (`uda`) | opacities 0..100 while playing ("Background opacity when playing"), shape | seen |

For non-COVER_CORNER contexts, `vea.a` (smali only) also inspects a read
`playing.iconOpacityPercent` when `content` is not `icon` (it feeds the derived
`labelAppearance` via `ja5.w`) and reports error 9 for a value outside 0..100; the exact
branch conditions were read from smali and are partly unconfirmed.

### 8A.8 Enums of iconAppearance

`IconContent` - `a9a.f` over `b9a`: `icon` ICON (default) | `icon-label` ICON_LABEL ("Icon +
label") | `label` LABEL ("Label only"). All seen.

`LabelPosition` - `d9a.f` over `e9a`: `start` START | `end` END | `above` ABOVE | `below`
BELOW. All code-only.

`IconTreatment` - `kba.f` over `lba`: `disabled` | `filled` | `outline` | `filled-outline`.

`IconSizing.mode` - `cea`: `bar-scale-percent`, `fixed`, `layout-dp`, `layout-scale-percent`,
`main`, `target-dp` (legacy read-time rewrite `released-text-action-scale-percent` ->
`layout-scale-percent`, `fha`/`x0a`).

`MainIconSize` (10.19), `ShapeSource` (10.20) as listed in section 10.

### 8A.9 `labelAppearance` - hand-written codec `c9a.a` (model `qa`, typography part `jpf`)

Unknown keys are skipped. Writer always emits the first six of: `fontFamilyRole`,
`fontSizeSp`, `fontWeight`, `italic`, `customColorArgb`, `opacityPercent`, then
`lineHeightPercent`, `letterSpacingPercent`, `legacyOpacity` only when non-null.

| field | JSON type | range (validated `eu2.u`) | default | meaning | status |
|---|---|---|---|---|---|
| `fontFamilyRole` | int or null | 0..1 | `null` (inherit) | font role index (ordinal of the text font role enum `yia`: 0 `body`, 1 `heading`; mapping inferred) | seen (null) |
| `fontSizeSp` | number or null | 6..32 | `null` | label size | seen |
| `fontWeight` | int or null | multiple of 100 in 100..900 (`ia6.k` must be identity) | `null` | | seen |
| `italic` | bool | | `false` | | seen |
| `lineHeightPercent` | int or null | 50..250 (`apf.G`) | `null` | | code-only |
| `letterSpacingPercent` | int or null | -25..50 (`apf.H`) | `null` | | code-only |
| `customColorArgb` | int or null | opaque ARGB | `null` (follow icon color) | | seen (null) |
| `opacityPercent` | int | 0..100 | `100` | | seen |
| `legacyOpacity` | object `{normal, active, playing}` (codec `yc7(jo7.b)`) | each 0..100 (`active`, `playing` nullable) | `null` | migrated opacities from older label styles | code-only |

### 8A.10 Built-in example (`nps_internal-modern.json`, portrait `controls.main.slots[2].slot.presentation`, the play button)

```json
{"actionPresentation":"default",
 "iconAppearance":{"active":{"treatment":null,"palette":null,"iconColor":null,"containerColor":null,"shape":null,"iconOpacityPercent":null,"containerOpacityPercent":null},
  "activeStateMarker":true,"inactiveStateMarker":false,"iconColor":null,"containerColor":null,
  "treatment":"filled","palette":{"source":"artwork-accent-strong","customIconArgb":null,"customContainerArgb":null},
  "geometry":{"shape":{"source":"round","customCorners":null},"visualPadding":{"startDp":16,"endDp":16},
              "shapePaddingHorizontalDp":0,"shapePaddingVerticalDp":0,"sizing":{"mode":"main","source":"extra-large","customDp":28}},
  "opacity":{"iconPercent":100,"containerPercent":100},
  "playing":{"shape":{"source":"rounded-square","customCorners":null}}}}
```

Cover corner form (same file, `cover.slots[0]`): `geometry.visualPadding`
`{"horizontalDp":8,"verticalDp":8}`, `sizing` `{"mode":"target-dp","dp":48}`, `palette.source`
`protection`, `opacity` `{iconPercent:100, containerPercent:25}`, `playing`
`{"iconOpacityPercent":100,"containerOpacityPercent":25,"shape":null}`.

Compact artwork play icon (same file, `compact.artwork.playIconAppearance`, bare object, no
`playing` key): `treatment` `disabled`, `palette.source` `neutral-tonal`, `visualPadding`
`{"startDp":0,"endDp":0}`, `sizing` `{"mode":"target-dp","dp":46}`.

## 9. Catalogs of ids

### 9.1 Slot identities (string ids; `wx9.a` = union in this order)

Every allowed id, written out (59 button-slot ids + 11 text-slot ids). Array position in its
list must match the order given here (except `cover.*`, see note).

| family | enum class | every allowed id | where | meaning |
|---|---|---|---|---|
| top bar | `e8a` (SLOT_1..8) | `top.1`, `top.2`, `top.3`, `top.4`, `top.5`, `top.6`, `top.7`, `top.8` | `bars.top.slots[].slot` (other agent) | top bar icon positions 1-8 |
| bottom bar | `iu9` (SLOT_1..7) | `bottom.1`, `bottom.2`, `bottom.3`, `bottom.4`, `bottom.5`, `bottom.6`, `bottom.7` | `bars.bottom.slots[]` (other agent) | bottom bar icon positions 1-7 |
| cover | `aw9` | `cover.top-start` ("Top left icon"), `cover.top-end` ("Top right icon"), `cover.bottom-start` ("Bottom left icon"), `cover.bottom-end` ("Bottom right icon"), `cover.center-play` ("Cover center Play") | `cover.slots` | artwork corner buttons + centered play button. Array order must be top-start, top-end, bottom-end, bottom-start, center-play |
| main controls | `n1a` (SLOT_1..7) | `main.1`, `main.2`, `main.3`, `main.4`, `main.5`, `main.6`, `main.7` | `controls.main.slots[].slot` | control button bar positions 1-7 ("Icon N action") |
| controls text icons | `mv9` (TEXT_n_ACTION_m) | `control-text.1.icon.1`, `control-text.1.icon.2`, `control-text.1.icon.3`, `control-text.2.icon.1`, `control-text.2.icon.2`, `control-text.2.icon.3`, `control-text.3.icon.1`, `control-text.3.icon.2`, `control-text.3.icon.3`, `control-text.4.icon.1`, `control-text.4.icon.2`, `control-text.4.icon.3`, `control-text.5.icon.1`, `control-text.5.icon.2`, `control-text.5.icon.3`, `control-text.6.icon.1`, `control-text.6.icon.2`, `control-text.6.icon.3`, `control-text.7.icon.1`, `control-text.7.icon.2`, `control-text.7.icon.3`, `control-text.8.icon.1`, `control-text.8.icon.2`, `control-text.8.icon.3` | `controls.textSlots[n-1].actionSlots[m-1].slot` | "Text n icon m" |
| cover text icons | `cw9` (TEXT_n_ACTION_m) | `cover-text.1.icon.1`, `cover-text.1.icon.2`, `cover-text.1.icon.3`, `cover-text.2.icon.1`, `cover-text.2.icon.2`, `cover-text.2.icon.3`, `cover-text.3.icon.1`, `cover-text.3.icon.2`, `cover-text.3.icon.3` | `cover.textSlots[n-1].actionSlots[m-1].slot` | "Cover text n icon m" |
| compact text icons | `fv9` (TITLE/SUBTITLE_ACTION_m) | `compact-text.title.icon.1`, `compact-text.title.icon.2`, `compact-text.title.icon.3`, `compact-text.subtitle.icon.1`, `compact-text.subtitle.icon.2`, `compact-text.subtitle.icon.3` | `compact.text.title/subtitle.actionSlots[m-1].slot` (other agent) | icons beside the compact player's title / subtitle |

Text slot identities (`kja.e`): `nv9` `control-text.1`, `control-text.2`, `control-text.3`,
`control-text.4`, `control-text.5`, `control-text.6`, `control-text.7`, `control-text.8`
("Text 1".."Text 8"); `dw9` `cover-text.1`, `cover-text.2`, `cover-text.3`. The compact player's
two text lines are keyed `title` / `subtitle` (enum `hv9`), not by id strings. All ids listed
are seen except `top.*`, `bottom.*`, `compact-text.*`, which are other agents' areas (not
checked here).

Uniqueness: every expanded-player list must contain each of its ids exactly once in canonical
order (`nka.g`/`nka.r` compare the identity list to the expected list with `equals`), so ids are
unique per orientation by construction; the same ids are reused in `portrait` and
`landscape.expanded`.

### 9.1a Bool toggles (`toggle-bool-1` .. `toggle-bool-5`)

Five user-controlled boolean flags exist for templates. Each is a **dynamic preference**
(bucket `d`, registry `v34` lines 955-959): `np.bool.1`, `np.bool.2`, `np.bool.3`, `np.bool.4`,
`np.bool.5`, all default `false`. Templates read them as the variables `bool1` .. `bool5`
(official template docs, "Utility"; e.g. `{%format|bool1=="true"%}`), so a toggle action switches
a custom text between two renderings. The flag is global (not per slot); the button icon
switches between `action.toggle.bool.N` and `action.toggle.bool.N.filled` by state (`cb3`), and
the toggle buttons are stateful (they use the `active` appearance). Every action family has the
same five ids:

| family (enum) | ids | status |
|---|---|---|
| button (`nu9`) | `button.toggle-bool-1`, `button.toggle-bool-2`, `button.toggle-bool-3`, `button.toggle-bool-4`, `button.toggle-bool-5` | 1, 5 seen |
| cover gesture (`pv9`) | `cover-gesture.toggle-bool-1`, `cover-gesture.toggle-bool-2`, `cover-gesture.toggle-bool-3`, `cover-gesture.toggle-bool-4`, `cover-gesture.toggle-bool-5` | 5 seen |
| text (`l5a`) | `text.toggle-bool-1`, `text.toggle-bool-2`, `text.toggle-bool-3`, `text.toggle-bool-4`, `text.toggle-bool-5` | all seen |
| main (`i1a`), compact (`wu9`), cover swipe (`bw9`) | none: these enums have no toggle-bool ids | - |

### 9.2 Button actions - enum `nu9` (36), JSON prefix `button.` (allowed in every non-main slot)

| JSON value | constant | app label (`hu4.d`) | status |
|---|---|---|---|
| `button.none` | NONE | "Disabled" (with `spacer`: "No icon (reserve space)") | seen |
| `button.play-pause` | PLAY_PAUSE | Play/Pause | seen |
| `button.cast` | CAST | Cast button | seen |
| `button.stop` | STOP | Stop | seen |
| `button.queue` | QUEUE | Current queue (with `queue-chevron`: "Current queue (Double up icon)") | seen |
| `button.lyrics-chapters` | LYRICS_CHAPTERS | Lyrics or chapters | seen |
| `button.chapters` | CHAPTERS | Chapters | seen |
| `button.lyrics` | LYRICS | Lyrics | seen |
| `button.repeat` | REPEAT | Repeat mode | seen |
| `button.shuffle` | SHUFFLE | Shuffle | seen |
| `button.playback-speed` | PLAYBACK_SPEED | Playback speed | seen |
| `button.equalizer` | EQUALIZER | Equalizer | seen |
| `button.more-action` | MORE_ACTION | More actions | seen |
| `button.skip-previous` | SKIP_PREVIOUS | Previous | code-only |
| `button.skip-next` | SKIP_NEXT | Next | code-only |
| `button.favorite` | FAVORITE | Favorite | seen |
| `button.quick-rate` | QUICK_RATE | Quick rate | seen |
| `button.sleep-timer` | SLEEP_TIMER | Sleep timer | seen |
| `button.share` | SHARE | Share | seen |
| `button.add-playlist` | ADD_PLAYLIST | Add to playlist | seen |
| `button.web-search` | WEB_SEARCH | Web search | code-only |
| `button.genius-search` | GENIUS_SEARCH | Genius search | seen |
| `button.instant-mix` | INSTANT_MIX | Instant mix | code-only |
| `button.radio-mix` | RADIO_MIX | Radio mix | code-only |
| `button.details` | DETAILS | Details | seen |
| `button.smart-flow` | SMART_FLOW | Smart flow / Smart queue | seen |
| `button.close-player` | CLOSE_PLAYER | Collapse button | seen |
| `button.toggle-lyrics` | TOGGLE_LYRICS | Toggle cover and lyrics | seen |
| `button.share-file` | SHARE_FILE | Share file | code-only |
| `button.skip-previous-chapter` | SKIP_PREVIOUS_CHAPTER | Previous chapter | seen |
| `button.skip-next-chapter` | SKIP_NEXT_CHAPTER | Next chapter | seen |
| `button.toggle-bool-1` .. `button.toggle-bool-5` | TOGGLE_BOOL_1..5 | "Toggle bool N" (flips template variable `boolN`) | 1 and 5 seen, 2-4 code-only |

Stateful actions (drawn with the iconAppearance "active" state, `an4.p`): `button.shuffle`,
`button.repeat`, `button.favorite`, `button.sleep-timer`, `button.toggle-lyrics`, `button.cast`,
`button.equalizer`, `button.smart-flow`, `button.toggle-bool-1..5`, `main.shuffle`,
`main.repeat`, `compact.favorite`.

### 9.3 Main control actions - enum `i1a` (15), JSON prefix `main.` (only in `main.N` slots and `cover.center-play`)

| JSON value | constant | label (`hu4.b`) | in editor list (`qt4.a`) | status |
|---|---|---|---|---|
| `main.none` | NONE | None (spacer: "No icon (reserve space)") | yes | seen |
| `main.play-pause` | PLAY_PAUSE | Play/Pause | yes | seen |
| `main.stop` | STOP | Stop | yes | code-only |
| `main.skip-previous` | SKIP_PREVIOUS | Previous | yes | seen |
| `main.skip-next` | SKIP_NEXT | Next | yes | seen |
| `main.replay-10` | REPLAY_10 | Replay 10s | no (parse/validate only) | seen |
| `main.forward-10` | FORWARD_10 | Skip 10s | no | seen |
| `main.replay-30` | REPLAY_30 | Replay 30s | no | code-only |
| `main.forward-30` | FORWARD_30 | Skip 30s | no | seen |
| `main.repeat` | REPEAT | Repeat mode | yes | seen |
| `main.shuffle` | SHUFFLE | Shuffle | yes | seen |
| `main.rewind` | REWIND | Back (X s), X = `skipAmountSeconds` | yes | seen |
| `main.forward` | FORWARD | Forward (X s), X = `skipAmountSeconds` | yes | seen |
| `main.skip-previous-chapter` | SKIP_PREVIOUS_CHAPTER | Previous chapter | yes | seen |
| `main.skip-next-chapter` | SKIP_NEXT_CHAPTER | Next chapter | yes | seen |

### 9.4 Compact actions - enum `wu9` (14), prefix `compact.` (compact player only; listed because the shared action codec `fia` accepts them)

`compact.replay-30`, `compact.replay-10`, `compact.back`, `compact.previous`,
`compact.previous-chapter`, `compact.play-pause`, `compact.stop`, `compact.next-chapter`,
`compact.next`, `compact.forward`, `compact.forward-10`, `compact.forward-30`,
`compact.favorite`, `compact.quick-rate` (seen: play-pause, next, favorite). In an expanded
player slot they fail validation.

Occurrence ids (`nextOccurrenceId`): only the compact player's controls (`compact.controls`,
wire `vaa`/`cba`) use them. There a slot's `identity` is an **integer** occurrence id (codec
`w9.x`, model `ev9`), not a string: it must be >= 1000 (smaller values decode to null and fail),
all ids must be distinct, and `compact.controls.nextOccurrenceId` (a long) must be >= max(id)+1
(or >= 1000 with no slots) and <= 2147483648 (validator `nka.v`, `$.compact.controls...`). The
counter lets the editor add new slots with fresh ids; built-ins use `1000`/`1001` with
`nextOccurrenceId` `1001`/`1002`. Expanded-player slots never use occurrence ids.

### 9.5 Cover swipe - enum `bw9` (codec `pca.e`)

| JSON value | constant | label | status |
|---|---|---|---|
| `cover-swipe.none` | NONE | Disabled | seen |
| `cover-swipe.change-track` | CHANGE_TRACK | Change track | seen |

### 9.6 Cover gestures - enum `pv9` (21, codec `wba.e`; labels `pu4.a`)

| JSON value | constant | label | status |
|---|---|---|---|
| `cover-gesture.none` | NONE | None | seen |
| `cover-gesture.play-pause` | PLAY_PAUSE | Play/Pause | seen |
| `cover-gesture.lyrics` | LYRICS | Lyrics | seen |
| `cover-gesture.seek-start` | SEEK_START | Jump to start | seen |
| `cover-gesture.replay-10` | REPLAY_10 | Replay 10s | seen |
| `cover-gesture.forward-10` | FORWARD_10 | Skip 10s | code-only |
| `cover-gesture.replay-30` | REPLAY_30 | Replay 30s | seen |
| `cover-gesture.forward-30` | FORWARD_30 | Skip 30s | seen |
| `cover-gesture.more-action` | MORE_ACTION | More actions | seen |
| `cover-gesture.add-playlist` | ADD_PLAYLIST | Add to playlist | seen |
| `cover-gesture.toggle-favorite` | TOGGLE_FAVORITE | Toggle favorite | seen |
| `cover-gesture.goto-album` | GOTO_ALBUM | Go to album | seen |
| `cover-gesture.goto-artists` | GOTO_ARTISTS | Go to Artists | code-only |
| `cover-gesture.goto-album-artists` | GOTO_ALBUM_ARTISTS | Go to Album artists | code-only |
| `cover-gesture.goto-contributors` | GOTO_CONTRIBUTORS | Go to Composers (label uses "composers") | code-only |
| `cover-gesture.goto-track-details` | GOTO_TRACK_DETAILS | Track details | code-only |
| `cover-gesture.toggle-bool-1` .. `-5` | TOGGLE_BOOL_1..5 | Toggle bool N | 5 seen, 1-4 code-only |

### 9.7 Text actions - enum `l5a` (52, codec `n5a.e`; labels `d7a.a`)

`d7a.h` = list offered for cover/compact texts, `d7a.i` = `d7a.h` plus the "playback" group
(offered for controls texts). `text.cycle-additional-info` and
`text.open-additional-info-context` are rejected in expanded text slots (they belong to other
screens).

| JSON value | label | editor list | status |
|---|---|---|---|
| `text.none` | Disabled | h, i | seen |
| `text.track-details` | Details | h, i | seen |
| `text.goto-track-artists` | Artists | h, i | seen |
| `text.goto-album-artists` | Album artists | h, i | seen |
| `text.goto-composers` | Composers | h, i | seen |
| `text.goto-album` | Album | h, i | seen |
| `text.goto-now-playing-queue` | Queue | h, i | seen |
| `text.goto-media-queues` | Media queues | h, i | seen |
| `text.goto-equalizer` | Equalizer | h, i | seen |
| `text.goto-sleep-timer` | Sleep timer | h, i | code-only |
| `text.smart-flow-queue` | Smart flow / Smart queue | h, i | seen |
| `text.rate` | Rate | h, i | seen |
| `text.add-playlist` | Add to playlist | h, i | code-only |
| `text.share` | Share | h, i | seen |
| `text.toggle-lyrics` | Show lyrics | h, i | code-only |
| `text.instant-mix` | Instant mix | h, i | seen |
| `text.radio-mix` | Radio mix | h, i | code-only |
| `text.web-search` | Web search | h, i | code-only |
| `text.genius-search` | Genius search | h, i | seen |
| `text.cast` | Play on | h, i | seen |
| `text.share-file` | Share file | h, i | seen |
| `text.show-chapters` | Show chapters | h, i | seen |
| `text.toggle-bool-1` .. `text.toggle-bool-5` | Toggle bool N | h, i | seen (all 5) |
| `text.goto-track-position` | Go to position (current track) | h, i | seen |
| `text.cycle-additional-info` | (Disabled label) | none; **rejected** here | code-only |
| `text.open-additional-info-context` | (Disabled label) | none; **rejected** here | code-only |
| `text.goto-audiobook-position` | Go to position (audiobook) | h, i | seen |
| `text.toggle-favorite` | Toggle favorite | i | code-only |
| `text.quick-rate` | Quick rate | i | code-only |
| `text.toggle-lyrics-over-cover` | Toggle cover and lyrics | i | code-only |
| `text.lyrics-chapters` | Lyrics or chapters | i | code-only |
| `text.playback-speed` | Playback speed | i | code-only |
| `text.repeat` | Repeat mode | i | code-only |
| `text.shuffle` | Shuffle | i | code-only |
| `text.play-pause` | Play/Pause | i | code-only |
| `text.stop` | Stop | i | code-only |
| `text.skip-previous` | Previous | i | code-only |
| `text.skip-next` | Next | i | code-only |
| `text.skip-previous-album` | Previous album | i | code-only |
| `text.skip-next-album` | Next album | i | code-only |
| `text.skip-previous-chapter` | Previous chapter | i | code-only |
| `text.skip-next-chapter` | Next chapter | i | code-only |
| `text.replay-10` | Replay 10s | i | code-only |
| `text.forward-10` | Skip 10s | i | code-only |
| `text.replay-30` | Replay 30s | i | code-only |
| `text.forward-30` | Skip 30s | i | code-only |
| `text.more-action` | More actions | i | code-only |
| `text.close-player` | Close player | i | code-only |

The validator does not restrict cover text slots to list `h`; any of the 50 non-forbidden ids
is accepted in both cover and controls texts.

## 10. Enums (every constant)

Format: JSON value | constant | meaning. Codec class in the heading; order = enum ordinal.

### 10.1 CoverRotation - `hca.f` over `ica`
`disabled` DISABLED (default) | `slow` SLOW | `medium` MEDIUM | `fast` FAST | `slower` SLOWER.
Seen: disabled, slower.

### 10.2 CoverStyle - `mca.f` over `nca`
`hidden` HIDDEN | `visible` VISIBLE (default) | `fill-size` FILL_SIZE ("Fill size"). All seen.

### 10.3 CoverPosition - `dca.f` over `eca`
`top` TOP (default) | `bottom` BOTTOM | `center` CENTER. All seen.

### 10.4 VerticalAlignment - `oka.f` over `pka`
`top` TOP | `center` CENTER | `bottom` BOTTOM. Default `center` for `imageVerticalAlignment`,
`top` for text `layout.verticalAlignment`. All seen (text).

### 10.5 MetadataProfile - `oo0.b` (read) / `po0.b` (write) over `qo0`
`MODERN` (default) | `LEGACY_LINEAR` | `LEGACY_GRADIENT`. Code-only.

### 10.6 CoverSwipe - see 9.5. ### 10.7 CoverGesture - see 9.6.

### 10.8 Visibility - `x4a.f` over `y4a`
`visible` VISIBLE | `hidden` HIDDEN | `when-available` WHEN_AVAILABLE (shown only when the action
applies, e.g. chapters exist). All seen.

### 10.9 ActionPresentation - `et9.f` over `ft9`
`default` DEFAULT | `queue-chevron` QUEUE_CHEVRON ("Current queue (Double up icon)", only with
`button.queue`) | `spacer` SPACER ("No icon (reserve space)", only with `*.none` and `visible`).
Read alias: `primary` -> DEFAULT. Seen: default, spacer.

### 10.10 Slot identities - see 9.1. ### 10.11 TextAction - see 9.7.

### 10.12 HorizontalAlignment - `hda.f` over `ida`
`center` CENTER | `start` START | `end` END | `space-evenly` SPACE_EVENLY | `space-between`
SPACE_BETWEEN. Allowed subsets: text layout all 5; `controls.main.alignment` center/start/end;
text action slot `alignment` start/end. All seen.

### 10.13 TextSource - `lja.f` over `mja` (labels `d7a.h`)

| JSON | constant | label | status |
|---|---|---|---|
| `none` | NONE | Disabled | seen |
| `title` | TITLE | Track name | seen |
| `album` | ALBUM | Album | seen |
| `track-artist` | TRACK_ARTIST | Display artist | seen |
| `album-artist` | ALBUM_ARTIST | Album artists | seen |
| `composer` | COMPOSER | Composers | code-only |
| `equalizer-configuration` | EQUALIZER_CONFIGURATION | Equalizer configuration | seen |
| `equalizer-profile` | EQUALIZER_PROFILE | Equalizer profile | code-only |
| `next-item` | NEXT_ITEM | Up next | code-only |
| `queue-position` | QUEUE_POSITION | Queue position | code-only |
| `sleep-timer` | SLEEP_TIMER | Sleep timer | code-only |
| `media-queue` | MEDIA_QUEUE | Current queue | code-only |
| `year` | YEAR | Year | code-only |
| `bpm` | BPM | BPM | code-only |
| `media-info` | MEDIA_INFO | Codec and bitrate/quality | seen |
| `additional-artist` | ADDITIONAL_ARTIST | Additional artists | code-only |
| `clean-title` | CLEAN_TITLE | Track name (Clean) | seen |
| `track-number-title` | TRACK_NUMBER_TITLE | Track name (With number) | code-only |
| `smart-queue` | SMART_QUEUE | Smart queue (not offered by the editor list `d7a.g`) | code-only |
| `lyrics-current` | LYRICS_CURRENT | Lyrics: Current line | code-only |
| `lyrics-current-translation` | LYRICS_TRANSLATION | Lyrics: Current translation | code-only |
| `lyrics-current-background` | LYRICS_BACKGROUND | Lyrics: Current background vocals | code-only |
| `additional-info` | ADDITIONAL_INFO | Additional information | seen |
| `custom` | CUSTOM | Custom (uses `customText`) | seen |

### 10.14 TextOverflow - `fja.f` over `gja`
`clip` CLIP | `ellipsis` ELLIPSIS | `marquee` MARQUEE | `scroll` SCROLL ("Manual scroll";
controls texts only). All seen.

### 10.15 MainStyle - `sfa.f` over `tfa`
`hidden` HIDDEN | `visible` VISIBLE (default). Both seen.

### 10.16 MainSpacing - `pea.f` over `qea`
`packed` PACKED | `fill-space` FILL_SPACE | `size-weighted-packed` SIZE_WEIGHTED_PACKED (default) |
`size-weighted-fill-space` SIZE_WEIGHTED_FILL_SPACE | `bottom-equal-weighted-packed`
BOTTOM_EQUAL_WEIGHTED_PACKED | `bottom-equal-weighted-fill-space`
BOTTOM_EQUAL_WEIGHTED_FILL_SPACE. Seen: packed, size-weighted-packed, size-weighted-fill-space.

### 10.17 RowAlignment - `qba.f` over `rba`
`top` TOP | `bottom` BOTTOM | `center` CENTER | `space-between` SPACE_BETWEEN | `space-evenly`
SPACE_EVENLY. Code default document: portrait `space-between`, landscape `center`. All seen.

### 10.18 ControlsRow (`controls.layout.order[]`) - `mba.f` over `nba` (labels `hu4.c`)

| JSON | constant | label | status |
|---|---|---|---|
| `progress` | PROGRESS | Progress bar | seen |
| `audiobook-progress` | AUDIOBOOK_PROGRESS | Chapters timeline | seen |
| `control-text.1` .. `control-text.8` | CONTROL_TEXT_1..8 | Text 1..8 | seen |
| `rating` | RATING | Rating bar | seen |
| `main` | MAIN | Control button bar | seen |
| `volume` | VOLUME | Volume bar | seen |
| `top-bar` | TOP_BAR | Top bar | seen |
| `bottom-bar` | BOTTOM_BAR | Bottom bar | seen |

Code default order: portrait `top-bar, progress, control-text.1..8, rating, main, volume,
bottom-bar`; landscape `control-text.1..8, rating, main, volume, progress`.

### 10.19 MainIconSize (`sizing.source` when `mode` is `main`) - `ufa.f` over `vfa`
`default` | `small` | `large` | `extra-large` | `extra-extra-large` | `extra-extra-extra-large` |
`extra-small` | `extra-extra-extra-extra-large` | `medium` | `custom` (uses `customDp`).
Seen: default, extra-small, medium, large, extra-large, extra-extra-large, custom.

### 10.20 ShapeSource (cover `shape.idle/playing.source`) - `aea.f` over `bea`
`custom` (uses `customCorners`), `round`, `rounded-square`, `material-diamond`,
`material-pentagon`, `material-cookie-6`, `material-clover-4`, `material-flower`,
`material-puffy`, `material-slanted`, `material-arch`, `material-fan`, `material-arrow`,
`material-semi-circle`, `material-oval`, `material-pill`, `material-triangle`,
`material-clam-shell`, `material-gem`, `material-sunny`, `material-very-sunny`,
`material-cookie-4`, `material-cookie-7`, `material-cookie-9`, `material-cookie-12`,
`material-ghostish`, `material-clover-8`, `material-burst`, `material-soft-burst`,
`material-boom`, `material-soft-boom`, `material-puffy-diamond`, `material-pixel-circle`,
`material-pixel-triangle`, `material-bun`, `material-heart`, `square`, `system` (38).
Seen on the cover: custom, round, square, material-cookie-12 (others seen on icons).

### 10.21 OverlayTreatment (text background `treatment` / `enabledTreatment`) - `kba.f` over `lba`
`disabled` | `filled` | `outline` | `filled-outline`. Seen: disabled, filled, outline,
filled-outline.

### 10.22 OverlayShapeSource (text background `shape.source`) - `hga.f` over `iga`
`custom` | `current` | `rectangle` | `rounded` (default; "Rounded rectangle") | `pill` | `system`.
Seen on text backgrounds: rounded.

### 10.23 Icon sizing modes - `cea` (see 6.2)
`bar-scale-percent`, `fixed`, `layout-dp`, `layout-scale-percent`, `main`, `target-dp`.
Legacy `released-text-action-scale-percent` is migrated to `layout-scale-percent` by `fha`.

## 11. Minimal examples (from the bundled style `nps_internal-modern`, portrait)

`iconAppearance` is replaced by a placeholder; copy a full one from a built-in (shared reference).
Arrays are trimmed for reading; a real file must keep 5 cover slots, 3 cover texts, 8 control
texts, 3 action slots per text and 7 main slots.

`cover.presentation`:
```json
{"layout":{"style":"visible","position":"top","margins":{"horizontalDp":16,"topDp":8,"bottomDp":16}},
 "shape":{"idle":{"source":"custom","customCorners":{"topStartPercent":6,"topEndPercent":6,"bottomEndPercent":6,"bottomStartPercent":6}},
          "playing":{"source":"custom","customCorners":{"topStartPercent":6,"topEndPercent":6,"bottomEndPercent":6,"bottomStartPercent":6}}},
 "preferAnimated":true,"lyricsProtectionPercent":0,"rotation":"disabled","noCrop":false,"dropShadow":false,"changeAnimation":true}
```

`cover.interaction`:
```json
{"horizontalSwipe":"cover-swipe.change-track","tap":"cover-gesture.play-pause","doubleTap":"cover-gesture.forward-30","longPress":"cover-gesture.seek-start"}
```

`cover.slots[4]` (geometry shown because sizing is slot-specific):
```json
{"identity":"cover.center-play","action":"main.play-pause",
 "presentation":{"actionPresentation":"default","iconAppearance":"<iconAppearance; geometry.sizing = {\"mode\":\"fixed\"}>"},
 "visibility":"hidden"}
```
Corner slots use `"sizing":{"mode":"target-dp","dp":48}`.

`cover.textSlots[0]` (actionSlots trimmed to 1 of 3):
```json
{"identity":"cover-text.1",
 "text":{"source":"none","content":{"customText":"","clickAction":"text.none","longClickAction":"text.none"},
   "typography":{"fontFamilyRole":"heading","fontSizeSp":16.0,"fontWeight":500,"italic":false},
   "layout":{"horizontalAlignment":"start","verticalAlignment":"top","margins":{"horizontalDp":8,"topDp":0,"bottomDp":4},"overflow":"ellipsis","lines":{"mode":"exact","count":1}},
   "appearance":{"color":{"source":"automatic","customArgb":null},"opacityPercent":65},
   "background":{"appearance":{"treatment":"filled","palette":{"source":"current","customContainerArgb":null},"shape":{"source":"rounded","customCorners":null},"containerOpacityPercent":65},"padding":{"horizontalDp":8,"verticalDp":4}}},
 "actionSlots":[{"slot":{"identity":"cover-text.1.icon.1","action":"button.none","presentation":{"actionPresentation":"default","iconAppearance":"<iconAppearance; sizing layout-scale-percent>"},"visibility":"hidden"},"alignment":"end"}]}
```

`controls.layout`:
```json
{"hidden":false,"order":["top-bar","control-text.1","control-text.2","control-text.3","progress","control-text.6","control-text.7","control-text.8","control-text.4","control-text.5","rating","main","volume","bottom-bar"],
 "margins":{"horizontalDp":0,"topDp":0,"bottomDp":0},"rowAlignment":"center","surface":{"kind":"none","transparencyPercent":35}}
```

`controls.main` (slots trimmed to 2 of 7):
```json
{"style":"visible","margins":{"horizontalDp":16,"topDp":4,"bottomDp":4},"alignment":"center","spacing":"size-weighted-packed","verticalFillSpace":true,
 "slots":[{"slot":{"identity":"main.1","action":"main.repeat","presentation":{"actionPresentation":"default","iconAppearance":"<iconAppearance>"},"visibility":"visible"},"skipAmountSeconds":30},
          {"slot":{"identity":"main.2","action":"main.skip-previous","presentation":{"actionPresentation":"default","iconAppearance":"<iconAppearance>"},"visibility":"visible"},"skipAmountSeconds":30}]}
```
The play button (`main.3` here) has `"sizing":{"mode":"main","source":"extra-large","customDp":28}`.

`controls.textSlots[0]` (actionSlots trimmed to 1 of 3):
```json
{"identity":"control-text.1",
 "text":{"source":"title","content":{"customText":"%title%","clickAction":"text.none","longClickAction":"text.none"},
   "typography":{"fontFamilyRole":"heading","fontSizeSp":22.0,"fontWeight":600,"italic":false},
   "layout":{"horizontalAlignment":"space-between","verticalAlignment":"top","margins":{"horizontalDp":16,"topDp":0,"bottomDp":0},"overflow":"marquee","lines":{"mode":"exact","count":1}},
   "appearance":{"color":{"source":"automatic","customArgb":null},"opacityPercent":100},
   "background":{"appearance":{"treatment":"disabled","palette":{"source":"current","customContainerArgb":null},"shape":{"source":"rounded","customCorners":null},"containerOpacityPercent":65},"padding":{"horizontalDp":8,"verticalDp":4}}},
 "actionSlots":[{"slot":{"identity":"control-text.1.icon.1","action":"button.more-action","presentation":{"actionPresentation":"default","iconAppearance":"<iconAppearance; sizing {\"mode\":\"layout-scale-percent\",\"percent\":80}>"},"visibility":"visible"},"alignment":"end"}]}
```

Objects with no built-in example (community exports, decoded):

- `overlay.bottom` (`full_application_style_rhythm.json`):
  `{"enabled":false,"color":{"source":"artwork-accent","customArgb":null},"opacityPercent":100,"fadeExtentPercent":36,"blurEnabled":false,"blurRadiusDp":9}`
- `content.lyrics` (`now_playing_style_full-combo.json`, cover-text.1, source custom):
  `{"customText":"{\\o(%lyrics.current.translation|lyrics.current.translation!=empty && bool1==\"false\"%)}","clickAction":"text.toggle-bool-5","longClickAction":"text.toggle-bool-1","lyrics":{"animate":true,"hold":false,"upcomingColor":{"source":"artwork-primary","customArgb":null}}}`
- `itemActions` (`now_playing_style_16x-combo.json`, control-text.3):
  `"usePerSplitActions":true,"itemActions":[{"clickAction":"text.goto-album-artists","longClickAction":"text.none"},{"clickAction":"text.none","longClickAction":"text.none"}, ...]`
- `useAvailableSpace` (`full_application_style_rhythm.json`): `main.1` with `main.play-pause`,
  `visible`, `default`, `"useAvailableSpace":true`.
- `playingScalePercent: 125` (rhythm), `imageVerticalAlignment: "top"` (full-combo).

## 12. Unconfirmed / could not determine

- Rendering semantics of code-only fields were not traced into Compose: `sideOverlay` (which
  edges, how left/right regions are drawn), `outline` (stroke placement; `thicknessPercent`
  relative to what), and the visual difference of `metadataProfile` `LEGACY_LINEAR` vs
  `LEGACY_GRADIENT`. Their parse, defaults and validation are confirmed.
- `playingFadePercent`: confirmed it feeds `km2.R` as a 0..1 fade factor that defaults to
  min(playingOpacity / opacity, 1); which element it fades is not traced.
- `lyricsProtectionPercent`, `preferAnimated`, `changeAnimation`, `fill-size`: labels confirmed
  from strings.xml; exact visual behaviour not traced.
- `when-available` availability conditions per action (which actions can be "unavailable") not
  enumerated.
- `customText` being ignored for non-`custom` sources is inferred from the editor (template
  section shown only for `custom`) and from built-ins keeping stale templates; the renderer path
  for each non-custom source was not traced.
- `controls.layout.order` omission semantics: omitted rows are not placed is inferred from the
  validator (only duplicates are rejected) and built-ins omitting rows; not traced in the
  renderer.
- The cover-text action list `d7a.h` vs controls list `d7a.i` assignment (which editor uses
  which) is inferred from list contents; the validator accepts both sets everywhere.
- The per-gesture behaviour of `cover-gesture.goto-contributors` (label says composers) not
  traced beyond the label.
- `skipAmountSeconds` has no import-time range check; values outside the editor's 1..300 were not
  tested.
- iconAppearance: what exactly `activeStateMarker` / `inactiveStateMarker` draw (a strings.xml
  label `Use "on" icon` exists but was not tied to either field); `labelAppearance.fontFamilyRole`
  int-to-role mapping (0 body, 1 heading) is inferred from enum `yia` order; `labelPosition`
  `null` default placement not traced; the `vea.a` normalizer for `playing` was read in smali and
  its branch conditions are only partly confirmed (the per-context written forms in 8A.7 are
  confirmed by the files).
- Exact allowed members of the shared subsets (iconAppearance contexts `rea.*`, overlay palette
  `bo2.OVERLAY`, typography line-height/letter-spacing ranges `apf.G/H`) are left to the
  shared-primitives reference.
