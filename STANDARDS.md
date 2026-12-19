# PICXY Suite — Shared Engineering Standards

> The single source of truth for how every app in the PICXY Suite is built,
> reviewed, tested and released. Every rule below is enforced in code review
> and verified by `verify_suite.py` (Phase 5) on each release train.

## 1 · Product identity

- 100% **native Kotlin + Jetpack Compose**. No React Native, no Flutter, no webviews for UI.
- The only browser engine in the suite is **Mozilla GeckoView** (`PICXY-Browser`).
  WebView is never used, TLS validation is never disabled, and no app ever
  claims to make the user anonymous.
- Every app ships a **monochrome, distraction-free "PICXY Liquid Glass" UI** —
  restraint over decoration; no gradients of unrelated brand colors, no ads,
  no trackers, no analytics SDKs.

## 2 · Color tokens (the PICXY monochrome palette — the only values allowed)

| Token | Hex | Role |
|---|---|---|
| `PureBlack` | `#080808` | Root background |
| `SurfaceDark` | `#151515` | Cards / sheets |
| `SurfaceElevated` | `#1B1B1B` | Chips / controls |
| `SurfacePressed` | `#202020` | Pressed state |
| `Hairline` / `SubtleBorder` | `#202020` | Dividers, outlines |
| `TextMuted` | `#555555` | Tertiary text, disabled |
| `TextSecondary` | `#8C8C8C` | Secondary text |
| `OffWhite` | `#EDEDE8` | Strong secondary |
| `SoftWhite` | `#E3E3DC` | Soft highlights |
| `PureWhite` | `#F4F4F0` | Primary text / active |

Rules:
- Defined once per app in `ui/theme` (`PicxyColors`); no hard-coded hex values
  anywhere else in Compose code.
- Active/selected states use `PureWhite` fill with `PureBlack` glyph — never an
  accent hue.
- Icons are Tabler outline vectors, monochrome-tinted via `ColorFilter`.

## 3 · Architecture

- Single-Activity (`ComponentActivity` + Compose), feature screens as `@Composable` functions.
- **Pure logic lives in a `*Logic.kt` object with zero Android imports**
  (or only `android.net.Uri`-level abstractions) so it is unit-testable on the JVM.
- State: `remember`/`mutableStateOf` locally; persistence via the narrowest
  mechanism that fits (SharedPreferences for settings, Room/JSON files for
  documents, content providers for system data).
- Liquid Glass backdrop (`com.kyant.backdrop`) is used for chrome-level blur
  only, with plain `SurfaceDark` fallbacks — the UI must remain fully usable if
  the backdrop fails to render.

## 4 · Permissions (least privilege)

- Declare only what the feature consumes; use `maxSdkVersion` where a legacy
  permission is only needed on old Androids.
- Request at runtime, **after a short in-app rationale** where the permission
  is sensitive (SMS, phone, contacts, call log).
- Never log, transmit or back up user content. `android:allowBackup="false"`
  for apps whose data must never leave the device (Gallery, Converter).
- System-privileged behavior goes through platform contracts:
  RoleManager for default-dialer, `MediaSessionService` intent-filter for media.

## 5 · Testing (real tests only)

- Every app has JVM unit tests for its pure logic — real assertions against
  real behavior. **No skipped tests, no `TODO()` placeholders, no tests that
  assert nothing.**
- CI (`build.yml`, identical across all 12 repos) runs on every push:
  1. `assembleDebug` + `assembleRelease` + `bundleRelease`
  2. `testDebugUnitTest` (blocking)
  3. **osv-scanner dependency report** (non-blocking, uploaded as an artifact —
     it is a *report*, never presented as a security guarantee)
  4. **SHA-256 checksums** (`SHA256SUMS.txt`) generated for every artifact
  5. GitHub Release publish with debug APK + release APK + AAB + checksums

## 6 · Versioning & releases (§11 of the master prompt)

- SemVer `major.minor.patch` in `versionName`, monotonic `versionCode`.
- A release tag (`vX.Y.Z`) is **never overwritten**: a new version always gets a
  new tag and a new release. Workflow-only changes rebuild the *same* source
  onto the existing release for that version and are noted in the audit.
- CHANGELOG.md gains a dated section for every version.
- Signing keys exist only as GitHub Actions ephemeral keystores / Secrets —
  never committed to a repository.

## 7 · Repository hygiene (§12 of the master prompt)

- **No force-push, ever.** History is append-only; conflicts are resolved with
  `git pull --rebase`.
- README.md on the repo page is always in sync with the shipped behavior —
  every user-visible change updates the README in the same commit.
- One repository per app; unrelated repositories are never modified.

## 8 · Honesty rules

- Feature claims in READMEs must match shipped code (verified in Phase 5).
- No "military-grade", "unhackable", or anonymity claims anywhere.
- Degraded paths (no flash unit, denied permission, missing provider) are
  handled explicitly — never faked with decorative controls.

## 9 · Liquid Glass design system (Backdrop + shared components)

Every app renders its UI through the shared **Liquid Glass** system built on
[Kyant0/AndroidLiquidGlass `backdrop` 1.0.0](https://github.com/Kyant0/AndroidLiquidGlass)
(`io.github.kyant0:backdrop:1.0.0` — **version locked suite-wide**; no 2.x APIs).

### Files (identical structure in all 12 apps)

| Path | Contents |
|---|---|
| `app/src/main/java/<pkg>/ui/theme/PicxyColors.kt` | Monochrome palette (§2) — **the only color source** |
| `…/ui/theme/PicxyTypography.kt` | Inter only, fixed type scale |
| `…/ui/theme/PicxyShapes.kt` | Shared shape tokens (XS pill → XL 28dp) |
| `…/ui/theme/PicxyDimensions.kt` | Spacing/radius/hairline elevation tokens |
| `…/ui/theme/PicxyMotion.kt` | Spring specs + reduced-motion flag (`LocalReducedMotion`) |
| `…/ui/glass/PicxyGlass.kt` | The component set below (single source, template-generated) |

### Component set (`ui/glass/PicxyGlass.kt`)

`GlassSurface`, `SolidSurface`, `GlassButton` (+ `Primary`/`Secondary`/`Ghost`/
`Destructive` variants), `GlassIconButton`, `GlassToggle` (haptic,
`hapticsEnabled` flag), `GlassChip` (selected), `GlassProgress` (determinate),
`GlassToolbar`, `GlassTabBar` + `GlassTab`, `GlassDialog`, `glassSheet` (bottom
sheet), `GlassScrim`, plus backdrop plumbing
(`LocalPicxyBackdrop` / `ProvideGlassBackdrop`).

### Backdrop rules (real rendering — no fakes)

- **One backdrop host per activity**: `rememberLayerBackdrop { drawRect(bg);
  drawContent() }` hoisted to a composition-local, applied with
  `.layerBackdrop(v)` on the root container, provided via `ProvideGlassBackdrop`.
- Every glass component calls the real
  `Modifier.drawBackdrop(backdrop, shape = { clip }, effects = { vibrancy();
  blur(r); lens(...) }, onDrawSurface = …)` — **no static translucency, no
  generic `graphicsLayer` blur, no decorative rectangles**.
- **Mandatory fallback**: when `LocalPicxyBackdrop.current == null`, glass
  components render an opaque elevated surface + hairline border — the control
  stays fully functional (never invisible, never fake).
- Camera and Gallery never blur over their preview/photo content — those apps
  keep solid chrome by design (identity table, §9.4).

### 9.4 Per-app identities (locked)

| App | Identity | Notes |
|---|---|---|
| Clock | Luxury-minimal | Hairline elegance, generous space |
| Note | Editorial | Type-led hierarchy |
| Recorder | Studio | Dense meter/transport controls |
| Music | Premium audio | Rich glass, backdrop-wired controls |
| Camera | Pro | **No blur over preview**; shutter fast; solid controls |
| Gallery | Immersive | **No blur over photos**; chrome glass only |
| Converter | Technical | Precise, compact readouts |
| Browser | Safari-like | GeckoView untouched; address bar glass |
| Dialer | Tactile keypad | Keypad keys stay solid (legibility), chrome glass |
| Messenger | Readable bubbles | Bubbles solid, chrome/sheets glass |
| Files | Finder-like | **Dense lists solid**; toolbar/overlays glass |
| Keyboard | Performance-first | **Opaque keycaps, no per-key backdrop** |

### Motion

- Springs: `PicxyMotion.{pressSpring, toggleSpring/toggleThumbSpring,
  spring, sheetSpring, dialogSpring}` — all `spring<Float/Dp>` with
  bouncy/medium damping; **no tween hard-cuts on controls**.
- Reduced motion: honor `LocalReducedMotion` (system `Animator duration scale`
  = 0) — swap springs for instant state changes.
- Sheets/dialogs: scale-in + scrim fade via `glassSheet` / `GlassDialog`.

### Accessibility & performance

- All interactive glass ≥ 48dp touch target; visible `Role` + optional
  `contentDescription` (e.g. `GlassToggle` role=Switch).
- TalkBack: semantics provided by underlying Material roles; dialogs use real
  `Dialog` windows.
- Insets: hosts use existing edge-to-edge + `WindowInsets` padding (unchanged).
- **Never** place backdrop blur over `LazyColumn`/`LazyRow` content, waveform
  surfaces, or the camera/photo preview — use `SolidSurface` or plain
  backgrounds there (Files rows, Keyboard keycaps, Dialer keypad, bubbles).

### Quality gates

CI (the only build environment) compiles the glass system, runs unit tests and
Android lint for every app on every push; a regression in any glass file fails
the app's workflow.
