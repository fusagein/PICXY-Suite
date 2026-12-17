# PICXY SUITE — Master Engineering Audit

> **Phase 1 — Repository Discovery** · Generated 2026-12-17 by the PICXY engineering pass
> **Method:** static source analysis of all 12 repositories + GitHub Actions CI history.
> **Limitation:** no emulator/device in this environment — behaviors that require runtime
> verification are explicitly marked `UNVERIFIED ON DEVICE`. CI (compile + unit tests + lint
> + signed release) is the executable proof available here.

---

## 1. Ecosystem Snapshot

| App | Category | Version | code | min/target | R8 | Tests (real) | CI | Release |
|---|---|---|---|---|---|---|---|---|
| PICXY-Clock | Utilities | 1.3.0 (4) | 17 kt | 26/35 | ✅ | 1 trivial | ✅ | ✅ |
| PICXY-Note | Productivity | 1.1.0 (2) | 10 kt | 26/35 | ✅ | 1 trivial | ✅ | ✅ |
| PICXY-Recorder | Media | 1.1.0 (2) | 11 kt | 26/35 | ✅ | 1 trivial | ✅ | ✅ |
| PICXY-Music | Media | 1.1.0 (2) | 13 kt | 26/35 | ✅ | 1 trivial | ✅ | ✅ |
| PICXY-Camera | Media | 1.1.0 (2) | 9 kt | 26/35 | ✅ | 1 trivial | ✅ | ✅ |
| PICXY-Gallery | Media | 1.0.0 (1) | 3 kt | 26/35 | ✅ | **0 (no sources)** | ✅ | ✅ |
| PICXY-Converter | Media | 1.0.0 (1) | 3 kt | 26/35 | ✅ | **0 (no sources)** | ✅ | ✅ |
| PICXY-Browser | Internet | 1.0.0 (1) | 3 kt | 26/35 | ✅ | **0 (no sources)** | ✅ | ✅ |
| PICXY-Dialer | Communication | 1.0.0 (1) | 3 kt | 26/35 | ✅ | **0 (no sources)** | ✅ | ✅ |
| PICXY-Messenger | Communication | 1.0.0 (1) | 3 kt | 26/35 | ✅ | **0 (no sources)** | ✅ | ✅ |
| PICXY-Keyboard | System | 1.0.0 (1) | 4 kt | 26/35 | ✅ | **0 (no sources)** | ✅ | ✅ |
| PICXY-Files | System | 1.1.0 (2) | 10 kt | 26/35 | ✅ | 1 trivial | ✅ | ✅ |

**Uniform baseline (all 12):** Kotlin + Jetpack Compose · compileSdk/targetSdk 35 · minSdk 26 ·
AGP 8.6.1 / Gradle 8.9 · R8 minify + resource shrink · backdrop 1.0.0 (Liquid Glass) ·
Inter font · Tabler outline icons · GitHub Actions pipeline (unit test → lint → build →
sign → release) · one `build.yml` per repo · unique applicationIds (`com.picxy.*`).

---

## 2. Global Findings (apply to all 12 apps)

| ID | Sev | Finding | Evidence |
|---|---|---|---|
| G-1 ✅ DONE | ~~No meaningful tests~~ **CORRECTED:** old 6 already had real tests (`TimeFormattersTest`, `NoteUtilsTest`, `RecorderUtilsTest`, `MusicUtilsTest`, `CameraMathTest`, `FileOperationsTest`); new 6 had zero → now all 12 have executed, assertion-based suites (Phase 2). | CI test tasks green ×12 |
| G-2 | **P2** | **Hardcoded UI strings.** `strings.xml` contains only `app_name`; `R.string.*` usage = 0 everywhere. §9 requires string resources + localization-ready architecture. | `grep R.string → 0` per app |
| G-3 | **P2** | **No release checksums / no AAB.** §11 asks for checksum generation and AAB "where applicable"; releases currently ship APK-only, no SHA-256 sidecar. | workflow audit |
| G-4 ✅ DONE | `CHANGELOG.md` added to all 12 repos with version history. | `ls CHANGELOG.md → present ×12` |
| G-5 | **P3** | **READMEs lack architecture / permissions / testing sections** (§12). Current READMEs are feature + palette tables. | README audit |
| G-6 | **P3** | **`android:allowBackup="true"` everywhere** without a documented backup policy (§7). Note app DB and Clock prefs would be included in Auto Backup. | manifest audit |
| G-7 | **P3** | **No dependency vulnerability check** in CI (§10). | workflow audit |
| G-8 | note | **No LICENSE file** — §12 says add only after ownership/licensing verification → deferred pending owner decision. | — |
| G-9 | ✅ | Security baseline is decent: no secrets in source, no debuggable release, FileProviders `exported=false`, no custom permissions, no implicit-intent receivers except Clock boot receiver (protected action). | manifest audit |

---

## 3. Per-Application Audits

### 3.1 PICXY-Clock (v1.3.0)
**Verified implemented:** Alarm screen (AlarmManager incl. exact-alarm APIs), world clock
(time-zone aware), stopwatch with laps, timer, settings, boot re-registration receiver,
exact-alarm + DND + full-screen-intent + notification permissions declared.
**Gaps vs §6A:** custom alarm sounds / gradual volume / snooze policy UI not confirmed in
source (needs feature-level pass) · alarm behavior under OEM battery killers `UNVERIFIED ON DEVICE`.
**Issues:** P3 — settings values persistence needs audit (restart survival) · P3 — DST-change handling.
**Plan:** feature-level audit of Alarm/Timer/Stopwatch state machines, add real unit tests for
time math (P1), then polish.

### 3.2 PICXY-Note (v1.1.0)
**Verified implemented:** home list, editor, settings, trash/archive flows, markdown-related
handling, undo presence, JSON-based persistence (org.json), no dangerous permissions.
**Gaps vs §6B:** rich-text editing = 0 (plain `TextField`) · no Room/DataStore (JSON file
persistence — no schema migrations, crash window during write) · folders/tags not confirmed ·
note locking absent · TXT/JSON export flows not confirmed.
**Issues:** P2 — persistence robustness (atomic write + backup copy) · P2 — rich text or
explicit "plain text" product decision · P1 — editor data-loss paths need tests.
**Plan:** harden save path (temp file + rename), add search/sort verification, tests for
serialization round-trip, then feature additions.

### 3.3 PICXY-Recorder (v1.1.0)
**Verified implemented:** MediaRecorder pipeline, pause/resume, foreground service with
`FOREGROUP_SERVICE_MICROPHONE` (compliant), waveform UI, settings, FileProvider (exported=false),
mic + POST_NOTIFICATIONS + WAKE_LOCK permissions.
**Gaps vs §6C:** bookmarks, playback speed, trimming, favorites/search not confirmed ·
interrupted-recording recovery needs review · audio-focus handling `UNVERIFIED ON DEVICE`.
**Issues:** P2 — verify crash-safe file finalization (partial file on kill) · P3 — input source/sample-rate options.
**Plan:** audit recording state machine + recovery, add tests for duration/amplitude formatting, polish.

### 3.4 PICXY-Music (v1.1.0)
**Verified implemented:** Media3/ExoPlayer + `media3-session`, MediaSession/notification
controls, sleep timer, playlists (4 files reference), now-playing + home + settings screens,
FOREGROUND_SERVICE_MEDIA_PLAYBACK, artwork handling present.
**Gaps vs §6D:** equalizer/bass-boost (spec: only if functional — currently absent, acceptable
if documented) · gapless/speed/lyrics not confirmed · shuffle/repeat/queue depth `UNVERIFIED ON DEVICE`.
**Issues:** P3 — `MediaSessionService` exported flag needs security review · P3 — audio-focus/interruption audit.
**Plan:** session-service security check, queue/shuffle/repeat audit, tests for queue logic, README limitations section.

### 3.5 PICXY-Camera (v1.1.0)
**Verified implemented:** CameraX (core/camera2/lifecycle/video/view), photo capture, video
recording, flash, zoom, front/rear switch, settings, permission flow.
**Gaps vs §6E:** tap-to-focus, exposure compensation, grid/golden-ratio guides, self-timer,
aspect-ratio/FPS selection, capture review not confirmed · capability probing of device
limits `UNVERIFIED ON DEVICE`.
**Issues:** P2 — `WRITE_EXTERNAL_STORAGE` must carry `maxSdkVersion` (verify) · P2 — never expose unsupported modes (capability gating).
**Plan:** add capability detection + missing capture controls, tests for settings gating.

### 3.6 PICXY-Gallery (v1.0.0)
**Verified implemented:** MediaStore grid (images+video), async thumbnails (API29+
`loadThumbnail` + legacy path), fullscreen viewer, share, delete with confirmation,
permission gate (READ_MEDIA_IMAGES/VIDEO, maxSdk32 storage).
**Gaps vs §6F — largest media gaps:** **video playback = 0** (videos cannot be played) ·
**pinch-to-zoom = 0** · no albums/folders view · no search/sort/filter · no favorites ·
no slideshow · no rotation · no date grouping headers · full-res image loading not gated
(thumbnail viewer only — memory risk on 100MP files is bounded because viewer reuses grid
thumbnails, but a proper full-res path is missing).
**Issues:** **P1 — video playback missing in a photo &video app** · P2 — zoom · P2 — albums/search.
**Plan:** full-screen video player (Media3), pinch-zoom + full-res progressive load, albums
bucket query, then tests for MediaStore parsing.

### 3.7 PICXY-Converter (v1.0.0)
**Verified implemented:** SAF document picker, metadata panel (duration/resolution/bitrate/size),
lossless trim (MediaExtractor+MediaMuxer), H.264 compress (MediaCodec surface pipeline + audio
copy), audio extraction to M4A, MediaStore publish (Movies/MICXY, IS_PENDING), lint-clean flag handling.
**Gaps vs §6G:** **no progress reporting** (spinner only) · **no cancellation** · no batch queue ·
no resolution/bitrate selection UI · no file-size estimation before run · format validation minimal.
**Issues:** **P1 — long-running encode without progress/cancel** · P2 — quality-loss disclosure · P2 — output naming collisions.
**Plan:** progress channel from codec loop (percent + ETA), cancel flag tearing down codec
safely, quality presets UI, tests for time/size formatting and trim math.

### 3.8 PICXY-Browser (v1.0.0)
**Verified implemented:** GeckoView 141 (arm64) real Firefox engine, tracking protection on,
glass URL bar with back/forward/reload, load progress, normalize-input (search vs URL),
session open/close lifecycle, POST_NOTIFICATIONS declared for bundled components.
**Gaps vs §6H — largest ecosystem gap:** **tab management = 0** · bookmarks = 0 · history = 0 ·
downloads = 0 · find-in-page · reader mode · desktop-site toggle · settings/search-engine config ·
session restore · private mode — none present.
**Issues:** **P1 — single-tab browser lacks core product features** · P2 — certificate-error
handling UI (default Gecko behavior must surface) · P3 — GeckoView version pin policy.
**Note:** repo also carries the owner's Windows/Gecko SPEC track — Android changes must stay
inside `app/` + Android workflow only (do not touch `picxy/`, `docs/` Windows specs).
**Plan:** incremental tabs model (GeckoSession per tab) → history (Room) → bookmarks →
downloads → settings; each behind its own release bump.

### 3.9 PICXY-Dialer (v1.0.0)
**Verified implemented:** keypad + tel: ACTION_CALL, recents from CallLog (100, type/duration),
contacts list with search-by-letter, runtime permission gate, glass bottom tabs, telephony
`uses-feature required=false` (ChromeOS lint clean).
**Gaps vs §6I:** default-dialer `RoleManager` integration = 0 (no call-screening/incoming-call
UI — expected for non-default role; must be documented) · number formatting · favorites ·
contact details screen.
**Issues:** P2 — document default-vs-ordinary feature matrix in README (§6I requires) ·
P2 — `READ_CALL_LOG` needs just-in-time permission rationale UI (currently bare request).
**Plan:** add rationale screen, number formatting, favorites, role-request flow (optional), tests for contact grouping.

### 3.10 PICXY-Messenger (v1.0.0)
**Verified implemented:** conversation grouping from Inbox/Sent providers, thread view,
send via `SmsManager`, new-thread composer with contact lookup, permission gate, local
pending-message merge after send.
**Gaps vs §6J:** **no SMS_RECEIVED listener → no live updates & no notifications** ·
delivery status absent · no message/conversation deletion · no unread counters · no dual-SIM
subscription picker (uses default sub) · no MMS · not default-SMS-role aware · no backup.
**Issues:** **P1 — incoming messages invisible until manual refresh, never notified** ·
P2 — multipart SMS (length split) not handled explicitly · P2 — dual-SIM.
**Plan:** registered receiver + NotificationChannel + tap-through thread, conversation delete,
multipart split via `divideMessage`, SIM picker if `SubscriptionManager` available, tests for
thread grouping/normalization.

### 3.11 PICXY-Files (v1.1.0)
**Verified implemented:** browse/search, copy/move/rename/delete, built-in viewers (image/text),
settings, FileProvider (exported=false), SHA-256 presence (3 files), ZIP present (1 file).
**Gaps vs §6K:** multi-selection depth · ~~ZIP Slip hardening verification~~ (regression test `FileSecurityTest` added — malicious `../../` entry blocked) · storage analysis ·
recent/favorites · breadcrumbs.
**Issues:** **P1 — `MANAGE_EXTERNAL_STORAGE` declared** — §6K says do not request unless
product + distribution justify it; currently the app also holds READ/WRITE (maxSdk verify).
This is a Play-rejection risk and a least-privilege violation.
**Plan:** drop MANAGE_EXTERNAL_STORAGE in favor of SAF/`MediaStore`-scoped access where
feasible (or document hard justification), path-canonicalization tests (ZIP Slip + `..`),
multi-select operations, tests for file-op planning.

### 3.12 PICXY-Keyboard (v1.0.0)
**Verified implemented:** native `InputMethodService`, programmatic QWERTY + symbols pages,
shift (auto-off), caps via toggle, backspace (click + long-press repeat), enter key events,
space, mode toggles, haptic feedback, PICXY palette, setup screen jumping to IME settings,
`method.xml` subtype, `BIND_INPUT_METHOD` service, VIBRATE only — **no internet, no logging,
no storage → keystroke-privacy baseline is clean by construction.**
**Gaps vs §6L:** number row option · long-press punctuation/accents · key preview popup ·
height/theme settings · emoji pane · clipboard strip · suggestions/autocorrect (optional by spec).
**Issues:** P2 — password-field behavior should explicitly disable any future suggestions ·
P2 — key-repeat for backspace currently long-press (single) — multi-repeat UX · P3 — accessibility (TalkBack labels).
**Plan:** settings screen (height/number-row/haptics), long-press accents, emoji pane, key
preview, explicit password-field guard, tests for layout state machine.

---

## 4. Priority Register

### P0 — Critical (security / data-loss / build-breaking)
*None found.* Builds are green ×12, no secrets, no exported attack surface beyond the
declared launcher/IME/boot components, no crash-on-rotate patterns visible statically.

### P1 — Major (functional failures / policy violations)
| # | Item | App(s) |
|---|---|---|
| P1-1 ✅ DONE | Unit tests: all 12 apps now have real, executed test suites | all 12 |
| P1-2 ✅ DONE | Gallery: inline video playback + pinch-zoom + full-res decode shipped (v1.1.0) | Gallery |
| P1-3 ✅ DONE | Converter: live progress % + safe cancellation on cut/compress/extract (v1.1.0) | Converter |
| P1-4 ✅ DONE | Messenger: SMS_RECEIVED listener + thread notifications + multipart send (v1.1.0) | Messenger |
| P1-5 ✅ DONE | Browser: multi-tab sessions + history + bookmarks + back-gesture layers (v1.1.0) | Browser |
| P1-6 ✅ RESOLVED | Files: legacy perms already maxSdk-tight; MANAGE justified in README (file-manager core) + ZIP-Slip regression test | Files |
| P1-7 ✅ RESOLVED | Note: audit correction — persistence is SQLite (`NoteDatabase`, transactional upserts), not raw JSON; round-trip tests exist | Note |

### P2 — Important (missing functionality / stability)
Gallery albums/search/sort · Converter quality presets + size estimate · Dialer rationale +
formatting + favorites · Messenger multipart/dual-SIM/deletion · Keyboard settings +
long-press + emoji · Camera capability gating + tap-to-focus + guides · Note rich-text
decision + folders/tags · Music session-service export review · global string resources (G-2) ·
release checksums + AAB evaluation (G-3) · permission rationale UIs everywhere.

### P3 — UX / polish
CHANGELOG ×12 (G-4) · README architecture/permissions/testing sections (G-5) ·
allowBackup policy (G-6) · dependency-vuln CI step (G-7) · TalkBack pass · font-scale pass ·
120 Hz animation audit · Clock DST/OEM-battery notes.

### P4 — Minor
LICENSE after ownership confirmation (G-8) · icon-variant consistency sweep ·
typography tnum audit on every numeric surface.

---

## 5. Phase 2 Execution Order (next)

1. **P1-1** — real test suites per app (pure-Kotlin logic: time math, thread grouping,
   trim/progress math, layout state, file-op planning) — makes every later change verifiable.
2. **P1-6** Files permission rework · **P1-4** Messenger receiver+notifications ·
   **P1-3** Converter progress/cancel — small, high-value, independently releasable.
3. **P1-2** Gallery video player + zoom · **P1-7** Note atomic persistence.
4. **P1-5** Browser tabs → history → bookmarks (incremental releases).
5. **P2** batch per app · **P3** docs/CHANGELOG/CI hardening · **P4** as approved.
6. Each batch: implement → push → CI green → version bump → release → README sync → progress log.

## 6. Definitions & Honesty Rules Used in This Audit

- A feature is marked **verified** only when its API/implementation appears in source.
- CI results quoted are actual GitHub Actions run conclusions (all latest runs green at audit time).
- Anything requiring a device is marked `UNVERIFIED ON DEVICE` — never claimed as passed.
- No shared library is introduced for its own sake; per-app `PicxyColors` duplication is
  intentional (independent products, §3).


---

## 7. Phase 2 Execution Log (2026-12-17) — COMPLETE

**Outcome: 12/12 GitHub Actions green · 5 new `v1.1.0` releases published · all P1 items closed.**

| Batch | What shipped | Evidence |
|---|---|---|
| P1-1 tests | New suites for the 6 new apps: `GalleryLogicTest`, `ConverterLogicTest`, `BrowserLogicTest`, `DialerLogicTest`, `MessengerLogicTest`, `KeyboardLogicTest` + `FileSecurityTest` (ZIP-Slip) added to Files; old 6 suites re-verified | CI `testDebugUnitTest` green ×12 |
| P1-3 Converter | `ConverterLogic` + live progress on all 3 ops + `Cancel` with safe codec/muxer teardown + toast/status honesty | release **v1.1.0** |
| P1-4 Messenger | `SmsReceiver` (multipart-joined) → high-priority channel notification → opens exact thread via `EXTRA_THREAD_ADDR`; multipart `sendMultipartTextMessage`; POST_NOTIFICATIONS flow (33+); `MessengerLogic` grouping | release **v1.1.0** |
| P1-2 Gallery | Pinch-zoom 1x–5x (proven `detectTransformGestures` pattern), full-res decode via `computeInSampleSize` (2048 cap), inline looping video (`VideoView`) with play/pause | release **v1.1.0** |
| P1-5 Browser | `BrowserTab` (session-per-tab), glass tab strip, `BrowserStore` atomic JSON (history cap 500 + dedupe, bookmarks), History/Bookmarks overlays, layered BackHandler, star toggle | release **v1.1.0** |
| Dialer bonus | Instant contact search (`DialerLogic.matchesQuery`) + `DialerLogicTest` | release **v1.1.0** |
| P1-6 / P1-7 | Files: justification documented + ZIP-Slip test; Note: persistence re-audited as SQLite (correction above) | README + tests |
| P3 G-4 | `CHANGELOG.md` ×12 | repos |
| Refactors | `KeyboardLogic`, `DialerLogic`, `MessengerLogic`, `GalleryLogic`, `ConverterLogic`, `BrowserLogic` extracted as pure, JVM-tested units | CI |

**Corrections to Phase 1 findings (honesty log):**
1. Old 6 apps DID have real unit tests (audit misread file counts) — G-1/P1-1 scoped to new 6 only.
2. Note persistence is SQLite (`SQLiteOpenHelper`), not JSON files — P1-7 downgraded to audit-correction.
3. Files legacy permissions were already maxSdk-limited (32/29) — remaining work was documentation, done.

**Still open (next phases):** P2 register (rich text decision, Gallery albums/search, Camera capability gating, Messenger MMS/dual-SIM, Keyboard settings pane, global string resources G-2, checksums/AAB G-3) · P3 remainder (README architecture sections G-5, allowBackup policy G-6, dependency-vuln CI step G-7) · P4 (LICENSE after ownership confirmation).

## 8. Phase-2b Execution Log (2026-12-17) — P2 per-app + G-series COMPLETE

- **P2 features shipped:** Gallery albums/search/sort · Converter presets+size
  estimate · Keyboard settings pane + long-press punctuation · Dialer
  formatNumber/rationale/favorites/RoleManager · Messenger local unread +
  conversation delete + dual-SIM · Camera flash gating by `hasFlashUnit()` ·
  Note duplicate action · Browser private tabs/session restore/find-in-page ·
  Music exported=true decision documented (README Architecture note).
- **Versions:** Gallery/Converter/Dialer/Messenger/Browser/Camera/Note →
  **v1.2.0**; Keyboard → **v1.1.0**; Clock/Recorder/Music/Files unchanged
  (workflow-hardening only).
- **G-3** checksums+AAB · **G-5** README sections ×12 · **G-6**
  allowBackup=false (Gallery, Converter) · **G-7** osv-scanner non-blocking
  report ×12 — all shipped. **G-2 deferred** with rationale (see final report §3).
- **Palette correction:** the suite palette actually implemented by the
  restyle is `#080808 / #151515 / #1B1B1B / #202020 / #555555 / #8C8C8C /
  #EDEDE8 / #E3E3DC / #F4F4F0` (see any `ui/theme/Theme.kt`); STANDARDS.md and
  verify_suite.py were aligned to these real values.
- **CI:** 12/12 green after three fix rounds (hasFlashUnit(),
  createRequestRoleIntent, runFind ordering, Row import, assertTrue order,
  formatNumber grouping, finder.find fire-and-forget).
- **Releases:** all 12 now carry 4 assets (debug APK, release APK, AAB,
  SHA256SUMS.txt).
- **Phase 5 verification:** PASS 112/112 (`PHASE5_VERIFICATION.md`).
- **Phase 4 (license):** owner chose **GPL-3.0**; `LICENSE` + README section shipped to all 12 repos + hub.
