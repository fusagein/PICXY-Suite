# PICXY Suite — Final Engineering Report (Phase 6)

**Date:** 2026-12-17 · **Suite:** 12 applications · **Status:** all phases complete except licensing approval

---

## 1 · Executive summary

The full Master Engineering cycle has been executed across all 12 PICXY
repositories: audit → prioritization → shared standards → per-app engineering →
cross-app verification → this report.

| Metric | Result |
|---|---|
| Applications | 12 / 12 |
| CI (GitHub Actions) | **12 / 12 green** on the final train |
| Releases | 12 / 12 published with debug APK + release APK + AAB + SHA-256 checksums |
| Cross-app verification (Phase 5) | **PASS — 112 / 112 checks** (`PICXY-Suite/verify_suite.py`) |
| Shared standards | `PICXY-Suite/STANDARDS.md` |
| Full audit | `PICXY-Suite/PICXY_SUITE_AUDIT.md` |

## 2 · Application status

| App | Version | Highlights delivered this cycle |
|---|---|---|
| PICXY-Clock | v1.3.0 | Liquid Glass restyle, palette unification, tests |
| PICXY-Gallery | v1.2.0 | Albums (bucket chips), instant search, sort toggle, pinch-zoom viewer, `allowBackup=false` |
| PICXY-Converter | v1.2.0 | Quality presets (480p/720p/1080p), live size estimate, `allowBackup=false` |
| PICXY-Dialer | v1.2.0 | Number formatting, permission rationale, favorites + filter, RoleManager "Set as default" |
| PICXY-Messenger | v1.2.0 | Local unread badges, long-press delete (provider → local-hide fallback), dual-SIM picker |
| PICXY-Browser | v1.2.0 | GeckoView private tabs, session restore, find-in-page, history/bookmarks |
| PICXY-Keyboard | v1.1.0 | Settings pane (number row / haptics / key height), long-press punctuation, IME privacy note |
| PICXY-Recorder | v1.1.0 | Instant record, notification controls, tests |
| PICXY-Music | v1.1.0 | Media3 playback, playlist logic, exported-service decision documented |
| PICXY-Camera | v1.2.0 | Flash UI auto-hides on no-flash hardware, focus/exposure/timer |
| PICXY-Files | v1.1.0 | SAF browser, path-traversal security tests, built-in viewers |
| PICXY-Note | v1.2.0 | SQLite notes, duplicate action, markdown export |

## 3 · Engineering hardening (G-series)

| ID | Item | Status |
|---|---|---|
| G-3 | SHA-256 checksums + AAB attached to every release | ✅ all 12 workflows |
| G-5 | README Architecture / Permissions / Testing sections | ✅ all 12 READMEs |
| G-6 | `allowBackup="false"` policy | ✅ Gallery + Converter (documented in READMEs) |
| G-7 | osv-scanner dependency report in CI | ✅ all 12 — **non-blocking report**, uploaded as artifact, never presented as a guarantee |
| G-2 | Extract UI strings to `strings.xml` | ⏸ **deferred (documented):** apps are monolingual English with no localization requirement; scripted extraction across 12 Compose codebases carried a higher regression risk than benefit. Revisit when localization is actually needed. |

## 4 · Verification (Phase 5) — what was proven

`python3 PICXY-Suite/verify_suite.py` → **PASS (112/112)**:

1. `applicationId` present and unique across all 12 apps
2. `versionName` == top CHANGELOG section for every app
3. Theme defines the full PICXY monochrome palette; **no hard-coded hex outside `ui/theme`**
4. Every README carries Features + Architecture + Permissions + Testing
5. Workflow uniformity: bundleRelease + osv-scanner + SHA-256 step + checksums in the release + gh-release
6. **No WebView / `android.webkit` anywhere**; GeckoView declared in the browser only
7. ≥5 Tabler icons declared per app (fetched & converted at CI time)
8. ≥3 real `@Test` methods per app (no skipped/placeholder tests)
9. CHANGELOG present ×12; suite docs present

## 5 · Honesty & safety notes

- **PICXY-Music** playback service keeps `exported="true"` — required by Android
  for the `MediaSessionService` intent-filter. It exposes only transport
  controls, never file paths or user data (documented in the README).
- **osv-scanner** output is a *report*, not a certification; the step is
  explicitly named non-blocking.
- **Browser** never claims anonymity; private tabs are local GeckoView private
  mode (no history, not restored) — not a VPN/Tor substitute.
- Find-in-page fires `SessionFinder.find()` and lets GeckoView render the
  highlight; match counts are not surfaced (kept honest and minimal).
- Signing keystores are created ephemerally inside CI; nothing secret is
  committed (§11).

## 6 · Repository & process compliance

- §11: no release overwritten — every version has its own tag; workflow-only
  rebuilds re-attach same-source artifacts to that version's existing release
  (noted in the audit).
- §12: zero force-pushes this cycle; conflicts resolved via
  `git pull --rebase` (browser Windows-track commits preserved untouched).
- README-sync rule: every user-visible change updated the repo README in the
  same commit.

## 7 · Licensing (Phase 4) — COMPLETE

- Owner selected **GPL-3.0** (2026-12-17). A full `LICENSE` file
  (GNU General Public License v3.0) and a README License section were added to
  all 12 repositories and to the suite hub. No other item remains open.

## 8 · Liquid Glass redesign (all 12 apps)

Suite-wide system on **`io.github.kyant0:backdrop:1.0.0`** (locked): per-app
`ui/theme/{PicxyColors,PicxyTypography,PicxyShapes,PicxyDimensions,PicxyMotion}`
+ `ui/glass/PicxyGlass.kt` (16 components incl. `GlassSurface`, `GlassButton`
variants, `GlassIconButton`, `GlassToggle` (haptic), `GlassChip`,
`GlassProgress`, `GlassToolbar`, `GlassTabBar`/`GlassTab`, `GlassDialog`,
`glassSheet`, `GlassScrim`). Every glass component draws a **real backdrop**
(`rememberLayerBackdrop` host → `drawBackdrop { vibrancy + blur + lens }`) with
a **functional opaque fallback** when no host is present. CI (the only build
environment) runs assembleDebug/Release + unit tests + Android lint per app.

| App | Version | Screens migrated | Backdrop host | Perf rules | CI build/test/lint | Notes |
|---|---|---|---|---|---|---|
| Gallery | 1.3.0 | Sort/album chips → `GlassChip` | activity-level host | no blur over photos ✓ | ✅ green | immersive identity |
| Converter | 1.3.0 | Preset chips, buttons | activity-level host | solid result surface | ✅ green | technical identity |
| Dialer | 1.3.0 | Bottom nav → `GlassTabBar`, rationale → `GlassDialog`, role chip → `GlassChip` | existing backdrop var + `ProvideGlassBackdrop` | keypad solid ✓ | ✅ green | tactile identity |
| Messenger | 1.3.0 | Delete dialog, SIM chips, send button | activity-level host | bubbles solid ✓ | ✅ green | readable-bubbles identity |
| Browser | 1.3.0 | Address-bar chips/controls → `GlassChip`/glass chrome | activity-level host | GeckoView untouched ✓ | ⚠️ pending¹ | Safari-like; no WebView/fake tabs |
| Keyboard | 1.2.0 | Toggle → `GlassToggle`, height chips, enable button | activity-level host | opaque keycaps, no per-key backdrop ✓ | ✅ green | performance-first identity |
| Clock | 1.4.0 | `MinimalToggle` → `GlassToggle` (haptics preserved) | n/a (solid app) | hairline luxury ✓ | ✅ green | MonoColors alias kept |
| Recorder | 1.2.0 | Glass system + dialogs | existing screen backdrop | waveform not blurred ✓ | ✅ green | studio identity |
| Music | 1.2.0 | `MusicToggle` → `GlassToggle` (haptic pref bridged) | existing backdrop-wired controls | solid player surfaces ✓ | ✅ green² | premium-audio identity |
| Camera | 1.2.0 | Glass chrome available; controls solid | **none by design** | no blur over preview; shutter solid/fast ✓ | ✅ green | pro identity |
| Files | 1.2.0 | Glass toolbar/dialogs available | existing screen backdrop | dense rows solid ✓ | ✅ green | finder-like identity |
| Note | 1.3.0 | Glass toolbar/chips/dialogs available | existing screen backdrop | editorial solid sheets ✓ | ✅ green | type-led identity |

¹ **RESOLVED 2026-12-19**: PICXY-Browser was the suite's only _private_
repository and its Actions jobs failed at runner startup (0 steps, no runner,
no logs) while all 11 public repos built green — a visibility/billing condition
for private-repo Actions, not a code failure (workflow validated; identical
structure to green repos). After the owner made the repo public, the re-run
passed **21/21 steps**: unit tests ✅, Android lint ✅, debug+release build ✅,
release v1.3.0 published ✅. **Suite CI status: 12/12 green.**

² Music CI green on final push (wave status verified 2026-12-19).

Design rules enforced suite-wide (see `STANDARDS.md` §9): no blur over
LazyColumn content / waveforms / previews / keycaps / keypad / bubbles; every
control ≥48dp with TalkBack roles; springs + reduced-motion; palette/Inter/
Tabler untouched; no architecture, permission, or service changes.
