#!/usr/bin/env python3
"""PICXY Suite — Phase 5 cross-app verification.

Run from the directory that contains all 12 app repos + PICXY-Suite.
Checks: applicationId uniqueness, version↔CHANGELOG sync, 7-token palette,
README section coverage, workflow uniformity, no-WebView rule, icon assets,
real test presence, release hygiene. Prints a report and exits non-zero on
any FAIL.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APPS = [
    "gallery", "converter", "dialer", "messenger", "browser", "keyboard",
    "PICXY-Clock", "PICXY-Recorder", "PICXY-Music", "PICXY-Camera",
    "PICXY-Files", "PICXY-Note",
]
PALETTE = {
    "#080808": "PureBlack", "#151515": "SurfaceDark", "#1B1B1B": "SurfaceElevated",
    "#202020": "SurfacePressed/Hairline", "#555555": "TextMuted",
    "#8C8C8C": "TextSecondary", "#EDEDE8": "OffWhite", "#E3E3DC": "SoftWhite",
    "#F4F4F0": "PureWhite",
}
README_SECTIONS = ["## Features", "## \U0001F3D7 Architecture",
                   "\U0001F510 Permissions", "\u2705 Testing"]

results = []


def check(ok, label, detail=""):
    results.append((ok, label, detail))


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace")


# 1 — applicationId uniqueness
ids = {}
for a in APPS:
    g = ROOT / a / "app/build.gradle.kts"
    m = re.search(r'applicationId\s*=\s*"([^"]+)"', read(g))
    ids[a] = m.group(1) if m else None
dupes = {v for v in ids.values() if list(ids.values()).count(v) > 1}
check(all(ids.values()) and not dupes, "applicationId present & unique",
      ", ".join(f"{k}={v}" for k, v in ids.items()))

# 2 — versionName ↔ CHANGELOG top section
for a in APPS:
    g = read(ROOT / a / "app/build.gradle.kts")
    ver = re.search(r'versionName\s*=\s*"([^"]+)"', g)
    cl = read(ROOT / a / "CHANGELOG.md")
    top = re.search(r"^## ([0-9][0-9.]*) —", cl, re.M)
    ok = bool(ver and top and ver.group(1) == top.group(1))
    check(ok, f"{a}: versionName==CHANGELOG top",
          f"{ver.group(1) if ver else '?'} vs {top.group(1) if top else '?'}")

# 3 — palette: theme defines exactly the 7 tokens; no stray hex in app code
for a in APPS:
    theme_files = list((ROOT / a).rglob("**/ui/theme/*.kt"))
    theme_txt = "\n".join(read(f) for f in theme_files).lower()
    missing = [h for h in PALETTE
               if h.lower() not in theme_txt and ("0xff" + h[1:].lower()) not in theme_txt]
    check(not missing, f"{a}: 7 palette tokens in theme", f"missing {missing}" if missing else "")
    stray = set()
    allowed = {h.lower() for h in PALETTE} | {"#000000", "#ffffff"}  # true black/white: descriptive mentions & OLED option
    for f in (ROOT / a).rglob("*.kt"):
        if "ui/theme" in str(f) or "/test/" in str(f):
            continue
        code = "\n".join(
            ln.split("//", 1)[0] for ln in read(f).splitlines()
        )
        for hexv in re.findall(r"#[0-9a-fA-F]{6}\b", code):
            if hexv.lower() not in allowed:
                stray.add(hexv)
    check(not stray, f"{a}: no hard-coded hex outside theme",
          ", ".join(sorted(stray)) if stray else "")

# 4 — README coverage
for a in APPS:
    txt = read(ROOT / a / "README.md")
    missing = [s for s in README_SECTIONS if s not in txt]
    check(not missing, f"{a}: README sections", f"missing {missing}" if missing else "")

# 5 — workflow uniformity (G-3 + G-7)
for a in APPS:
    wf = read(ROOT / a / ".github/workflows/build.yml")
    need = {
        "bundleRelease": "bundleRelease" in wf,
        "osv-scanner": "osv-scanner" in wf,
        "SHA-256 step": "Checksums (SHA-256)" in wf,
        "SHA256SUMS in release": "SHA256SUMS.txt" in wf.split("files:")[-1],
        "release step": "action-gh-release" in wf,
    }
    bad = [k for k, v in need.items() if not v]
    check(not bad, f"{a}: workflow uniformity", f"missing {bad}" if bad else "")

# 6 — no WebView anywhere; GeckoView only in browser
for a in APPS:
    hits = []
    for f in (ROOT / a).rglob("*.kt"):
        t = read(f)
        if re.search(r"\bandroid\.webkit\.WebView\b|import android\.webkit", t):
            hits.append(str(f.relative_to(ROOT)))
    check(not hits, f"{a}: no WebView/webkit", ", ".join(hits) if hits else "")
gv = "geckoview" in "\n".join(
    read(f) for f in list((ROOT / "browser").rglob("*.gradle.kts"))
    + [ROOT / "browser" / "settings.gradle.kts"] if f.exists()
).lower()
check(gv, "browser: GeckoView dependency declared")

# 7 — icon assets: Tabler set is fetched+converted at CI time; verify the
# fetch script declares >=5 icons (or drawables are already committed)
for a in APPS:
    script = ROOT / a / ".github/scripts/fetch_tabler_icons.py"
    committed = list((ROOT / a).rglob("ic_tabler_*.xml"))
    if script.exists():
        m = re.search(r"ICONS\s*=\s*\[(.*?)\]", read(script), re.S)
        n = len(re.findall(r'"[^"]+"', m.group(1))) if m else 0
        detail = f"{n} declared in CI fetch script"
    else:
        n = len(committed)
        detail = f"{n} committed drawables"
    check(n >= 5, f"{a}: ≥5 Tabler icons", detail)

# 8 — real unit tests present
for a in APPS:
    tests = [f for f in (ROOT / a).rglob("*Test.kt") if "/test/" in str(f)]
    asserts = sum(read(f).count("@Test") for f in tests)
    check(asserts >= 3, f"{a}: ≥3 @Test methods", f"{asserts} tests in {len(tests)} files")

# 9 — CHANGELOG present
for a in APPS:
    check((ROOT / a / "CHANGELOG.md").exists(), f"{a}: CHANGELOG.md")

# 10 — suite docs
for doc in ["STANDARDS.md", "PICXY_SUITE_AUDIT.md"]:
    check((ROOT / "PICXY-Suite" / doc).exists(), f"Suite: {doc}")

# report
fails = [r for r in results if not r[0]]
lines = ["# PICXY Suite — Phase 5 Cross-App Verification", "",
         f"**Result: {'PASS' if not fails else 'FAIL'}** — "
         f"{len(results) - len(fails)}/{len(results)} checks passed.", ""]
for ok, label, detail in results:
    lines.append(f"- {'✅' if ok else '❌'} {label}" + (f" — {detail}" if detail else ""))
out = ROOT / "PICXY-Suite" / "PHASE5_VERIFICATION.md"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines[:4]))
print(f"…full report: {out}")
sys.exit(1 if fails else 0)
