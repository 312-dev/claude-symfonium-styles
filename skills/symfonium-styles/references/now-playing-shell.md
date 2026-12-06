# Now playing configuration: the shell (Symfonium 16.0.0B8)

Preference key `now.playing.page.configuration`, bucket `i`, value is a JSON **string** holding the
document below. This file covers the top level, all of `compact`, and in `portrait` /
`landscape.expanded`: `chrome`, `background`, `bars`, `auxiliary`; plus `landscape.layout`, `queue`
and `showChapterProgress`.

Not covered here (other reference files):
- `portrait.cover`, `portrait.controls` (and the same under `landscape.expanded`), the slot /
  `presentation` / action-id catalog (`button.*`, `text.*`): see the cover/controls file.
- Shared primitive types, named here by codec class only: color source `{"source","customArgb"}`
  (codec family `s1a`), icon appearance `iconAppearance` (`jda`), shape `{"source","customCorners"}`
  (`yda`), text typography (`nja`), text content (`via`), text layout (`zia`), text appearance
  (`qia`), text background `{appearance, padding}` (`ria`, appearance `cga`), surface effect
  `settings` (`u9`).

## How the parser works (read this first)

- Every object is decoded by a subclass of `bc7`: `new X("Name", "f1\u0001f2...", null, "<flags>", null)`.
  One flag character per field; `(char - 0x20)`: bit 1 = nullable (JSON `null` accepted, value
  becomes null), bit 2 = **required**, bit 4 = writer omits the key when it equals the default,
  bit 8 = custom codec (exact-one-value check), bits 4-7 = primitive type
  (1 String, 2 int, 3 long, 4 boolean, 5 double, 6 float). A missing non-required key takes the
  default from the class's `e()` factory (listed in the tables). Missing required key: import fails
  ("Required value 'x' missing").
- **Unknown keys are ignored** (skipped), except the legacy member names listed under "Legacy forms",
  which divert the import to the migration path.
- String enums use `pd7`: exact, case-sensitive strings; an unknown string fails the import.
- After decoding, the whole document is validated by `nka.v` (ranges, subsets, slot lists). The
  ranges in the tables come from there. A validation failure rejects the import with an error code
  (4 value not allowed here, 5 structure / list mismatch, 6 wrong action family, 7 presentation or
  visibility not allowed, 8 nextOccurrenceId, 9 out of range, 10 not a finite number, 11 action not
  allowed) and the JSON path.
- Integers are read with `jd7.i()`; floats (`sizeScale`) with `ot2.u`. Built-in styles always write
  floats with a decimal point (`1.0`); whether `ot2.u` accepts a bare integer was not checked.
- Field order below is the parser's index order, which is also the order the app writes. It matched
  the built-in styles key for key (checked by hand on `nps_internal-classic` and
  `nps_internal-blurry`: `compact.layout`, `portrait.chrome`, `portrait.background`,
  `portrait.auxiliary.volume`, `landscape.layout.dimensions`).
- "seen" = appears in at least one of the 37 bundled/community files; "code-only" = accepted by the
  parser but in none of them.

### Load sequence (`cb3.f`)

1. Fast path `fha.d` (reader `fb` mode 3): only if the **first** key is `schemaVersion` and its
   token is the number `1`. Decodes with codec `sca.k`. Any legacy member (below) throws and falls
   through.
2. Slow path: the string is parsed as a generic JSON tree.
   - not an object: error 4;
   - no `schemaVersion` key: treated as the **pre-schema ("markerless") legacy format**, converted by
     `wr9.F` -> `n2d.a` / `m2d.a` (see Legacy forms);
   - `schemaVersion` not an integer: error 5; greater than 1: rejected as a style from a newer app
     version (`ycb.M`, "Future"); any other value but 1: error 5;
   - `schemaVersion` = 1: `fha.h` rewrites legacy members to the current form, decodes, validates.
3. The model constructor `tca` itself requires `schemaVersion == 1`.

## Root object `NowPlayingWireDocument`

Codec `sca` (model `tca`), default document `rca.a` (built by `mt2.v(false)` for portrait and
`mt2.v(true)` for landscape).

| field | JSON type | allowed values / range | default if omitted | meaning | status |
|---|---|---|---|---|---|
| `schemaVersion` | int | exactly `1` (required) | none, required | Format version. See load sequence. | seen |
| `artworkAccentExtraction` | string enum | see `ArtworkAccentExtraction` | `"automatic"` | "Artwork accent extraction": which palette swatch of the artwork feeds the `artwork-accent` colors. | seen |
| `compact` | object `NowPlayingWireCompact` | | default compact (below) | Compact (mini) player. | seen |
| `portrait` | object `NowPlayingWireExpanded` | | default portrait expanded | Expanded player, portrait. | seen |
| `landscape` | object `NowPlayingWireLandscapeExpanded` | | default landscape | Expanded player, landscape. | seen |
| `queue` | object `NowPlayingWireQueue` | | all defaults (below) | Now playing queue presentation. Omitted by the writer when default. | seen (6) |
| `showChapterProgress` | bool | | `false` | "Show chapter progress": use the current chapter for progress bars and time labels when chapters exist. Omitted when false. | seen (5) |

### Enum `ArtworkAccentExtraction` (codec `g9a.f`, enum `h9a`)

| value | constant | UI label |
|---|---|---|
| `automatic` | AUTOMATIC | Automatic |
| `vibrant` | VIBRANT | Vibrant |
| `dominant` | DOMINANT | Dominant |
| `light-vibrant` | LIGHT_VIBRANT | Light vibrant |
| `dark-vibrant` | DARK_VIBRANT | Dark vibrant |
| `muted` | MUTED | Muted |
| `light-muted` | LIGHT_MUTED | Light muted |
| `dark-muted` | DARK_MUTED | Dark muted |

## Shared small objects used throughout this file

### Margins `NowPlayingWireMargins` (codec `yfa`, model `zfa`)

| field | type | range | default | status |
|---|---|---|---|---|
| `horizontalDp` | int | required; 0..128 (0..64 under `compact.layout.margins`) | required | seen |
| `topDp` | int | required; same | required | seen |
| `bottomDp` | int | required; same | required | seen |

### Surface `{kind, transparencyPercent, solidColor, settings}` (codec family `jba`, model `n8f`)

Not a `bc7` object: a hand-written codec. Used by `compact.background.surface` (`jia.d`),
`compact.background.protectionSurface` (`kia.d`), `chrome.statusBar` / `chrome.navigationBar` and
`bars.*.appearance.surface` (`lia.d`).

| field | type | allowed | default | meaning | status |
|---|---|---|---|---|---|
| `kind` | string enum | `SurfaceKind`, subset per call site (below) | required | Fill kind. | seen |
| `transparencyPercent` | int | 0..100, required | required | Transparency of the fill. | seen |
| `solidColor` | color source (codec `faa.e`, role SURFACE, accepts legacy color numbers) | | `automatic` | Fill color for `solid`. Writer omits it when automatic. | seen |
| `settings` | effect object (codec `u9`, third reference file) | keys `cornerRadiusDp`, `blur`, `glass` | default effect (`iia.d`) | Corner radius and blur/glass effect settings. Writer omits when default. | seen |

Enum `SurfaceKind` (enum `p8f`, JSON is the lowercased constant name):

| value | constant | allowed at |
|---|---|---|
| `none` | NONE | statusBar, navigationBar, bars appearance, compact protectionSurface |
| `solid` | SOLID | everywhere |
| `blur` | BLUR | statusBar, navigationBar, bars appearance, compact surface |
| `glass` | GLASS | statusBar, navigationBar, bars appearance, compact surface |

Subsets: `lia.d` = all four; `jia.d` (compact `surface`) = solid, blur, glass; `kia.d` (compact
`protectionSurface`) = none, solid. A kind outside the subset fails validation with code 4 at
`<path>.kind`.

### Color source call sites (internals: third reference file)

Each color field names its codec; the codec fixes the allowed `source` subset ("role", enum `u82`)
and extra alias spellings:

| codec | role (`u82`) | extra accepted `source` aliases | used by |
|---|---|---|---|
| `daa.e` | SURFACE | `app-surface` -> automatic | compact background color; expanded background color, reflectionFill, tint |
| `eaa.e` | FOREGROUND | `secondary`, `tertiary`, `match-surrounding-content` -> automatic, `legacy-player-accent` -> primary, `legacy-surface-foreground` -> contrasted-with-surface, `legacy-tertiary-container` -> fixed-tertiary-container, `theme-neutral` -> neutral | compact progress color; seek, volume, rating, audiobookProgress colors |
| `jaa.e` | PROTECTION | `app-surface` -> theme-surface, `app-soft-surface` -> theme-surface-container-low, `app-inverse-surface` -> theme-inverse-surface | chrome.defaultProtectionColor, background.protectionColor |
| `kaa.e` | FOREGROUND | `secondary` -> theme-secondary, `tertiary` -> theme-tertiary | top bar text color, seek/audiobook label color |

The validator also rejects a `source` outside the role and a `customArgb` whose alpha byte is not
0xFF (code 9).

## `compact` `NowPlayingWireCompact` (codec `maa`, model `naa`)

All six members optional; an omitted member takes the default-document value.

| field | type | default | status |
|---|---|---|---|
| `layout` | `CompactLayout` | see below | seen |
| `background` | `CompactBackground` | see below | seen |
| `artwork` | `CompactArtwork` | see below | seen |
| `progress` | `CompactProgress` | see below | seen |
| `text` | `CompactText` | see below | seen |
| `controls` | `CompactControls` | see below | seen |

### `compact.layout` `NowPlayingWireCompactLayout` (codec `xaa`, model `p4a`)

| field | type | range | default | meaning (app label) | status |
|---|---|---|---|---|---|
| `heightDp` | int | 48..128 | 60 | "Size": compact player height. | seen |
| `floating` | bool | | true | "Floating player". | seen |
| `floatingProtection` | bool | | true | "Floating player overlay": background protection behind the floating player. | seen |
| `floatingShadow` | bool | | false | "Show drop shadow". | seen |
| `margins` | Margins | each 0..64 | default document: `{"horizontalDp":8,"topDp":0,"bottomDp":8}` | "Compact player horizontal / bottom margin". | seen |
| `cornerRadiusDp` | int | 0..64 | 12 | "Rounded corner size" of the floating player. | seen |
| `leftHanded` | bool | | false | "Left handed mode". | seen |
| `floatingProtectionFollowsNavigation` | bool | | false (omitted when false) | "Overlay follows navigation bar color". | seen (6) |

### `compact.background` `NowPlayingWireCompactBackground` (codec `uaa`, model `nn6`)

| field | type | allowed | default | meaning | status |
|---|---|---|---|---|---|
| `color` | color source `daa.e` (SURFACE) | | `artwork-background` | Background color. | seen |
| `surface` | Surface `jia.d` | kind solid, blur, glass | `{"kind":"solid","transparencyPercent":0}` | Background fill ("Background style" / "Background transparency"). | seen |
| `protectionSurface` | Surface `kia.d` | kind none, solid | `{"kind":"none","transparencyPercent":35}` | "Background overlay". | seen |

### `compact.artwork` `NowPlayingWireCompactArtwork` (codec `qaa`, model `raa`)

| field | type | allowed / range | default | meaning | status |
|---|---|---|---|---|---|
| `style` | enum `CompactArtworkStyle` | | `full` | "Thumbnail style". | seen |
| `shape` | shape object (`yda`, third file) | validated by `eu2.x` | `{"source":"square","customCorners":null}` (omitted when default) | Thumbnail shape / rounded corners. | seen (13) |
| `paddingStartDp` | int | 0..64 | 4 (omitted when 4) | Thumbnail padding. | seen (3) |
| `paddingEndDp` | int | 0..64 | 4 | | seen (1) |
| `paddingVerticalDp` | int | 0..64 | 4 | | seen (2) |
| `clickPlayPause` | bool | | false | "Touch thumbnail to play or pause". | seen |
| `pauseButton` | bool | | false | "Show play button when paused" (overlay on thumbnail). | seen |
| `preferAnimated` | bool | | false | "Prefer animated artwork". | seen |
| `rotation` | enum `CoverRotation` | | `disabled` | "Cover rotation". | seen |
| `playIconAppearance` | icon appearance (`jda`, third file) | validated with context `STATIC_LOGICAL` (`rea.A`); `geometry.sizing` must be `{"mode":"fixed"}` or `{"mode":"target-dp","dp":24..128}` (lower bound 12 when `explicitPadding` is true) | default: target-dp 27 with explicitPadding, treatment `disabled`, palette `neutral-tonal`, opacity 100/100 | "Compact artwork Play" icon. | seen |

Legacy: `compact.artwork.roundedCornerDp` (int) is still read when `shape` is absent and converted to
a shape (`pq8.m`, uses `heightDp` and `style`).

### `compact.progress` `NowPlayingWireCompactProgress` (codec `yaa`, model `zaa`)

| field | type | default | meaning | status |
|---|---|---|---|---|
| `style` | enum `CompactProgressStyle` | `background` | "Progress style". | seen |
| `color` | color source `eaa.e` (FOREGROUND) | `artwork-accent` | "Progress bar color". | seen |
| `showBufferedProgress` | bool | false | Inverse of "Hide buffer progress". | seen |
| `invertColors` | bool | false | "Inverted colors". | seen |
| `animated` | bool | false (omitted when false) | Not labelled in strings; name says animated progress. | **code-only** |

### `compact.text` `NowPlayingWireCompactText` (codec `eba`, element codec `gba` -> `hba`)

| field | type | default | status |
|---|---|---|---|
| `title` | `CompactTextLine` | source `title`, `%title%`, heading 17.6 sp weight 600, opacity 100, margins 8/0/0, overflow `marquee`, lines exact 1 | seen |
| `subtitle` | `CompactTextLine` | source `track-artist`, `%artist%`, body 12 sp weight 300, opacity 65, margins 8/0/2, overflow `ellipsis`, lines at-most 1 | seen |

`CompactTextLine` = `NowPlayingWireCompactTextLineMembers` (codec `hba`, model `fba`/`nia`):

| field | type | allowed | default | status |
|---|---|---|---|---|
| `source` | enum text source (`lja.f`, enum `mja`; catalog in cover/controls file) | required | required | seen |
| `content` | text content (`via`) | required; `itemActions` and `usePerSplitActions` must be absent; click actions `cycle-additional-info` / `open-additional-info-context` not allowed | required | seen |
| `typography` | typography (`nja`) | required; fontSizeSp 6..110, fontWeight 100..900 in steps of 100 | required | seen |
| `layout` | text layout (`zia`) | required; `overflow` may not be `scroll` (code 4); `lines.count` 1..4; margins 0..128 | required | seen |
| `appearance` | text appearance (`qia`) | opacity values 0..100; color role FOREGROUND | | seen |
| `background` | text background (`ria`) | padding 0..64 each | | seen |
| `actionSlots` | array of `{ "slot": <slot>, "alignment": <Alignment> }` (element codec `oia`, slot codec `w9a`: same slot type as the cover/top/bottom slots) | required; exactly 3 entries whose `slot.identity` is, in order, `compact-text.title.icon.1..3` (title) or `compact-text.subtitle.icon.1..3` (subtitle); `slot.action` must be a `button.*` action; `slot.useAvailableSpace` must be false/absent; `alignment` start or end; icon `geometry.sizing` must be `layout-scale-percent` | required | seen |

Slot fields (codec `w9a`, same type as cover/controls slots): `identity` (required), `action`
(required), `presentation` (required, codec `gia`: `actionPresentation`, `iconAppearance`),
`visibility` (required, enum `SlotVisibility`), `useAvailableSpace` (bool, omitted when false).

Legacy: a text line that has `icons` and no `actionSlots` is migrated (`fha.h`), each icon being
`{identity, action, actionPresentation, iconAppearance, visibility, alignment}`.

### `compact.controls` `NowPlayingWireCompactControls` (codec `vaa`, model `waa`)

| field | type | range / rule | default | meaning | status |
|---|---|---|---|---|---|
| `slots` | array of `CompactSlot` | identities unique; see below | one slot `{identity 1000, action compact.play-pause, visibility visible}` | "Visible buttons" of the compact player. | seen |
| `nextOccurrenceId` | int (read as long) | from `max(identity)+1` (1000 when no slots) to 2147483648 | 1001 | Next free slot identity the editor will hand out. Too low: error 8. | seen |
| `backSkipSeconds` | int | no validation found | 15 | "Back amount" for `compact.back`. | seen |
| `forwardSkipSeconds` | int | no validation found | 30 | "Forward amount" for `compact.forward`. | seen |
| `swipeToSkip` | bool | | true | "Swipe to skip". | seen |
| `paddingStartDp` | int | 0..64 | 0 (omitted when 0) | Button row padding. | **code-only** |
| `paddingEndDp` | int | 0..64 | 8 (omitted when 8) | | seen (1) |
| `paddingVerticalDp` | int | 0..64 | 0 (omitted when 0) | | **code-only** |

`CompactSlot` = `NowPlayingWireCompactSlot` (codec `cba`, model `dba`). Not the `w9a` slot type:
the identity is an integer and the action catalog is `compact.*`; `presentation` is the same
`gia` type as cover/controls slots.

| field | type | allowed | default | status |
|---|---|---|---|---|
| `identity` | int (codec `w9.x`) | required; >= 1000 ("Occurrence ... outside the compact range" otherwise) | required | seen |
| `action` | string enum `CompactAction` | required | required | seen |
| `presentation` | slot presentation (`gia`) | required. `actionPresentation`: only `default` (alias `primary`) passes for compact actions (`queue-chevron` needs `button.queue`, `spacer` needs an action id ending in `.none`). `iconAppearance` validated with context `ACTION_LOGICAL` (`rea.B`); sizing `fixed` or `target-dp` 24..128 (12..128 with explicitPadding) | required | seen |
| `visibility` | enum `SlotVisibility` | | `visible` | seen |

## Expanded player (`portrait`, `landscape.expanded`) `NowPlayingWireExpanded`

Codec `wca`, model `xca`. Both orientations use the same type and the same validation (`nka.f`).

| field | type | required | default | status |
|---|---|---|---|---|
| `chrome` | `Chrome` | no | default document | seen |
| `background` | `ExpandedBackground` | no | default document | seen |
| `bars` | `Bars` | no | default document | seen |
| `cover` | cover object (`tba`, cover/controls file) | **yes** | none | seen |
| `controls` | controls object (`oba`, cover/controls file) | **yes** | none | seen |
| `auxiliary` | `Auxiliary` | no | default document | seen |

### `chrome` `NowPlayingWireChrome` (codec `y9a`, model `m3a`)

| field | type | allowed | default | meaning | status |
|---|---|---|---|---|---|
| `ignoreStatusBar` | bool | | false | "Ignore status bar": draw content under the status bar. | seen |
| `invertTopAndBottomBars` | bool | | false | "Switch top and bottom bar positions". | seen |
| `defaultProtectionColor` | color source `jaa.e` (PROTECTION) | | `theme-surface-container-low` | "Default overlay and protection color". | seen |
| `statusBar` | Surface `lia.d` | kind any | `{"kind":"none","transparencyPercent":35}` | Status bar overlay. | seen |
| `navigationBar` | Surface `lia.d` | kind any | `{"kind":"none","transparencyPercent":35}` | "Navigation bar overlay". | seen |
| `ignoreDisplayCutout` | bool | | false (omitted when false) | Draw into the display cutout area. | seen (1) |

Legacy: `statusBar` / `navigationBar` objects that have `style` or `effects` and no `kind` are
migrated.

### `background` `NowPlayingWireExpandedBackground` (codec `yca`, model `zca`)

| field | type | allowed / range | default | meaning (label) | status |
|---|---|---|---|---|---|
| `style` | enum `BackgroundStyle` | | `flat` | "Background Style". | seen |
| `color` | color source `daa.e` (SURFACE) | | `theme-surface` | "Background color". | seen |
| `preferAnimatedArtwork` | bool | | false | Use animated artwork for artwork-based styles. | seen |
| `blurLevel` | int | 0..256 | 160 | Blur strength for blur styles. | seen |
| `protection` | enum `BackgroundProtection` | | `none` | "Background Overlay". | seen |
| `protectionGradientProfile` | enum `ProtectionGradientProfile` | must be `none` when `protection` is `none` or `solid`, and must NOT be `none` for any gradient protection (code 5) | `none` | "Gradient profile". | seen |
| `protectionColor` | color source `jaa.e` (PROTECTION) | | `theme-surface` | "Background protection color". | seen |
| `protectionTransparencyPercent` | int | 0..100 | 0 | Overlay transparency. | seen |
| `gestureAction` | enum `BackgroundGesture` | | `background-gesture.queue` | "Swipe up action". | seen |
| `reflectionBlendHeightDp` | int | 0..256 | 160 (omitted when 160) | "Blend height" for `cover-reflection`. | seen (7) |
| `reflectionFill` | color source `daa.e` (SURFACE) | | `artwork-background` (omitted when default) | "Background fill" for `cover-reflection`. | seen (1) |
| `grainPercent` | int | 0..100 | 0 (omitted when 0) | "Grain". | seen (5) |
| `protectionCoveragePercent` | int | 25..300 | 100 (omitted when 100) | "Background overlay coverage": how far the gradient reaches. | **code-only** |
| `tint` | color source `daa.e` (SURFACE) | | `theme-surface` (omitted when default) | Background tint color. | seen (1) |
| `tintOpacityPercent` | int | 0..100 | 0 (omitted when 0) | "Tint opacity". | **code-only** |

Decoder note: `protection` is read by `xa1.b` and `protectionGradientProfile` by `dac.b`; they
accept exactly the same strings the writer (`w1.o`, `p69.A`) emits.

### `bars` `NowPlayingWireBars` (codec `s9a`, model `kob`)

| field | type | default | status |
|---|---|---|---|
| `top` | `TopBar` | default document | seen |
| `bottom` | `BottomBar` | default document | seen |

#### Bar appearance `NowPlayingWireBarAppearance` (codec `o9a`, model `p9a`), used by both bars

| field | type | range | default | meaning | status |
|---|---|---|---|---|---|
| `enabled` | bool | required | required | Bar shown (exact effect unconfirmed, see end). | seen |
| `sizeScale` | float | required; 0.0..1.5, finite | required | Bar / icon size multiplier. | seen |
| `surface` | Surface `lia.d` | kind any | default document `{"kind":"none","transparencyPercent":35}` | Bar background ("Background overlay"). | seen |

Default document: top `{"enabled":false,"sizeScale":1.0,...}`, bottom `{"enabled":true,"sizeScale":0.9,...}`.

Legacy: an `appearance` with `backgroundProtection`, `backgroundProtectionTransparencyPercent`
(default 35) or `effects` and no `surface` is migrated; legacy `backgroundProtection` values:
`none`, `solid`, `blur-thin`, `blur-regular`, `glass` (enum `ap7`).

#### Bar padding `NowPlayingWireBarPadding` (codec `q9a`, model `r9a`, validator `gda.a`)

| field | type | range | default when key omitted | status |
|---|---|---|---|---|
| `horizontalDp` | int | 0..128 | 0 | seen |
| `topDp` | int | 0..128 | 0 | seen |
| `bottomDp` | int | 0..128 | 0 | seen |
| `minimumHeightDp` | int | 0..128 | 0 (omitted when 0) | seen |
| `minimumItemWidthDp` | int | 0..128 | 0 (omitted when 0) | seen |
| `contentOffsetYDp` | int | -128..128 | 0 (omitted when 0) | seen |
| `maximumHeightDp` | int | -1..128 (-1 = no maximum) | -1 (omitted when -1) | seen |

When the whole `padding` object is omitted the decoder uses all zeros and -1. The app's own fresh
default is different: top `{16,0,0,...}`, bottom `{16,0,8,...}` (`mt2.v`).

#### `bars.top` `NowPlayingWireTopBar` (codec `rja`, model `sja`)

| field | type | default | status |
|---|---|---|---|
| `appearance` | Bar appearance | default document | seen |
| `content` | `TopBarContent` | default document | seen |
| `layout` | `TopBarLayout` | default document | seen |
| `slots` | array of `{ "slot": <slot w9a>, "side": <Alignment> }` (element codec `kka`, model `lka`) | 8 slots: top.1..top.5 `button.none`, top.6 `button.cast`, top.7 `button.more-action`, top.8 `button.close-player`; side `end` except top.8 `start` | seen |

Top slot rules (`nka.g` with list `e8a`): exactly 8 entries, identities `top.1` .. `top.8` in this
order (code 5 otherwise); `side` required, only `start` or `end`; `slot.action` must be a
`button.*` action; `slot.useAvailableSpace` not allowed; `slot.visibility` must fit the action and
presentation (`w5b.J`, same rule as the other slots); icon `geometry.sizing` must be
`{"mode":"fixed"}` or `{"mode":"bar-scale-percent","percent":50..150}`; presentation validated with
context `ACTION_LOGICAL`. Slot field list: see compact.text above (`w9a`, cover/controls file).

`TopBarContent` = `NowPlayingWireTopBarContent` (codec `vja`, model `kyf`):

| field | type | default | meaning | status |
|---|---|---|---|---|
| `title` | `TopBarText` | source `title`, `%title%`, opacity 100 | "Title text". | seen |
| `subtitle` | `TopBarText` | source `track-artist`, `%artist%`, opacity 65 | "Subtitle text". | seen |
| `background` | text background (`ria`, third file) | treatment `filled`, palette current, shape `rounded`, container opacity 65, padding 8/4 | Shared text background. Padding 0..64. | seen |
| `backgroundScope` | enum `TopBarBackgroundScope` | `combined` | "Background scope". | seen |

Legacy: `content.backgroundOverlay` / `content.backgroundPadding` (without `background`) are
migrated into `background`.

`TopBarText` = `NowPlayingWireTopBarText` (codec `bka`, model `cka`, validator `nka.s`):

| field | type | allowed / range | default | status |
|---|---|---|---|---|
| `source` | text source enum (`lja.f`) | required | required | seen |
| `content` | text content (`via`) | required; `itemActions`, `usePerSplitActions` must be absent; click actions `cycle-additional-info` / `open-additional-info-context` not allowed | required | seen |
| `typography` | `TopBarTypography` (polymorphic on `mode`) | | `{"mode":"responsive-bar"}` | seen |
| `color` | color source `kaa.e` (FOREGROUND) | | `automatic` | seen |
| `opacityPercent` | int | required; 0..100 | required | seen |
| `overflow` | enum `TextOverflow` | not `scroll` (code 4) | `ellipsis` | seen |
| `background` | `{ "appearance": <cga or null>, "padding": <{horizontalDp,verticalDp} or null> }` (codec `dka`) | both nullable; padding 0..64 | both null | seen (non-null padding: **code-only**) |
| `externalPadding` | `{ "horizontalDp": int, "verticalDp": int }` (codec `wja`) | each 0..128 | 0 / 0 | seen |
| `side` | Alignment or null | start, center, end | null | seen (only null) |
| `fillWidth` | bool or null | | null | seen (only null) |

`TopBarTypography` (decoder `eka.c`, writer `p69.s`), discriminator key `mode`:

| `mode` | codec | fields |
|---|---|---|
| `explicit` | `fka` | `fontFamilyRole` (required, `body`/`heading`), `fontSizeSp` (float, required, 6..110), `fontWeight` (int, required, 100..900 step 100), `italic` (bool), `lineHeightPercent` (int or null), `letterSpacingPercent` (int or null) |
| `responsive-bar` | `hka` | `lineHeightPercent` (int or null), `letterSpacingPercent` (int or null) |

(Ranges of lineHeightPercent / letterSpacingPercent come from `apf.G` / `apf.H`, typography file.)

`TopBarLayout` = `NowPlayingWireTopBarLayout` (codec `xja`, model `az4`):

| field | type | range | default when key omitted | meaning | status |
|---|---|---|---|---|---|
| `margins` | Margins | 0..128 | 0/0/0 | "Top Bar margins". | seen |
| `inControls` | bool | | false | Place the top bar inside the controls area. | seen |
| `iconSpacing` | `{ "source": TopBarSpacing, "customDp": int }` (codec `yja`) | customDp 0..96 | `{"source":"released","customDp":4}` | Icon spacing. | seen |
| `textSide` | Alignment | start, center, end only | `start` | Where title/subtitle sit. | seen |
| `textFillWidth` | bool | | false | Text takes the free width. | seen |
| `padding` | Bar padding | | all 0, max -1 (omitted when so) | | seen |
| `overContent` | bool | | false (omitted when false) | "Show over content". | **code-only** |

#### `bars.bottom` `NowPlayingWireBottomBar` (codec `u9a`, model `rq8`)

| field | type | default | status |
|---|---|---|---|
| `appearance` | Bar appearance | default document | seen |
| `layout` | `BottomBarLayout` | default document | seen |
| `slots` | array of slot (`w9a`, no wrapper) | 7 slots: `button.favorite`, `button.shuffle`, `button.queue`, `button.repeat`, `button.more-action`, `button.none`, `button.none` | seen |

Bottom slot rules: exactly 7, identities `bottom.1` .. `bottom.7` in order; action `button.*`;
`useAvailableSpace` **allowed** here; visibility rule `w5b.J`; sizing `fixed` or
`bar-scale-percent` 50..150.

`BottomBarLayout` = `NowPlayingWireBottomBarLayout` (codec `v9a`, model `eg7`):

| field | type | allowed | default when key omitted | status |
|---|---|---|---|---|
| `iconAlignment` | Alignment | start, center, end only | `center` | seen |
| `iconSpacing` | enum `BarIconSpacing` | | `bottom-equal-weighted-packed` | seen |
| `margins` | Margins | 0..128 | 0/0/0 | seen |
| `inControls` | bool | | false | seen |
| `padding` | Bar padding | | all 0, max -1 (omitted when so) | seen |

### `auxiliary` `NowPlayingWireAuxiliarySurfaces` (codec `k9a`, model `xw`)

| field | type | default | status |
|---|---|---|---|
| `seek` | `Seek` | default document | seen |
| `volume` | `Volume` | default document | seen |
| `rating` | `Rating` | default document | seen |
| `lyrics` | `{ "invertOverlayColors": bool }` (codec `qfa`, model `m81`; default false) | | seen |
| `audiobookProgress` | `AudiobookProgress` (omitted when default) | `fu2.q()` | seen (5) |

#### `auxiliary.seek` `NowPlayingWireSeek` (codec `hha`, model `iha`)

| field | type | range | default | meaning | status |
|---|---|---|---|---|---|
| `behavior` | `SeekBehavior` | | default document | Progress bar style and geometry. | seen |
| `layout` | `{ "sizeScale": float, "margins": Margins }` (codec `nha`) | sizeScale 0.2..5.0; margins 0..128 | sizeScale 1.0, margins 16/4/4 | "Progress bar margins". | seen |
| `label` | `SeekLabel` | | default document | Time / speed labels. | seen |
| `color` | color source `eaa.e` (FOREGROUND) | | `artwork-accent` | Active track color. | seen |
| `invertColors` | bool | | false | "Swap active and inactive track colors". | seen |
| `opacityPercent` | int | 0..100 | 100 (omitted when 100) | | **code-only** |
| `unplayedColor` | color source `eaa.e` | | `automatic` (omitted when default) | "Inactive track color". | seen (7) |
| `timeLabels` | `SeekTimeLabels` | | all default (omitted) | Styling of the time labels. | **code-only** |
| `thumbMatchesInactiveTrack` | bool | | false (omitted) | "Match thumb to inactive track". | **code-only** |

`SeekBehavior` (codec `jha`, model `kha`):

| field | type | default | meaning | status |
|---|---|---|---|---|
| `style` | enum `SeekStyle` | `waveform` | "Progress Bar Style". | seen |
| `missingWaveformStyle` | enum `MissingWaveformStyle` | `keep` | "Progress bar style when no waveform data is available". | seen |
| `showThumb` | bool | true | | seen |
| `showSeekOverlay` | bool | true | | seen |
| `basic` | `BasicSlider` | default document | Settings for `basic`. | seen |
| `wave` | `WaveSlider` | default document | Settings for `wave`. | seen |
| `waveform` | `WaveformAppearance` | default document | Settings for `waveform` / `waveform-bar`. | seen |
| `hideForAudiobooks` | bool | false (omitted) | "Hide for audiobooks". | seen (1) |

`BasicSlider` (codec `t9a`, model `hs9`): `thumb` (SliderThumb, default 4/20/2/4),
`showStopIndicator` (bool, default true), `showBufferedProgress` (bool, default true),
`roundedTrackSegments` (bool, default false). All seen.

`WaveSlider` (codec `ala`, model `bg0`): `wave` (WaveGeometry, default document), `thumb`
(SliderThumb, default 5/18/2/0), `showStopIndicator` (bool, default false), `showBufferedProgress`
(bool, default true). All seen. Label "Animated progress bar".

`WaveGeometry` (codec `yka`, model `zka`), all seen:

| field | type | range | default |
|---|---|---|---|
| `lengthDp` | int | 0..128 | 32 |
| `heightDp` | int | 0..24 | 4 |
| `velocityDpPerSecond` | int | 0..64 | 10 |
| `direction` | enum `WaveDirection` | | `toward-start` |
| `waveThicknessDp` | int | 1..16 | 3 |
| `trackThicknessDp` | int | 1..16 | 3 |
| `thumblessTrackGapDp` | int | 0..16 | 0 |
| `incremental` | bool | | false |

`WaveformAppearance` (codec `bla`, model `cla`), all seen:

| field | type | range | default |
|---|---|---|---|
| `sharpness` | int | 1..10 | 10 |
| `barMode` | enum `WaveformBarMode` | | `up-down` |
| `barWidthDp` | int | 1..16 | 6 |
| `barSpacingDp` | int | 1..8 | 1 |
| `reflectionSizePercent` | int | 0..100 | 75 |
| `reflectionIntensityPercent` | int | 0..100 | 75 |
| `reflectionGapDp` | int | 0..8 | 0 |

`SliderThumb` `NowPlayingWireSliderThumb` (codec `aia`, model `bia`, validator `l9a.a`), all seen:

| field | type | range | default |
|---|---|---|---|
| `widthDp` | int | required; 1..32 | required |
| `heightDp` | int | required; 1..48 | required |
| `cornerRadiusDp` | int | 0..24 | 2 |
| `trackGapDp` | int | required; 0..16 | required |

`SeekLabel` `NowPlayingWireSeekLabel` (codec `lha`, model `mha`), also used by audiobookProgress:

| field | type | range | default when key omitted | meaning | status |
|---|---|---|---|---|---|
| `showSpeed` | enum `ShowSpeed` | | `always` | "Show playback speed". | seen |
| `showTimes` | enum `ShowTimes` | | `always` | "Show position and duration". | seen |
| `timePosition` | enum `TimePosition` | | `below` | | seen |
| `speedPosition` | enum `SpeedPosition` | | `below` | | seen |
| `protection` | enum `LabelProtection` | | `when-paused` | "Text Overlay". | seen |
| `transparencyPercent` | int | 0..100 | 35 | | seen |
| `color` | color source `kaa.e` (FOREGROUND) | | `automatic` | "Text color". | seen |

Legacy: `label.inline: true` without `timePosition` becomes `timePosition: "inline"` (seek and
audiobookProgress).

`SeekTimeLabels` (codec `rha`, model `o90`), all **code-only**:

| field | type | range | default |
|---|---|---|---|
| `typography` | typography (`nja`) or null | fontSizeSp 6..110, fontWeight 100..900 step 100 | null (omitted) |
| `opacityPercent` | int | 0..100 | 100 (omitted) |
| `background` | text background (`ria`) or null | padding 0..64 | null (omitted) |
| `margins` | Margins or null | 0..128 | null (omitted) |

#### `auxiliary.volume` `NowPlayingWireVolume` (codec `qka`, model `iha`)

| field | type | range | default | meaning | status |
|---|---|---|---|---|---|
| `style` | enum `VolumeStyle` | | `hidden` | "Volume Bar Style". | seen |
| `layout` | `{ "margins": Margins, "sizeScale": float }` (codec `tka`; note key order) | margins 0..128; sizeScale 0.2..3.0 | margins 8/8/8, sizeScale 1.0 | "Volume bar margin(s)". | seen |
| `behavior` | `{ "showThumb", "showStopIndicator", "roundedTrackSegments" }` bools (codec `rka`) | | true, true, false | | seen |
| `color` | color source `eaa.e` | | `artwork-accent` | | seen |
| `invertColors` | bool | | false | | seen |
| `icons` | `{ "down": iconAppearance, "up": iconAppearance }` (codec `ska`, element `jda`) | context `STATIC_LOGICAL`; sizing `fixed` or `target-dp` 24..64 with `explicitPadding` false | default document | "Icon Color" etc. | seen |
| `opacityPercent` | int | 0..100 | 100 (omitted) | | **code-only** |
| `thumbMatchesInactiveTrack` | bool | | false (omitted) | | **code-only** |
| `inactiveColor` | color source `eaa.e` | | `automatic` (omitted) | | **code-only** |

#### `auxiliary.rating` `NowPlayingWireRating` (codec `zga`, model `aha`)

| field | type | range | default | meaning | status |
|---|---|---|---|---|---|
| `style` | enum `RatingStyle` | | `hidden` | "Rating bar Style". | seen |
| `sizeScale` | float | 0.2..3.0 | 1.0 | "Scale Factor". | seen |
| `color` | color source `eaa.e` | | `artwork-accent` | | seen |
| `background` | text background (`ria`) | padding 0..64 | treatment disabled, palette current, shape current, container opacity 65, padding 8/8 | "Rating bar overlay". | seen |
| `alignment` | Alignment | start, center, end only | `center` | "Rating bar position". | seen |
| `margins` | Margins | 0..128 | 8/8/8 | "Rating bar margin(s)". | seen |
| `opacityPercent` | int | 0..100 | 100 (omitted) | | **code-only** |
| `outlineColor` | color source `eaa.e` or null | | null (omitted) | | **code-only** |

Legacy: `rating.protection` (`always` -> filled background) and `rating.protectionTransparencyPercent`
(0..100, container opacity = 100 - value) without `background` are migrated.

#### `auxiliary.audiobookProgress` `NowPlayingWireAudiobookProgress` (codec `i9a`, model `j9a`)

| field | type | range | default | status |
|---|---|---|---|---|
| `enabled` | bool | | false | seen |
| `onlyShowForAudiobooks` | bool | | true ("Only show for audiobooks") | seen |
| `showThumb` | bool | | false | seen |
| `showSeekOverlay` | bool | | true | seen |
| `layout` | `{ "sizeScale", "margins" }` (codec `nha`) | sizeScale 0.2..5.0, margins 0..128 | 1.0, 16/4/4 | seen |
| `label` | SeekLabel | | default document label | seen |
| `color` | color source `eaa.e` | | `artwork-accent` | seen |
| `unplayedColor` | color source `eaa.e` | | `automatic` | seen |
| `invertColors` | bool | | false | seen |
| `thumb` | SliderThumb | | 4/20/2/4 | seen |
| `roundedTrackSegments` | bool | | false | seen |
| `opacityPercent` | int | 0..100 | 100 (omitted) | **code-only** |
| `thumbMatchesInactiveTrack` | bool | | false (omitted) | **code-only** |

## `landscape` `NowPlayingWireLandscapeExpanded` (codec `hfa`, model `tv6`)

| field | type | default | status |
|---|---|---|---|
| `expanded` | Expanded player (same type as `portrait`, `cover` and `controls` required) | default landscape expanded | seen |
| `layout` | `LandscapeLayout` | default document | seen |

### `landscape.layout` `NowPlayingWireLandscapeLayout` (codec `ifa`, model `jfa`)

| field | type | allowed | default | meaning | status |
|---|---|---|---|---|---|
| `leftOrder` | array of `LandscapePane` | no duplicates (code 5); any subset | `["cover","controls","queue","lyrics"]` | Vertical order of panes placed at `start`. | seen |
| `rightOrder` | array of `LandscapePane` | no duplicates | `["cover","controls","queue","lyrics"]` | Vertical order of panes placed at `end`. | seen |
| `placements` | `Placements` | | see below | Column of each element. | seen |
| `dimensions` | `Dimensions` | | see below | | seen |

`Placements` `NowPlayingWireLandscapePlacements` (codec `kfa`, model `zwe`), every field enum
`LandscapePlacement`, all seen:

| field | default when key omitted |
|---|---|
| `topBar` | `global` |
| `bottomBar` | `end` |
| `cover` | `start` |
| `controls` | `end` |
| `queue` | `hidden` |
| `lyrics` | `hidden` |

`Dimensions` `NowPlayingWireLandscapeDimensions` (codec `ffa`, model `gfa`):

| field | type | range | default | meaning | status |
|---|---|---|---|---|---|
| `queueMargins` | Margins | 0..128 | 16/0/0 | Queue pane margins. | seen |
| `lyricsMargins` | Margins | 0..128 | 16/0/0 | Lyrics pane margins. | seen |
| `coverPercent` | int | 1..100 | 100 | Size of the cover. | seen |
| `controlsPercent` | int | 1..100 | 100 | | seen |
| `queuePercent` | int | 1..100 | 100 | | seen |
| `lyricsPercent` | int | 1..100 | 100 | | seen |
| `coverFillSpace` | bool | | false | Cover fills the free space. | seen |
| `coverBehindNavigation` | bool | | false (omitted) | "Cover art behind gesture navigation". | **code-only** |
| `leftPaneWidthPercent` | int | 20..80 (`kw9.w2`) | 50 (omitted when 50) | "Left pane width". | seen (1) |

## `queue` `NowPlayingWireQueue` (codec `mga`, model `nga`)

All fields optional; all defaults below. Seen in 6 community files.

| path | type | default | status |
|---|---|---|---|
| `actions.clear` | bool | true | seen |
| `actions.filter` | bool | true | seen |
| `actions.mediaQueue` | bool | true | seen |
| `actions.radio` | bool | true | seen |
| `summary.visible` | bool | true | seen |
| `summary.position` | bool | true | seen |
| `summary.duration` | enum `QueueSummaryDuration` | `total` | seen |
| `summary.endTime` | bool | true | seen |
| `items.subtitle` | enum `QueueItemSubtitle` | `artist` | seen |
| `items.sourceIcon` | bool | true | seen |
| `items.duration` | bool | true | seen |
| `items.reorder` | enum `QueueReorder` | `always` | seen |
| `items.swipeRight` | enum `QueueSwipe` | `queue-next` | seen |
| `items.swipeLeft` | enum `QueueSwipe` | `remove` | seen |

Codecs: `actions` `oga` (model `w15`), `summary` `wga` (model `hs9`), `items` `rga` (model `az4`).

## Enums

Every enum lists all constants of its class. JSON strings are exact.

### `CompactArtworkStyle` (codec `saa.f`, enum `taa`)
| value | constant |
|---|---|
| `hidden` | HIDDEN |
| `full` | FULL |
| `default` | DEFAULT |

### `CoverRotation` (codec `hca.f`, enum `ica`; also used by `cover.presentation.rotation`)
| value | constant |
|---|---|
| `disabled` | DISABLED |
| `slow` | SLOW |
| `medium` | MEDIUM |
| `fast` | FAST |
| `slower` | SLOWER |

### `CompactProgressStyle` (codec `aba.f`, enum `bba`)
| value | constant |
|---|---|
| `bottom` | BOTTOM |
| `play-button` | PLAY_BUTTON |
| `background` | BACKGROUND |
| `disabled` | DISABLED |

### `CompactAction` (codec `paa.e`, enum `wu9`)
| value | constant |
|---|---|
| `compact.replay-30` | REPLAY_30 |
| `compact.replay-10` | REPLAY_10 |
| `compact.back` | BACK (uses `backSkipSeconds`) |
| `compact.previous` | PREVIOUS |
| `compact.previous-chapter` | PREVIOUS_CHAPTER |
| `compact.play-pause` | PLAY_PAUSE |
| `compact.stop` | STOP |
| `compact.next-chapter` | NEXT_CHAPTER |
| `compact.next` | NEXT |
| `compact.forward` | FORWARD (uses `forwardSkipSeconds`) |
| `compact.forward-10` | FORWARD_10 |
| `compact.forward-30` | FORWARD_30 |
| `compact.favorite` | FAVORITE |
| `compact.quick-rate` | QUICK_RATE |

### `SlotVisibility` (codec `x4a.f`, enum `y4a`)
| value | constant |
|---|---|
| `visible` | VISIBLE |
| `hidden` | HIDDEN |
| `when-available` | WHEN_AVAILABLE |

### `ActionPresentation` (codec `et9.f`, enum `ft9`; field of the shared slot `presentation`)
| value | constant |
|---|---|
| `default` | DEFAULT |
| `queue-chevron` | QUEUE_CHEVRON |
| `spacer` | SPACER |
| `primary` | alias of DEFAULT (read only) |

### `BackgroundStyle` (codec `ada.f`, enum `bda`)
| value | constant | UI label |
|---|---|---|
| `flat` | FLAT | Flat |
| `vertical-gradient` | VERTICAL_GRADIENT | Gradient |
| `horizontal-start-gradient` | HORIZONTAL_START_GRADIENT | Gradient from start |
| `horizontal-end-gradient` | HORIZONTAL_END_GRADIENT | Gradient from end |
| `blur` | BLUR | Blur |
| `blurry` | BLURRY | Blurry |
| `thumbnail` | THUMBNAIL | (album art, label unconfirmed) |
| `custom-blur` | CUSTOM_BLUR | (label unconfirmed) |
| `glow` | GLOW | Animated glow |
| `cover-reflection` | COVER_REFLECTION | Cover reflection |

### `BackgroundProtection` (decoder `xa1.b`, writer `w1.o`, enum `ya1`)
| value | constant | gradient (needs a profile) |
|---|---|---|
| `none` | NONE | no |
| `solid` | SOLID | no |
| `vertical-bottom` | VERTICAL_BOTTOM | yes |
| `vertical-top` | VERTICAL_TOP | yes |
| `vertical-edges` | VERTICAL_EDGES | yes |
| `horizontal-start` | HORIZONTAL_START | yes |
| `horizontal-end` | HORIZONTAL_END | yes |
| `horizontal-edges` | HORIZONTAL_EDGES | yes |

### `ProtectionGradientProfile` (decoder `dac.b`, writer `p69.A`, enum `eac`)
| value | constant | UI label |
|---|---|---|
| `none` | NONE | (no gradient) |
| `normal` | NORMAL | Normal |
| `dark` | DARK | Dark |
| `custom-edge-weighted` | CUSTOM_EDGE_WEIGHTED | Edge weighted |

### `BackgroundGesture` (codec `n9a.e`, enum `vt9`)
| value | constant | UI label |
|---|---|---|
| `background-gesture.none` | NONE | |
| `background-gesture.queue` | QUEUE | Show now playing queue |
| `background-gesture.lyrics` | LYRICS | Show lyrics |
| `background-gesture.toggle-lyrics` | TOGGLE_LYRICS | |
| `background-gesture.track-details` | TRACK_DETAILS | |

### `Alignment` (codec `hda.f`, enum `ida`)
| value | constant |
|---|---|
| `center` | CENTER |
| `start` | START |
| `end` | END |
| `space-evenly` | SPACE_EVENLY |
| `space-between` | SPACE_BETWEEN |

Per-field subsets enforced by the validator: top slot `side` and compact text `alignment`: start,
end; `textSide`, bottom `iconAlignment`, rating `alignment`, top text `side`: start, center, end.

### `BarIconSpacing` (codec `pea.f`, enum `qea`)
| value | constant |
|---|---|
| `packed` | PACKED |
| `fill-space` | FILL_SPACE |
| `size-weighted-packed` | SIZE_WEIGHTED_PACKED |
| `size-weighted-fill-space` | SIZE_WEIGHTED_FILL_SPACE |
| `bottom-equal-weighted-packed` | BOTTOM_EQUAL_WEIGHTED_PACKED |
| `bottom-equal-weighted-fill-space` | BOTTOM_EQUAL_WEIGHTED_FILL_SPACE |

### `TopBarSpacing` (codec `zja.f`, enum `aka`)
| value | constant |
|---|---|
| `small` | SMALL |
| `medium` | MEDIUM |
| `large` | LARGE |
| `extra-small` | EXTRA_SMALL |
| `custom` | CUSTOM (uses `customDp`) |
| `released-small` | RELEASED_SMALL |
| `released-medium` | RELEASED_MEDIUM |
| `released-large` | RELEASED_LARGE |
| `released-extra-small` | RELEASED_EXTRA_SMALL |
| `released` | RELEASED |

### `TopBarBackgroundScope` (codec `tja.f`, enum `uja`)
| value | constant | UI label |
|---|---|---|
| `combined` | COMBINED | Combined |
| `per-string` | PER_STRING | Per text item |

### `TextOverflow` (codec `fja.f`, enum `gja`)
| value | constant |
|---|---|
| `clip` | CLIP |
| `ellipsis` | ELLIPSIS |
| `marquee` | MARQUEE |
| `scroll` | SCROLL (rejected for compact text and top bar text) |

### `SeekStyle` (codec `pha.f`, enum `qha`)
| value | constant |
|---|---|
| `hidden` | HIDDEN |
| `basic` | BASIC |
| `wave` | WAVE |
| `waveform` | WAVEFORM |
| `waveform-bar` | WAVEFORM_BAR |

### `MissingWaveformStyle` (codec `aga.f`, enum `bga`)
| value | constant |
|---|---|
| `keep` | KEEP |
| `hidden` | HIDDEN |
| `basic` | BASIC |
| `wave` | WAVE |

### `WaveDirection` (codec `wka.f`, enum `xka`)
| value | constant |
|---|---|
| `toward-start` | TOWARD_START |
| `toward-thumb` | TOWARD_THUMB |

### `WaveformBarMode` (codec `dla.f`, enum `ela`)
| value | constant |
|---|---|
| `up-down` | UP_DOWN |
| `up` | UP |
| `up-reflection` | UP_REFLECTION |
| `down` | DOWN |
| `down-reflection` | DOWN_REFLECTION |

### `ShowSpeed` (codec `uha.f`, enum `vha`)
| value | constant |
|---|---|
| `none` | NONE |
| `always` | ALWAYS |
| `not-default` | NOT_DEFAULT |
| `paused` | PAUSED |

### `ShowTimes` (codec `wha.f`, enum `xha`)
| value | constant |
|---|---|
| `none` | NONE |
| `always` | ALWAYS |
| `paused` | PAUSED |

### `TimePosition` (codec `cia.f`, enum `dia`)
| value | constant |
|---|---|
| `above` | ABOVE |
| `inline` | INLINE |
| `below` | BELOW |

### `SpeedPosition` (codec `yha.f`, enum `zha`)
| value | constant |
|---|---|
| `above` | ABOVE |
| `below` | BELOW |

### `LabelProtection` (codec `sha.f`, enum `tha`)
| value | constant |
|---|---|
| `none` | NONE |
| `always` | ALWAYS |
| `when-paused` | WHEN_PAUSED |

### `VolumeStyle` (codec `uka.f`, enum `vka`)
| value | constant |
|---|---|
| `hidden` | HIDDEN |
| `default` | DEFAULT |
| `no-button` | NO_BUTTON |

### `RatingStyle` (codec `bha.f`, enum `cha`)
| value | constant |
|---|---|
| `hidden` | HIDDEN |
| `small` | SMALL |
| `large` | LARGE |

### `LandscapePane` (codec `lfa.f`, enum `mfa`)
| value | constant |
|---|---|
| `cover` | COVER |
| `controls` | CONTROLS |
| `queue` | QUEUE |
| `lyrics` | LYRICS |

### `LandscapePlacement` (codec `jga.f`, enum `kga`)
| value | constant |
|---|---|
| `global` | GLOBAL |
| `start` | START |
| `end` | END |
| `hidden` | HIDDEN |

### `QueueSummaryDuration` (codec `pga.f`, enum `qga`)
`total` TOTAL, `remaining` REMAINING, `both` BOTH, `hidden` HIDDEN.

### `QueueItemSubtitle` (codec `uga.f`, enum `vga`)
`artist` ARTIST, `album` ALBUM, `artist-album` ARTIST_ALBUM, `album-artist` ALBUM_ARTIST, `hidden` HIDDEN.

### `QueueReorder` (codec `sga.f`, enum `tga`)
`always` ALWAYS, `button` BUTTON, `disabled` DISABLED.

### `QueueSwipe` (codec `xga.f`, enum `yga`)
`queue-next` QUEUE_NEXT, `remove` REMOVE, `disabled` DISABLED.

### Slot identities used by the shell (validator lists)
- Top bar: `top.1` .. `top.8` (enum `e8a`, SLOT_1..SLOT_8), all eight, in order.
- Bottom bar: `bottom.1` .. `bottom.7` (enum `iu9`), all seven, in order.
- Compact text: `compact-text.title.icon.1..3`, `compact-text.subtitle.icon.1..3` (enum `fv9`).
- Compact controls: integers >= 1000 (codec `w9.x`), free choice, unique.

### Other enums referenced (constants listed for completeness; owned elsewhere)
- Surface kind `p8f`: none, solid, blur, glass (above).
- Text source `lja.f` (enum `mja`): none, title, album, track-artist, album-artist, composer,
  equalizer-configuration, equalizer-profile, next-item, queue-position, sleep-timer, media-queue,
  year, bpm, media-info, additional-artist, clean-title, track-number-title, smart-queue,
  lyrics-current, lyrics-current-translation, lyrics-current-background, additional-info, custom.
- Font family role `xia.f` (enum `yia`): body, heading.

## Minimal examples (copied from built-in styles)

Top level and compact, from `nps_internal-blurry` (`text`, `controls.slots` and
`artwork.playIconAppearance` left out: they are optional and fall back to defaults):

```json
{
  "schemaVersion": 1,
  "artworkAccentExtraction": "automatic",
  "compact": {
    "layout": {"heightDp": 60, "floating": true, "floatingProtection": true, "floatingShadow": false,
               "margins": {"horizontalDp": 8, "topDp": 0, "bottomDp": 8}, "cornerRadiusDp": 12, "leftHanded": false},
    "background": {"color": {"source": "artwork-background", "customArgb": null},
                   "surface": {"kind": "solid", "transparencyPercent": 0},
                   "protectionSurface": {"kind": "none", "transparencyPercent": 35}},
    "artwork": {"style": "full", "clickPlayPause": false, "pauseButton": false, "preferAnimated": false, "rotation": "disabled"},
    "progress": {"style": "background", "color": {"source": "artwork-accent", "customArgb": null},
                 "showBufferedProgress": false, "invertColors": false},
    "controls": {"nextOccurrenceId": 1001, "backSkipSeconds": 15, "forwardSkipSeconds": 30, "swipeToSkip": true}
  }
}
```

Portrait shell, from `nps_internal-blurry`. Not importable on its own: `portrait.cover` and
`portrait.controls` are required (see the cover/controls file). `bars.*.content` and `slots` and
`auxiliary.volume.icons` are omitted (optional, defaults apply).

```json
"portrait": {
  "chrome": {"ignoreStatusBar": false, "invertTopAndBottomBars": false,
             "defaultProtectionColor": {"source": "theme-surface-container-low", "customArgb": null},
             "statusBar": {"kind": "none", "transparencyPercent": 35},
             "navigationBar": {"kind": "none", "transparencyPercent": 35}},
  "background": {"style": "blur", "color": {"source": "theme-surface", "customArgb": null},
                 "preferAnimatedArtwork": false, "blurLevel": 160, "protection": "none",
                 "protectionGradientProfile": "none",
                 "protectionColor": {"source": "theme-surface", "customArgb": null},
                 "protectionTransparencyPercent": 0, "gestureAction": "background-gesture.queue"},
  "bars": {
    "top": {"appearance": {"enabled": true, "sizeScale": 0.75, "surface": {"kind": "none", "transparencyPercent": 35}},
            "layout": {"margins": {"horizontalDp": 0, "topDp": 0, "bottomDp": 0}, "inControls": false,
                       "iconSpacing": {"source": "released-small", "customDp": 4}, "textSide": "start", "textFillWidth": false,
                       "padding": {"horizontalDp": 16, "topDp": 0, "bottomDp": 0, "minimumHeightDp": 48, "minimumItemWidthDp": 32}}},
    "bottom": {"appearance": {"enabled": false, "sizeScale": 0.9, "surface": {"kind": "none", "transparencyPercent": 35}},
               "layout": {"iconAlignment": "center", "iconSpacing": "bottom-equal-weighted-packed",
                          "margins": {"horizontalDp": 0, "topDp": 0, "bottomDp": 8}, "inControls": false,
                          "padding": {"horizontalDp": 16, "topDp": 0, "bottomDp": 0, "minimumHeightDp": 50,
                                      "minimumItemWidthDp": 42, "maximumHeightDp": 50}}}
  },
  "auxiliary": {
    "rating": {"style": "hidden", "sizeScale": 1.0, "color": {"source": "primary", "customArgb": null},
               "background": {"appearance": {"treatment": "disabled", "palette": {"source": "current", "customContainerArgb": null},
                                             "shape": {"source": "current", "customCorners": null}, "containerOpacityPercent": 65},
                              "padding": {"horizontalDp": 8, "verticalDp": 8}},
               "alignment": "center", "margins": {"horizontalDp": 8, "topDp": 8, "bottomDp": 8}},
    "lyrics": {"invertOverlayColors": false},
    "volume": {"style": "hidden", "layout": {"margins": {"horizontalDp": 8, "topDp": 8, "bottomDp": 8}, "sizeScale": 1.0},
               "behavior": {"showThumb": true, "showStopIndicator": true, "roundedTrackSegments": false},
               "color": {"source": "primary", "customArgb": null}, "invertColors": false}
  }
}
```

Seek, from `nps_internal-blurry`:

```json
"seek": {"behavior": {"style": "waveform-bar", "missingWaveformStyle": "wave", "showThumb": true, "showSeekOverlay": true,
           "basic": {"thumb": {"widthDp": 4, "heightDp": 20, "cornerRadiusDp": 2, "trackGapDp": 4},
                     "showStopIndicator": true, "showBufferedProgress": true, "roundedTrackSegments": false},
           "wave": {"wave": {"lengthDp": 32, "heightDp": 4, "velocityDpPerSecond": 10, "direction": "toward-start",
                             "waveThicknessDp": 3, "trackThicknessDp": 3, "thumblessTrackGapDp": 0, "incremental": false},
                    "thumb": {"widthDp": 5, "heightDp": 18, "cornerRadiusDp": 2, "trackGapDp": 0},
                    "showStopIndicator": false, "showBufferedProgress": true},
           "waveform": {"sharpness": 10, "barMode": "up-down", "barWidthDp": 6, "barSpacingDp": 1,
                        "reflectionSizePercent": 75, "reflectionIntensityPercent": 75, "reflectionGapDp": 0}},
         "layout": {"sizeScale": 1.0, "margins": {"horizontalDp": 16, "topDp": 0, "bottomDp": 0}},
         "label": {"showSpeed": "none", "showTimes": "none", "timePosition": "below", "speedPosition": "below",
                   "protection": "none", "transparencyPercent": 35, "color": {"source": "automatic", "customArgb": null}},
         "color": {"source": "primary", "customArgb": null}, "invertColors": false}
```

Landscape layout, from `nps_internal-blurry`:

```json
"layout": {"leftOrder": ["cover", "controls", "queue", "lyrics"],
           "rightOrder": ["cover", "controls", "queue", "lyrics"],
           "placements": {"topBar": "end", "bottomBar": "end", "cover": "start", "controls": "end",
                          "queue": "hidden", "lyrics": "hidden"},
           "dimensions": {"queueMargins": {"horizontalDp": 16, "topDp": 0, "bottomDp": 0},
                          "lyricsMargins": {"horizontalDp": 16, "topDp": 0, "bottomDp": 0},
                          "coverPercent": 100, "controlsPercent": 100, "queuePercent": 100,
                          "lyricsPercent": 100, "coverFillSpace": false}}
```

## Legacy forms (migration)

1. **Pre-schema ("markerless") format**: a JSON object with no `schemaVersion` is converted by
   `n2d.a` / `m2d.a` (`wr9.F`). Keys found in `n2d`: `compactConfiguration`,
   `landscapeConfiguration`, flat keys such as `ignoreStatusBar`, `invertTopAndBottomBars`,
   `adaptivePrimaryColor`, `backgroundStyle`, `backgroundBlurLevel`, `backgroundProtection`,
   `backgroundGestureAction`, `topBarStyle`, `bottomBarStyle`, `bottomBarButton1..7`,
   `coverArt*`, `controlButton1..7`, `controlText1..6`, `controlsOrder`, `landscape*Position`,
   `landscape*Percent`, `landscapeLeftOrder`, `landscapeRightOrder`, `slider*`, `volumeBar*`,
   `ratingBar*`, `statusBarProtection`, `navigationBarProtection`, compact keys `size`, `floating`,
   `floatingProtection`, `floatingShadow`, `playerMargins`, `playerCornerRadius`, `leftHanded`,
   `thumbnail*`, `progress*`, `swipeToSkip`, `buttonsColor`, `backSkipAmount`, `forwardSkipAmount`
   (integer-coded; defaults in `uh8.O` / `uh8.P`). New styles should not use this form.
2. **Schema 1 legacy members** (`fha.b`; their presence aborts the fast path and `fha.h` rewrites
   them): `compact.background.{protection, transparencyPercent, protectionTransparencyPercent,
   effect, protectionColor}` (only when `surface`/`protectionSurface` are absent; `effect.kind`
   none/blur/glass maps to surface kind solid/blur/glass, `protection` none/solid to the
   protection surface); `compact.text.title.icons`, `compact.text.subtitle.icons`;
   `compact.artwork.roundedCornerDp`; `compact.useArtworkAccentColors`,
   `portrait.useArtworkAccentColors`, `landscape.expanded.useArtworkAccentColors` (true rewrites
   `primary` / `player-primary` colors and icon palettes to artwork-accent, `jq8.N` / `jq8.P`);
   `<expanded>.chrome.statusBar|navigationBar.{style, effects}`;
   `<expanded>.bars.top|bottom.appearance.{backgroundProtection,
   backgroundProtectionTransparencyPercent, effects}`; `<expanded>.controls.layout` (same keys);
   `<expanded>.bars.top.content.{backgroundOverlay, backgroundPadding}`;
   `<expanded>.auxiliary.seek.label.inline`, `<expanded>.auxiliary.audiobookProgress.label.inline`;
   `<expanded>.auxiliary.rating.{protection, protectionTransparencyPercent}`.

## Unconfirmed / could not determine

- `bars.*.appearance.enabled`: the exact visual effect (whether false hides the bar or only its
  background) was not traced into the Compose code. Default document has top `false`, bottom `true`.
- `compact.progress.animated`, `seek.opacityPercent`, `volume.opacityPercent`,
  `rating.opacityPercent`, `rating.outlineColor`, `volume.inactiveColor`: no matching UI string was
  found; meanings are from field names only.
- `backSkipSeconds` / `forwardSkipSeconds`: no range check found in the validator or parser; the
  values the UI offers were not traced.
- `landscape.layout.placements`: whether `global` is honoured for elements other than `topBar`, and
  exactly how `leftOrder` / `rightOrder` interact with `placements`, was inferred from names, not
  traced. Lists may be any duplicate-free subset; no check requires all four panes.
- `thumbnail` and `custom-blur` background styles: UI labels not matched.
- `TopBarTypography` line-height / letter-spacing ranges (`apf.G`, `apf.H`) are left to the
  typography file.
- The pre-schema conversion (`n2d`/`m2d`) exists only as smali (jadx produced no Java); the
  per-key mapping and integer codes were not documented here.
- Error code meanings (4..11) are inferred from where each code is raised, not from UI strings.
