# Symfonium 16.0.0B8: icon packs, app icon, widgets, fonts, smart playlists, other surfaces

Scope: everything a skin author can ship or set that is NOT the style JSON body proper. Every claim
cites the obfuscated class in this build (r8 map id baa5a69d...). Marks: `seen` = present in at least
one of the 37 bundled/community files (or, for icon packs, in the official template); `code-only` =
accepted by the code but in none of them. ROOT = the local analysis workspace (decompiled APK, bundled styles, samples); it is not part of this skill.

Join points with the other references:
- Per-text font object `{"family":{"kind":...,"name":...}}`: parser `gd8` (keys `kind`,`name`), model
  `hd8` (toString "LyricsFont"), kind enum `jd8` with JSON strings from `id8`: `APP_BODY`, `APP_HEADING`,
  `SYSTEM`, `NAMED`. Text style parser `ph8` (`family`,`size`,`weight`,`italic`,`lineHeight`,`letterSpacing`).
  `NAMED` fonts are fetched with the same Google Fonts loader as the app-level custom font (`n36.c(10, name)`,
  called from `qj6`), see Fonts.
- Icon keys are the names used by `%icon:<key>%` placeholders in the string template language.
- Style body keys referenced here live in bucket `i` (registry `o37`) and bucket `a` (registry `nc0`).

---

## 1. Icon packs

### 1.1 Discovery (class `rza` = "IconPackRepository", `et6`, `yk6.j`)

| step | exact behaviour (code) | class |
|---|---|---|
| query | `PackageManager.queryIntentServices(new Intent("app.symfonium.intent.action.ICON_PACK").addCategory("android.intent.category.DEFAULT"), GET_META_DATA)` over all packages (or one package on refresh) | `rza.e` |
| visibility | Symfonium's manifest declares `<queries><intent><action android:name="app.symfonium.intent.action.ICON_PACK"/></intent></queries>`, so packs are visible on Android 11+ without QUERY_ALL_PACKAGES | AndroidManifest.xml |
| map resource | `serviceInfo.metaData.getInt("app.symfonium.iconpack.MAP")`; 0 (missing) = the service yields no packs | `rza.a` |
| resources | `getResourcesForApplication(pkg).getXml(mapId)` | `rza.a` |
| display name | `"<service label, or package name if blank> - <pack label, or pack id if blank>"` | `rza.a` |
| stored id | `"<packageName>:<packId>"` (`dt6.a`) | `rza.a` |
| cache key | `versionCode + ":" + lastUpdateTime + ":" + apkFile.lastModified()` | `rza.a` |
| refresh | dynamic receiver for `PACKAGE_ADDED`, `PACKAGE_CHANGED`, `PACKAGE_FULLY_REMOVED`, `PACKAGE_REMOVED`, `PACKAGE_REPLACED` (scheme `package`) calls `onPackageChanged(pkg)` | `et6`, `rza` |
| errors | any exception while reading a package is logged "Error discovering icon pack <pkg>" and that package yields no packs | `rza.a` |
| service code | none needed: the template service returns `null` from `onBind` and stops itself; only the manifest entry matters | template `SymfoniumIconPackService.java` |

The service must be resolvable by another app, so keep `android:exported="true"` as in the template
(Android does not return non-exported services of other packages; standard platform behaviour, not
re-verified in this APK).

### 1.2 Map XML grammar (parser `yk6.j(XmlResourceParser)`)

```xml
<symfonium-icon-pack version="1">
    <pack id="my-pack" label="My Pack">
        <icon key="playback.play" drawable="@drawable/ic_play" />
    </pack>
</symfonium-icon-pack>
```

| element / attribute | rule (code) | mark |
|---|---|---|
| `<symfonium-icon-pack>` | start tag enables parsing. `version` read with `getAttributeIntValue(null,"version",0)`; if 0, the raw string is parsed as a base-10 int. Parsing is on only when the value is exactly `1`; any other value (or missing) silently ignores every pack and icon | template |
| `<pack>` | processed only after a valid root start tag. `id` is trimmed and must fully match regex `[A-Za-z0-9._-]+` (`ht6.a`, `Matcher.matches`), otherwise the whole pack and its icons are skipped. `label` trimmed; blank or missing -> the id is used as label | template |
| `</pack>` | closes the current pack; later `<icon>` elements until the next `<pack>` are ignored | code |
| `<icon>` | must be inside a valid `<pack>`. `key` trimmed, case-sensitive, must be one of the 409 keys (set `bbf.a.b().E` plus `xaf.a` custom slots); unknown keys are dropped silently | template |
| `drawable` | `getAttributeResourceValue(null,"drawable",0)` (a compiled `@drawable/...` / `@mipmap/...` reference); if 0, the raw string with a leading `@` removed is parsed as a base-10 resource id (`"@2131230720"` works). 0 or unparsable -> icon dropped | template / code-only (numeric form) |
| duplicates | same key twice in a pack: `LinkedHashMap.put`, the later one wins. Same pack id twice in one APK: both kept; the first match wins at selection (`r91` case 5 iterates and returns the first `dt6.a` equal to the stored id) | code-only |
| empty packs | a pack with zero valid icons is dropped after parsing | code-only |
| other elements / attributes | ignored | code |

Limits: the parser has no maximum number of packs per APK and no maximum number of icons per pack.
The only caps are runtime caches: decoded `Drawable.ConstantState` cache cleared when it reaches 512
entries, and the failed-load set cleared at 512 (`gh9.H`, `w95.d`). Not limits on the pack.

### 1.3 Drawable loading, types and tinting

| aspect | behaviour | class |
|---|---|---|
| loader | `Resources.getDrawable(id, null)` on the pack's Resources (theme = null), then `mutate()`; ConstantState cached per `"<pkg>:<packId>:<resId>"` | `s8d.a`, `gh9.H`, `w95.e` |
| accepted types | whatever the framework inflates without a theme: `<vector>`, PNG/WebP/JPEG bitmaps, `<adaptive-icon>`, `<shape>`, `<layer-list>`, `<selector>`, `<animated-vector>`. Theme attributes (`?attr/...`) cannot resolve because the theme is null | `s8d.a` |
| animation | drawn as a static frame; nothing calls `Animatable.start()` | `yaf` |
| sizing | drawn into the slot the built-in vector would occupy; aspect ratio kept (scale = min(w/iw, h/ih)), centered. A drawable with no intrinsic size fills the slot | `yaf.j` |
| tint | the in-app painter `yaf` is drawn by the Material `Icon` composable (`xs6.a`), which passes a tint color filter (default `LocalContentColor`); `yaf.b` applies it with `setColorFilter`. So in-app pack icons are tinted to one color | `zaf.a`, `yaf` |
| alpha | `setAlpha(round(alpha*255))` | `yaf.a` |
| while loading / on error | the built-in vector's size is used; a failed load is logged once ("IconPackBitmapRenderer"/`w95.d`) and the transparent fallback is shown (template docs); for semantic keys the built-in icon is the fallback | `zaf.c`, `w95` |
| bitmap surfaces | outside Compose, pack icons are rasterized by `at6.c(key, sizePx, densityDpi, tintColor, alpha, paddingPx)`: `drawable.mutate().setTint(tintColor)`, `setAlpha`, drawn aspect-fit and centered into a `sizePx` square ARGB_8888 bitmap minus padding; cache key `IconPackBitmapCacheKey(iconKey, sourceCacheKey, tintColor, sizePx, densityDpi, alpha, paddingPx)` (`ys6`); cache evicted when the active pack changes; returns null when no pack is active (`dbf` not a `w95`) or the key does not resolve | `at6`, `ys6`, `zs6`, `qs5` |

Every bitmap surface passes an explicit tint, so pack colors are never kept anywhere. Callers of `at6`
(smali `Lat6;->d(...)`):

| surface | keys | tint | class |
|---|---|---|---|
| media notification actions ("NotificationActionFactory") | the action icons of the notification; logged "Notification icons from the icon pack: n/m", errors "Error rendering icon-pack notification icons" | `-1` (white), size 24 dp x density | `ec0.u` -> `m92` |
| notification small (status bar) icon | not from the pack: `Notification.Builder.setSmallIcon(int resId, int level)` takes an app resource id | n/a | `gh9` |
| home-screen widgets ("WidgetIconRenderStyle(sizePx, densityDpi, colorControlNormal, onPrimary)") | `action.favorite`, `action.favorite.filled`, `playback.play.filled`, `playback.pause.filled`, `playback.previous`, `playback.next` | favorite/play/pause: `onPrimary` = color `widget_on_primary` / `widget_on_primary_dark` / `widget_on_primary_light` by widget theme; previous/next: a tint passed in by the caller; `colorControlNormal` (resolved `android:colorControlNormal`) is the other style color | `pq9` (smali_classes3), `gg1` byte 8 |
| launcher shortcuts (`ShortcutInfo.Builder.setIcon`) | `playback.playlist.play`, `playback.personal.mix` | `0xFF000000` (black); falls back to `Icon.createWithResource` when null | `s50` |
| Android Auto / media browser items | `rating.half`, `rating.star.filled`, `status.download.done`, `status.downloading`, `status.favorite.filled`, `status.offline.available` | tint passed by caller (not traced) | `eq9` |

Untinted surfaces: none found, in-app or bitmap.

### 1.4 Resolution and fallback chain (`w95.a/b/e`, `ckd`, `kyf.o`)

For a key K with an active pack:
1. The pack maps K -> load that drawable (exact key match only).
2. Else, if K is `custom.0`..`custom.9` -> `xaf.b`, an empty transparent 24x24 vector named
   "CustomIconSlot": nothing is drawn and the slot is treated as unavailable (`w95.c` reports custom keys
   available only when mapped).
3. Else K's own built-in vector from the registry (`yt2.A()` / provider map), `navigation.back` via its own
   fallback (`ckd.a`).
4. Unknown key (not in the registry): the `media.album` icon (`ckd` field E) in `w95.a`; `w95.b` returns null.

There is NO suffix stripping: an unmapped `action.favorite.filled` falls back to the built-in
`action.favorite.filled` vector, never to the pack's `action.favorite`. A pack that maps only the base
key therefore shows mixed styles for the state variant.

Suffix semantics (template docs, consistent with the 55 suffixed keys in the registry; per-key "state of" notes in 1.7):

| suffix | meaning | count | keys without a base key |
|---|---|---|---|
| `.selected` | selected tab / selected navigation destination | 31 | none |
| `.filled` | explicit "on" state (favorite set, etc.); for `playback.play`/`playback.pause` it is a different usage site (other playback controls), not a state | 19 | `status.favorite.filled` |
| `.on` | explicit on state of a toggle | 4 | `interface.screen.on` is a setting name, not a state |
| `.active` | active state (e.g. Smart Flow running) | 1 | none |

### 1.5 Active pack preference

| key | bucket | type | default | value format | mark |
|---|---|---|---|---|---|
| `active.icon.pack.id` | `i` (`o37.t`) | string | `""` (built-in icons) | `"<applicationId>:<packId>"`, e.g. `"com.solar.iconpack:solar"` | seen (4 distinct values in samples) |

UI: Settings > Interface > Theme, icons, font and colors > Icon pack (strings `icon.pack`,
`icon.pack.count.one/other` "%1$d icon(s)"). Because the key is in bucket `i`, an application style
export carries it, but only the id: the APK is never embedded.

Pack not installed: selection (`r91` case 5) finds no discovered pack whose id equals the stored string
and returns no external resolver, so built-in icons are used; the stored id is kept, and the picker shows
it as `"<id> (Unavailable)"` (string `icon.pack.missing`, used in `wie`/`dqf`). Installing the pack later
triggers the package receiver and re-discovery; since selection matches the stored id, the pack should
become active without re-importing the style (inferred from `et6` + `r91`, not run).

### 1.6 Built-in icon variants without a pack

None. There is no preference choosing outlined/rounded/sharp/filled built-in icons: the full pref
inventory of `o37`, `nc0`, `v34`, `di8` contains no such key, and strings.xml has no such option. The
only built-in icon switch is `quick.rate.thumb.icons` (bucket `d`, bool, default false, `v34.Q7`,
label "Thumb icons for quick rate"): quick-rate shows `rating.thumbs.up.down` / `rating.thumb.up` /
`rating.thumb.down` instead of stars.

### 1.7 Complete icon key list (proof of completeness)

Source of truth in the APK: registry `yt2.A()` (393 `cbf.a("...")` entries, one per key, no duplicates)
merged in `c9f` case 5 with 6 provider keys (`provider.audiobookshelf`, `provider.emby`,
`provider.jellyfin`, `provider.kodi`, `provider.plex`, `provider.subsonic`), plus the 10 custom slots in
`xaf.a`. The parser accepts exactly `keySet(registry) U xaf.a`.

| set | count |
|---|---|
| APK registry keys (yt2 393 + c9f 6) | 399 |
| APK custom slots (`xaf.a`) | 10 |
| APK total accepted keys | **409** (409 unique) |
| template docs/ICON_KEYS.md table rows | **409** (409 unique) |
| keys in APK but not in ICON_KEYS.md | **none** (empty set) |
| keys in ICON_KEYS.md but not in APK | **none** (empty set) |
| template map XML | every key mapped exactly twice (two packs) |

Method: `grep -o 'cbf.a("[^"]*")' yt2.java` + provider literals from `c9f.java` + `xaf.a`, vs. the first
column of ICON_KEYS.md; `comm -23` / `comm -13` both empty. Lists kept at
`apk_icon_keys.txt` (not included) and `tpl_icon_keys.txt`.

Group counts: action 79, settings 57, library 56, playback 50, interface 42, media 26, system 24,
output 15, provider 15, navigation 13, rating 11, status 11, custom 10.

The "meaning" column is copied from ICON_KEYS.md (it is per-group generic there). "Referenced by" lists
up to six classes (other than the registry) that contain the key as a literal: the usage sites to open
when you need to know exactly where an icon appears. Keys marked "only built dynamically / registry"
are looked up through computed strings (settings ids, action ids).


#### `action.*` (79 keys)

| key | meaning (ICON_KEYS.md) | referenced by (classes, besides registry yt2) | notes |
|---|---|---|---|
| `action.add` | User action or command | ci2, e8g, ei2, oi2, om8, vbe |  |
| `action.archive` | Archive files as a ZIP | (only built dynamically / registry) |  |
| `action.cancel` | User action or command | ane, vk4 |  |
| `action.check` | User action or command | bwc, ch8, ci2, pt2, sgc, th2 |  |
| `action.checklist` | User action or command | em8, oyb, tl8, zr6 |  |
| `action.clear.all` | User action or command | oi2 |  |
| `action.close` | User action or command | ei2, luc, vh2, vk4, vr, zh8 |  |
| `action.copy` | User action or command | a26, el8, gk8, wl0 |  |
| `action.delete` | User action or command | af8, ci2, ei2, gz, l72, le8 |  |
| `action.delete.forever` | User action or command | l67, tm8 |  |
| `action.delete.missing` | User action or command | tm8 |  |
| `action.delete.sweep` | User action or command | om8, tm8, wp |  |
| `action.details` | User action or command | cb3, l67 |  |
| `action.download` | User action or command | sf8 |  |
| `action.download.file` | User action or command | le8, w0, ze8 |  |
| `action.drag.handle` | User action or command | jq8, sgc, tv7, yf8 |  |
| `action.duplicates.remove` | User action or command | (only built dynamically / registry) |  |
| `action.edit` | User action or command | ci2, ei2, vd, w0, xkh, y1b |  |
| `action.edit.note` | User action or command | em8, oyb, ptd |  |
| `action.export` | User action or command | m70 |  |
| `action.favorite` | User action or command | bs8, cb3, ha6, le8, ml1, nt2 |  |
| `action.favorite.filled` | User action or command | bs8, cb3, ft2, ha6, le8, nt2 | state of `action.favorite` |
| `action.help` | User action or command | ei2, mt8, pq8, yu8 |  |
| `action.hide` | User action or command | gcc |  |
| `action.home.add` | User action or command | (only built dynamically / registry) |  |
| `action.import` | User action or command | ei2, oi2, xs8 |  |
| `action.info` | User action or command | af8, ei2, eq9, ew8, lm8, lp8 |  |
| `action.lock` | User action or command | gu8, th2, yu8 |  |
| `action.more` | User action or command | c3a, cb3, ci2, ha6, k0, om8 |  |
| `action.more.horizontal` | User action or command | (only built dynamically / registry) |  |
| `action.open.externally` | User action or command | qj8, vh2, wl0 | settings id qj8: `theme.icon-pack.catalog` |
| `action.pin` | User action or command | af8, zh8 |  |
| `action.play.history.reset` | User action or command | gcc, gz, tn8 |  |
| `action.played.mark` | User action or command | gcc |  |
| `action.playlist.add` | User action or command | ft2, gcc, gk8, ja5, le8, lh8 |  |
| `action.playlist.add.button` | User action or command | cb3 |  |
| `action.playlist.create` | User action or command | vf |  |
| `action.playlist.import` | User action or command | w0 |  |
| `action.playlist.open` | User action or command | k0 |  |
| `action.queue.add` | User action or command | vl0, wzd |  |
| `action.queue.next` | User action or command | vl0, wzd |  |
| `action.refresh` | User action or command | (only built dynamically / registry) |  |
| `action.remove` | User action or command | ci2, ei2, vbe |  |
| `action.reorder` | User action or command | em8, lh8, oyb, zh8 |  |
| `action.reset` | User action or command | ci2, gcc, luc, zh8 |  |
| `action.restore` | User action or command | blc, lp8, y31 |  |
| `action.save` | User action or command | oi2, vh2 |  |
| `action.search` | User action or command | bo0, c42, cb3, em8, ir7, ktb |  |
| `action.search.off` | User action or command | em8, kd5, ktb, tl8, y31 |  |
| `action.select.all` | User action or command | bwc |  |
| `action.selection.remove` | User action or command | (only built dynamically / registry) |  |
| `action.share` | User action or command | cb3, l67, th2, w0 |  |
| `action.share.file` | User action or command | cb3, l67, le8 |  |
| `action.shortcut.add` | User action or command | xbe |  |
| `action.shuffle` | User action or command | q17, u5d, vl0, wzd |  |
| `action.skip.history.reset` | User action or command | gcc, tn8 |  |
| `action.sort` | User action or command | el8, of8, vr |  |
| `action.sort.alpha` | User action or command | th2, vr |  |
| `action.sort.direction.down` | User action or command | cg8, f59, sf8, vr |  |
| `action.sort.direction.up` | User action or command | cg8, sf8, vr |  |
| `action.swap` | User action or command | vh2 |  |
| `action.sync` | User action or command | c42, em8, gu8, gz, kd5, oi2 |  |
| `action.sync.disabled` | User action or command | gz, th2, vr |  |
| `action.toggle.bool.1` | User action or command | cb3 |  |
| `action.toggle.bool.1.filled` | User action or command | cb3 | state of `action.toggle.bool.1` |
| `action.toggle.bool.2` | User action or command | cb3 |  |
| `action.toggle.bool.2.filled` | User action or command | cb3 | state of `action.toggle.bool.2` |
| `action.toggle.bool.3` | User action or command | cb3 |  |
| `action.toggle.bool.3.filled` | User action or command | cb3 | state of `action.toggle.bool.3` |
| `action.toggle.bool.4` | User action or command | cb3 |  |
| `action.toggle.bool.4.filled` | User action or command | cb3 | state of `action.toggle.bool.4` |
| `action.toggle.bool.5` | User action or command | cb3 |  |
| `action.toggle.bool.5.filled` | User action or command | cb3 | state of `action.toggle.bool.5` |
| `action.unlock` | User action or command | lp8 |  |
| `action.upload` | User action or command | gcc |  |
| `action.visibility` | User action or command | f5e, vk4 |  |
| `action.visibility.filled` | User action or command | ane, gz | state of `action.visibility` |
| `action.visibility.off` | User action or command | (only built dynamically / registry) |  |
| `action.visibility.off.filled` | User action or command | ane, gz | state of `action.visibility.off` |

#### `custom.*` (10 keys)

| key | meaning (ICON_KEYS.md) | referenced by (classes, besides registry yt2) | notes |
|---|---|---|---|
| `custom.0` | Custom icon 0: pack-defined optional slot; default numeral 0 | yad | xaf.a slot; no built-in icon (transparent CustomIconSlot) |
| `custom.1` | Custom icon 1: pack-defined optional slot; default numeral 1 | yad | xaf.a slot; no built-in icon (transparent CustomIconSlot) |
| `custom.2` | Custom icon 2: pack-defined optional slot; default numeral 2 | yad | xaf.a slot; no built-in icon (transparent CustomIconSlot) |
| `custom.3` | Custom icon 3: pack-defined optional slot; default numeral 3 | yad | xaf.a slot; no built-in icon (transparent CustomIconSlot) |
| `custom.4` | Custom icon 4: pack-defined optional slot; default numeral 4 | yad | xaf.a slot; no built-in icon (transparent CustomIconSlot) |
| `custom.5` | Custom icon 5: pack-defined optional slot; default numeral 5 | yad | xaf.a slot; no built-in icon (transparent CustomIconSlot) |
| `custom.6` | Custom icon 6: pack-defined optional slot; default numeral 6 | yad | xaf.a slot; no built-in icon (transparent CustomIconSlot) |
| `custom.7` | Custom icon 7: pack-defined optional slot; default numeral 7 | yad | xaf.a slot; no built-in icon (transparent CustomIconSlot) |
| `custom.8` | Custom icon 8: pack-defined optional slot; default numeral 8 | yad | xaf.a slot; no built-in icon (transparent CustomIconSlot) |
| `custom.9` | Custom icon 9: pack-defined optional slot; default numeral 9 | yad | xaf.a slot; no built-in icon (transparent CustomIconSlot) |

#### `interface.*` (42 keys)

| key | meaning (ICON_KEYS.md) | referenced by (classes, besides registry yt2) | notes |
|---|---|---|---|
| `interface.align.left` | Interface control or display option | (only built dynamically / registry) |  |
| `interface.black.mode` | Interface control or display option | xle |  |
| `interface.chevron.right` | Interface control or display option | au8, d11, jde, paf, qh5, u5d |  |
| `interface.collapse.down` | Interface control or display option | cb3, hoe, lh8, q17, vk4, wk8 |  |
| `interface.collapse.up` | Interface control or display option | hoe, vk4 |  |
| `interface.color.fill` | Interface control or display option | qj8, yg6 | settings id qj8: `theme.color.source` |
| `interface.color.picker` | Interface control or display option | qj8, xle | settings id qj8: `theme.color.seed`, xle: `color` |
| `interface.contrast` | Interface control or display option | qj8 | settings id qj8: `theme.color.contrast` |
| `interface.corner.shape` | Interface control or display option | (only built dynamically / registry) |  |
| `interface.crop.square` | Interface control or display option | th2 |  |
| `interface.dark.mode` | Interface control or display option | qj8, xle | settings id qj8: `theme.mode` |
| `interface.display.cutout` | Interface control or display option | (only built dynamically / registry) |  |
| `interface.display.foldable` | Interface control or display option | th2 |  |
| `interface.dropdown` | Interface control or display option | em8 |  |
| `interface.eink` | Interface control or display option | xle | settings id xle: `eink` |
| `interface.expand` | Interface control or display option | gk8 |  |
| `interface.filter` | Interface control or display option | c42, gz, kd5, th2, wt2 |  |
| `interface.filter.filled` | Interface control or display option | gz, wt2 | state of `interface.filter` |
| `interface.filter.list` | Interface control or display option | kd5, x95, xbe |  |
| `interface.font.size` | Interface control or display option | qj8 | settings id qj8: `theme.typography.family` |
| `interface.gradient` | Interface control or display option | (only built dynamically / registry) |  |
| `interface.grid` | Interface control or display option | em8, jb2, le8, m1b, pk8, tl8 |  |
| `interface.icon.size` | Interface control or display option | yg6 |  |
| `interface.image.aspect.ratio` | Interface control or display option | d65 |  |
| `interface.light.mode` | Interface control or display option | xle |  |
| `interface.list` | Interface control or display option | ci2, em8, jb2, le8, m1b, oyb |  |
| `interface.list.numbered` | Interface control or display option | ptd, th2, zh8 |  |
| `interface.night.auto` | Interface control or display option | xle | settings id xle: `theme.mode` |
| `interface.overscan` | Interface control or display option | (only built dynamically / registry) |  |
| `interface.palette` | Interface control or display option | c42, fl0, jt2, qj8, tmf, xle | settings id xle: `system` |
| `interface.screen.on` | Interface control or display option | th2 | no base key exists |
| `interface.screen.rotation` | Interface control or display option | th2 |  |
| `interface.search.recent` | Interface control or display option | cg8 |  |
| `interface.space` | Interface control or display option | (only built dynamically / registry) |  |
| `interface.swipe.left` | Interface control or display option | f59 |  |
| `interface.swipe.right` | Interface control or display option | f59 |  |
| `interface.swipe.up` | Interface control or display option | (only built dynamically / registry) |  |
| `interface.tab` | Interface control or display option | gk8 |  |
| `interface.theme` | Interface control or display option | qj8, xle | settings id qj8: `theme.custom.selection`, xle: `custom` |
| `interface.touch` | Interface control or display option | f59, gk8 |  |
| `interface.transition` | Interface control or display option | ane, zh8 |  |
| `interface.view.module` | Interface control or display option | xbe |  |

#### `library.*` (56 keys)

| key | meaning (ICON_KEYS.md) | referenced by (classes, besides registry yt2) | notes |
|---|---|---|---|
| `library.album.artists` | Library section, library shortcut, or selected library state | bd1, in9, ptd |  |
| `library.album.artists.selected` | Library section, library shortcut, or selected library state | bd1, in9 | state of `library.album.artists` |
| `library.album.artists.shortcut` | Library section, library shortcut, or selected library state | c42, ir7 |  |
| `library.album.tags` | Library section, library shortcut, or selected library state | c42, in9, ir7, yr |  |
| `library.album.tags.selected` | Library section, library shortcut, or selected library state | in9, yr | state of `library.album.tags` |
| `library.albums` | Library section, library shortcut, or selected library state | bu, c42, in9, ir7 |  |
| `library.albums.all` | Library section, library shortcut, or selected library state | c42, in9, ir7, wu, xbe |  |
| `library.albums.all.selected` | Library section, library shortcut, or selected library state | in9, wu | state of `library.albums.all` |
| `library.albums.selected` | Library section, library shortcut, or selected library state | bu, in9 | state of `library.albums` |
| `library.artist.tags` | Library section, library shortcut, or selected library state | c42, in9, ir7, rl0 |  |
| `library.artist.tags.selected` | Library section, library shortcut, or selected library state | in9, rl0 | state of `library.artist.tags` |
| `library.artists` | Library section, library shortcut, or selected library state | in9, lvf, o20, om0, vq |  |
| `library.artists.selected` | Library section, library shortcut, or selected library state | in9, lvf, om0 | state of `library.artists` |
| `library.artists.shortcut` | Library section, library shortcut, or selected library state | c42, ir7 |  |
| `library.compilation.artists` | Library section, library shortcut, or selected library state | c42, fg2, in9, ir7 |  |
| `library.compilation.artists.selected` | Library section, library shortcut, or selected library state | fg2, in9 | state of `library.compilation.artists` |
| `library.compilations` | Library section, library shortcut, or selected library state | c42, gg2, in9, ir7 |  |
| `library.compilations.selected` | Library section, library shortcut, or selected library state | gg2, in9 | state of `library.compilations` |
| `library.composers` | Library section, library shortcut, or selected library state | c42, in9, ir7, tj2 |  |
| `library.composers.selected` | Library section, library shortcut, or selected library state | in9, tj2 | state of `library.composers` |
| `library.countries` | Library section, library shortcut, or selected library state | c42, in9, ir7, vl |  |
| `library.countries.selected` | Library section, library shortcut, or selected library state | in9, vl | state of `library.countries` |
| `library.files` | Library section, library shortcut, or selected library state | c42, evb, gz, ir7 |  |
| `library.genres` | Library section, library shortcut, or selected library state | bo0, c42, gk8, in9, ir7, jb2 |  |
| `library.genres.selected` | Library section, library shortcut, or selected library state | in9, xy5 | state of `library.genres` |
| `library.grouping` | Library section, library shortcut, or selected library state | c42, in9, ir7, zn |  |
| `library.grouping.selected` | Library section, library shortcut, or selected library state | in9, zn | state of `library.grouping` |
| `library.internet.radios` | Library section, library shortcut, or selected library state | c42, e77, gz, in9, ir7 |  |
| `library.internet.radios.selected` | Library section, library shortcut, or selected library state | e77, in9 | state of `library.internet.radios` |
| `library.labels` | Library section, library shortcut, or selected library state | c42, di7, in9, ir7 |  |
| `library.labels.selected` | Library section, library shortcut, or selected library state | di7, in9 | state of `library.labels` |
| `library.languages` | Library section, library shortcut, or selected library state | c42, in9, ir7, pi7, ptd, th2 |  |
| `library.languages.selected` | Library section, library shortcut, or selected library state | in9, pi7 | state of `library.languages` |
| `library.main` | Library section, library shortcut, or selected library state | c42, ci2, xbe |  |
| `library.media.types` | Library section, library shortcut, or selected library state | c42, in9, ir7, rp |  |
| `library.media.types.selected` | Library section, library shortcut, or selected library state | in9, rp | state of `library.media.types` |
| `library.mix.decade` | Library section, library shortcut, or selected library state | ane, c42, vbe |  |
| `library.moods` | Library section, library shortcut, or selected library state | c42, in9, ir7, ub9 |  |
| `library.moods.selected` | Library section, library shortcut, or selected library state | in9, ub9 | state of `library.moods` |
| `library.occasions` | Library section, library shortcut, or selected library state | c42, in9, ir7, up |  |
| `library.occasions.selected` | Library section, library shortcut, or selected library state | in9, up | state of `library.occasions` |
| `library.playlists` | Library section, library shortcut, or selected library state | bo0, byb, c42, ci2, gz, in9 |  |
| `library.playlists.selected` | Library section, library shortcut, or selected library state | byb, in9 | state of `library.playlists` |
| `library.recently.added` | Library section, library shortcut, or selected library state | ml1 |  |
| `library.song.moods` | Library section, library shortcut, or selected library state | ase, c42, in9, ir7 |  |
| `library.song.moods.selected` | Library section, library shortcut, or selected library state | ase, in9 | state of `library.song.moods` |
| `library.song.styles` | Library section, library shortcut, or selected library state | c42, in9, ir7, pse |  |
| `library.song.styles.selected` | Library section, library shortcut, or selected library state | in9, pse | state of `library.song.styles` |
| `library.song.tags` | Library section, library shortcut, or selected library state | c42, in9, ir7, qse |  |
| `library.song.tags.selected` | Library section, library shortcut, or selected library state | in9, qse | state of `library.song.tags` |
| `library.styles` | Library section, library shortcut, or selected library state | c42, d4f, in9, ir7 |  |
| `library.styles.selected` | Library section, library shortcut, or selected library state | d4f, in9 | state of `library.styles` |
| `library.tracks` | Library section, library shortcut, or selected library state | c42, gz, in9, ir7, rse, xbe |  |
| `library.tracks.selected` | Library section, library shortcut, or selected library state | in9, rse | state of `library.tracks` |
| `library.years` | Library section, library shortcut, or selected library state | c42, in9, ir7, nn6, plg, ptd |  |
| `library.years.selected` | Library section, library shortcut, or selected library state | in9, plg | state of `library.years` |

#### `media.*` (26 keys)

| key | meaning (ICON_KEYS.md) | referenced by (classes, besides registry yt2) | notes |
|---|---|---|---|
| `media.album` | Media item type or media metadata concept | bwc, c3a, c42, ckd, gu8, hc4 |  |
| `media.album.filled` | Media item type or media metadata concept | ir7 | state of `media.album` |
| `media.artist` | Media item type or media metadata concept | ane, bwc, i47, o20, ptd, vq |  |
| `media.artist.image` | Media item type or media metadata concept | c3a, gk8, ha6, jde, jq, ki8 |  |
| `media.bpm` | Media item type or media metadata concept | nn6, ptd |  |
| `media.composer` | Media item type or media metadata concept | ha6, o20, ptd, vl0, vq, xh6 |  |
| `media.file` | Media item type or media metadata concept | jde, kz3, le8, oyb, tm8, vz2 |  |
| `media.file.present` | Media item type or media metadata concept | pk8, s4h, ze8 |  |
| `media.folder` | Media item type or media metadata concept | af8, ag8, d11, jde, luc, mt8 |  |
| `media.genre` | Media item type or media metadata concept | bwc, fl0, iw4, ki8, m1b, ptd |  |
| `media.grouping` | Media item type or media metadata concept | ptd |  |
| `media.image` | Media item type or media metadata concept | ci2, gz, l67, qj8, s4h, xbe | settings id qj8: `theme.now-playing.source` |
| `media.image.none` | Media item type or media metadata concept | l67 |  |
| `media.internet.radio` | Media item type or media metadata concept | ci2, ha6, i06, i47, jq, ki8 |  |
| `media.label` | Media item type or media metadata concept | (only built dynamically / registry) |  |
| `media.lyrics` | Media item type or media metadata concept | zh8 |  |
| `media.metadata.tag` | Media item type or media metadata concept | ptd |  |
| `media.mood` | Media item type or media metadata concept | ane, ptd |  |
| `media.occasion` | Media item type or media metadata concept | ptd |  |
| `media.photo.filter` | Media item type or media metadata concept | s4h |  |
| `media.playlist` | Media item type or media metadata concept | bl8, bwc, c3a, cg8, i47, jq |  |
| `media.playlist.tag` | Media item type or media metadata concept | (only built dynamically / registry) |  |
| `media.style` | Media item type or media metadata concept | gi6, if6, ptd |  |
| `media.track` | Media item type or media metadata concept | a28, bwc, c3a, gk8, gu8, ha6 |  |
| `media.track.filled` | Media item type or media metadata concept | (only built dynamically / registry) | state of `media.track` |
| `media.type` | Media item type or media metadata concept | ptd |  |

#### `navigation.*` (13 keys)

| key | meaning (ICON_KEYS.md) | referenced by (classes, besides registry yt2) | notes |
|---|---|---|---|
| `navigation.back` | Navigation tab, destination, or selected navigation state | bbf, ckd, f59, luc, vh2, vk4 | special-cased in bbf.a/ckd.a (own fallback vector) |
| `navigation.files` | Navigation tab, destination, or selected navigation state | in9, mi5 |  |
| `navigation.files.selected` | Navigation tab, destination, or selected navigation state | in9, mi5 | state of `navigation.files` |
| `navigation.home` | Navigation tab, destination, or selected navigation state | ci2, in9, jn6, wl0 |  |
| `navigation.home.selected` | Navigation tab, destination, or selected navigation state | ei2, in9, jn6, th2 | state of `navigation.home` |
| `navigation.library` | Navigation tab, destination, or selected navigation state | in9, or7 |  |
| `navigation.library.selected` | Navigation tab, destination, or selected navigation state | in9, or7 | state of `navigation.library` |
| `navigation.now.playing` | Navigation tab, destination, or selected navigation state | in9, k5a |  |
| `navigation.now.playing.selected` | Navigation tab, destination, or selected navigation state | in9, k5a | state of `navigation.now.playing` |
| `navigation.search` | Navigation tab, destination, or selected navigation state | in9, rqd |  |
| `navigation.search.selected` | Navigation tab, destination, or selected navigation state | in9, rqd | state of `navigation.search` |
| `navigation.settings` | Navigation tab, destination, or selected navigation state | in9, m7e |  |
| `navigation.settings.selected` | Navigation tab, destination, or selected navigation state | in9, m7e | state of `navigation.settings` |

#### `output.*` (15 keys)

| key | meaning (ICON_KEYS.md) | referenced by (classes, besides registry yt2) | notes |
|---|---|---|---|
| `output.bluetooth` | Output device, volume, cast, or renderer state | lp8, zh8 |  |
| `output.cast` | Output device, volume, cast, or renderer state | c42, cb3, f5e, fw1, gk8, lp8 |  |
| `output.cast.connected` | Output device, volume, cast, or renderer state | cb3, fw1, wt2 |  |
| `output.cast.warning` | Output device, volume, cast, or renderer state | cb3, fw1, vbe, wt2 |  |
| `output.devices` | Output device, volume, cast, or renderer state | ik, lp8 |  |
| `output.headphones` | Output device, volume, cast, or renderer state | lp8, nn6, zh8 |  |
| `output.local.device` | Output device, volume, cast, or renderer state | lp8 |  |
| `output.speaker` | Output device, volume, cast, or renderer state | vbe |  |
| `output.speaker.group` | Output device, volume, cast, or renderer state | vbe |  |
| `output.tv` | Output device, volume, cast, or renderer state | lp8, vbe |  |
| `output.usb` | Output device, volume, cast, or renderer state | lp8, zh8 |  |
| `output.volume.down` | Output device, volume, cast, or renderer state | om8, vbe, zh8 |  |
| `output.volume.mute` | Output device, volume, cast, or renderer state | (only built dynamically / registry) |  |
| `output.volume.off` | Output device, volume, cast, or renderer state | om8, zh8 |  |
| `output.volume.up` | Output device, volume, cast, or renderer state | om8 |  |

#### `playback.*` (50 keys)

| key | meaning (ICON_KEYS.md) | referenced by (classes, besides registry yt2) | notes |
|---|---|---|---|
| `playback.autoplay` | Playback control, queue, mode, or playback state | nn6, tv7 |  |
| `playback.chapter.next` | Playback control, queue, mode, or playback state | cb3, nt2, xt2 |  |
| `playback.chapter.previous` | Playback control, queue, mode, or playback state | cb3, nt2, xt2 |  |
| `playback.chapters` | Playback control, queue, mode, or playback state | cb3, d11, l67 |  |
| `playback.current.track` | Playback control, queue, mode, or playback state | lh8 |  |
| `playback.equalizer` | Playback control, queue, mode, or playback state | cb3, ei2, gz, nn6, ptd, vbe |  |
| `playback.equalizer.expert` | Playback control, queue, mode, or playback state | zh8 |  |
| `playback.forward.10` | Playback control, queue, mode, or playback state | cb3, nt2, pk8, xt2 |  |
| `playback.forward.30` | Playback control, queue, mode, or playback state | cb3, nt2, pk8, xt2 |  |
| `playback.forward.5` | Playback control, queue, mode, or playback state | cb3, pk8 |  |
| `playback.forward.media` | Playback control, queue, mode, or playback state | cb3, nt2, pk8 |  |
| `playback.lyrics` | Playback control, queue, mode, or playback state | cb3, l67 |  |
| `playback.lyrics.filled` | Playback control, queue, mode, or playback state | (only built dynamically / registry) | state of `playback.lyrics` |
| `playback.lyrics.overlay` | Playback control, queue, mode, or playback state | cb3 |  |
| `playback.lyrics.overlay.filled` | Playback control, queue, mode, or playback state | cb3 | state of `playback.lyrics.overlay` |
| `playback.next` | Playback control, queue, mode, or playback state | cb3, ml1, nn6, nt2, pk8, pq9 |  |
| `playback.pause` | Playback control, queue, mode, or playback state | cb3, ktb, zh8 |  |
| `playback.pause.filled` | Playback control, queue, mode, or playback state | cb3, nt2, pq9, xt2, zh8 | state of `playback.pause` |
| `playback.personal.mix` | Playback control, queue, mode, or playback state | bs8, c42, cb3, ftg, jde, l67 |  |
| `playback.play` | Playback control, queue, mode, or playback state | cb3, ja5, ktb, le8, lt2, p63 |  |
| `playback.play.circle` | Playback control, queue, mode, or playback state | e8g, ml1, sf8 |  |
| `playback.play.filled` | Playback control, queue, mode, or playback state | cb3, nt2, pq9, xt2 | state of `playback.play` |
| `playback.playlist.play` | Playback control, queue, mode, or playback state | c42, nn6, ntg, oh8, s50, zh8 |  |
| `playback.previous` | Playback control, queue, mode, or playback state | cb3, nt2, pk8, pq9, xt2, zh8 |  |
| `playback.queue` | Playback control, queue, mode, or playback state | cb3, nn6, oh8, wp, zh8 |  |
| `playback.queue.active` | Playback control, queue, mode, or playback state | zh8 | state of `playback.queue` |
| `playback.queue.add` | Playback control, queue, mode, or playback state | e8g, ft2, ja5, le8, sf8 |  |
| `playback.queue.chevron` | Playback control, queue, mode, or playback state | cb3 |  |
| `playback.queue.next` | Playback control, queue, mode, or playback state | ane, e8g, ft2, gk8, ja5, le8 |  |
| `playback.radio.mix` | Playback control, queue, mode, or playback state | l67, vl0, wzd, xt2 |  |
| `playback.radio.mix.button` | Playback control, queue, mode, or playback state | cb3 |  |
| `playback.repeat` | Playback control, queue, mode, or playback state | cb3, lh8, xt2, zh8 |  |
| `playback.repeat.on` | Playback control, queue, mode, or playback state | cb3, lh8, xt2 | state of `playback.repeat` |
| `playback.repeat.one` | Playback control, queue, mode, or playback state | cb3 |  |
| `playback.repeat.one.on` | Playback control, queue, mode, or playback state | cb3, lh8, xt2, zh8 | state of `playback.repeat.one` |
| `playback.replay` | Playback control, queue, mode, or playback state | cb3, nt2, pk8, zh8 |  |
| `playback.replay.10` | Playback control, queue, mode, or playback state | cb3, nt2, pk8, xt2 |  |
| `playback.replay.30` | Playback control, queue, mode, or playback state | cb3, nt2, pk8, xt2 |  |
| `playback.replay.5` | Playback control, queue, mode, or playback state | cb3, pk8 |  |
| `playback.resume` | Playback control, queue, mode, or playback state | e8g, vl0, wzd, zh8 |  |
| `playback.resume.point.remove` | Playback control, queue, mode, or playback state | gcc, w0 |  |
| `playback.shuffle` | Playback control, queue, mode, or playback state | ane, c42, cb3, e8g, ftg, gk8 |  |
| `playback.shuffle.on` | Playback control, queue, mode, or playback state | cb3, lh8, xt2 | state of `playback.shuffle` |
| `playback.sleep.timer` | Playback control, queue, mode, or playback state | cb3, nn6 |  |
| `playback.sleep.timer.filled` | Playback control, queue, mode, or playback state | cb3 | state of `playback.sleep.timer` |
| `playback.smart.flow` | Playback control, queue, mode, or playback state | l67, tv7, zh8 |  |
| `playback.smart.flow.button` | Playback control, queue, mode, or playback state | cb3, ktb |  |
| `playback.smart.flow.filled` | Playback control, queue, mode, or playback state | cb3, ktb | state of `playback.smart.flow` |
| `playback.speed` | Playback control, queue, mode, or playback state | anb, cb3, zh8 |  |
| `playback.stop` | Playback control, queue, mode, or playback state | cb3, nt2, xt2, zh8 |  |

#### `provider.*` (15 keys)

| key | meaning (ICON_KEYS.md) | referenced by (classes, besides registry yt2) | notes |
|---|---|---|---|
| `provider.audiobookshelf` | Media provider, storage backend, or provider setup | (only built dynamically / registry) | registered in c9f case 5, not yt2 |
| `provider.box` | Media provider, storage backend, or provider setup | (only built dynamically / registry) |  |
| `provider.cloud` | Media provider, storage backend, or provider setup | kd5, p63, y31 |  |
| `provider.dropbox` | Media provider, storage backend, or provider setup | (only built dynamically / registry) |  |
| `provider.emby` | Media provider, storage backend, or provider setup | (only built dynamically / registry) | registered in c9f case 5, not yt2 |
| `provider.google.drive` | Media provider, storage backend, or provider setup | (only built dynamically / registry) |  |
| `provider.jellyfin` | Media provider, storage backend, or provider setup | (only built dynamically / registry) | registered in c9f case 5, not yt2 |
| `provider.kodi` | Media provider, storage backend, or provider setup | vbe | registered in c9f case 5, not yt2 |
| `provider.local.device` | Media provider, storage backend, or provider setup | vbe, y31 |  |
| `provider.onedrive` | Media provider, storage backend, or provider setup | (only built dynamically / registry) |  |
| `provider.pcloud` | Media provider, storage backend, or provider setup | (only built dynamically / registry) |  |
| `provider.plex` | Media provider, storage backend, or provider setup | vbe | registered in c9f case 5, not yt2 |
| `provider.smb` | Media provider, storage backend, or provider setup | (only built dynamically / registry) |  |
| `provider.subsonic` | Media provider, storage backend, or provider setup | (only built dynamically / registry) | registered in c9f case 5, not yt2 |
| `provider.webdav` | Media provider, storage backend, or provider setup | (only built dynamically / registry) |  |

#### `rating.*` (11 keys)

| key | meaning (ICON_KEYS.md) | referenced by (classes, besides registry yt2) | notes |
|---|---|---|---|
| `rating.half` | Rating or user feedback state | eq9, ki8, th2, ty5 |  |
| `rating.sentiment.dissatisfied` | Rating or user feedback state | jq8, xt2 |  |
| `rating.sentiment.neutral` | Rating or user feedback state | jq8, xt2 |  |
| `rating.sentiment.satisfied` | Rating or user feedback state | jq8, xt2 |  |
| `rating.star` | Rating or user feedback state | (only built dynamically / registry) |  |
| `rating.star.filled` | Rating or user feedback state | eq9, ft2, gcc, ki8, le8, ty5 | state of `rating.star` |
| `rating.star.rate` | Rating or user feedback state | kz3, vh2 |  |
| `rating.stars` | Rating or user feedback state | kz3, vf |  |
| `rating.thumb.down` | Rating or user feedback state | jq8, xt2 |  |
| `rating.thumb.up` | Rating or user feedback state | jq8, xt2, zh8 |  |
| `rating.thumbs.up.down` | Rating or user feedback state | jq8, xt2 |  |

#### `settings.*` (57 keys)

| key | meaning (ICON_KEYS.md) | referenced by (classes, besides registry yt2) | notes |
|---|---|---|---|
| `settings.advanced` | Settings page, settings group, or settings action | (only built dynamically / registry) |  |
| `settings.auto` | Settings page, settings group, or settings action | (only built dynamically / registry) |  |
| `settings.auto.recent` | Settings page, settings group, or settings action | (only built dynamically / registry) |  |
| `settings.backup` | Settings page, settings group, or settings action | pk8 |  |
| `settings.cache` | Settings page, settings group, or settings action | (only built dynamically / registry) |  |
| `settings.cache.general` | Settings page, settings group, or settings action | x95 |  |
| `settings.cache.image` | Settings page, settings group, or settings action | x95, ze8 |  |
| `settings.cache.media` | Settings page, settings group, or settings action | x95 |  |
| `settings.cache.playback` | Settings page, settings group, or settings action | gz, x95, ze8 |  |
| `settings.cache.transcoding` | Settings page, settings group, or settings action | ze8 |  |
| `settings.crash.reporting` | Settings page, settings group, or settings action | th2 |  |
| `settings.database` | Settings page, settings group, or settings action | ze8 |  |
| `settings.donation` | Settings page, settings group, or settings action | qq8, yuh |  |
| `settings.http` | Settings page, settings group, or settings action | om8, zh8 |  |
| `settings.icon.pack` | Settings page, settings group, or settings action | qj8 | settings id qj8: `theme.icon-pack.selection` |
| `settings.interface` | Settings page, settings group, or settings action | (only built dynamically / registry) |  |
| `settings.interface.advanced` | Settings page, settings group, or settings action | bo0 |  |
| `settings.interface.album` | Settings page, settings group, or settings action | bo0 |  |
| `settings.interface.artist` | Settings page, settings group, or settings action | bo0 |  |
| `settings.interface.home` | Settings page, settings group, or settings action | bo0 |  |
| `settings.interface.library` | Settings page, settings group, or settings action | bo0 |  |
| `settings.interface.media` | Settings page, settings group, or settings action | bo0 |  |
| `settings.interface.navigation` | Settings page, settings group, or settings action | bo0 |  |
| `settings.library` | Settings page, settings group, or settings action | th2 |  |
| `settings.lyrics` | Settings page, settings group, or settings action | (only built dynamically / registry) |  |
| `settings.main` | Settings page, settings group, or settings action | c42, ei2, gz, vr |  |
| `settings.manage.files` | Settings page, settings group, or settings action | (only built dynamically / registry) |  |
| `settings.manage.providers` | Settings page, settings group, or settings action | gz, ptd, yuh |  |
| `settings.manage.space` | Settings page, settings group, or settings action | ze8 |  |
| `settings.now.playing` | Settings page, settings group, or settings action | bo0 |  |
| `settings.output.device` | Settings page, settings group, or settings action | zh8 |  |
| `settings.playback` | Settings page, settings group, or settings action | (only built dynamically / registry) |  |
| `settings.playback.advanced` | Settings page, settings group, or settings action | zh8 |  |
| `settings.playback.automatic` | Settings page, settings group, or settings action | zh8 |  |
| `settings.playback.buttons` | Settings page, settings group, or settings action | zh8 |  |
| `settings.playback.buttons.click.one` | Settings page, settings group, or settings action | zh8 |  |
| `settings.playback.buttons.click.three` | Settings page, settings group, or settings action | zh8 |  |
| `settings.playback.buttons.click.two` | Settings page, settings group, or settings action | zh8 |  |
| `settings.playback.buttons.slow` | Settings page, settings group, or settings action | zh8 |  |
| `settings.playback.decoding` | Settings page, settings group, or settings action | ptd, zh8 |  |
| `settings.playback.focus` | Settings page, settings group, or settings action | zh8 |  |
| `settings.playback.general` | Settings page, settings group, or settings action | zh8 |  |
| `settings.playback.history` | Settings page, settings group, or settings action | ml1 |  |
| `settings.playback.last.played` | Settings page, settings group, or settings action | ml1, zh8 |  |
| `settings.playback.progress` | Settings page, settings group, or settings action | ptd, zh8 |  |
| `settings.playback.session` | Settings page, settings group, or settings action | zh8 |  |
| `settings.playback.transitions` | Settings page, settings group, or settings action | zh8 |  |
| `settings.playback.transitions.smart` | Settings page, settings group, or settings action | zh8 |  |
| `settings.restore.default` | Settings page, settings group, or settings action | ci2, yu8, zh8 |  |
| `settings.sync.manager` | Settings page, settings group, or settings action | (only built dynamically / registry) |  |
| `settings.theme` | Settings page, settings group, or settings action | bo0 |  |
| `settings.theme.custom` | Settings page, settings group, or settings action | (only built dynamically / registry) |  |
| `settings.theme.import` | Settings page, settings group, or settings action | (only built dynamically / registry) |  |
| `settings.translation` | Settings page, settings group, or settings action | th2, wl0 |  |
| `settings.waveform` | Settings page, settings group, or settings action | ane, ptd, th2 |  |
| `settings.widgets` | Settings page, settings group, or settings action | (only built dynamically / registry) |  |
| `settings.widgets.shortcut.type` | Settings page, settings group, or settings action | (only built dynamically / registry) |  |

#### `status.*` (11 keys)

| key | meaning (ICON_KEYS.md) | referenced by (classes, besides registry yt2) | notes |
|---|---|---|---|
| `status.check.circle` | Status, warning, or availability state | ane, gk8, lp8, vr |  |
| `status.download.done` | Status, warning, or availability state | eq9, iy7 |  |
| `status.downloading` | Status, warning, or availability state | eq9, iy7 |  |
| `status.error` | Status, warning, or availability state | blc, gk8, iw4, jq8, lp8, q17 |  |
| `status.favorite.filled` | Status, warning, or availability state | eq9, fu2, iw4, ml1 | no base key exists |
| `status.offline.available` | Status, warning, or availability state | eq9, iy7, p63, ptd, yuh |  |
| `status.offline.download` | Status, warning, or availability state | af8, ft2, l67, le8, vl0, wzd |  |
| `status.offline.missing` | Status, warning, or availability state | le8, ptd |  |
| `status.offline.sync` | Status, warning, or availability state | af8, em8, gu8, gz, l67, yf8 |  |
| `status.unselected` | Status, warning, or availability state | pt2 |  |
| `status.warning` | Status, warning, or availability state | ag8, blc, cqc, jv8, qq8, th2 |  |

#### `system.*` (24 keys)

| key | meaning (ICON_KEYS.md) | referenced by (classes, besides registry yt2) | notes |
|---|---|---|---|
| `system.android` | System, device, support, or platform concept | ci2, ntg, v37, xs8 |  |
| `system.architecture` | System, device, support, or platform concept | (only built dynamically / registry) |  |
| `system.bug.report` | System, device, support, or platform concept | sf8, th2, xkh |  |
| `system.contact.support` | System, device, support, or platform concept | gcc, xkh |  |
| `system.credit.card` | System, device, support, or platform concept | blc, gcc |  |
| `system.face` | System, device, support, or platform concept | th2 |  |
| `system.feed` | System, device, support, or platform concept | wl0, xkh |  |
| `system.forum` | System, device, support, or platform concept | wl0 |  |
| `system.high.quality` | System, device, support, or platform concept | cg8, ptd |  |
| `system.insights` | System, device, support, or platform concept | th2 |  |
| `system.leaderboard` | System, device, support, or platform concept | vf |  |
| `system.live.help` | System, device, support, or platform concept | gcc |  |
| `system.mail` | System, device, support, or platform concept | (only built dynamically / registry) |  |
| `system.network` | System, device, support, or platform concept | (only built dynamically / registry) |  |
| `system.public` | System, device, support, or platform concept | blc, s4h |  |
| `system.question` | System, device, support, or platform concept | (only built dynamically / registry) |  |
| `system.security` | System, device, support, or platform concept | vr, wl0, xs8 |  |
| `system.shield` | System, device, support, or platform concept | blc, th2 |  |
| `system.signal` | System, device, support, or platform concept | zh8 |  |
| `system.support.agent` | System, device, support, or platform concept | (only built dynamically / registry) |  |
| `system.toast` | System, device, support, or platform concept | gk8 |  |
| `system.version` | System, device, support, or platform concept | (only built dynamically / registry) |  |
| `system.wifi` | System, device, support, or platform concept | th2 |  |
| `system.wifi.signal` | System, device, support, or platform concept | zh8 |  |


---

## 2. App icon and widgets

### 2.1 Launcher icon: `app.icon` (bucket `i`, `o37.u`, default `"default"`)

Applied by `ia0.a(PackageManager, value)`: unknown values become `"default"`; the matching
`activity-alias` is enabled and all others disabled (`setComponentEnabledSetting(s)`, DONT_KILL_APP).
Labels from `l96.o` (option list `l96.s` byte 11 order).

| value | activity-alias (AndroidManifest.xml) | icon resource | English label | mark |
|---|---|---|---|---|
| `default` | `app.symfonik.ui.MainActivity` (enabled in manifest) | `@mipmap/ic_default_launcher` | Default (`default.value`) | seen |
| `default_white` | `app.symfonik.ui.MainActivity.White` | `@mipmap/ic_default_white_launcher` | Default (White background) | code-only |
| `default_red` | `app.symfonik.ui.MainActivity.Red` | `@mipmap/ic_default_red_launcher` | Default (Red background) | code-only |
| `legacy` | `app.symfonik.ui.MainActivity.Legacy` | `@mipmap/ic_legacy_launcher` | Legacy | code-only |
| `legacy_modern` | `app.symfonik.ui.MainActivity.LegacyModern` | `@mipmap/ic_legacy_modern_launcher` | Legacy (Modern) | code-only |
| `note` | `app.symfonik.ui.MainActivity.Note` | `@mipmap/ic_note_launcher` | Music note | seen |

All aliases target `app.symfonik.ui.StartActivity` with MAIN + MUSIC_PLAYER filters. A style cannot ship
its own launcher image: only these six values exist. A second list in `w23` (byte 13:
`default`, `legacy`, `legacy_modern`, `note`) uses the same labels; its consumer was not traced
(see Unconfirmed).

### 2.2 Home header icon (bucket `i`, part of a style export)

| key | type | default | values / range | label | mark |
|---|---|---|---|---|---|
| `home.icon` | string | `"app"` | `app` (Symfonium logo), `custom` (user image), or a provider logo: `plex`, `jellyfin`, `emby`, `kodi`, `audiobookshelf`, `subsonic`, `onedrive`, `box`, `dropbox`, `pcloud`, `googledrive` (only offered when that provider is available), `webdav`, `smb` (`m81` byte 1 `s()`, labels `m81.o`) | Choose icon | seen: `app`, `custom` |
| `home.custom.icon` | string (absolute file path on device) | `""` | path to the image the app copied into `<externalFiles>/cached_thumbnail/` | Custom home icon | seen |
| `home.icon.size` | int (dp) | `96` (`o37.o`) | editor slider 16..512, step 1 (`xg6`: `new k27(16, 512, 1)`, label "Icon size"); no clamp on import; `<= 0` means "use the legacy switches" | Icon size | seen 32, 40, 45, 48, 55, 96, 128 |
| `home.icon.large` | bool | false | legacy: 128 dp, only when `home.icon.size <= 0` | Large icon ("Display a bigger icon.") | seen |
| `home.icon.small` | bool | false | legacy: 36 dp, only when `home.icon.size <= 0` and `large` is false | Small icon ("Display a smaller icon.") | seen |

Header icon size, exactly as computed in `xyc.f` (smali, params p5 = `iconLarge`, p6 = `iconSmall`,
p8 = `iconSize`, mapped from `j9a` "HomeIconSettings" in `vd6`):

```
size_dp = iconSize > 0 ? iconSize : iconSmall ? 36 : iconLarge ? 128 : 64
```

The editor (`yg6` case 4) shows the Large switch only while `size <= 0` and Small is off, and the Small
switch only while `size <= 0` and Large is off. With the default 96 the switches are hidden and inert.
| `home.icon.left.align` | bool | false | | Align icon to the left | seen |
| `home.custom.icon.banner` | bool | false | only meaningful with `custom` | Banner custom icon ("Fill the home width...") | seen |
| `tint.home.icon` | bool | true | paint with primary color; not for `custom` | Tint home page icon | seen |
| `home.icon.color` | JSON-in-string color source object, e.g. `{"source":"automatic"}`, `{"source":"custom","customArgb":-52480}` | `""` | color-source primitive (other agent) | | seen |
| `home.icon.appearance` | JSON-in-string appearance object (`treatment`, `palette`, `iconColor`, `containerColor`, `shape`, `iconOpacityPercent`, `containerOpacityPercent`, `innerPadding*Dp`, `outerPadding*Dp`, ...) | `""` | shared appearance primitive (other agent) | Icon and button appearance | seen |

Embedded custom home icon: style key `ci` (top level, sibling of `i`, `a`, `d`). Confirmed in
`gk8.H`, `gk8.o`, `gk8.J`, `kz1` (export), `e8g.z` (migration), `tm8` (validation); seen in
`stellar-tidal-music.json` (a PNG, 15284 chars).

| rule | detail |
|---|---|
| when written | on export/share when `i.home.icon == "custom"` and the file at `home.custom.icon` is readable: bytes base64url, no padding (`Base64.getUrlEncoder().withoutPadding()`) |
| when read | only if `i.home.icon == "custom"`; `ci` must be a string; whitespace and `=` are stripped, padding re-added, decoded with the URL-safe decoder |
| size | decoded 1 byte .. 16 MiB (16777216); else "Unsupported custom icon size" / unreadable |
| storage | written to `<externalFiles>/cached_thumbnail/ic-custom-style_<styleId sanitized to [A-Za-z0-9_-]>_<first 16 hex of SHA-256>.png`; `home.custom.icon` is rewritten to that absolute path and `ci` removed |
| format | any bytes are written with a `.png` name; the decoder used later is Android's image loader (PNG/JPEG/WebP expected to work; only PNG seen) |
| invalid `ci` | export refuses ("Not sharing custom style ... with an unreadable custom icon"); import validation `tm8` rejects a style whose `ci` is present but undecodable |
| without `ci` | `home.custom.icon` pointing to a path that does not exist on the target device: the icon cannot load (the path in a community export is the author's device path) |

### 2.3 Top bar buttons named `widget.*` (bucket `i`; NOT home-screen widgets)

`fk` maps them to Interface > Advanced: `advanced.hideFilterButton`, `advanced.hideHomeButton`,
`advanced.hideCastButton`; `ei8` uses them for the top bar ("filter", "cast").

| key | type | default | label | mark |
|---|---|---|---|---|
| `widget.hide.filter.button` | bool | true | Hide top filter button | seen |
| `widget.hide.home.button` | bool | false | Hide top home button | seen |
| `widget.hide.cast.button` | bool | true | Hide cast button | seen |

### 2.4 Home-screen widgets (device-only, not in any style)

Four Glance/AppWidget providers; each has its own configuration activity (`widgetFeatures="reconfigurable"`),
stored per widget instance, not in the interface/application/dynamic DataStores, so a style cannot set them.

| provider receiver | xml | min size (dp) | target cells | resize | configure activity | description |
|---|---|---|---|---|---|---|
| `app.symfonik.ui.widgets.nowplaying.DefaultGlanceWidgetReceiver` | `widget_default.xml` | 220 x 30 | 4 x 1 | horizontal/vertical | `...nowplaying.DefaultConfigurationActivity` | Standard now playing widget. |
| `app.symfonik.ui.widgets.resizable.ResizableGlanceWidgetReceiver` | `widget_resizable.xml` | 100 x 100 (min resize 100) | 2 x 2 | horizontal/vertical | `...resizable.ResizableConfigurationActivity` | Dynamic resizable now playing widget. |
| `app.symfonik.ui.widgets.circle.CircleWidgetReceiver` | `widget_circle.xml` | 150 x 100 (min resize 150 x 100) | 3 x 2 | horizontal/vertical | `...circle.CircleConfigurationActivity` | Circle now playing widget. |
| `app.symfonik.ui.widgets.shortcut.ShortcutWidgetReceiver` | `widget_shortcut.xml` | 40 x 40 | 1 x 1 | none | `...shortcut.ShortcutConfigurationActivity` | Shortcut widget. |

All: `widgetCategory="home_screen|keyguard"`. Widget configuration labels in strings.xml:
`settings.widget` "Widget settings", `settings.widget.hide.icon` "Hide Symfonium logo",
`settings.widget.skip.next` "Skip next as secondary action", `settings.tint.widget.icon` "Tint widget icon".
Widgets do use the active icon pack for their buttons (`action.favorite`, `action.favorite.filled`,
`playback.play.filled`, `playback.pause.filled`, `playback.previous`, `playback.next`), rasterized and
tinted by `at6` (see 1.3; `pq9`, "WidgetIconRenderStyle"). Which widget layouts show which button was
not traced per widget.

---

## 3. Fonts

### 3.1 App-level preferences (bucket `a`, registry `nc0`; exported in a full application style)

| key | type | default | allowed values | label | mark |
|---|---|---|---|---|---|
| `typography` | string | `"Symfonium"` | exactly one of the 12 values below (list `lv8` byte 11 `s()`); unknown strings fall to the `default` branch = same as `Symfonium` | Typography / Font family | seen: `Symfonium`, `Material`, `Custom` |
| `typography.custom` | string | `"Pacifico"` | any Google Fonts family name, case-sensitive, free text; used only when `typography == "Custom"` (condition string "Font family is set to Custom") | Custom font / Font name: "Enter the name of a font available on Google Fonts. The value is case-sensitive!" | seen: Pacifico, Murecho, Geist, Courier Prime, Outfit, Inter |

Name entry is a plain text field, not a picker. `typography.custom` is edited by `qh5.e` (title
`typography_custom`, label `settings_typography_custom_font_name`, help
`settings_typography_custom_description`, test tag `theme.typography.custom`) through `ncb` with no length
limit. Per-text `NAMED` family names (now-playing/lyrics text objects, `if6`) use the same `qh5.e` with
limit 100: the callback `bf1` case 26 trims the input and keeps the first 100 characters. No list of
accepted names, no lookup against Google Fonts and no validation exists at entry or at style import; the
only hard check is `l36` ("name cannot be empty") when the request object is built. The per-text family
`kind` picker (`la6.u`, label `now_playing_text_font`) offers three kinds: `jd8.B`, `jd8.A`, `jd8.D`
(= `NAMED`, which reveals the name field).

### 3.2 `typography` values and the fonts they load (`g05.j`, `xt2.d`, `n36.c`)

`xt2.d(body, heading)` builds a Material 3 Typography: display/headline/titleLarge/titleMedium styles
(8 styles) use the heading family; titleSmall/body/label styles (7 styles) use the body family; the
emphasized set mirrors them.

| value (JSON) | UI label | heading family | body family | mark |
|---|---|---|---|---|
| `Symfonium` (default; also any unknown value) | Symfonium | Montserrat | Roboto | seen |
| `Bitter / Rubik` | Bitter / Rubik | Bitter | Rubik | code-only |
| `Inter` | Inter | Inter | Inter | code-only |
| `Lato` | Lato | Lato | Lato | code-only |
| `Material` | Material | Material 3 default Typography (`new s2g()`, platform default sans) | same | seen |
| `Nunito` | Nunito | Nunito | Nunito Sans | code-only |
| `Roboto Slab` | Roboto Slab | Roboto Slab | Roboto Slab | code-only |
| `Lexend Deca` | Lexend Deca | Lexend Deca | Lexend Deca | code-only |
| `Bebas Neue` | Bebas Neue | Bebas Neue | Bebas Neue | code-only |
| `Castoro Titling` | Castoro Titling | Castoro Titling | Castoro Titling | code-only |
| `System` | System default (`theme.system`) | null family (device system font) | same | code-only |
| `Custom` | Custom (`theme.custom`) | `typography.custom` | `typography.custom` | seen |

Full catalog of font family names in the code: Montserrat, Roboto, Bitter, Rubik, Inter, Lato,
Nunito, Nunito Sans, Roboto Slab, Lexend Deca, Bebas Neue, Castoro Titling (+ Roboto as last-resort
fallback in `n36.c`). There is no other list: `Custom` and per-text `NAMED` accept any Google Fonts name.

### 3.3 How fonts are obtained

| question | answer | evidence |
|---|---|---|
| bundled font files? | none: apktool output has no `res/font` directory and `assets/` holds only styles, dexopt and PublicSuffixDatabase | `ls res`, `ls assets` |
| source | downloadable Google Fonts through the Google Play services font provider: authority `com.google.android.gms.fonts`, package `com.google.android.gms`, certs `R.array.com_google_android_gms_fonts_certs` (Compose `GoogleFont.Provider`) | `iq5`, `l96` byte 14, `b34` case 28, `rae` |
| user-imported TTF/OTF? | not supported: no `Typeface.createFromFile`, no `.ttf`/`.otf`/`font/*` MIME handling anywhere in the code | grep over all jadx sources |
| weights requested | for every family, 9 weights 100,200,...,900 (`wq5` E..M) | `n36.c` |
| variable fonts | for `Custom` and `NAMED` (`n36.c(10, ...)`) each weight is first requested with variation settings `wght=<weight>` and `ital=0` (`vq5`, `uq5`), then as a static instance; built-in presets (`n36.c(14, ...)`) request static instances only | `n36.c`, `uq5` |
| exact provider query | `name=<family>&weight=<w>&italic=0&besteffort=true` for each requested weight `w`; no width parameter; provider request `iq5(authority "com.google.android.gms.fonts", package "com.google.android.gms", query, certificates R.array.com_google_android_gms_fonts_certs)`; fetched through the AndroidX FontsContract path (`nq5`: typeface LRU cache keyed by query, a shared thread pool, callbacks grouped per query) | `a00`, `iq5`, `nq5`, `m36` ("Font(GoogleFont(name, bestEffort=true), weight, style=Normal, fontVariationSettings)") |
| italic | `italic=0` in every query and `ital` axis 0 in variation settings; no italic instance is ever requested, so italic text is synthesized by the platform | `a00`, `uq5` |
| while loading | no placeholder of the app's own: fonts are Compose `GoogleFont` entries resolved asynchronously; text draws with the fallback family until the typeface arrives (Compose library behaviour, not traced inside this APK; no app-side loading indicator found) | `a00`, `m36` |
| failure | if no font descriptor can be built, `n36.c` substitutes Roboto weight 400. A name Google Fonts does not have fails at download time; text stays on the fallback family. No error message to the user was found | `n36.c` |
| devices without Play services | `rae` case 11 resolves content provider `com.google.android.gms.fonts`, requires package `com.google.android.gms`, and compares its signing certificates to `R.array.com_google_android_gms_fonts_certs`. The result is `supportsCustomFonts` in the theme settings state (`sqf.r`, filled in `mhb` from `oqf.d`). When false, the `Custom` typography row gets `ThemeTypographyAvailability(applicability=Unsupported, rendersRows=false)` instead of `(Applicable, true)` (`wie` smali, `uk`, `ofb.v`): the custom-font rows are not rendered. The built-in presets also come from the same provider; their behaviour without it is the download failure path above | `rae`, `oqf`, `sqf`, `wie`, `uk` |
| style export | embeds only the name (`a.typography`, `a.typography.custom`, per-text `family.name`); never font bytes | style samples, `nc0` |
| import of an absent font | nothing to install: the name is requested from Google Fonts on the target device; no validation at import (no font check found in the style import path) | code |
| app-level font size scaling | none. No preference scales app text; `interface.font.size` is only an icon key (icon of the "theme.typography.family" setting, `qj8`). Sizes exist only per text object (`size` in `ph8`, `fontSizeSp` in now-playing typography objects) and `lyrics.font.size.new` (bucket `d`, int, default 38), `lyrics.font.weight` (int, default 500), `lyrics.inactive.scale` (other agents) | `o37`, `nc0`, `v34`, `di8` inventories |

---

## 4. Smart playlists (`.symspl`)

Everything in this section is parser-confirmed from code; there is NO sample `.symspl` file, so every
field is `code-only`. Model names come from the parsers' own error strings
(`app.symfonik.api.model.smartfilters.SmartPlaylist`, `...SmartFilter`, `...SmartFilterGroup`,
`...SmartFilterRule`, `...SmartFilterSort`, `app.symfonik.api.model.ProviderMediaSource`).

### 4.1 File

| aspect | detail | class |
|---|---|---|
| content | one JSON object = one SmartPlaylist (not an array) | import `vlb` -> `one.a` = `yc7(gne.d)` |
| export writer | `nne`: writes all fields except `localThumbnailEntry`; writes `localThumbnailBase64` + `localThumbnailExtension` only when a thumbnail exists | `nne`, `mwb.j0`, `sf8.V` |
| backup writer | `hne` (inside backup `smart_playlists.json`, array): writes every field including `localThumbnailEntry` | `hne`, `gh8`, `z3` |
| export path/name | `<externalFilesDir>/<title>.symspl`, or `<title>_<yyyyMMdd_HHmmss>.symspl` if that exists | `vlb` smali |
| import UI | Playlists > Import > "Exported smart playlist" (`import.smart.playlist`); file picker lists `*.symspl` as playlist type | `jm8`, strings |
| unknown keys | skipped (`jd7.u()/v()`) at every level | all parsers |
| parse error | logged "Error parsing smart playlist" (PlaylistRepository), import fails | `vlb` |
| update vs create | an existing playlist with the same `title` and same non-empty `uniqueId` (or matching filter) is updated instead of duplicated | `yf8.m0` |

### 4.2 SmartPlaylist object (parser `gne`, model `ine`, writers `hne`/`nne`)

| field | JSON type | required | default if absent | meaning |
|---|---|---|---|---|
| `title` | string | no | `""` | playlist name |
| `description` | string | no | `""` | description |
| `mediaType` | string enum (4.6) | no | `Invalid` | playlist media type; `Song` or `Album` in practice (home rows only match `Song`/`Album`, 4.9) |
| `smartFilter` | object (4.3) | **yes** | - | the rule set |
| `isFavorite` | boolean | **yes** | - | playlist marked favorite |
| `tags` | string | **yes** | - | copied verbatim from column `playlists.tags` (`arb.V`, exporter `sf8`); free string, `""` when none. Library multi-value columns are matched as `', ' || col || ',' LIKE '%, <v>,%'` (`hg9`, `sg9`, `pme.e`), i.e. stored `a, b, c`; that playlist tags use the same `, ` separator is likely but not confirmed |
| `displayMode` | int | **yes** | - | column `playlists.display_mode` (`arb.a0`). `<= 0` is treated as `1` (`bu3`); `1`, `10`, `11` are list layouts, every other value a grid layout (`w93.K0`, used by `em8` to pick the `interface.list`/`interface.grid` toggle icon). The full int-to-layout name table was not traced; `1` (list) is the safe value |
| `favDate` | string | **yes** | - | column `playlists.fav_date` (`arb.b0`). Unfavoriting writes `""` (`f5e`); no app code path that writes a non-empty value for playlists was found (values come from provider sync), so `""` is the normal value for a local smart playlist |
| `uniqueId` | string | **yes** | - | stable id; exports use a UUID. Home rows reference it (4.9) |
| `appVersion` | string | no | `""` | exporting app version |
| `localThumbnailBase64` | string | no | `""` | custom playlist image bytes, base64url without padding (`Base64.getUrlEncoder().withoutPadding()`), file read up to 16 MiB |
| `localThumbnailExtension` | string | no | `""` | image extension; exporter normalizes to 3-5 lowercase letters/digits, else `png` (`sf8.O`) |
| `localThumbnailEntry` | string | no | `""` | name of the image entry in a backup archive (backup writer only) |
| `hidden` | boolean | no | `false` | playlist hidden |

Parser behaviour: a missing required value logs "Required value '<name>' missing" and the object is
rejected (`gh3.k(7, ...)` returns null). `jd7.n()` on a JSON null for a string field is not guarded,
so send strings, not null.

### 4.3 smartFilter object (parser `dle`, model `kle`, writer `ele`)

| field | JSON type | required | default | meaning |
|---|---|---|---|---|
| `name` | string | no | `""` | filter name |
| `mediaType` | string enum (4.6) | no | `Invalid` | what the filter returns; fields exist only for `Song`, `Album`, `Artist` (4.7); sorting is implemented for `Album` and everything else is treated as songs |
| `mergeRule` | string enum | no | `AT_LEAST_ONE` | how the groups in `rules` combine |
| `rules` | array of group objects (4.4) | no | `[]` | rule groups |
| `sourceFilter` | array of `{providerId, externalId}` (4.5) | no | `[]` | restrict to media sources (libraries) |
| `sort` | array of sort objects (4.8) | no | `[]` | only the first entry is used |
| `limit` | int | no | `-1` | applied as SQL LIMIT only when `> 0` (`mwb`) |

`mergeRule` enum (`gle`, model `hle`):

| value | constant | meaning |
|---|---|---|
| `ALL` | `hle.A` | all children must match (SQL ` AND `) |
| `AT_LEAST_ONE` | `hle.B` | any child matches (SQL ` OR `) |
| `SINGLE_RULE` | `hle.C` | group holds one rule |

Any other string is a parse error.

### 4.4 Rule group and rule

Group (parser `qle`, model `sle`): `{ "mergeRule": <enum, default SINGLE_RULE>, "rules": [rule...] (default []) }`.
Groups do not nest: `rules` inside a group are rule objects. Top-level `smartFilter.mergeRule` joins the
groups.

Rule (parser `vle`, model `wle`):

| field | JSON type | default | meaning |
|---|---|---|---|
| `field` | string | `""` | field id from 4.7 |
| `operator` | string enum | `FALSE` (`jle.J`) | from the table below |
| `value` | string | `""` | always a string, even for numbers and dates |

Operators (`ile`, enum `jle`, in ordinal order) and how the generic compiler (`pme.f`, smali) turns them
into SQL on the field's column:

| value | ordinal | SQL / meaning | value format |
|---|---|---|---|
| `EQUALS` | 0 | `col = ?` | text / number |
| `NOT_EQUALS` | 1 | `col != ?` | text / number |
| `CONTAINS` | 2 | `LIKE %v%` | text |
| `NOT_CONTAINS` | 3 | `NOT LIKE %v%` | text |
| `START_WITH` | 4 | `LIKE v%` | text |
| `END_WITH` | 5 | `LIKE %v` | text |
| `GREATER_THAN` | 6 | `col > ?` | number; validated by regex `-?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)` (`pme.b`) |
| `LESS_THAN` | 7 | `col < ?` | number |
| `TRUE` | 8 | boolean true (per-field SQL, see below) | value ignored |
| `FALSE` | 9 | boolean false (per-field SQL) | value ignored |
| `AFTER` | 10 | `col > ?` with the raw value | date string compared as text; stored dates use `yyyy-MM-dd HH:mm:ss`, so `2024-01-31` or `2024-01-31 00:00:00` |
| `BEFORE` | 11 | `col < ?` raw value | same |
| `OVER` | 12 | `col < (now - N days)` formatted `yyyy-MM-dd HH:mm:ss` (US locale) | N = base-10 integer days (86400000 ms per day); unparsable = 0 |
| `WITHIN` | 13 | `col > (now - N days)` | N days |
| `CACHED` | 14 | `col > 0` (offline status) | ignored |
| `ROLLING_CACHED` | 15 | `col = 10001` | ignored |
| `RULE_CACHED` | 16 | `col = 20001` | ignored |
| `PERMANENT_CACHED` | 17 | `col = 1` | ignored |
| `FULLY_CACHED` | 18 | `col IN (...)` | ignored |
| `PARTIAL_CACHED` | 19 | `col > 1 AND col NOT IN (...)` | ignored |
| `NOT_CACHED` | 20 | `col = 0` | ignored |
| `STRING_MISSING` | 21 | `(col IS NULL OR col = '')` | ignored |
| `STRING_PRESENT` | 22 | `(col IS NOT NULL AND col != '')` | ignored |

Many fields have dedicated SQL in `c3e.i` (artist/album joins, `percentage` on resume point,
`file` path LIKE with escaping, `in_playlist` EXISTS subquery). Special value formats confirmed:

| field | value |
|---|---|
| `explicit` | `"0"` Unspecified, `"1"` Explicit (E), `"2"` Clean (C) (`jah` label function, string ids 0x7f0d0346/0x7f0d0345) |
| `in_playlist`, `in_smart_playlist` | a playlist local `_id` or its `unique_id` (`playlists._id = ? OR playlists.unique_id = ?`) |
| `percentage` | number, compared to `resume_point/duration*100` (LESS_THAN / GREATER_THAN only) |
| `resumable` | Song: TRUE -> `songs.resume_point > 0`, FALSE -> `<= 0`; Album: TRUE -> `albums.resume_file IS NOT NULL`, FALSE -> `IS NULL` (`ycb`) |
| `rating`, `user_rating`, `album_rating`, `album_user_rating` | number on a 0 to 10 scale: the rule editor labels these fields "%1$s (0 to 10)" (`filter.rating.description`, `jv8`); compared raw against `songs.rating` / `songs.user_rating` / `albums.rating` / `albums.user_rating` / `artists.user_rating`. The 5-star UI ("%1$s out of 5 stars", optional half stars) presumably displays the same 0-10 value (4 stars = `8`; inference from the two labels, conversion code not traced) |
| `offline` | operators CACHED family (see lists) |

Boolean SQL (resolves the apparent TRUE/FALSE inversion). The generic branch in `pme.f` (smali
`pswitch_e` for ordinal 8 = TRUE appends `col = ?` with `"0"`, `pswitch_d` for ordinal 9 = FALSE with
`"1"`; ordinals checked in `jle.<clinit>`) is real but is never reached by an offered BOOLEAN field:
every BOOLEAN field has its own SQL keyed on `jleVar == jle.I` (TRUE) in the per-type builders, and
those are correct:

| mediaType | field | TRUE | FALSE | class |
|---|---|---|---|---|
| Song | `favorite` | `songs.is_favorite>0` | `<=0` | `c3e` |
| Song | `excluded_mix` | `songs.exclude_mix>0` | `<=0` | `c3e` |
| Song | `resumable` | `songs.resume_point>0` | `<=0` | `c3e` |
| Song | `album_favorite` | `albums.is_favorite>0` | `<=0` | `c3e` |
| Song | `artist_favorite` | `artists.is_favorite>0` (joins `songs_artists`, `artists`) | `<=0` | `c3e` |
| Song | `song_single` | `songs.album_id = -1` | `!= -1` | `c3e` |
| Song | `album_compilation` | `albums.compilation>0` | `<=0` | `c3e` |
| Album | `favorite` | `albums.is_favorite>0` | `<=0` | `ycb` |
| Album | `compilation` | `albums.compilation>0` | `<=0` | `ycb` |
| Album | `resumable` | `albums.resume_file IS NOT NULL` | `IS NULL` | `ycb` |
| Artist | `favorite` | `artists.is_favorite>0` | `<=0` | `xjb` |
| Artist | `album_artist` | `EXISTS (... albums_artists.artist_id = artists._id)` | `NOT EXISTS (...)` | `xjb` |

`offline` (Song/Album/Artist) is typed BOOLEAN but offers only the CACHED operators, so TRUE/FALSE are not
offered for it. Only a hand-written rule that sends TRUE/FALSE for a field without dedicated boolean SQL
(including `offline`, not verified) can reach the inverted generic branch; avoid it.

### 4.5 sourceFilter entry (parser `flc`, model `glc` = ProviderMediaSource)

| field | JSON type | required | meaning |
|---|---|---|---|
| `providerId` | integer (long) | **yes** | local media provider id on the device that exported it |
| `externalId` | string | **yes** | the source/library id on that provider |

Provider ids are device-local; on import `yf8.m0` treats `providerId` 0 as a wildcard when comparing
filters. A shared smart playlist should normally use `"sourceFilter": []`.

### 4.6 mediaType enum (parser `s49`, enum `u49`; same table for SmartPlaylist and smartFilter)

`Song`, `Album`, `Artist`, `Genre`, `DirectoryItem`, `File`, `Music`, `Playlist`, `Favorite`,
`InternetRadio`, `Custom`, `Unknown`, `Invalid` (ordinals 0-12). Any other string is a parse error.

### 4.7 Every rule field id (`jah.t(Application, ule, u49)`; 136 entries)

Type comes from enum `fle` (`TEXT`, `NUMERIC`, `DATE`, `BOOLEAN`). "operators offered" is what the
editor offers; the first one is the editor default. Fields with "default" lists use `jah.r`:
TEXT = EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT;
NUMERIC = EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN; DATE = BEFORE, AFTER, WITHIN, OVER,
STRING_MISSING, STRING_PRESENT; BOOLEAN = TRUE, FALSE. The parser itself does not check that a field
belongs to the mediaType or that the operator is in the offered list; that is unconfirmed at query time.


#### mediaType `Song` (74 fields, in UI order)

| field id | value type (fle) | operators offered | entity the value picker lists | English label (strings.xml, best match) |
|---|---|---|---|---|
| `title` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Song | Title |
| `work` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Song | Work |
| `movement_name` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Song | Movement name |
| `movement_number` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | Song | Movement number |
| `genre` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, STRING_PRESENT, STRING_MISSING | Song | Genre |
| `thumbnail` | TEXT | STRING_PRESENT, STRING_MISSING | - | Thumbnail |
| `track_thumbnail` | TEXT | STRING_PRESENT, STRING_MISSING | - | Track thumbnail |
| `local_thumbnail` | TEXT | STRING_PRESENT, STRING_MISSING | - | Local thumbnail |
| `original_artist` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, STRING_PRESENT, STRING_MISSING | Song | Original artist |
| `original_album` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, STRING_PRESENT, STRING_MISSING | Song | Original album |
| `grouping` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, STRING_PRESENT, STRING_MISSING | Song | Grouping |
| `media_type` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, STRING_PRESENT, STRING_MISSING | Song | Media type |
| `occasion` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, STRING_PRESENT, STRING_MISSING | - | Occasion |
| `tag` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | - | Tag |
| `year` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | - | Year |
| `bitrate` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | - | Bitrate |
| `bpm` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | - | BPM |
| `sample_rate` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | - | Sample rate |
| `bits_per_sample` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | - | Bits per sample |
| `channel_count` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | Song | Channel count |
| `skip_count` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | - | Skip count |
| `codec` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Song | Codec |
| `rating` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | Song | Rating |
| `explicit` | NUMERIC | EQUALS, NOT_EQUALS | - | Explicit |
| `user_rating` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | Song | User rating |
| `favorite` | BOOLEAN | TRUE, FALSE | - | Favorite |
| `excluded_mix` | BOOLEAN | TRUE, FALSE | - |  |
| `resumable` | BOOLEAN | TRUE, FALSE | - |  |
| `offline` | BOOLEAN | CACHED, ROLLING_CACHED, PERMANENT_CACHED, RULE_CACHED, NOT_CACHED | - | Offline |
| `duration` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | - | Duration |
| `track` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | - | Track |
| `disc` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | - | Disc |
| `album` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Album |
| `display_artist` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Song |  |
| `display_album_artist` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Song |  |
| `display_composer` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Song |  |
| `mood` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Mood |
| `label` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Label |
| `comment` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Song | Comment |
| `artist` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Artist | Artist |
| `percentage` | NUMERIC | LESS_THAN, GREATER_THAN | - |  |
| `file` | TEXT | CONTAINS, NOT_CONTAINS, START_WITH, END_WITH | - |  |
| `play_count` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | - | Play count |
| `date_added` | DATE | BEFORE, AFTER, WITHIN, OVER, STRING_MISSING, STRING_PRESENT | - | Date added |
| `last_played` | DATE | BEFORE, AFTER, WITHIN, OVER, STRING_MISSING, STRING_PRESENT | - | Last played |
| `last_skipped` | DATE | BEFORE, AFTER, WITHIN, OVER, STRING_MISSING, STRING_PRESENT | - | Last skipped |
| `fav_date` | DATE | BEFORE, AFTER, WITHIN, OVER, STRING_MISSING, STRING_PRESENT | - |  |
| `in_playlist` | TEXT | EQUALS, NOT_EQUALS | Playlist | In playlist |
| `in_smart_playlist` | TEXT | EQUALS, NOT_EQUALS | Playlist | In smart playlist |
| `album_favorite` | BOOLEAN | TRUE, FALSE | - | Album is favorite |
| `artist_favorite` | BOOLEAN | TRUE, FALSE | - | Artist is favorite |
| `song_single` | BOOLEAN | TRUE, FALSE | - | Is a single |
| `artist_style` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Artist | Artist style |
| `artist_tag` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Artist | Artist tag |
| `artist_genre` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Artist | Artist genre |
| `artist_instrument` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Artist | Artist instrument |
| `artist_mood` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Artist | Artist mood |
| `artist_type` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Artist | Type |
| `artist_gender` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Artist | Artist gender |
| `artist_last_played` | DATE | BEFORE, AFTER, WITHIN, OVER, STRING_MISSING, STRING_PRESENT | - | Artist last played |
| `style` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Song | Style |
| `album_style` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Album style |
| `album_tag` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Album tag |
| `album_compilation` | BOOLEAN | TRUE, FALSE | - | Album is compilation |
| `album_country` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Album country |
| `album_genre` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Album genre |
| `album_grouping` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Album grouping |
| `album_media_type` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Album media type |
| `album_occasion` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Album occasion |
| `album_rating` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | Album | Album rating |
| `album_user_rating` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | Album | Album user rating |
| `release_type` | TEXT | EQUALS, NOT_EQUALS | Album |  |
| `languages` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Song | Languages |
| `song_mood` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Song |  |

#### mediaType `Album` (38 fields, in UI order)

| field id | value type (fle) | operators offered | entity the value picker lists | English label (strings.xml, best match) |
|---|---|---|---|---|
| `title` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Title |
| `album_version` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Album version |
| `release_status` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Release status |
| `genre` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, STRING_PRESENT, STRING_MISSING | Album | Genre |
| `thumbnail` | TEXT | STRING_PRESENT, STRING_MISSING | - | Thumbnail |
| `local_thumbnail` | TEXT | STRING_PRESENT, STRING_MISSING | - | Local thumbnail |
| `grouping` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, STRING_PRESENT, STRING_MISSING | Album | Grouping |
| `media_type` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, STRING_PRESENT, STRING_MISSING | Album | Media type |
| `occasion` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, STRING_PRESENT, STRING_MISSING | Album | Occasion |
| `country` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, STRING_PRESENT, STRING_MISSING | Album | Country |
| `year` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | Album | Year |
| `explicit` | NUMERIC | EQUALS, NOT_EQUALS | - | Explicit |
| `display_artist` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album |  |
| `duration` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | - | Duration |
| `song_count` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | - | Track count |
| `disc_count` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | - | Disc count |
| `fav_date` | DATE | BEFORE, AFTER, WITHIN, OVER, STRING_MISSING, STRING_PRESENT | - |  |
| `rating` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | Album | Rating |
| `user_rating` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | Album | User rating |
| `in_playlist` | TEXT | EQUALS, NOT_EQUALS | Playlist | In playlist |
| `favorite` | BOOLEAN | TRUE, FALSE | - | Favorite |
| `offline` | BOOLEAN | CACHED, NOT_CACHED, FULLY_CACHED, PARTIAL_CACHED | - | Offline |
| `compilation` | BOOLEAN | TRUE, FALSE | - | Compilation |
| `resumable` | BOOLEAN | TRUE, FALSE | - |  |
| `style` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Style |
| `mood` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Mood |
| `tag` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Tag |
| `release_type` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, STRING_PRESENT, STRING_MISSING | Album |  |
| `label` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Label |
| `album_artist` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Artist | Album artist |
| `artist` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Artist | Artist |
| `file` | TEXT | CONTAINS, NOT_CONTAINS, START_WITH, END_WITH | - |  |
| `play_count` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | - | Play count |
| `date_added` | DATE | BEFORE, AFTER, WITHIN, OVER, STRING_MISSING, STRING_PRESENT | - | Date added |
| `last_played` | DATE | BEFORE, AFTER, WITHIN, OVER, STRING_MISSING, STRING_PRESENT | - | Last played |
| `date_released` | DATE | BEFORE, AFTER, WITHIN, OVER, STRING_MISSING, STRING_PRESENT | - |  |
| `date_original` | DATE | BEFORE, AFTER, WITHIN, OVER, STRING_MISSING, STRING_PRESENT | - |  |
| `languages` | TEXT | EQUALS, NOT_EQUALS, STRING_PRESENT, STRING_MISSING | Album | Languages |

#### mediaType `Artist` (24 fields, in UI order)

| field id | value type (fle) | operators offered | entity the value picker lists | English label (strings.xml, best match) |
|---|---|---|---|---|
| `name` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Artist | Name |
| `role` | TEXT | EQUALS | Artist |  |
| `genre` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, STRING_PRESENT, STRING_MISSING | Artist | Genre |
| `thumbnail` | TEXT | STRING_PRESENT, STRING_MISSING | - | Thumbnail |
| `local_thumbnail` | TEXT | STRING_PRESENT, STRING_MISSING | - | Local thumbnail |
| `song_mood` | TEXT | EQUALS, NOT_EQUALS, STRING_PRESENT, STRING_MISSING | Artist |  |
| `favorite` | BOOLEAN | TRUE, FALSE | - | Favorite |
| `user_rating` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | Artist | User rating |
| `offline` | BOOLEAN | CACHED, NOT_CACHED, FULLY_CACHED, PARTIAL_CACHED | - | Offline |
| `date_added` | DATE | BEFORE, AFTER, WITHIN, OVER, STRING_MISSING, STRING_PRESENT | - | Date added |
| `album_artist` | BOOLEAN | TRUE, FALSE | - | Album artist |
| `fav_date` | DATE | BEFORE, AFTER, WITHIN, OVER, STRING_MISSING, STRING_PRESENT | - |  |
| `style` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Artist | Style |
| `tag` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Artist | Tag |
| `mood` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Mood |
| `year` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | Song | Year |
| `languages` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Song | Languages |
| `label` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Album | Label |
| `instrument` | TEXT | EQUALS, NOT_EQUALS, CONTAINS, NOT_CONTAINS, START_WITH, END_WITH, STRING_MISSING, STRING_PRESENT | Artist | Instrument |
| `file` | TEXT | CONTAINS, NOT_CONTAINS, START_WITH, END_WITH | - |  |
| `song_count` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | - | Track count |
| `album_count` | NUMERIC | EQUALS, NOT_EQUALS, LESS_THAN, GREATER_THAN | - | Album count |
| `type` | TEXT | EQUALS, NOT_EQUALS, STRING_PRESENT, STRING_MISSING | Artist |  |
| `gender` | TEXT | EQUALS, NOT_EQUALS, STRING_PRESENT, STRING_MISSING | Artist | Gender |


### 4.8 sort entry (parser `mme`, model `nme`)

| field | JSON type | required | meaning |
|---|---|---|---|
| `field` | string | **yes** | sort id below |
| `ascending` | boolean | **yes** | direction |
| `seed` | string | no (default `""`) | seed for `stable_random*` |

Sort ids offered by the editor (`q04` smali; implemented in `mwb`):

| mediaType | sort ids |
|---|---|
| `Album` | `none`, `random`, `title`, `sort_title`, `rating`, `user_rating`, `year`, `display_artist`, `play_count`, `date_added`, `last_played`, `date_released`, `date_original`, `stable_random`, `fav_date` (+ code-only `artist`, handled in `mwb` but not offered) |
| `Song` (and anything not Album) | `none`, `random`, `title`, `sort_title`, `album`, `rating`, `user_rating`, `duration`, `year`, `track`, `disc`, `display_artist`, `play_count`, `date_added`, `bpm`, `bitrate`, `sample_rate`, `last_played`, `stable_random`, `fav_date`, `last_skipped`, `random_albums`, `stable_random_albums` |

With an empty `sort` list the order is `albums._id` (Album) or `songs._id`.

Artist smart filters are not run through `mwb` at all. They are applied as an extra WHERE clause on the
normal artist list queries: `hg9` and `sg9` call `pme.g(smartFilter, af8.Y())` (`af8.Y()` = `new xjb(24)`,
the Artist field builder) and add the result to the same `wtc` query that lists artists, mapped by
`qm0.fromRows`. The result is a filtered artist list ordered by the artist list's own sort; no artist
sort ids exist for `sort`, and a `sort` entry on an Artist filter has no traced effect. The filter
reaches `hg9`/`sg9` as a parameter; which screen opens an Artist smart playlist into that query was not
traced.

### 4.9 Relation to application styles

- A smart playlist is never inside a style body. On styles.symfonium.app it is uploaded separately as
  "associated content" of a full application style (upload guidelines).
- A style references it through home rows: `i.home.rows` entries of the form
  `pl:s-u:<uniqueId>§§<title>` (song playlist) or `pl:a-u:<uniqueId>§§<title>` (album playlist), seen in
  `amo-red-2`, `rhythm`, `shifting-hues`. Parsed by `ycb.o`: prefix `pl:a-` -> Album, `pl:s-` -> Song;
  after `u:` the id is matched against the playlist `uniqueId` (`arb.d0`); without `u:` it must be a
  numeric local playlist id. The playlist's `mediaType` must equal the row's type. So the `uniqueId` in the
  `.symspl` must equal the id in the style's row for the row to work after import.

### 4.10 Minimal valid example (built strictly from the parser's required fields)

```json
{
  "title": "Recently added",
  "mediaType": "Song",
  "smartFilter": {
    "mediaType": "Song",
    "mergeRule": "ALL",
    "rules": [
      { "mergeRule": "SINGLE_RULE",
        "rules": [ { "field": "date_added", "operator": "WITHIN", "value": "30" } ] }
    ],
    "sourceFilter": [],
    "sort": [ { "field": "date_added", "ascending": false } ],
    "limit": 100
  },
  "isFavorite": false,
  "tags": "",
  "displayMode": 0,
  "favDate": "",
  "uniqueId": "4ca52fbc-353e-470c-af55-2e02ec2388d4"
}
```

Strictly required: `smartFilter` (may be `{}`), `isFavorite`, `tags`, `displayMode`, `favDate`,
`uniqueId`. The rest is shown for usefulness. `displayMode: 0` and `favDate: ""` are parser-valid;
whether 0 is a meaningful display mode is unconfirmed.

---

## 5. Other customization surfaces

| surface | where it lives | in a style export? | evidence |
|---|---|---|---|
| Icon pack | separate signed APK; style carries only `i.active.icon.pack.id` | id only | 1 |
| Custom home icon image | style key `ci` (base64url) + `i.home.custom.icon` | yes (embedded when `home.icon=custom`) | 2.2 |
| Launcher icon | `i.app.icon` (6 values) | yes | 2.1 |
| Fonts | `a.typography`, `a.typography.custom`, per-text `family` | names only | 3 |
| Smart playlist | `.symspl` file; referenced by `i.home.rows` `pl:*-u:<uniqueId>` | no (separate file) | 4 |
| Color theme | separate JSON (`name`,`id`,`imported`,`appVersion`,`schemes`) and `a.custom.material.theme` | yes, inside the style too (other agent) | samples |
| Theme mode / E-ink | `a.dark.mode` (seen `auto`,`on`,`black`), `a.theme.color.source` = `custom`/`system`/`eink`/`color` (`xle`, `zqf`), `a.theme.color.eink.inverted` (bool, default false) | yes (bucket a) | `nc0`, `xle` |
| Dynamic color options | `a.theme.color.palette`, `.spec`, `.contrast`, `.seed`, `.now.playing.style`, `.np.surface`, `a.disable.color.animations`, `a.theme.corner.size.custom` | yes (other agent owns values) | `nc0` |
| Foldable layouts | `a.internal.display.mode`, `a.external.display.mode` (default `"default"`), `a.lock.orientation` (`"off"`), `a.hide.status.bar`, `a.overscan` (0) | yes (bucket a) | `nc0` |
| Device-class style variants | built-in application styles `internal-modern`, `-floating`, `-universal`, `-classic`, `-single`, `-old`, `-adventurous`, `-medium-tablet`, `-large-tablet`, plus `internal-androidTV` listed only on Android TV (`v01`). First-run default by screen diagonal (`tdg`): >= 6.9 and < 9.0 -> `internal-medium-tablet`, >= 9.0 -> `internal-large-tablet`, else `internal-modern`. These are ordinary style bodies; there is no per-device field inside a style | n/a | `u13`, `tdg`, `v01` |
| Built-in now playing styles | `internal-modern`, `-fruit`, `-green`, `-compact`, `-minimalist`, `-extensive`, `-classic`, `-resonance`, `-cover`, `-blurry`, `-circle`, `-tablet` | n/a | `r53` |
| Android Auto look | `d.auto.album.style`, `d.auto.artist.style`, `d.auto.genre.style` (bucket d) | yes (bucket d) | `io0.v` keys |
| Application profiles | device-only: a profile = an application style + smart queue settings + Source filter settings (docs); key `app.profiles` | no | docs, `qj8` |
| Home-screen widgets | per-widget configuration | no | 2.4 |
| Backups | `.symbak`, `.symfbkpz`; sections `settings.enc`, `providers.enc`, `eq_profiles.json`, `internet_radios.json`, `smart_playlists.json`, `playlists.json`, `auto_offline_rules.json`, `file_favorites.json`, `smart_filters.json`, `user_data.json`, `tag_cache.json` | no (separate) | `z3`, `jm8` |
| Custom images for playlists/genres/etc. | "Local thumbnails (Custom images)": per-item library data (`local_thumbnail` column); travels in backups and in `.symspl` (`localThumbnailBase64`) | no | strings, `sf8.V` |
| Equalizer / AutoEQ profiles | `eq_profiles.json`, AutoEQ import file | no | strings |
| Custom tag parser | provider-level metadata parsing (docs page), not visual | no | docs |
| Saved filters | `smart_filters.json` in backups (same filter model `kle`) | no | `z3` |

### 5.1 strings.xml inventory (name or text matches style/theme/appearance/customize/layout/icon/font/typography/widget/eink/skin/banner/profile)

175 entries remain after excluding prefixes that plainly belong to other agents' areas
(`now.playing.*`, `settings.player.*`, `lyrics.appearance.*`, `icon.shape.*`, `overview.shortcut.*`,
`home.shortcut.*`, `appearance*`, `background.*`, `switch.style.*`, `nav.type.*`, `theme.color.*`,
`color.source.*`, `icon.padding.*`, `icon.opacity.*`, `compact.thumbnail.*`, `action.editor.*`,
`dynamics.*`, `settings.page.*`, `search.page.*`, `url.forum.*`). Notes say where each belongs.

| R.string name | English text | note |
|---|---|---|
| `action.content.icon.label` | Icon + label | per-element appearance inside style JSON configs (other agents) |
| `album.styles` | Album styles | library metadata "style" (music genre-like tag), not visual |
| `app.theme` | App theme | theme mode / color source UI: a.dark.mode, a.theme.color.* (bucket a, exported in style) |
| `application.style` | Application style | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `artwork.color.selection.legacy.themed` | Themed (legacy, uses Automatic) | artwork color picker option (now playing config, other agent) |
| `auto.album.display.style` | Album display style | Android Auto display style: d.auto.*.style (bucket d) |
| `auto.artist.display.style` | Artist display style | Android Auto display style: d.auto.*.style (bucket d) |
| `auto.display.style` | Display style | Android Auto display style: d.auto.*.style (bucket d) |
| `auto.genre.display.style` | Genre display style | Android Auto display style: d.auto.*.style (bucket d) |
| `card.styles.description` | Symfonium interface is fully customizable. Press the "Change style" button to explore predefined interface ... | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `color.theme.tertiary.container` | Theme - Tertiary container | color role label (color/primitive agents) |
| `compact.progress.style` | Progress style | compact player progress style (now playing config) |
| `create.theme` | Create | custom color theme UI (color theme agent) |
| `current.queue.alternate` | Current queue (Double up icon) | queue action label naming its icon; not a setting |
| `detail.body.heading.description` | Section titles and their navigation icons, including disc headings. | per-element appearance inside style JSON configs (other agents) |
| `detail.color.source.page.theme` | Page theme | per-element appearance inside style JSON configs (other agents) |
| `detail.header.actions.apply.group.description` | Apply this style to every button in this group? Enabled states and selected actions will not change. | per-element appearance inside style JSON configs (other agents) |
| `detail.header.rating.appearance` | Rating bar appearance | per-element appearance inside style JSON configs (other agents) |
| `detail.page.about.labels.appearance` | Label appearance | per-element appearance inside style JSON configs (other agents) |
| `dialog.save.profile.title` | Save profile | application profiles / EQ profiles: device-only, not in style |
| `dialog.save.style.title` | Save style | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `display.style` | Style | library metadata "style" (music genre-like tag), not visual |
| `eq.profile` | Equalizer profile | application profiles / EQ profiles: device-only, not in style |
| `export.style.done` | Style exported! | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `export.theme.done` | Theme exported! | custom color theme UI (color theme agent) |
| `field.album.style` | Album style | library metadata "style" (music genre-like tag), not visual |
| `field.artist.style` | Artist style | library metadata "style" (music genre-like tag), not visual |
| `field.style` | Style | library metadata "style" (music genre-like tag), not visual |
| `font.family.body` | Body | fonts: a.typography, a.typography.custom (this file, Fonts) |
| `font.family.heading` | Heading | fonts: a.typography, a.typography.custom (this file, Fonts) |
| `header.image.corners.use.theme` | Use theme corners | detail header corners follow a.theme.corner.size.custom (detail pages agent) |
| `home.customize` | Customize | home "Customize" entry; i.home.show.customize.button |
| `home.header.icon.mix` | Mix | home header icon: i.home.icon* (this file, Other surfaces) |
| `home.header.icon.more` | More | home header icon: i.home.icon* (this file, Other surfaces) |
| `home.header.icon.padding.bottom` | Outer bottom padding | home header icon: i.home.icon* (this file, Other surfaces) |
| `home.header.icon.padding.top` | Outer top padding | home header icon: i.home.icon* (this file, Other surfaces) |
| `icon.button.appearance` | Icon and button appearance | per-element appearance inside style JSON configs (other agents) |
| `icon.color` | Icon color | per-element appearance inside style JSON configs (other agents) |
| `icon.number` | Icon %1$d | per-element appearance inside style JSON configs (other agents) |
| `icon.number.with.action` | Icon %1$d - %2$s | per-element appearance inside style JSON configs (other agents) |
| `icon.only` | Icon only | per-element appearance inside style JSON configs (other agents) |
| `icon.pack` | Icon pack | icon pack picker (this file) |
| `icon.pack.count.one` | %1$d icon | icon pack picker (this file) |
| `icon.pack.count.other` | %1$d icons | icon pack picker (this file) |
| `icon.pack.missing` | %1$s (Unavailable) | icon pack picker (this file) |
| `icon.size` | Icon size | per-element appearance inside style JSON configs (other agents) |
| `jellyfin.qc.description` | Open the Jellyfin website, select Quick Connect from your user icon and enter this code to connect to the s... | false positive (word "icon"); provider login |
| `library.configuration.description` | The entries on this page, their order, and their style are fully configurable from the "Settings/Interface/... | library page config i.library.page.configuration (other agent) |
| `lyrics.cover.appearance` | Lyrics over cover appearance | per-element appearance inside style JSON configs (other agents) |
| `lyrics.page.appearance` | Page appearance | per-element appearance inside style JSON configs (other agents) |
| `none.space` | No icon (reserve space) | per-element appearance inside style JSON configs (other agents) |
| `overview.mode.grid.style.landscape` | Grid (Landscape) | home row display mode (other agent) |
| `profile` | Profile | application profiles / EQ profiles: device-only, not in style |
| `profile.applied` | Profile applied | application profiles / EQ profiles: device-only, not in style |
| `profile.apply.error` | Could not apply profile. | application profiles / EQ profiles: device-only, not in style |
| `profile.change` | Change profile | application profiles / EQ profiles: device-only, not in style |
| `profile.delete` | Delete saved profile? | application profiles / EQ profiles: device-only, not in style |
| `profiles.empty` | No profiles found. Save some first. | application profiles / EQ profiles: device-only, not in style |
| `save.profile.warning` | This will replace any profile with the same name. | application profiles / EQ profiles: device-only, not in style |
| `save.style.warning` | This will replace any custom style with the same name. | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `select.eq.profile` | Select profile | application profiles / EQ profiles: device-only, not in style |
| `settings.custom.home.icon` | Custom home icon | home header icon: i.home.icon* (this file, Other surfaces) |
| `settings.home.icon.title` | Choose icon | home header icon: i.home.icon* (this file, Other surfaces) |
| `settings.home.row.icon` | Home page icon | home header icon: i.home.icon* (this file, Other surfaces) |
| `settings.home.show.customize.button` | Show Customize button | i.home.show.customize.button (bool, default true) |
| `settings.home.theme.description` | Theme, icons, font and colors | settings screen title "Theme, icons, font and colors" (holds icon pack, typography) |
| `settings.interface.advanced.external.display.mode.description` | %1$s Choose the app layout for the built-in cover screen of a foldable or flip device. Default, or an unide... | a.external.display.mode (foldable cover screen layout; bucket a, exported) |
| `settings.interface.advanced.internal.display.mode.description` | %1$s Choose the app layout for the main inner screen of a foldable or flip device. Default, or an unidentif... | a.internal.display.mode (foldable inner screen layout; bucket a, exported) |
| `settings.interface.advanced.section.app.device` | App and device appearance | Advanced section grouping a.app.icon etc. |
| `settings.interface.album.section.more.layout` | More from artist and layout | per-element appearance inside style JSON configs (other agents) |
| `settings.interface.artist.section.albums.layout` | Albums and layout | per-element appearance inside style JSON configs (other agents) |
| `settings.interface.compact.section.appearance.progress` | Appearance and progress | per-element appearance inside style JSON configs (other agents) |
| `settings.interface.compact.section.layout.behavior` | Layout and behavior | per-element appearance inside style JSON configs (other agents) |
| `settings.interface.custom.theme.reset.draft` | Discard all changes made since opening this theme? | custom color theme UI (color theme agent) |
| `settings.interface.custom.theme.revert.changes` | Revert changes | custom color theme UI (color theme agent) |
| `settings.interface.custom.theme.sample.text` | Sample text | custom color theme UI (color theme agent) |
| `settings.interface.entity.section.header.appearance` | Appearance and artwork | per-element appearance inside style JSON configs (other agents) |
| `settings.interface.entity.section.page.appearance` | Page appearance | per-element appearance inside style JSON configs (other agents) |
| `settings.interface.home.row.section.media.layout` | Media layout | per-element appearance inside style JSON configs (other agents) |
| `settings.interface.home.row.type.icon` | Icon | per-element appearance inside style JSON configs (other agents) |
| `settings.interface.library.layout.grid.condition` | Style is Grid or Horizontal | per-element appearance inside style JSON configs (other agents) |
| `settings.interface.media.section.item.metadata` | Item appearance and metadata | per-element appearance inside style JSON configs (other agents) |
| `settings.interface.navigation.appearance` | Bottom navigation appearance | navigation bar style (bucket d keys, other agent) |
| `settings.interface.navigation.floating.condition` | a navigation style uses a floating toolbar | navigation bar style (bucket d keys, other agent) |
| `settings.interface.navigation.left.condition` | a navigation style uses a left rail or left drawer | navigation bar style (bucket d keys, other agent) |
| `settings.interface.theme.condition.color` | Custom color is selected | theme mode / color source UI: a.dark.mode, a.theme.color.* (bucket a, exported in style) |
| `settings.interface.theme.condition.custom` | Custom theme is selected | theme mode / color source UI: a.dark.mode, a.theme.color.* (bucket a, exported in style) |
| `settings.interface.theme.condition.custom.font` | Font family is set to Custom | fonts: a.typography, a.typography.custom (this file, Fonts) |
| `settings.interface.theme.condition.eink` | E-ink is selected | theme mode / color source UI: a.dark.mode, a.theme.color.* (bucket a, exported in style) |
| `settings.interface.theme.section.mode.palette` | Theme mode and palette | theme mode / color source UI: a.dark.mode, a.theme.color.* (bucket a, exported in style) |
| `settings.interface.theme.section.player.colors` | Player-derived colors | theme mode / color source UI: a.dark.mode, a.theme.color.* (bucket a, exported in style) |
| `settings.interface.theme.typography.family` | Font family | fonts: a.typography, a.typography.custom (this file, Fonts) |
| `settings.library.tabs.landscape.style` | Landscape navigation style | navigation bar style (bucket d keys, other agent) |
| `settings.library.tabs.portrait.style` | Portrait navigation style | navigation bar style (bucket d keys, other agent) |
| `settings.media.session.quick.rate.thumbs` | Thumb icons for quick rate | d.quick.rate.thumb.icons (bool): rating.thumb* icon keys instead of stars |
| `settings.navigation.compact.condition` | a navigation style uses a bottom navigation bar or bottom docked toolbar | navigation bar style (bucket d keys, other agent) |
| `settings.navigation.indicator.shape.condition` | a navigation style uses a floating toolbar without labels | navigation bar style (bucket d keys, other agent) |
| `settings.navigation.system.buttons.background.summary` | Fill the area behind the Android navigation buttons with the theme color when the app bottom bar is hidden. | navigation bar style (bucket d keys, other agent) |
| `settings.output.profile.operation.failed` | Unable to update the equalizer profile. Please try again. | application profiles / EQ profiles: device-only, not in style |
| `settings.preserve.play.next.description` | When adding multiple items with "Play next", new items are placed after existing "Play next" items (Spotify... | false positive ("Spotify-style"); playback |
| `settings.theme.dialog` | Choose theme | theme mode / color source UI: a.dark.mode, a.theme.color.* (bucket a, exported in style) |
| `settings.tint.home.banner.icon` | Banner custom icon | home header icon: i.home.icon* (this file, Other surfaces) |
| `settings.tint.home.banner.icon.description` | Fill the home width to show the custom icon as a banner. | home header icon: i.home.icon* (this file, Other surfaces) |
| `settings.tint.home.icon` | Tint home page icon | home header icon: i.home.icon* (this file, Other surfaces) |
| `settings.tint.home.icon.description` | Paint icon with primary color. | home header icon: i.home.icon* (this file, Other surfaces) |
| `settings.tint.home.large.icon` | Large icon | home header icon: i.home.icon* (this file, Other surfaces) |
| `settings.tint.home.large.icon.description` | Display a bigger icon. | home header icon: i.home.icon* (this file, Other surfaces) |
| `settings.tint.home.small.icon` | Small icon | home header icon: i.home.icon* (this file, Other surfaces) |
| `settings.tint.home.small.icon.description` | Display a smaller icon. | home header icon: i.home.icon* (this file, Other surfaces) |
| `settings.tint.left.align.icon` | Align icon to the left | home header icon: i.home.icon* (this file, Other surfaces) |
| `settings.tint.widget.icon` | Tint widget icon | home-screen widgets: per-widget config, device-only (this file) |
| `settings.typography.custom.description` | Enter the name of a font available on Google Fonts. The value is case-sensitive! | fonts: a.typography, a.typography.custom (this file, Fonts) |
| `settings.typography.custom.font.name` | Font name | fonts: a.typography, a.typography.custom (this file, Fonts) |
| `settings.typography.dialog` | Choose typography | fonts: a.typography, a.typography.custom (this file, Fonts) |
| `settings.widget` | Widget settings | home-screen widgets: per-widget config, device-only (this file) |
| `settings.widget.hide.icon` | Hide Symfonium logo | home-screen widgets: per-widget config, device-only (this file) |
| `settings.widget.skip.next` | Skip next as secondary action | home-screen widgets: per-widget config, device-only (this file) |
| `single.line.text.only` | Make the text-only style single-line | d.list.text.only.single.line (list display) |
| `smart.queue.style` | Style-based | smart queue mode, not a style setting |
| `string.style.subtitle` | Subtitle | per-element appearance inside style JSON configs (other agents) |
| `string.style.title` | Title | per-element appearance inside style JSON configs (other agents) |
| `style.applied` | Style applied | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `style.apply.error` | Could not apply style. | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `style.built.in.styles` | Included styles | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `style.change` | Change style | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `style.custom.applied` | Custom style applied | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `style.custom.import.error` | Error importing custom style! | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `style.custom.import.invalid` | Invalid style detected! | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `style.default.adventurous` | Adventurous | built-in application style name (assets as_internal-*) |
| `style.default.basic.old` | Basic old school | built-in application style name (assets as_internal-*) |
| `style.default.classic.navigation` | Classic navigation | built-in application style name (assets as_internal-*) |
| `style.default.floating` | Floating | built-in application style name (assets as_internal-*) |
| `style.default.fruit.music` | Fruit Music | built-in application style name (assets as_internal-*) |
| `style.default.green.music` | Green Music | built-in application style name (assets as_internal-*) |
| `style.default.modern` | Modern | built-in application style name (assets as_internal-*) |
| `style.default.single.page` | Single page | built-in application style name (assets as_internal-*) |
| `style.default.universal` | Universal | built-in application style name (assets as_internal-*) |
| `style.delete` | Delete saved style? | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `style.delete.error` | Could not update saved styles. | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `style.delete.named` | Delete %1$s | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `style.export.named` | Export %1$s | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `style.list.empty` | No styles available. | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `style.saved.styles` | Saved styles | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `style.saved.unavailable` | Saved styles could not be read. | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `styles` | Styles | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `surface.effect.glass.preset` | Glass style | surface effect preset (navigation/top bar effect JSON, other agent) |
| `surface.effect.navigation.condition` | a navigation style uses a bottom bar or toolbar | navigation bar style (bucket d keys, other agent) |
| `switch.profile.description` | Choose a profile | application profiles / EQ profiles: device-only, not in style |
| `text.typography.reset.automatic` | Return %1$s to Automatic | fonts: a.typography, a.typography.custom (this file, Fonts) |
| `theme` | Theme | generic label |
| `theme.black` | Black | theme mode / color source UI: a.dark.mode, a.theme.color.* (bucket a, exported in style) |
| `theme.custom` | Custom | custom color theme UI (color theme agent) |
| `theme.custom.color.name` | Custom color theme | custom color theme UI (color theme agent) |
| `theme.custom.color.save` | Save as custom theme | custom color theme UI (color theme agent) |
| `theme.custom.color.seed` | Seed color | custom color theme UI (color theme agent) |
| `theme.custom.import.error` | Error importing custom theme! | custom color theme UI (color theme agent) |
| `theme.custom.import.invalid` | Invalid theme detected! | custom color theme UI (color theme agent) |
| `theme.custom.theme` | Custom theme | custom color theme UI (color theme agent) |
| `theme.dark` | Dark | theme mode / color source UI: a.dark.mode, a.theme.color.* (bucket a, exported in style) |
| `theme.eink` | E-ink | theme mode / color source UI: a.dark.mode, a.theme.color.* (bucket a, exported in style) |
| `theme.light` | Light | theme mode / color source UI: a.dark.mode, a.theme.color.* (bucket a, exported in style) |
| `theme.mode` | Theme mode | theme mode / color source UI: a.dark.mode, a.theme.color.* (bucket a, exported in style) |
| `theme.mode.auto` | System Light/Dark | theme mode / color source UI: a.dark.mode, a.theme.color.* (bucket a, exported in style) |
| `theme.mode.auto.black` | System Light/Black | theme mode / color source UI: a.dark.mode, a.theme.color.* (bucket a, exported in style) |
| `theme.name` | Theme name | custom color theme UI (color theme agent) |
| `theme.system` | System default | theme mode / color source UI: a.dark.mode, a.theme.color.* (bucket a, exported in style) |
| `track.styles` | Track styles | library metadata "style" (music genre-like tag), not visual |
| `typography` | Typography | fonts: a.typography, a.typography.custom (this file, Fonts) |
| `typography.custom` | Custom font | fonts: a.typography, a.typography.custom (this file, Fonts) |
| `url.styles` | https://styles.symfonium.app/ | application/now playing style save/apply/import/export UI (style envelope, other agent) |
| `url.support.themes` | https://docs.symfonium.app/wiki/other/symfonium-custom-themes/ | custom color theme UI (color theme agent) |
| `widget.circle.description` | Circle now playing widget. | home-screen widgets: per-widget config, device-only (this file) |
| `widget.resizable.description` | Dynamic resizable now playing widget. | home-screen widgets: per-widget config, device-only (this file) |
| `widget.shortcut.description` | Shortcut widget. | home-screen widgets: per-widget config, device-only (this file) |
| `widget.standard.description` | Standard now playing widget. | home-screen widgets: per-widget config, device-only (this file) |


---

## 6. Styles site rules (styles.symfonium.app docs, quoted/condensed exactly)

| type | file | import path in app (docs) | site validation (docs) |
|---|---|---|---|
| Color theme | "a JSON export that contains only the color theme data" | Settings > Interface settings > Theme, icons, font and colors > Default color source = Custom theme > Custom theme section > Import | upload "the exported file ... directly"; do not rename or edit |
| Full application style | "The downloaded JSON contains the full application style export" | Settings > Interface settings > Application style section > Import | export: Save (name) then Change > export button under Saved styles |
| Now playing style | "the now playing layout and style data only" | Settings > Interface settings > Now playing screens > Now playing style > Import | same two-step export |
| Smart playlist | "The downloaded `.symspl` file contains the smart playlist export" | Playlists > Import > Exported smart playlist | "Smart playlists can be uploaded from a full application style detail page as associated content. Export the playlist from Symfonium and upload the `.symspl` file directly." |
| Icon pack | "a signed Android APK ... icon-pack service and icon map" ; requires Symfonium 16.0.0+ | install APK, then Settings > Interface settings > Theme, icons, font and colors > (Theme mode and palette section) Icon pack | "The APK must expose exactly one Symfonium icon-pack service, include the required `res/xml/symfonium_icon_pack.xml` map, and keep the same package name and signer certificate set for later updates." "Symfonium Customizations validates the APK package name, signer fingerprints, manifest surface, icon-pack XML version, pack count, and icon counts before moderation. The current icon-pack XML format requires `version="1"` and maps to Symfonium `16.0.0` or newer." |

General upload rules (upload guidelines): file must come "directly from Symfonium or from your icon pack
build"; at least one screenshot; clear name and description; no offensive, deceptive or
copyright-infringing content; uploads are moderated before becoming public; the uploaded file must match
the selected customization type.

Note the site requires the map at the path `res/xml/symfonium_icon_pack.xml`, while the app itself only
follows the `app.symfonium.iconpack.MAP` meta-data resource (any XML resource name works in the app).

Template license: the template LICENSE is the MIT License, "Copyright (c) 2026 Symfonium Icon
Pack contributors", covering the repository (code, docs, build files). `THIRD_PARTY_NOTICES.md`: the
generated Material Rounded / Rounded Filled drawables come from `@material-symbols/svg-400@0.45.5`,
Google, Apache License 2.0; provider logos and fallback symbols generated from Symfonium's vector paths
"remain subject to their original upstream trademark and logo usage requirements".

---

## 7. Unconfirmed / could not determine

Closed in this revision (details in the sections named): font name entry is free text with no list
(3.1); exact provider query, weights, italic, loading/failure and no-Play-services path (3.3);
`home.icon.size` slider 16..512 and the large/small legacy sizes 128/36/64 dp (2.2); `tags`, `favDate`,
`displayMode` sources and value rules (4.2); rating scale 0 to 10 (4.4); TRUE/FALSE inversion confined
to an unused generic branch, per-field boolean SQL listed (4.4); Artist smart filters go through the
artist list query, not `mwb` (4.8); pack icons in notifications, widgets, shortcuts and Android Auto
are always tinted, and the status-bar small icon never comes from a pack (1.3, 2.4).

Still open:

- Smart playlist `displayMode`: full int-to-layout table (only "1/10/11 = list, others = grid" known).
- Smart playlist `tags`: separator for playlist tags specifically (library columns use `, `).
- `favDate` format when a provider fills it (local smart playlists hold `""`).
- Rating: the code converting stars to the 0-10 value was not read (scale taken from the editor label).
- Whether a rule whose `field` is not offered for its mediaType, or an operator outside the offered
  list, is rejected or produces broken SQL at query time (parser accepts both).
- `FULLY_CACHED` / `PARTIAL_CACHED` exact IN-list (`pme.a()` content not decoded).
- Which screen opens an Artist smart playlist into the `hg9`/`sg9` query.
- Font loading display: the fallback shown while a Google Font downloads is Compose library behaviour,
  not traced in this APK; no user-visible error for an unknown family name was found.
- Android Auto (`eq9`) and widget previous/next icons: tint value is passed in by the caller and was
  not traced to a color.
- Consumer of the second launcher-icon list in `w23` (byte 13: `default`, `legacy`, `legacy_modern`, `note`).
- Precise semantics of the boolean that selects `internal-modern` vs tablet styles in `tdg`.
