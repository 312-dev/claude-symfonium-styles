# Shared primitive types (Symfonium 16.0.0B8)

Small value types reused across the application style (buckets `i`, `a`, `d`) and the now playing
style. Every claim cites the obfuscated class in this build (R8 map id `baa5a69d...`). "seen" = appears
in at least one of the 37 bundled/community files (`observed_all.json`); "code-only" = parser accepts
it, no file uses it.

Parsing model: hand-rolled `jd7` streaming readers. Two families exist:

- **Lenient** readers (`g3f`, `x9`, `so0`, `l8f`, ...): unknown keys are skipped, unknown enum strings
  fall back to the context default, numbers are clamped where they are used.
- **Strict** readers (`s1a` subclasses, `jba`, `iia`, `za8`, `ph8`, ...): unknown enum strings,
  missing required keys or out-of-range numbers make model construction fail (`f04.h("Failed
  requirement.")`, "Required value 'x' missing"). A failure aborts that whole object.

The application style buckets each go to their own store on import (`v01` case 24): `i` -> interface
(`o37`/`ka3`), `a` -> application (`nc0`/`k93`), `d` -> dynamic (`v34`/`w93`).

---

## Color source

Model `k72` ("ColorSelection"). Lenient parser `g3f.d` / `g3f.c`, writer `g3f.e`. Strict parsers:
subclasses of `s1a` (see contexts below).

| field | JSON type | allowed values / range | default | meaning | seen |
|---|---|---|---|---|---|
| `source` | string (or legacy int) | `g72` strings below, filtered by context | context default | which color role | seen |
| `customArgb` | int or null | signed 32-bit ARGB, e.g. `-16777216` = `0xFF000000` | null | color when `source` = `custom` | seen |

Notes:

- The writer (`g3f.e`) always writes both keys; bundled files often omit `customArgb`.
- `customArgb` alpha is forced to `0xFF` when resolved (`qj8.M`: `i | 0xFF000000`). Transparency
  comes from separate opacity fields, never from the alpha byte. `g3f.a` also accepts a numeric
  string within int range (code-only).
- Lenient, string: unknown or context-disallowed value gives the context default. Lenient, int:
  looked up in the context's legacy int map (`no7`); unmapped gives the default.
- Strict (`s1a`): unknown string throws an error; int accepted only if in the `no7` map ("Unknown
  color number"); missing `source` throws an error.
- Some places use a **bare string** instead of the object (`g3f.c`, w9 cases 27 and 29): e.g.
  `"tint": "theme-surface"`... In practice built-ins write the object form; treat bare string as
  code-only.

### Enum `g72` (source)

| value | ordinal | meaning (resolver `km2.P`/`km2.S`, label from strings.xml) |
|---|---|---|
| `automatic` | 0 | caller's default color |
| `custom` | 1 | `customArgb` (null falls back to default) |
| `primary` | 2 | "Legacy player accent" (player accent) |
| `contrasted-with-surface` | 3 | "Legacy content on surface" (onSurface) |
| `fixed-tertiary-container` | 4 | "Legacy tertiary container" |
| `player-primary` | 5 | default for icons; resolved by the caller (unconfirmed detail) |
| `theme-primary` | 6 | M3 primary |
| `theme-secondary` | 7 | M3 secondary |
| `theme-tertiary` | 8 | M3 tertiary |
| `theme-primary-container` | 9 | M3 primaryContainer |
| `theme-secondary-container` | 10 | M3 secondaryContainer |
| `theme-tertiary-container` | 11 | M3 tertiaryContainer |
| `theme-surface` | 12 | M3 surface |
| `theme-surface-container-low` | 13 | M3 surfaceContainerLow |
| `theme-inverse-surface` | 14 | M3 inverseSurface |
| `app-surface-foreground` | 15 | onSurface |
| `neutral` | 16 | onSurfaceVariant, "Muted content on surface" |
| `artwork-accent` | 17 | "Artwork - Accent": palette primary, contrast-adjusted |
| `artwork-complement` | 18 | "Artwork - Complement": accent hue +180 deg, S and L clamped 0.33..0.67 (`x14.j`) |
| `artwork-primary` | 19 | artwork palette primary |
| `artwork-secondary` | 20 | artwork palette secondary |
| `artwork-background` | 21 | "Artwork - Background" |
| `artwork-foreground` | 22 | "Artwork - Content on background" |
| `legacy-inverted` | 23 | "Legacy inverted colors": surfaceContainerLow pair swapped |
| `page-theme` | 24 | detail pages only; resolved by caller |
| `page-background` | 25 | detail pages only; resolved by caller |
| `cutout` | 26 | icon punched out of its container; only via `extra` |
| `monochrome` | 27 | "Monochrome"; only via `extra` (detail action containerColor) |

Without artwork (`km2.q`): artwork-accent = theme primary, artwork-primary = primary,
artwork-secondary = secondary, artwork-background = surface-ish `i72.F`, artwork-foreground = onSurface.

### Caller-resolved values

The generic resolver returns the caller default for these five; each caller handles them itself.

| value | constant (`g72` field) | resolves to, per caller |
|---|---|---|
| `player-primary` | `PLAYER_PRIMARY` (`H`) | Player context `sy6.o`: returns `gz9.c.a`, the **primary of the color scheme the player is drawn with**. `if1.e` builds `gz9.c` as `i7f(i72.a, i72.b)` (primary / onPrimary) of the player's scheme, which follows the artwork when the player is artwork-themed. `jq8.K` rewrites `primary` and `player-primary` to `artwork-accent` in some now playing conversions (5 call sites in `jq8`). |
| `page-theme` | `PAGE_THEME` (`a0`) | Detail pages, `jde.t`: takes the page's own theme palette (`e9h` in the page colors `pn3.h`) and picks the swatch by text role (`qn3`): SecondaryText -> `e9h.d`, Accent -> `e9h.e`, every other role -> `e9h.c`; then contrast-corrected with `l86.e`. Not contrast-forced like other sources (excluded from the 4.5:1 pass along with `artwork-complement`). `ha6` line 3037 flags it for `f96`. Picker `wn3.b`: in HEADER_CONTENT it is replaced by `automatic`. |
| `page-background` | `PAGE_BACKGROUND` (`b0`) | Detail pages: `ln3.a` treats it as `automatic` when computing the page background color itself (avoids self-reference). Picker `wn3.b` (contexts `pj3`: CONTENT, HEADER_CONTENT, BACKGROUND, ACTION_FILL, PAGE_BACKGROUND): kept only in BACKGROUND and ACTION_FILL, otherwise replaced by `automatic`. |
| `cutout` | `CUTOUT` (`c0`) | Action icon color only (`x9`, `u9.i` pass it as `extra`). `ot2` line 129: when `iconColor` is `cutout`, the icon is not painted; it is punched out of the filled container so the background shows through (`ot2.D` called with iconColor cleared). Also honoured in `aw0`, `x31`, `uf`, `ftg`, `le8`, `f9b`, `xk3` (same punch-out). |
| `monochrome` | `MONOCHROME` (`d0`) | Detail action `containerColor` only (`u9.h` extra), and palette `monochrome`. `ot2` line 140: when treatment is 1 or 3 and containerColor is `monochrome`, colors come from `tl8.y(backdrop, containerOpacity, iconOpacity, borderOpacity)`: each color is **black or white** (at the given opacity), whichever reaches 3:1 contrast against the backdrop behind the button (`tl8.x`, contrast 3.0, candidates `Color.Black`/`Color.White`). |

### Contexts (allowed set `u82`, default, legacy ints `no7`)

Let L = the 6 `theme-*` roles (primary, secondary, tertiary and their containers),
`app-surface-foreground`, `neutral`, `artwork-accent`, `artwork-complement`, `artwork-primary`,
`artwork-secondary`, `artwork-background`, `artwork-foreground`.
Let N = `automatic`, `custom`, `theme-surface`, `theme-surface-container-low`,
`theme-inverse-surface`, the 6 theme roles, `artwork-background`, `artwork-accent`,
`artwork-complement`, `artwork-primary`, `artwork-secondary`.

| context | allowed | default |
|---|---|---|
| FOREGROUND | `automatic`, `custom`, `primary`, `contrasted-with-surface`, `fixed-tertiary-container` + L | `automatic` |
| HOME | `automatic`, `custom`, `primary`, `fixed-tertiary-container` + L | `automatic` |
| ACTIVE_ICON | `player-primary`, `custom` + L minus `neutral` | `player-primary` |
| ICON | ACTIVE_ICON + `cutout` | `player-primary` |
| SURFACE | N | `automatic` |
| PROTECTION | N + `legacy-inverted` | `automatic` |
| DETAIL | N + `app-surface-foreground`, `neutral`, `artwork-foreground`, `page-theme`, `page-background` | `automatic` |

`monochrome` and `cutout` are accepted only where the caller passes them as `extra` (`u9.h` = detail
action containerColor -> monochrome; `u9.i` = detail/home iconColor -> cutout).

Legacy integer maps (`no7`), value -> source:

| ctx | map |
|---|---|
| FOREGROUND | 0 automatic, 1 primary, 2 contrasted-with-surface, 3 fixed-tertiary-container, 4 neutral, 5 theme-secondary, 6 theme-tertiary, 7 custom, 8 artwork-accent, 9 artwork-foreground, 10 artwork-background, 11 theme-primary-container, 12 theme-secondary-container, 13 theme-primary, 14 app-surface-foreground, 15 theme-tertiary-container, 16 artwork-primary, 17 artwork-secondary |
| HOME | 0 automatic, 1 primary, 2 fixed-tertiary-container, 3 theme-secondary, 4 theme-tertiary, 5 theme-primary-container, 6 theme-secondary-container, 7 app-surface-foreground, 8 neutral, 9 custom, 10 theme-primary, 11 theme-tertiary-container, 12 artwork-accent, 13 artwork-primary, 14 artwork-secondary, 15 artwork-background, 16 artwork-foreground |
| SURFACE | -1 and 0 automatic, 1 artwork-background, 2 artwork-accent, 3 theme-primary, 4 theme-secondary, 5 theme-tertiary, 6 theme-primary-container, 7 theme-secondary-container, 8 theme-tertiary-container, 9 custom, 10 theme-surface, 11 artwork-primary, 12 artwork-secondary, 13 theme-surface-container-low, 14 theme-inverse-surface |
| LYRICS_PROTECTION | 0 automatic, 1 theme-surface, 2 theme-surface-container-low, 3 theme-inverse-surface, 4 artwork-accent, 5 artwork-background, 6 theme-primary, 7 theme-secondary, 8 theme-tertiary, 9 theme-primary-container, 10 theme-secondary-container, 11 theme-tertiary-container, 12 custom, 13 legacy-inverted, 14 artwork-primary, 15 artwork-secondary |
| DETAIL | 0, 1, 2 automatic, 3 artwork-background, 4 artwork-primary, 5 artwork-secondary, 6 artwork-accent, 7 page-background, 8 custom, 9..14 theme-primary/secondary/tertiary/primary-container/secondary-container/tertiary-container, 15 theme-surface, 16 theme-surface-container-low, 17 theme-inverse-surface, 18 app-surface-foreground, 19 neutral, 20 artwork-foreground, 21 page-theme |

Strict-parser aliases (accepted on read, mapped to the canonical value; all code-only unless noted):

| parser | context | alias -> canonical |
|---|---|---|
| `kaa` | FOREGROUND | `secondary` -> theme-secondary, `tertiary` -> theme-tertiary |
| `eaa` | FOREGROUND | kaa aliases + `match-surrounding-content` -> automatic, `legacy-player-accent` -> primary, `legacy-surface-foreground` -> contrasted-with-surface, `legacy-tertiary-container` -> fixed-tertiary-container, `theme-neutral` -> neutral |
| `gaa`, `haa` | ICON, ACTIVE_ICON | `theme-neutral` -> app-surface-foreground |
| `baa`, `caa` | ICON, ACTIVE_ICON | gaa alias + `automatic` -> automatic |
| `daa` | SURFACE | `app-surface` -> automatic |
| `jaa` | PROTECTION | `app-surface` -> theme-surface, `app-soft-surface` -> theme-surface-container-low, `app-inverse-surface` -> theme-inverse-surface |
| `faa` | SURFACE | legacy ints via SURFACE map |
| `iaa` | DETAIL | legacy ints via DETAIL map |

Minimal example (built-in `as_internal-androidTV.json`, `d/navigation.background.effect`):

```json
{"source": "automatic"}
```

---

## Action appearance

Model `t9` ("ActionAppearance"), parser `x9.a(jd7, v9 ctx)`, writer `x9.b`. Used for detail page
actions, home shortcuts/tiles and the home play button (`v9` context). The now playing style has its
own icon appearance model (string `treatment` such as `"filled"`, `"outline"`, `"filled-outline"`,
`"disabled"`, seen); that one belongs to the now playing reference, not here.

| field | JSON type | range / values | default (DETAIL / HOME / PLAY) | meaning | seen |
|---|---|---|---|---|---|
| `treatment` | int | 0..3; outside -> 0 (`t9.g`) | 0 / 0 / 1 | 0 icon only, 1 "Filled", 2 "Outline", 3 "Filled + outline" | seen |
| `palette` | string (legacy int in HOME) | `wn2`, per context | `automatic-strong` / `default` (effective) / `automatic-tonal` | color pairing for icon and container | seen |
| `customIconArgb` | int or null | ARGB | null | legacy custom icon color; migrated into `iconColor` | seen |
| `customContainerArgb` | int or null | ARGB | null | legacy custom container color; migrated into `containerColor` | seen |
| `iconColor` | Color source or null | DETAIL+cutout / HOME+cutout | `{automatic}` | icon tint override | seen |
| `containerColor` | Color source or null | DETAIL+monochrome / HOME | `{automatic}` / null | container color override | seen |
| `shape` | int | 0..37, outside -> 0 | 0 | container shape (table below) | seen |
| `customCorners` | Corner spec or null | | null | corners when `shape` = 2 | seen (null only) |
| `iconOpacityPercent` | int | 0..100 (clamp at use) | 100 | | seen |
| `containerOpacityPercent` | int | 0..100 | 100 / 100 / 85 | | seen |
| `innerPaddingHorizontalDp` | int | 0..128 (`t9.e`) | 0 / 8 / 4 | | seen |
| `innerPaddingVerticalDp` | int | 0..128 (`t9.f`) | 0 / 8 / 4 | | seen |
| `outerPaddingStartDp`, `outerPaddingEndDp`, `outerPaddingTopDp`, `outerPaddingBottomDp` | int | 0..128 | 0 | margin around the button | seen |
| `borderColor` | Color source or null | DETAIL / HOME | null | outline color (treatment 2, 3); written only when non-null | seen |
| `borderOpacityPercent` | int | 0..100 | 100 | written only when != 100 | seen |
| `labelAppearance` | Label appearance | | `qa.E` | text label under/next to the action | seen (9 uses) |
| `borderThicknessPercent` | int | 0..100 (clamp at use, `x95`) | 50 | outline thickness; read only in DETAIL context, skipped elsewhere; written only when != 50 | code-only |

No clamping happens at parse time in `x9`; ranges are applied where values are used.

### Enum `wn2` (palette)

| value | label (`if8.D` via `bo2.C`) |
|---|---|
| `automatic-tonal`, `automatic-strong` | "Match player - Tonal / Strong" |
| `neutral-tonal`, `neutral-strong` | "Theme - Surface - Tonal / Strong" |
| `primary-tonal`, `primary-strong` | "Theme - Primary - ..." |
| `secondary-tonal`, `secondary-strong` | "Theme - Secondary - ..." |
| `tertiary-tonal`, `tertiary-strong` | "Theme - Tertiary - ..." |
| `artwork-accent-tonal`, `artwork-accent-strong` | "Artwork - Accent - ..." |
| `artwork-background` | "Artwork - Background" |
| `custom` | "Custom colors" (uses iconColor/containerColor) |
| `player-primary` | "Legacy player accent" |
| `protection` | "Default overlay and protection color" |
| `legacy-tertiary` | "Legacy tertiary container" |
| `monochrome` | "Monochrome" |
| `current` | overlay: keep current |
| `default`, `legacy-primary`, `none` | home tile background |

Palette contexts (`bo2`). Y = {neutral, primary, secondary, tertiary, artwork-accent} x {tonal,
strong} + `artwork-background` + `custom`; A = Y + `automatic-tonal`, `automatic-strong`.

| context | allowed | default |
|---|---|---|
| ICON | A + `player-primary`, `protection`, `legacy-tertiary`, `monochrome` | `automatic-tonal` |
| OVERLAY | A + `current` | `current` |
| HOME_TILE | Y + `default`, `legacy-primary`, `none` | `default` |
| HOME_BADGE | Y | `primary-tonal` |
| DETAIL_ACTION (v9 DETAIL) | A | `automatic-strong` |
| HOME_OVERLAY | A | `automatic-tonal` |

`v9` HOME declares `bo2.F` but `po7.C` overrides it, so in practice HOME accepts the HOME_TILE set and
legacy ints. DETAIL and HOME_PLAY_BUTTON accept strings only (an int gives the default).

Legacy int maps (`po7`): HOME_BACKGROUND 0 default, 1 legacy-primary, 2 none, 3 neutral-tonal,
4 neutral-strong, 5 primary-tonal, 6 primary-strong, 7 secondary-tonal, 8 secondary-strong,
9 tertiary-tonal, 10 tertiary-strong, 11 artwork-accent-tonal, 12 artwork-accent-strong,
13 artwork-background, 14 custom. OVERLAY_PALETTE 0 current, 1 automatic-tonal, 2 neutral-tonal,
3 primary-tonal, 4 secondary-tonal, 5 tertiary-tonal, 6 custom, 7 artwork-accent-tonal,
8 artwork-background, 9 automatic-strong, 10 neutral-strong, 11 primary-strong, 12 secondary-strong,
13 tertiary-strong, 14 artwork-accent-strong.

### Shape (int, labels `if8.E`)

| value | shape | value | shape |
|---|---|---|---|
| 0 | Round (default) | 19 | Sunny |
| 1 | Rounded square | 20 | Very sunny |
| 2 | Custom (uses `customCorners`) | 21 | Cookie 4 |
| 3 | Diamond | 22 | Cookie 7 |
| 4 | Pentagon | 23 | Cookie 9 |
| 5 | Cookie 6-sided | 24 | Cookie 12 |
| 6 | Clover 4-leaf | 25 | Ghost-ish |
| 7 | Flower | 26 | Clover 8-leaf |
| 8 | Puffy | 27 | Burst |
| 9 | Slanted | 28 | Soft burst |
| 10 | Arch | 29 | Boom |
| 11 | Fan | 30 | Soft boom |
| 12 | Arrow | 31 | Puffy diamond |
| 13 | Semi-circle | 32 | Pixel circle |
| 14 | Oval | 33 | Pixel triangle |
| 15 | Pill | 34 | Bun |
| 16 | Triangle | 35 | Heart |
| 17 | Clam shell | 36 | Square |
| 18 | Gem | 37 | System rounded corner |

3..35 are the Material 3 expressive shapes. Picker order (`mz9.b`): 2, 37, 0, 36, 1, 3..35.

### Legacy migration (`mk3`, `b03` case 16)

For detail-page action entries: if an entry has no `"action"` key but has `"presentation"` or any of
`iconColor, containerColor, iconOpacityPercent, containerOpacityPercent, shape, customCorners,
innerPaddingHorizontalDp, innerPaddingVerticalDp, outerPadding*Dp`, those keys move into a nested
`"action"` object. `treatment` comes from the legacy int `presentation` (0..7): 2,4 -> 1; 3,5 -> 2;
6,7 -> 3; else 0. `"label"` = presentation in {2,3,7}. `"presentation"` is then removed.

Also `x9.c`/`x9.d`/`t9.i`: a legacy `palette: "custom"` with `customIconArgb`/`customContainerArgb`
becomes `iconColor`/`containerColor` `{custom}` and the palette is reset to the context default
(DETAIL: contrast-adjusted, palette becomes `automatic-tonal`).

Minimal example (`as_internal-adventurous.json`, `i/overview.row.s:shortcut2 .../icon/action`):

```json
{"treatment": 0, "palette": "primary-tonal", "iconColor": {"source": "automatic"},
 "containerColor": null, "shape": 0, "iconOpacityPercent": 100, "containerOpacityPercent": 100,
 "innerPaddingHorizontalDp": 8, "innerPaddingVerticalDp": 8, "outerPaddingStartDp": 0,
 "outerPaddingEndDp": 0, "outerPaddingTopDp": 0, "outerPaddingBottomDp": 0}
```

---

## Corner spec

Model `or2` ("CornerPercents"), parser `nr2`, written by `x9` (`w1.u`) and `v1a`.

| field | JSON type | range | default | meaning | seen |
|---|---|---|---|---|---|
| `topStartPercent` | int | 0..50 (clamp at use, `or2.b`) | 50 | "Top start" corner radius, % of size | seen |
| `topEndPercent` | int | 0..50 | 50 | "Top end" | seen |
| `bottomEndPercent` | int | 0..50 | 50 | "Bottom end" | seen |
| `bottomStartPercent` | int | 0..50 | 50 | "Bottom start" | seen |

The whole object is nullable where it is used (`customCorners: null`). 50 on all corners = circle.

Example (now playing cover shape, built-in):

```json
{"topStartPercent": 6, "topEndPercent": 6, "bottomEndPercent": 6, "bottomStartPercent": 6}
```

---

## Label appearance

Model `qa` ("ActionLabelAppearance"), parser `oa`.

| field | JSON type | range | default | meaning | seen |
|---|---|---|---|---|---|
| `typography` | Text style (`jpf`, see below) | | empty override | font of the label; must not be null | seen |
| `customColorArgb` | int or null | ARGB | null | label color | seen |
| `opacityPercent` | int | 0..100 (`qa.b`) | 100 | label opacity | seen |
| `legacyOpacity` | object `ko7` or null | see below | null | older opacity form; its `normal` overrides `opacityPercent` when present (`qa.b`) | code-only |

`legacyOpacity` ("LegacyActionLabelOpacity", parser `jo7`, lenient):

| field | type | default | meaning |
|---|---|---|---|
| `normal` | int | 100 | label opacity %, clamped 0..100 at use |
| `active` | int or null | null | opacity when the action is active |
| `playing` | int or null | null | opacity while playing |

`vbe` line 878 creates it from older settings (all 100 gives the default appearance instead).

Label font size is clamped 6..32 sp at use (`qa.c`). A flat legacy form (`fontSizeSp`, `fontWeight`,
`italic`, `fontFamilyRole` directly in `labelAppearance`) was also observed in community files.

Minimal example: `{"typography": {}, "opacityPercent": 100}` (shape of default `qa.E`; built-ins write
only non-default label appearances).

---

## Text style

Four typography models exist. All keys optional.

### TextTypographyOverride (`jpf`, parser `ipf`): labels, detail pages

| field | JSON type | range (normalize `jpf.b`) | default | meaning | seen |
|---|---|---|---|---|---|
| `fontFamilyRole` | int or null | 0 body, 1 heading; else 0 | null (inherit) | which app font | seen |
| `fontSizeSp` | number or null | 6..110 (`ia6.j`) | null | size in sp | seen |
| `fontWeight` | int or null | 100..900, rounded to nearest 100 (`ia6.k`) | null | weight | seen |
| `italic` | bool | | false | | seen |
| `lineHeightPercent` | int or null | 50..250, else null | null | line height % of size | seen (1 file) |
| `letterSpacingPercent` | int or null | -25..50, else null | null | tracking % of size | seen (1 file) |

### TextTypography (`apf`, parser `zof`)

Same keys; defaults role 0, size 14.0, weight 400, italic false, line/letter null; same normalize
(`apf.b`).

### Now playing wire typography (`jka`), polymorphic on `"mode"` (`eka`)

- `"explicit"` (`fka`): `fontFamilyRole` as string `"body"`/`"heading"` (`xia`/`yia`), `fontSizeSp`,
  `fontWeight`, `italic`, `lineHeightPercent`, `letterSpacingPercent`.
- `"responsive-bar"` (`hka`): `lineHeightPercent`, `letterSpacingPercent` only.

Detailed in the now playing reference.

### Lyrics typography (`rh8`, parser `ph8`), strict

| field | JSON type | range | default | meaning | seen |
|---|---|---|---|---|---|
| `family` | Font family or null | | null (inherit) | | seen |
| `size` | float or null | 8..120 sp | null | | seen |
| `weight` | int or null | 100..900 | null | | seen |
| `italic` | bool or null | | null | | seen |
| `lineHeight` | float or null | 8..180 sp (absolute, not %) | null | | seen |
| `letterSpacing` | float or null | -10..30 sp (not em) | null | | seen |

Out-of-range values fail construction (strict). Units applied in `if8.Q` as Sp.

Example (`as_internal-adventurous.json`, `d/lyrics.appearance/main/default/typography`):

```json
{"family": {"kind": "APP_BODY", "name": ""}, "size": 38.0, "weight": 500, "italic": false,
 "lineHeight": 43.0, "letterSpacing": 0.0}
```

---

## Font family

### Lyrics font (`hd8` "LyricsFont", parser `gd8`), strict

| field | JSON type | range | default | meaning | seen |
|---|---|---|---|---|---|
| `kind` | string | `jd8`: `APP_BODY`, `APP_HEADING`, `SYSTEM`, `NAMED` | `APP_BODY` | font source | seen (SYSTEM code-only) |
| `name` | string | max 100 chars; non-blank required when `NAMED` | `""` | Google Fonts family name | seen |

| kind | resolves to (`if8.Q`) |
|---|---|
| `APP_BODY` | app bodyMedium family (`s2g.k`) |
| `APP_HEADING` | app headlineMedium family (`s2g.e`) |
| `SYSTEM` | `FontFamily.Default` (`zp5.A`) |
| `NAMED` | downloadable Google Font (`n36.c`, provider `com.google.android.gms.fonts`, variable `wght`); body font until loaded |

**How fonts are obtained.** Every font the app uses by name, including its own theme fonts, is a
downloadable Google Font fetched at runtime through Google Play services
(`n36.c` -> `l36` GoogleFont + `l96` provider; provider authority `com.google.android.gms.fonts`,
certificates `R.array.com_google_android_gms_fonts_certs`, `iq5`, `rae`). `n36.c(14, name)` requests
weights 100..900 (`wq5.E`..`wq5.M`) as static instances; `n36.c(10, name)` (used for `NAMED` lyrics
fonts and `typography.custom`) also requests each weight with the variable `wght` axis. If no
request can be built it falls back to Roboto 400 (`n36` line 179).

- The APK ships **no font files**: no `res/font`, no preloaded-fonts array, no `.ttf`/`.otf` in code
  or assets. No font-file import (document picker for fonts) exists in the code.
- So **any family name in the Google Fonts catalog** works for `NAMED` and for `typography.custom`;
  a name the provider does not know, or a device without Google Play services, silently gives the
  fallback (body font for lyrics). Names are matched exactly by the provider (`"​Plus Jakarta
  Sans"`, seen in a community file with a leading zero-width space, will not resolve).
- The only hard-coded font names in the code are the theme presets in `g05` (and `"Roboto"` in `j07`,
  `n36`, default `"Pacifico"` in `nc0`): Roboto, Montserrat, Nunito, Nunito Sans, Lato, Inter, Bebas
  Neue, Roboto Slab, Rubik, Bitter, Castoro Titling, Lexend Deca, Pacifico. There is no other
  font list in the code (searched for common catalog names and font extensions).

`qj6` preloads all NAMED names. The UI sets `"Roboto"` when NAMED is first picked (`j07` line 371).
Observed names: `Archivo`, `Courier Prime`, `"​Plus Jakarta Sans"`.

### App font preference (bucket `a`, `nc0`)

| key | JSON type | values | default |
|---|---|---|---|
| `typography` | string | `Symfonium`, `Bitter / Rubik`, `Inter`, `Lato`, `Material`, `Nunito`, `Roboto Slab`, `Lexend Deca`, `Bebas Neue`, `Castoro Titling`, `System`, `Custom` (picker `lv8`) | `Symfonium` |
| `typography.custom` | string | Google Fonts family name | `Pacifico` |

Mapping (`g05` -> `xt2.d(body, heading)`; heading font goes to display/headline/titleLarge/
titleMedium, body font to titleSmall/body/label):

| value | body | heading |
|---|---|---|
| `Symfonium` | Roboto | Montserrat |
| `Nunito` | Nunito Sans | Nunito |
| `Bitter / Rubik` | Rubik | Bitter |
| `Lato`, `Inter`, `Bebas Neue`, `Roboto Slab`, `Castoro Titling`, `Lexend Deca` | same | same |
| `Material` | default M3 Typography | |
| `System` | system font | |
| `Custom` | `typography.custom` | same |

Observed: `"Custom"`, `"Material"`, `"Symfonium"`, and an int `0` in one community file (not a
valid value; likely a broken export).

---

## Background effect

"SurfaceTreatment" (`n8f`). Two wire forms.

### Bucket `d` prefs `navigation.background.effect`, `top.bar.background.effect`

Stored as a JSON string (pref default `""`, `v34`). Decoded by `u24.f` -> `l8f.d`, encoded by `m8f.b`.

| field | JSON type | values | default | meaning | seen |
|---|---|---|---|---|---|
| `kind` | string, UPPERCASE | `o8f`: `NONE`, `SOLID`, `BLUR`, `GLASS` | `SOLID` | effect | SOLID, BLUR seen; NONE code-only (read as SOLID here) |
| `settings` | object `a8f` | below | defaults below | effect parameters | seen |
| `solidColor` | Color source (SURFACE, lenient) | | `{automatic}`; null throws an error | color for SOLID | seen |

No `transparencyPercent` in this form (fixed 0). Separate prefs: `top.bar.transparency` (default 25),
`navigation.bar.transparency`, `navigation.background.color`, `navigation.background.effect.corners`.

### Now playing form (`jba`, bucket `i`)

Lowercase `kind` (`none`, `solid`, `blur`, `glass`), required `transparencyPercent` 0..100
(strict), `solidColor` via strict `faa` (SURFACE), `settings` via `u9.d`. Subclasses restrict kinds:
`lia` all, `jia` {blur, glass, solid}, `kia` {none, solid}. The writer omits `solidColor` and
`settings` at default. Enum strings inside are lowercase too (`"fixed"`, `"legacy_thin"`, `"clear"`).

### `settings` (`a8f` "SurfaceEffectSettings"; parser `y7f` in d, `u9.d` in NP)

| field | type | range | default | seen |
|---|---|---|---|---|
| `cornerRadiusDp` | int | 0..64 (strict) | 0 | seen |
| `blur` | object `fi1` | `appearance`, `grainPercent` 0..100 (default 15) | | seen |
| `glass` | object `w16` | below | | seen |

`glass` (`w16`):

| field | type | range | default | seen |
|---|---|---|---|---|
| `appearance` | appearance | | glass defaults | seen |
| `refractionPercent` | int | 0..100 | 70 | seen |
| `depthPercent` | int | 0..100 | 65 | seen |
| `highlightsPercent` | int | 0..100 | 48 | seen |
| `edgeSoftnessDp` | int | 0..24 | 1 | seen |
| `dispersionPercent` | int | 0..100 | 0 | seen |
| `preset` | string | `y16`: `REGULAR`, `CLEAR` (lowercase in NP) | `REGULAR` | seen |

`appearance` (`l7f` "SurfaceEffectAppearance", parser `j7f`):

| field | type | range | blur default | glass default | seen |
|---|---|---|---|---|---|
| `blurRadiusDp` | float | 0..80 | 24.0 | 20.0 | seen |
| `tint` | object `d8f` | below | | | seen |
| `transparencyPercent` | int | 0..100 | 0 | 0 | seen |
| `saturationPercent` | int | 0..200 | 100 | 150 | seen |

`tint` (`d8f`, parser `c8f`):

| field | type | range | default | seen |
|---|---|---|---|---|
| `colorSource` | Color source string (SURFACE); null throws an error | | `automatic` | seen |
| `customArgb` | int or null | | null | seen |
| `opacityPercent` | int | 0..100 | 35 (blur) / 0 (glass) | seen |
| `opacityMode` | string `f8f` | `FIXED`, `LEGACY_THIN`, `LEGACY_REGULAR` | `FIXED` | FIXED, legacy_thin seen; LEGACY_REGULAR code-only |

Effective tint opacity (`d8f.b(boolean)`, called from `bs8` line 3280 with
`luminance(tintColor) >= 0.5`):

| opacityMode | light tint (luminance >= 0.5) | dark tint |
|---|---|---|
| `FIXED` | `opacityPercent` | `opacityPercent` |
| `LEGACY_THIN` | 35 | 55 |
| `LEGACY_REGULAR` | 73 | 80 |

The effect is active only for BLUR/GLASS with transparency < 100 (`n8f.c`).

**Android version gating** (`w7f.c(l7f, m7f)`): transparency 100 -> CLEAR (nothing drawn); otherwise
the real backdrop blur / glass (`x7f.NATIVE`) needs **Android 13, API 33+** (`pt2.x(i)` is
`i >= 33`) and an available backdrop source; on older Android, or without a backdrop, it falls back to
`x7f.TINT`, a flat fill of the tint color at the effective opacity (`st2.y`). The custom shader path
in `bi1` has the same floor ("API 31/32 custom shaders require logical output-stage styling").

Minimal example (`as_internal-androidTV.json`, `d/navigation.background.effect`, decoded):

```json
{"kind": "SOLID", "settings": {"blur": {"appearance": {"blurRadiusDp": 24.0, "tint":
 {"colorSource": "automatic", "opacityPercent": 35, "opacityMode": "FIXED"},
 "transparencyPercent": 0, "saturationPercent": 100}, "grainPercent": 15}, "glass": {"appearance":
 {"blurRadiusDp": 20.0, "tint": {"colorSource": "automatic", "opacityPercent": 0, "opacityMode":
 "FIXED"}, "transparencyPercent": 0, "saturationPercent": 150}, "refractionPercent": 70,
 "depthPercent": 65, "highlightsPercent": 48, "edgeSoftnessDp": 1, "dispersionPercent": 0,
 "preset": "REGULAR"}, "cornerRadiusDp": 0}, "solidColor": {"source": "automatic"}}
```

Remember the pref value itself is this object serialized to a string.

---

## Protection spec

Model `to0` ("ArtworkOverlayRegion"), parser `so0`, validation `fo4`. Used e.g. by
`overview.row.<id>` `overlayBlur`.

| field | type | range | default | meaning | seen |
|---|---|---|---|---|---|
| `enabled` | bool | | false | draw the protection | seen |
| `color` | Color source (DETAIL); null throws an error | | `{automatic}` | protection color | seen |
| `opacityPercent` | int | 0..100 (`nka.k` = `nka.m(value, IntRange(0,100))`) | 68 | | seen |
| `fadeExtentPercent` | int | 0..100 (`nka.k`) | 45 | how far the gradient reaches | seen |
| `blurEnabled` | bool | | false | blur behind | seen |
| `blurRadiusDp` | int | 0..80 | 24 | | seen |
| `metadataProfile` | string `oo0` | `MODERN`, `LEGACY_LINEAR`, `LEGACY_GRADIENT` | `MODERN` | gradient curve | MODERN, LEGACY_GRADIENT seen; LEGACY_LINEAR code-only |

Legacy migration (`l83` case 15 with `bj6`), applied if any of `strengthDp`, `coveragePercent`,
`tintArgb` is present (all code-only in samples): `strengthDp` -> `blurRadiusDp`, `coveragePercent` ->
`fadeExtentPercent`, `tintArgb` -> `color {custom, customArgb}`, and `enabled`/`blurEnabled` default
to true.

Minimal example (built-in overview row overlayBlur, defaults):

```json
{"enabled": false, "color": {"source": "automatic"}, "opacityPercent": 68, "fadeExtentPercent": 45,
 "blurEnabled": false, "blurRadiusDp": 24, "metadataProfile": "MODERN"}
```

---

## Lyrics appearance

**Authoritative bucket: `d`** (`lyrics.appearance`, `v34.q0`, string pref, default `""`, read in
`w93`). Neither interface registry (`o37`, `ka3`) references it, so a copy in bucket `i` (seen in 5
community exports) is not read by any preference definition. Parser `za8` (smali only), writer
`ab8`, model `bb8`. A separate standalone export type also exists (`l75`/`e7a`,
`"lyrics-appearance"`). Strict reader.

| field | type | range / values | default | seen |
|---|---|---|---|---|
| `main`, `background`, `translation`, `voice1`, `voice2`, `group` | LyricsStyleOverrides (`ih8`, parser `eh8`): `default`, `active`, `inactive`, each a LyricsStyle | | empty | seen |
| `timestamps`, `metadata`, `metadataTitle`, `metadataArtist`, `labels` | LyricsStyle | | empty | seen |
| `controls`, `playbackControls` | LyricsPaint `{color, opacity}` | | empty | seen |
| `progressBarColor`, `progressTextColor` | Color source or null | | null | seen |
| `fullscreen` | LyricsBackground `wb8` | below | | seen |
| `coverMargins` | `pc8` | below | | seen |
| `coverShape` | string | `MATCH_COVER`, `SQUARE`, `ROUNDED_SQUARE` | `MATCH_COVER` | MATCH_COVER seen; others code-only |
| `secondaryLineSpacing` | int | 0..48 (strict) | 0 | seen |
| `thumbnailInTopBar` | bool | | true | seen |
| `showProgressTime` | bool | | true | seen |
| `fadeDistantLines` | bool | | true | seen |
| `translationsAbove` | bool | | true | seen |
| `translationsFollowVoiceAlignment` | bool | | false | seen |
| `backgroundVocalsAbove` | bool | | false | seen |
| `glowLongSyllables` | bool | | false | seen |
| `activeLinePosition` | string | `CENTER`, `NEAR_TOP` | `CENTER` | seen |
| `blankLineIndicator` | string | `OFF`, `STATIC`, `ANIMATED` | `OFF` | OFF, ANIMATED seen; STATIC code-only |
| `seek` | `dg8` (`bg8`): `matchPlayer` bool true, `backwardSeconds` 10, `forwardSeconds` 30, seconds 1..300 strict | | | seen |

An observed `shared` key is not in the parser (ignored).

LyricsStyle (`dh8`, parser `ah8`), all nullable = inherit:

| field | type | range | seen |
|---|---|---|---|
| `typography` | lyrics Text style (`rh8`) | | seen |
| `paints` | `we8` (`ue8`): `text`, `sung`, `upcoming`, `marker`, `shadow`, each LyricsPaint | | seen |
| `emphasisScale` | float | 0.1..2.0 | seen |
| `shadowEnabled` | bool | | seen |
| `shadowRadius` | float | 0..24 | seen |
| `shadowUpcomingWords` | bool | | seen |
| `alignment` | string `wa8` | `START`, `CENTER`, `END` | seen |

LyricsPaint (`me8`, parser `ke8`): `color` Color source (FOREGROUND, lenient), `opacity` float 0..1
(strict).

Merge (`ih8.b`): `default` merged with `active` (current line) or `inactive`; the override's
typography is dropped, so typography comes only from `default`. Branch scaling (`vh8`): background
vocals 0.75x, translation 0.6x of the base size.

Cover margins (`pc8`, parser `nc8`): `useCoverMargins` true, `initialized` false, `horizontal` 16,
`top` 0, `bottom` 0 (each 0..128 strict), `landscape` object or null (`lc8`: horizontal 16, top 0,
bottom 0; seen as object 34 times).

Fullscreen background (`wb8`):

| field | type | values / range | default | seen |
|---|---|---|---|---|
| `mode` | string `zb8` | `AUTOMATIC`, `MATCH_PLAYER`, `SOLID`, `GRADIENT`, `ARTWORK`, `BLURRED_ARTWORK`, `GLOW` | `AUTOMATIC` | seen (not all values) |
| `gradientStyle` | int | see below | 2 | seen |
| `background` | PlayerBackgroundAppearance `bpb` (`zob`) | below | | seen |
| `tint` | Color source (SURFACE) | | `{theme-surface}` | seen |
| `tintOpacity` | int | 0..100 | 0 | seen |
| `animate` | bool | | true | seen |
| `protectionCoveragePercent` | int | 25..300 | 100 | code-only |

`gradientStyle` (`wb8.B`) is read only in `c3a.a0`, and only when the resolved background kind is the
gradient one (`c3a.D(...)` ordinal 3). There it is looked up with `ia6.z(int)`; any value whose
descriptor has `d == 1` is rejected and replaced by 2. Descriptor fields from `ia6.g/p/q/e` and
`r5d`: direction `by9` (UNIFORM, VERTICAL, HORIZONTAL); a reverse flag (`r5d.g`, which `ta1`
uses to reverse the color-stop list); a count argument (2 or 3).

| value | accepted | direction | count arg | reversed |
|---|---|---|---|---|
| 2 (default) | yes | VERTICAL | 2 | no |
| 3 | yes | VERTICAL | 3 | no |
| 7 | yes | HORIZONTAL | 2 | yes |
| 8 | yes | HORIZONTAL | 2 | no |
| 9 | yes | HORIZONTAL | 3 | yes |
| 10 | yes | HORIZONTAL | 3 | no |
| 1, 4, 5, 6, 11, 12, 13, anything else | no, becomes 2 | | | |

For the other resolved kinds `c3a.a0` ignores `gradientStyle` and uses fixed player background codes
(6, 11, 12 or 0). No settings screen edits this field.

`background`: `color` (SURFACE, default automatic), `blurRadius` 0..256 (160), `protection` (`ya1`:
`none`, `solid`, `vertical-bottom`, `vertical-top`, `vertical-edges`, `horizontal-start`,
`horizontal-end`, `horizontal-edges`), `protectionColor` (LYRICS_PROTECTION context),
`protectionTransparency` 0..100 (0), `protectionGradientProfile` (`eac`: `none`, `normal`, `dark`,
`custom-edge-weighted`).

Legacy flat keys (`xb8` pre-transform): `colorSource`/`customArgb` -> `background.color`;
`protectionColorSource`/`protectionCustomArgb` -> `background.protectionColor`; `blurRadius`,
`protection`, `protectionTransparency`, `protectionGradientProfile` move into `background`;
`tintColorSource`/`tintCustomArgb` -> `tint`. Int protection codes 0 none, 17 solid, 19
vertical-bottom, 20 vertical-top, 21 vertical-edges, 22 horizontal-start, 23 horizontal-end, 27
horizontal-edges; profile ints 0 none, 1 normal, 2 dark, 3 custom-edge-weighted.

Example (`as_internal-adventurous.json`, `d/lyrics.appearance`, decoded, `main` only):

```json
{"default": {"typography": {"family": {"kind": "APP_BODY", "name": ""}, "size": 38.0,
 "weight": 500, "italic": false, "lineHeight": 43.0, "letterSpacing": 0.0},
 "paints": {"text": {"color": {"source": "automatic"}}}, "shadowEnabled": false},
 "inactive": {"paints": {"text": {"color": {"source": "automatic"}, "opacity": 0.45}},
 "emphasisScale": 0.85}}
```

---

## String template

Custom text (`customText`) in now playing text slots and bars, and album / artist / genre / playlist
subtitle templates on detail pages. Pipeline: `yad.c` = `yad.o(q(r(i(h(b(...))))))`.

- `yad.b` / `ahf.a`: finds blocks with regex `\{([^{}]+)\}` and placeholders with `%([^%]+)%` (`ahf`
  static init). Blocks do not nest.
- `ahf.a`: inside a placeholder, the first single `|` (one not part of `||`) splits field and
  condition; both sides are trimmed (`v1f.N0`).
- `ahf.b`: first asks the icon resolver (`fyc` -> `yad.j`); if the text is not `icon:...`, asks the
  field resolver (`bhf`/`ibf` -> context resolver below). Missing or unknown field = empty string.
- `pi1` / `r1f.e`: conditions. `f87.A`: formatting markup. `p7h.y`: rendering, including icons.
- If any step throws, the template is shown as literal text (`yad.c` catch -> `dbd(6, str)`).

### Syntax and modifiers

| construct | form | behaviour (class) | doc |
|---|---|---|---|
| placeholder | `%field%` | value, or nothing if empty/unknown (`ahf.b`) | official |
| conditional placeholder | `%field\|condition%` | value only if condition true (`ahf.a`, `r1f.e`) | official |
| condition placeholder | `%\|condition%` | prints nothing; makes its block visible when true (`ahf.a`: empty field -> status "display" when true) | official |
| optional block | `{ ... }` | kept only if its **first** placeholder produced text or was a true condition placeholder; later placeholders do not matter (`ahf.a` returns the first placeholder's status, `yad.b` drops the block when it is empty). A block with no placeholder gets status "nonempty" and is kept | official |
| line break | `%lb%` (value `"\n"`), or `\n` typed as backslash + n | `yad.i` turns literal `\n` into a newline in template text (not in field values) | official |
| segment split | `\t` (backslash + t) | splits into left / center / right segments (`yad.o`, `yad.l`); now playing only | official |
| protection overlay | `\o` | applies the protection overlay to that segment only (official doc). Not traced in code | official |
| next item | `next.` prefix | `%next.title%`, `%next.chapter.title%`: next queue item / next chapter (`mp0`: `c2f.K(field,"next.")`); not for `output.*` | official |
| non-zero time part | `.nz` suffix on `duration.d/h/m/s/dd/hh/mm/ss` and the same parts of `chapter.*` times | hides the part when it is 0 (`c88.s`: without `.nz` a 0 part is still printed) | official |
| localized label | `%string.<name>%` | translated text (`r1f.c`); works in every context (fallback in `hv4`, `q25`, `y4b`, `mp0`) | official (2 names code-only) |
| icon | `%icon:<key>%`, `%icon:<key>\|condition%` | see Icon placeholders | official (icon pack guide) |
| literal text | anything else | trimmed at the start of the first segment and end of the last (`yad.r`, `yad.q`) | |

Field values are inserted as raw text when the resolver marks them raw (`fbd` byte 1, e.g. chapter
values in `hv4`): markup characters inside such metadata are not interpreted (`ahf.b` -> `fl4.b`).

### Icon placeholders

Parsed in `yad.j(String, dbf)`: the placeholder text must start with `icon:` (case-sensitive,
`c2f.K(str,"icon:",false)`); the rest, trimmed, is the icon key. If the key is blank or the active
icon registry (`dbf`: `w95` with an icon pack, `xf3` without) does not know it (`dbf.c` ->
`bbf.a`), the placeholder yields nothing and status "" (so it does not open its block). Otherwise it
yields an icon token (`el4` -> `cbd`) with status "display".

Keys: any icon key of the icon pack contract (see `docs/ICON_KEYS.md` of the official icon pack template, 409 keys in
`symfonium_icon_pack.xml`) plus the ten free slots `custom.0` .. `custom.9` (`yad.a` static map of
`cbf("custom.N")`). A condition works as for fields: `%icon:custom.0|quality.hires.lossless=="true"%`.

**No size or tint syntax exists in the template code.** `yad.j` takes only `icon:<key>`; there is no
further `:` or `|` option. Size and tint are inherited from the text the icon sits in (`p7h.y`): each
icon becomes an inline placeholder of exactly **1.0 em x 1.0 em** of the current font size
(`g87.V(1.0f, 8589934592L)` = 1 em) and is drawn tinted with the text color (`j2` = the slot text
color, or the ambient content color when that is unspecified). This is what the icon pack guide's
"Existing conditions, inline size, and tint apply" refers to: change the slot's font size or color
to size or tint the icon.

### Condition operators (`pi1`, tokenizer `r1f.g`)

| operator | meaning | doc |
|---|---|---|
| `==empty` | field is empty | official |
| `!=empty` | field is not empty | official |
| `==` | equals; against a quoted literal case-insensitive, field vs field exact | official |
| `!=` | not equals | official |
| `+=` | contains, case-insensitive (literal or field) | official |
| `-=` | does not contain | official |
| `>` | greater than; first number in each side is extracted (regex `[+\-−]?(?:\d+(?:\.\d+)?\|\.\d+)`) | official |
| `<` | less than, same number extraction | official |
| `[]` | inclusive numeric range `field[]"a".."b"`; bounds may be fields | official |
| `=` | single equals: case-insensitive equals with the right side taken as literal text, quotes optional | code-only |
| `&&`, `\|\|`, `( )` | and, or (`&&` binds tighter), grouping | official |

Literals: `"..."` or the smart quotes `“...”` (code-only); backslash escapes the next character. An
unquoted right side is a field name. Empty condition = true; any parse error = false; more than 512
tokens = false. `>=` and `<=` do not exist (they parse into the `=` branch and do not compare
numbers).

### Formatting markup (`fi3`; parsed in `f87.A`, applied in `p7h`)

Markers pair like brackets (stack); an unmatched marker stays literal (`gi3.C`). A backslash before a
marker (`\**`) prints it literally.

| marker | effect (`p7h` span) | doc |
|---|---|---|
| `**` | bold (`wq5.K` = weight 700) | official |
| `__` | underline | official |
| `//` | italic | official |
| `~~` | strikethrough | official |
| `^^` | uppercase (text upper-cased with the locale) | official |
| `##` | superscript: 0.7 em size, baseline shifted up 0.5 | code-only |

### Contexts and field resolvers

| context | resolver | what it accepts |
|---|---|---|
| NP: now playing (compact, expanded, bars) | `mp0.invoke` | track fields (current, or next with `next.`), `chapter.*` via `yfb.i`, `output.*` via `oh8.H`, `quality*` via `xy8.a`, `duration.<part>` via `c88.s`, `string.*` via `r1f.c` |
| album: album subtitle | `hv4` byte 3 + map `ze8.A` | `ao.a` set + format/quality fields; `chapter.*` because `le8` passes the album's `yfb`; `duration.<part>`; `string.*` |
| artist: artist subtitle | `hv4` byte 3 + map `ze8.B` (`ze8.I`) | `ze8.B` keys, `duration.<part>`, `string.*` |
| genre: genre subtitle | `hv4` byte 3 + map `ze8.C` | `ze8.C` keys, `duration.<part>`, `string.*` (context not in the docs) |
| playlist: playlist subtitle | `hv4` byte 3 + map `ze8.D` | `ze8.D` keys, `duration.<part>`, `string.*` (context not in the docs) |

### Every placeholder name

"doc" = listed in `docs_symfonium_app_wiki_other_symfonium_custom_string_template_v12.txt` for that
context. Generated by `tools/tpl_fields.py` from the code sets above; the doc check is
self-tested (it reports `next.chapter.title`, which the doc lists as a `next.` example, as not a
base name).

| placeholder | contexts | doc | meaning |
|---|---|---|---|
| `album` | NP | official | album title |
| `album.count` | artist, genre | official | number of albums |
| `album.label` | NP | code-only | record label |
| `album.raw` | NP | official | album title as tagged |
| `album.tags` | NP | official | album tags |
| `album.title` | NP | official | album title |
| `album.title.raw` | NP | official | album title as tagged |
| `album.title.version` | NP | official | album title with version |
| `album.type` | NP | official | release type |
| `album.version` | NP | official | album version |
| `albumartist` | NP, album | official (NP); code-only elsewhere | album artist |
| `artist` | NP, album | official | artist(s) |
| `artist.count` | genre | code-only | number of artists |
| `audiobook.duration` | NP | code-only | duration over the whole audiobook |
| `audiobook.duration.seconds` | NP | code-only | duration over the whole audiobook, seconds |
| `audiobook.position` | NP | code-only | position over the whole audiobook |
| `audiobook.position.seconds` | NP | code-only | position over the whole audiobook, seconds |
| `audiobook.remaining` | NP | code-only | remaining over the whole audiobook |
| `audiobook.remaining.seconds` | NP | code-only | remaining over the whole audiobook, seconds |
| `bool1` | NP | official | user toggle ("true"/"false"), flipped by a toggle action |
| `bool2` | NP | official | user toggle ("true"/"false"), flipped by a toggle action |
| `bool3` | NP | official | user toggle ("true"/"false"), flipped by a toggle action |
| `bool4` | NP | official | user toggle ("true"/"false"), flipped by a toggle action |
| `bool5` | NP | official | user toggle ("true"/"false"), flipped by a toggle action |
| `bpm` | NP | official | beats per minute |
| `chapter.all.duration` | NP, album | official (NP); code-only elsewhere | book duration |
| `chapter.all.duration.d` | NP, album | official (NP); code-only elsewhere | book duration, days part of duration; .nz hides 0 |
| `chapter.all.duration.dd` | NP, album | official (NP); code-only elsewhere | book duration, days (2-digit) part of duration; .nz hides 0 |
| `chapter.all.duration.h` | NP, album | official (NP); code-only elsewhere | book duration, hours part of duration; .nz hides 0 |
| `chapter.all.duration.hh` | NP, album | official (NP); code-only elsewhere | book duration, hours (2-digit) part of duration; .nz hides 0 |
| `chapter.all.duration.m` | NP, album | official (NP); code-only elsewhere | book duration, minutes part of duration; .nz hides 0 |
| `chapter.all.duration.mm` | NP, album | official (NP); code-only elsewhere | book duration, minutes (2-digit) part of duration; .nz hides 0 |
| `chapter.all.duration.s` | NP, album | official (NP); code-only elsewhere | book duration, seconds part of duration; .nz hides 0 |
| `chapter.all.duration.seconds` | NP, album | official (NP); code-only elsewhere | book duration, seconds |
| `chapter.all.duration.ss` | NP, album | official (NP); code-only elsewhere | book duration, seconds (2-digit) part of duration; .nz hides 0 |
| `chapter.all.position` | NP, album | official (NP); code-only elsewhere | book position |
| `chapter.all.position.d` | NP, album | official (NP); code-only elsewhere | book position, days part of duration; .nz hides 0 |
| `chapter.all.position.dd` | NP, album | official (NP); code-only elsewhere | book position, days (2-digit) part of duration; .nz hides 0 |
| `chapter.all.position.h` | NP, album | official (NP); code-only elsewhere | book position, hours part of duration; .nz hides 0 |
| `chapter.all.position.hh` | NP, album | official (NP); code-only elsewhere | book position, hours (2-digit) part of duration; .nz hides 0 |
| `chapter.all.position.m` | NP, album | official (NP); code-only elsewhere | book position, minutes part of duration; .nz hides 0 |
| `chapter.all.position.mm` | NP, album | official (NP); code-only elsewhere | book position, minutes (2-digit) part of duration; .nz hides 0 |
| `chapter.all.position.s` | NP, album | official (NP); code-only elsewhere | book position, seconds part of duration; .nz hides 0 |
| `chapter.all.position.seconds` | NP, album | official (NP); code-only elsewhere | book position, seconds |
| `chapter.all.position.ss` | NP, album | official (NP); code-only elsewhere | book position, seconds (2-digit) part of duration; .nz hides 0 |
| `chapter.all.remaining` | NP, album | official (NP); code-only elsewhere | book remaining (shown with leading -) |
| `chapter.all.remaining.d` | NP, album | official (NP); code-only elsewhere | book remaining, days part of duration; .nz hides 0 |
| `chapter.all.remaining.dd` | NP, album | official (NP); code-only elsewhere | book remaining, days (2-digit) part of duration; .nz hides 0 |
| `chapter.all.remaining.h` | NP, album | official (NP); code-only elsewhere | book remaining, hours part of duration; .nz hides 0 |
| `chapter.all.remaining.hh` | NP, album | official (NP); code-only elsewhere | book remaining, hours (2-digit) part of duration; .nz hides 0 |
| `chapter.all.remaining.m` | NP, album | official (NP); code-only elsewhere | book remaining, minutes part of duration; .nz hides 0 |
| `chapter.all.remaining.mm` | NP, album | official (NP); code-only elsewhere | book remaining, minutes (2-digit) part of duration; .nz hides 0 |
| `chapter.all.remaining.s` | NP, album | official (NP); code-only elsewhere | book remaining, seconds part of duration; .nz hides 0 |
| `chapter.all.remaining.seconds` | NP, album | official (NP); code-only elsewhere | book remaining, seconds |
| `chapter.all.remaining.ss` | NP, album | official (NP); code-only elsewhere | book remaining, seconds (2-digit) part of duration; .nz hides 0 |
| `chapter.count` | NP, album | official (NP); code-only elsewhere | chapter count |
| `chapter.duration` | NP, album | official (NP); code-only elsewhere | chapter duration |
| `chapter.duration.d` | NP, album | official (NP); code-only elsewhere | chapter duration, days part of duration; .nz hides 0 |
| `chapter.duration.dd` | NP, album | official (NP); code-only elsewhere | chapter duration, days (2-digit) part of duration; .nz hides 0 |
| `chapter.duration.h` | NP, album | official (NP); code-only elsewhere | chapter duration, hours part of duration; .nz hides 0 |
| `chapter.duration.hh` | NP, album | official (NP); code-only elsewhere | chapter duration, hours (2-digit) part of duration; .nz hides 0 |
| `chapter.duration.m` | NP, album | official (NP); code-only elsewhere | chapter duration, minutes part of duration; .nz hides 0 |
| `chapter.duration.mm` | NP, album | official (NP); code-only elsewhere | chapter duration, minutes (2-digit) part of duration; .nz hides 0 |
| `chapter.duration.s` | NP, album | official (NP); code-only elsewhere | chapter duration, seconds part of duration; .nz hides 0 |
| `chapter.duration.seconds` | NP, album | official (NP); code-only elsewhere | chapter duration, seconds |
| `chapter.duration.ss` | NP, album | official (NP); code-only elsewhere | chapter duration, seconds (2-digit) part of duration; .nz hides 0 |
| `chapter.index` | NP, album | official (NP); code-only elsewhere | chapter number |
| `chapter.position` | NP, album | official (NP); code-only elsewhere | chapter position |
| `chapter.position.d` | NP, album | official (NP); code-only elsewhere | chapter position, days part of duration; .nz hides 0 |
| `chapter.position.dd` | NP, album | official (NP); code-only elsewhere | chapter position, days (2-digit) part of duration; .nz hides 0 |
| `chapter.position.h` | NP, album | official (NP); code-only elsewhere | chapter position, hours part of duration; .nz hides 0 |
| `chapter.position.hh` | NP, album | official (NP); code-only elsewhere | chapter position, hours (2-digit) part of duration; .nz hides 0 |
| `chapter.position.m` | NP, album | official (NP); code-only elsewhere | chapter position, minutes part of duration; .nz hides 0 |
| `chapter.position.mm` | NP, album | official (NP); code-only elsewhere | chapter position, minutes (2-digit) part of duration; .nz hides 0 |
| `chapter.position.s` | NP, album | official (NP); code-only elsewhere | chapter position, seconds part of duration; .nz hides 0 |
| `chapter.position.seconds` | NP, album | official (NP); code-only elsewhere | chapter position, seconds |
| `chapter.position.ss` | NP, album | official (NP); code-only elsewhere | chapter position, seconds (2-digit) part of duration; .nz hides 0 |
| `chapter.remaining` | NP, album | official (NP); code-only elsewhere | chapter remaining (shown with leading -) |
| `chapter.remaining.d` | NP, album | official (NP); code-only elsewhere | chapter remaining, days part of duration; .nz hides 0 |
| `chapter.remaining.dd` | NP, album | official (NP); code-only elsewhere | chapter remaining, days (2-digit) part of duration; .nz hides 0 |
| `chapter.remaining.h` | NP, album | official (NP); code-only elsewhere | chapter remaining, hours part of duration; .nz hides 0 |
| `chapter.remaining.hh` | NP, album | official (NP); code-only elsewhere | chapter remaining, hours (2-digit) part of duration; .nz hides 0 |
| `chapter.remaining.m` | NP, album | official (NP); code-only elsewhere | chapter remaining, minutes part of duration; .nz hides 0 |
| `chapter.remaining.mm` | NP, album | official (NP); code-only elsewhere | chapter remaining, minutes (2-digit) part of duration; .nz hides 0 |
| `chapter.remaining.s` | NP, album | official (NP); code-only elsewhere | chapter remaining, seconds part of duration; .nz hides 0 |
| `chapter.remaining.seconds` | NP, album | official (NP); code-only elsewhere | chapter remaining, seconds |
| `chapter.remaining.ss` | NP, album | official (NP); code-only elsewhere | chapter remaining, seconds (2-digit) part of duration; .nz hides 0 |
| `chapter.title` | NP, album | official (NP); code-only elsewhere | chapter title |
| `cleantitle` | NP | official | title without added track number or explicit symbol |
| `comment` | NP | official | comment tag |
| `composer` | NP, album | official | composer |
| `description` | album, artist, playlist | official | description |
| `disc` | NP | official | disc number |
| `disctitle` | NP | official | disc subtitle |
| `duration` | NP, album, artist, genre, playlist | official | formatted duration |
| `duration.d` | NP, album, artist, genre, playlist | official | days part of duration; .nz hides 0 |
| `duration.dd` | NP, album, artist, genre, playlist | official | days (2-digit) part of duration; .nz hides 0 |
| `duration.h` | NP, album, artist, genre, playlist | official | hours part of duration; .nz hides 0 |
| `duration.hh` | NP, album, artist, genre, playlist | official | hours (2-digit) part of duration; .nz hides 0 |
| `duration.m` | NP, album, artist, genre, playlist | official | minutes part of duration; .nz hides 0 |
| `duration.mm` | NP, album, artist, genre, playlist | official | minutes (2-digit) part of duration; .nz hides 0 |
| `duration.s` | NP, album, artist, genre, playlist | official | seconds part of duration; .nz hides 0 |
| `duration.seconds` | NP, album, artist, genre, playlist | official | duration in seconds |
| `duration.ss` | NP, album, artist, genre, playlist | official | seconds (2-digit) part of duration; .nz hides 0 |
| `eq.config` | NP | official | equalizer configuration |
| `eq.profile` | NP | official | equalizer profile |
| `explicit` | NP, album | official | explicit marker glyph (🅴 explicit / 🅲 clean) |
| `favorite` | NP, album, artist, playlist | official | favorite flag |
| `filename` | NP | official | file name |
| `filepath` | NP | official | file path |
| `format` | NP, album | official | summary of codec, bit depth/sample rate, bitrate |
| `format.bitandsample` | NP, album | official | bit depth / sample rate |
| `format.bitdepth` | NP, album | official | bit depth |
| `format.bitrate` | NP, album | official | formatted bitrate |
| `format.bitrate.raw` | NP, album | official | bitrate number |
| `format.channels` | NP, album | official | channel count |
| `format.codec` | NP, album | official | codec |
| `format.samplerate` | NP, album | official | formatted sample rate |
| `format.samplerate.raw` | NP, album | official | sample rate number |
| `gender` | artist | official | artist gender |
| `genre` | NP, album, artist, genre | official | genre(s) |
| `grouping` | NP, album | official | grouping |
| `instrument` | artist | official | instrument |
| `isaudiobook` | NP, album | official (NP); code-only elsewhere | true/false |
| `label` | album | code-only | record label |
| `language` | NP, album | official | language |
| `lastSkipped` | NP, album | official | last skipped date |
| `lastSkipped.days` | NP | code-only | days since last skipped |
| `lastplayed` | NP, album, artist | official | last played date |
| `lastplayed.days` | NP, album, artist | code-only | days since last played |
| `lb` | NP, album, artist, genre, playlist | official | line break |
| `mediatype` | NP, album | official | media type |
| `mood` | NP, album, artist | official | mood |
| `movement.name` | NP | official | movement name |
| `movement.number` | NP | official | movement number |
| `movement.number.roman` | NP | official | movement number in roman numerals |
| `occasion` | NP, album | official | occasion |
| `offlinestatus` | NP, album, artist | official | offline (downloaded) status |
| `original.album` | NP | official | original album |
| `original.artist` | NP | official | original artist |
| `originaldate` | NP, album | official | original date |
| `originaldate.days` | NP, album | code-only | days since original date |
| `originaldate.year` | NP, album | official | original year |
| `output.bitdepth` | NP | code-only | output bit depth |
| `output.bitperfect` | NP | code-only | true/false |
| `output.channels` | NP | code-only | output channel count |
| `output.current` | NP | official | current local output device |
| `output.dsd.quality` | NP | code-only | DSD conversion quality |
| `output.dsd.samplerate` | NP | code-only | DSD output rate |
| `output.dsp` | NP | code-only | true/false: DSP active |
| `output.format` | NP | code-only | output sample format |
| `output.mode` | NP | code-only | standard, pcm_passthrough, android_usb_bitperfect, libusb_exclusive, hiby_smart_audio, vendor_native_dsd |
| `output.resample` | NP | code-only | normal, high_quality |
| `output.samplerate` | NP | code-only | output sample rate |
| `output.summary` | NP | code-only | path summary, e.g. Bit-perfect PCM, Resampled PCM, DSD to PCM |
| `output.transport` | NP | code-only | output transport |
| `playcount` | NP, album, artist | official | play count |
| `player.duration` | NP | official | track length |
| `player.duration.seconds` | NP | official | track length in seconds |
| `player.lyrics.over.cover` | NP | code-only | true/false: lyrics shown over cover |
| `player.paused` | NP | official | true/false |
| `player.position` | NP | official | elapsed time |
| `player.position.seconds` | NP | official | elapsed seconds |
| `player.remaining` | NP | official | remaining time |
| `player.remaining.seconds` | NP | official | remaining seconds |
| `player.repeat.mode` | NP | official | repeat mode |
| `player.shuffle.mode` | NP | official | true/false |
| `player.speed` | NP | code-only | playback speed |
| `providername` | NP, album, artist, genre | official | media provider name |
| `providertype` | NP, album, artist, genre | code-only | media provider type |
| `quality` | NP, album | code-only | localized quality label |
| `quality.high.efficiency` | NP, album | code-only | "true" if quality class is high.efficiency |
| `quality.high.quality` | NP, album | code-only | "true" if quality class is high.quality |
| `quality.hires` | NP, album | code-only | "true" if quality class is hires |
| `quality.hires.lossless` | NP, album | code-only | "true" if quality class is hires.lossless |
| `quality.lossless` | NP, album | code-only | "true" if quality class is lossless |
| `quality.lossy` | NP, album | code-only | "true" if quality class is lossy |
| `quality.low.quality` | NP, album | code-only | "true" if quality class is low.quality |
| `quality.unknown` | NP, album | code-only | "true" if quality class is unknown |
| `queue.name` | NP | official | queue name |
| `queue.position` | NP | official | position in queue |
| `queue.size` | NP | official | queue length |
| `radio.mode` | NP | official | 1 Smart Queue, 2+ Smart Flow |
| `rating` | NP, album | official | rating |
| `rating.5` | NP, album | official | rating on 5 |
| `releasedate` | NP, album | official | release date |
| `releasedate.days` | NP, album | code-only | days since release |
| `releasedate.year` | NP, album | official | release year |
| `renderer.current` | NP | official | current renderer name |
| `renderer.type` | NP | official | renderer type (e.g. Android) |
| `skipcount` | NP, album | official | skip count |
| `sleep.timer` | NP | official | sleep timer remaining |
| `sleep.timer.eos` | NP | official | sleep at end of song |
| `sleep.timer.seconds` | NP | official | sleep timer seconds |
| `sleep.timer.tracks` | NP | code-only | sleep timer tracks left |
| `smartflow` | NP | official | Smart Flow state |
| `smartqueue` | NP | official | Smart Queue state |
| `song.count` | album, artist, genre, playlist | official | number of songs |
| `status` | album | official | release status |
| `string.album.one` | all | official | localized label |
| `string.album.other` | all | official | localized label |
| `string.chapter` | all | code-only | localized "chapter" |
| `string.high.efficiency` | all | official | localized label |
| `string.high.quality` | all | official | localized label |
| `string.hires` | all | official | localized label |
| `string.hires.lossless` | all | official | localized label |
| `string.lossless` | all | official | localized label |
| `string.lossy` | all | official | localized label |
| `string.low.quality` | all | official | localized label |
| `string.time.unit.day.one` | all | official | localized label |
| `string.time.unit.day.other` | all | official | localized label |
| `string.time.unit.day.short` | all | official | localized label |
| `string.time.unit.hour.one` | all | official | localized label |
| `string.time.unit.hour.other` | all | official | localized label |
| `string.time.unit.hour.short` | all | official | localized label |
| `string.time.unit.minute.one` | all | official | localized label |
| `string.time.unit.minute.other` | all | official | localized label |
| `string.time.unit.minute.short` | all | official | localized label |
| `string.time.unit.second.one` | all | official | localized label |
| `string.time.unit.second.other` | all | official | localized label |
| `string.time.unit.second.short` | all | official | localized label |
| `string.track.one` | all | official | localized label |
| `string.track.other` | all | official | localized label |
| `string.unknown` | all | code-only | localized "unknown" |
| `style` | NP, album, artist | official | style |
| `tags` | album, artist | official | tags |
| `title` | NP, album, artist, genre, playlist | official | title (track number / explicit marker may be added per settings) |
| `title.raw` | NP, album, artist, genre, playlist | official | title as tagged |
| `track` | NP | official | track number |
| `track.tags` | NP | official | track tags |
| `type` | album, artist, playlist | official | type / release type |
| `userrating` | NP, album, artist | official | user rating |
| `userrating.5` | NP, album, artist | official | user rating on 5 |
| `version` | album, artist | official | version |
| `volume.current` | NP | official | current volume |
| `work` | NP | official | work |
| `year` | NP, album | official | year |

237 names; 40 are code-only in every context, and many more are code-only outside the context the
doc lists them for (marked). `next.` can prefix any NP track field and the `chapter.*` fields.

Value notes from code: `player.paused`, `player.shuffle.mode`, `player.lyrics.over.cover`,
`isaudiobook`, `output.dsp`, `output.bitperfect`, `quality.*` and `bool1..5` give `"true"`/`"false"`
(`String.valueOf(boolean)`); `chapter.remaining` and `chapter.all.remaining` print with a leading `-`
(`yfb.e` flag 16); `chapter.position` prints 0, `chapter.duration` hides 0 (`yfb.e` flags 24 / 8);
`explicit` prints a glyph (U+1F174 explicit, U+1F172 clean) rather than text; `genre` in the genre
context returns the genre name (`q25` case 25).

### Five real templates from built-in styles

1. `as_internal-androidTV.json`: `{(%composer|composer!=artist%)\n}%artist%`
2. `as_internal-androidTV.json`: `%album% {(%year%)}`
3. `nps_internal-fruit.json`: `{🅴 %cleantitle|explicit=="🅴"%}{🅲 %cleantitle|explicit!="🅴"%}`
4. `nps_internal-green.json`: `{🎧 %output.current|renderer.type=="Android"%}{🔊 %renderer.current|renderer.type!="Android"%}`
5. `as_internal-universal.json`: `%player.position%\t%format%\t%player.duration%`

Also (truncated here, `as_internal-floating.json`):
`%player.position%\t\o{%format|bool1=="true"%}{Dolby Atmos %|format.channels>"2" && bool1=="false"%}...`

---

## Unconfirmed / could not determine

- `\o`: behaviour taken from the official doc; the code path that applies it was not traced.
- `player-primary` outside the now playing screen: `sy6.o` (player context) is traced; other
  `z9` implementations (`wb`) were not read line by line.
- `page-background` final color: traced to the picker rules (`wn3`) and to `ln3` treating it as
  automatic when computing the page background itself; the exact swatch used for text on it was not
  followed into `ln3.n`.
- `gradientStyle`: the second `r5d` argument (2 or 3) is read as the number of gradient stops by
  analogy with the constructor shape; `ta1` builds the stop list itself, so this is unconfirmed.
  No settings screen reads `wb8.B` (only `c3a.a0` and the writer `vb8`), so it is JSON-only.
- Value formats of `player.repeat.mode`, `smartflow`, `smartqueue`, `sleep.timer*`, `eq.*`,
  `output.transport`, `output.format` were not enumerated (they come from runtime objects).
- Whether import copies a bucket-`i` `lyrics.appearance` into `d`: no such code path found; only `d`
  is read.
- Bare-string Color source form (`g3f.c`) is accepted at some call sites; which JSON paths use it was
  not enumerated.
