"""
Readability report for team branding colours (report only, never fails).

For every record in teams/teams.canonical.json this prints, per club:

  * the WCAG 2.1 contrast ratio of primaryColor and alternateColor against the
    dark-mode surface #0D1117, the surface the fan-facing score bar and widget
    snapshot render on;
  * the hue distance between primaryColor and alternateColor, so a club whose
    alternate is only a darker or lighter shade of its primary is called out;
  * near-black and near-white flags, because those colours collapse into the
    surface or into white text and stop doing any work in a two-team matchup.

Thresholds and why:

  contrast 3.0:1
      WCAG 2.1 AA for large text (>= 18.66px bold / 24px regular) and for UI
      components and graphical objects (1.4.11). A score bar renders a club
      colour as a fill behind a club abbreviation or a large score numeral, so
      3.0:1 is the bar it has to clear. 4.5:1 (AA normal text) is reported as a
      stronger tier but is not required, because nothing renders 12px body copy
      in a club colour on this surface.

  hue distance 30 degrees
      Below 30 degrees the two colours read as the same family to most viewers.
      One step of a 12-hue colour wheel is 30 degrees, which is the smallest gap
      that stays legible when the swatches are only a few pixels tall. Hue is
      only compared when both colours are chromatic (HSV saturation >= 0.25 and
      value >= 0.20); greys and near-blacks have no meaningful hue.

  near-black
      relative luminance < 0.02, i.e. contrast below 1.5:1 against #0D1117. The
      colour disappears into the dark surface.

  near-white
      HSV value >= 0.97 with saturation <= 0.08, i.e. a colour that is actually
      neutral at the top of the range. Saturated brights such as a signal yellow
      are deliberately not flagged: they are bright, but they still read as a
      distinct hue, and they are exactly what a club switches to on a dark
      surface. Only genuinely white-ish neutrals collapse into white chrome.

This script is intentionally report-only: it exits 0 even when it flags rows, so
it can run in CI without blocking a data update that a human has already
reviewed. Run it from the repository root:

    python3 teams_readability_report.py
"""

import colorsys
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
CANONICAL = BASE / "teams" / "teams.canonical.json"

DARK_BG = "#0D1117"
WHITE = "#FFFFFF"

CONTRAST_MIN = 3.0
CONTRAST_STRONG = 4.5
HUE_CLASH_MAX = 30.0
NEAR_BLACK_LUMINANCE = 0.02
NEAR_WHITE_VALUE = 0.97
NEAR_WHITE_SATURATION = 0.08
CHROMA_MIN_SATURATION = 0.25
CHROMA_MIN_VALUE = 0.20


def hex_to_rgb(hex_color):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def linearize(channel):
    c = channel / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(hex_color):
    r, g, b = hex_to_rgb(hex_color)
    return 0.2126 * linearize(r) + 0.7152 * linearize(g) + 0.0722 * linearize(b)


def contrast_ratio(fg, bg):
    l1, l2 = relative_luminance(fg), relative_luminance(bg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def hsv(hex_color):
    r, g, b = (c / 255 for c in hex_to_rgb(hex_color))
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return h * 360.0, s, v


def hue_distance(a, b):
    """Shortest angular distance in degrees, or None when either colour is grey."""
    ha, sa, va = hsv(a)
    hb, sb, vb = hsv(b)
    if min(sa, sb) < CHROMA_MIN_SATURATION or min(va, vb) < CHROMA_MIN_VALUE:
        return None
    delta = abs(ha - hb) % 360.0
    return min(delta, 360.0 - delta)


def near_black(hex_color):
    return relative_luminance(hex_color) < NEAR_BLACK_LUMINANCE


def near_white(hex_color):
    _, s, v = hsv(hex_color)
    return v >= NEAR_WHITE_VALUE and s <= NEAR_WHITE_SATURATION


def contrast_verdict(ratio):
    if ratio >= CONTRAST_STRONG:
        return "PASS-STRONG"
    if ratio >= CONTRAST_MIN:
        return "PASS"
    return "FAIL"


def evaluate(team):
    branding = team.get("branding") or {}
    primary = branding.get("primaryColor")
    alternate = branding.get("alternateColor")
    if not primary:
        return None

    row = {
        "slug": team.get("slug"),
        "league": team.get("leagueCode"),
        "primary": primary,
        "alternate": alternate,
        "primary_contrast": contrast_ratio(primary, DARK_BG),
        "alternate_contrast": None,
        "hue_gap": None,
        "flags": [],
    }

    if near_black(primary):
        row["flags"].append("primary near-black")
    if near_white(primary):
        row["flags"].append("primary near-white")
    # Contrast is checked separately from near-black: a mid-dark primary such as
    # Barrie's #003A8A (1.78:1) or Innsbruck's #244BA6 (2.37:1) is not near-black
    # but still misses the floor, and that is the case worth surfacing.
    if row["primary_contrast"] < CONTRAST_MIN:
        row["flags"].append("primary below 3.0:1 on #0D1117")

    if alternate:
        row["alternate_contrast"] = contrast_ratio(alternate, DARK_BG)
        row["hue_gap"] = hue_distance(primary, alternate)
        if row["alternate_contrast"] < CONTRAST_MIN:
            row["flags"].append("alternate below 3.0:1 on #0D1117")
        if row["hue_gap"] is not None and row["hue_gap"] < HUE_CLASH_MAX:
            row["flags"].append(f"alternate hue {row['hue_gap']:.0f} deg from primary")
        if near_black(alternate):
            row["flags"].append("alternate near-black")
        if near_white(alternate):
            row["flags"].append("alternate near-white")
    else:
        row["flags"].append("no alternateColor")

    return row


def main():
    if not CANONICAL.exists():
        sys.exit(f"missing {CANONICAL}")

    with open(CANONICAL, encoding="utf-8") as handle:
        data = json.load(handle)

    teams = data.get("teams", [])
    rows = [r for r in (evaluate(t) for t in teams) if r]
    rows.sort(key=lambda r: (r["league"] or "", r["slug"] or ""))

    print("Team branding readability report")
    print(f"schemaVersion {data.get('schemaVersion')} - {len(teams)} clubs")
    print(f"Dark surface {DARK_BG}; contrast floor {CONTRAST_MIN}:1; "
          f"hue-clash floor {HUE_CLASH_MAX:.0f} deg")
    print()

    header = (f"{'league':14} {'slug':28} {'primary':8} {'alt':8} "
              f"{'pri/dark':>9} {'alt/dark':>9} {'hue':>5}  flags")
    print(header)
    print("-" * len(header))

    for row in rows:
        alt = row["alternate"] or "-"
        alt_contrast = (
            f"{row['alternate_contrast']:9.2f}" if row["alternate_contrast"] is not None else " " * 9
        )
        hue = f"{row['hue_gap']:5.0f}" if row["hue_gap"] is not None else "    -"
        print(
            f"{row['league'] or '-':14} {row['slug'] or '-':28} {row['primary']:8} {alt:8} "
            f"{row['primary_contrast']:9.2f} {alt_contrast} {hue}  "
            f"{', '.join(row['flags']) if row['flags'] else 'clean'}"
        )

    print()
    with_alternate = [r for r in rows if r["alternate"]]
    flagged = [r for r in rows if r["flags"]]
    low_primary = [r for r in rows if r["primary_contrast"] < CONTRAST_MIN]
    low_contrast = [r for r in rows if r["alternate_contrast"] is not None
                    and r["alternate_contrast"] < CONTRAST_MIN]
    hue_clash = [r for r in rows if r["hue_gap"] is not None and r["hue_gap"] < HUE_CLASH_MAX]

    print("Summary")
    print(f"  clubs evaluated                 : {len(rows)}")
    print(f"  with alternateColor             : {len(with_alternate)}")
    print(f"  primary below {CONTRAST_MIN}:1 on dark    : {len(low_primary)}"
          + (f" ({', '.join(r['slug'] for r in low_primary)})" if low_primary else ""))
    print(f"  alternate below {CONTRAST_MIN}:1 on dark  : {len(low_contrast)}"
          + (f" ({', '.join(r['slug'] for r in low_contrast)})" if low_contrast else ""))
    print(f"  alternate hue within {HUE_CLASH_MAX:.0f} deg    : {len(hue_clash)}"
          + (f" ({', '.join(r['slug'] for r in hue_clash)})" if hue_clash else ""))
    print(f"  rows with at least one flag     : {len(flagged)}")
    print()
    print("Report only - no rows fail this script.")


if __name__ == "__main__":
    main()
