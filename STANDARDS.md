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
