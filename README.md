# Hockey League Assets

Official logos, brand color palettes, and WCAG 2.1 accessibility reports for 19 professional and amateur hockey leagues worldwide.

## Structure

```
leagues/
├── <Country>/
│   └── <League>/
│       ├── logo.*                     # Official logo (SVG or PNG, highest available resolution)
│       ├── colors.json                # Brand colors — primary, secondary, accent + accessible text colors for light & dark mode
│       └── accessibility_report.json  # WCAG 2.1 contrast audit for all color pair combos
├── teams/
│   ├── teams.canonical.json           # Per-club records: canonical name, slug, league code, aliases, external IDs, branding
│   ├── assets/<leagueCode>/<slug>/    # Per-club official crest
│   └── README.md                      # Team schema, including branding.alternateColor
├── accessibility_audit.txt            # Full audit report across all leagues
├── accessibility_audit.py             # Script used to generate the audit
├── add_text_colors.py                 # Script used to compute and write text colors
└── teams_readability_report.py        # Report-only readability check for team branding colors
```

## Leagues

| League | Full Name | Country/Region | Logo Format |
|--------|-----------|----------------|-------------|
| [NHL](./North_America/NHL/) | National Hockey League | Canada & USA | SVG |
| [AHL](./Canada/AHL/) | American Hockey League | Canada & USA | PNG |
| [CHL](./Canada/CHL/) | Canadian Hockey League | Canada | PNG |
| [OHL](./Canada/OHL/) | Ontario Hockey League | Canada | PNG |
| [WHL](./Canada/WHL/) | Western Hockey League | Canada | PNG |
| [QMJHL](./Canada/QMJHL/) | Quebec Maritimes Junior Hockey League | Canada | PNG |
| [ECHL](./USA/ECHL/) | East Coast Hockey League | USA | SVG |
| [NCAA](./USA/NCAA/) | National Collegiate Athletic Association | USA | SVG |
| [SHL](./Sweden/SHL/) | Swedish Hockey League | Sweden | SVG |
| [DEL](./Germany/DEL/) | Deutsche Eishockey Liga (PENNY DEL) | Germany | SVG |
| [KHL](./Russia_Belarus_China_Kazakhstan/KHL/) | Kontinental Hockey League | Russia / Belarus / China / Kazakhstan | PNG |
| [LIIGA](./Finland/LIIGA/) | Liiga | Finland | PNG |
| [NL](./Switzerland/NL/) | National League | Switzerland | PNG |
| [SL](./Switzerland/SL/) | Swiss League | Switzerland | PNG |
| [Alps HL](./Austria_Italy_Slovenia/Alps_HL/) | Alps Hockey League | Austria / Italy / Slovenia | PNG |
| [Czech Extraliga](./Czech_Republic/Czech_Extraliga/) | Extraliga ledního hokeje | Czech Republic | PNG |
| [EIHL](./United_Kingdom/EIHL/) | Elite Ice Hockey League | United Kingdom | SVG |
| [ICEHL](./Austria_Italy_Slovenia/ICEHL/) | win2day ICE Hockey League | Austria / Italy / Slovenia / Hungary | SVG |
| [MHL](./Switzerland/MHL/) | MyHockey League | Switzerland | SVG |

## Color Schema

Each `colors.json` follows this structure:

```json
{
  "league": "NHL",
  "light": {
    "primary":   "#041E42",
    "secondary": "#C8102E",
    "accent":    "#00A9E0",
    "text": {
      "on_background": { "color": "#000000", "contrast_ratio": 21.0 },
      "on_primary":    { "color": "#FFFFFF",  "contrast_ratio": 16.54 },
      "on_secondary":  { "color": "#FFFFFF",  "contrast_ratio": 5.88 },
      "on_accent":     { "color": "#000000",  "contrast_ratio": 7.75 }
    }
  },
  "dark": {
    "primary":   "#00A9E0",
    "secondary": "#C8102E",
    "accent":    "#FFFFFF",
    "text": {
      "on_background": { "color": "#FFFFFF",  "contrast_ratio": 18.92 },
      "on_primary":    { "color": "#000000",  "contrast_ratio": 7.75 },
      "on_secondary":  { "color": "#FFFFFF",  "contrast_ratio": 5.88 },
      "on_accent":     { "color": "#000000",  "contrast_ratio": 21.0 }
    }
  },
  "source": "nhl.com CSS custom properties"
}
```

Each `text` block provides the highest-contrast readable text color (`#FFFFFF` or `#000000`) for every surface — chosen by WCAG 2.1 contrast ratio comparison against the surface color. The `contrast_ratio` is included for auditability. Dark mode background baseline is `#0D1117`.

Colors are sourced from official websites, CSS custom properties, and brand guidelines where available.

## Team records (`teams/`)

Beyond the per-league palettes, `teams/teams.canonical.json` holds a record per club: a canonical name, stable slug, league code, aliases, external IDs, and a `branding` block with the club's `primaryColor`, `secondaryColor` and optional `alternateColor`, plus a cited `sources` entry for every colour.

`alternateColor` (schema `1.2.0+`) is the colour a club actually uses as its alternate or away look. It exists so that when two clubs in a fixture have similar primary colours, one side can switch to a colour that still reads on the dark `#0D1117` surface instead of the score bar ending up red-on-red. It is optional: when a club's alternate cannot be verified from an official source, the field is left off rather than guessed.

45 clubs are tracked today: the full 2026/27 Sky Swiss League field (10), the full 2026/27 win2day ICE Hockey League field (14), and 21 clubs across the NL, OHL, NHL, NCAA, USHL and D-Sports community leagues. See [`teams/README.md`](./teams/README.md) for the schema and sourcing rules.

### Team readability report

```bash
python3 teams_readability_report.py
```

Prints, per club, the WCAG 2.1 contrast of `primaryColor` and `alternateColor` against the dark surface `#0D1117`, the hue distance between the two, and near-black / near-white flags. Report only — it never fails a build.

## Accessibility Audit

Each league folder includes an `accessibility_report.json` with WCAG 2.1 contrast ratios for every color pair combination in both light and dark mode.

### WCAG 2.1 Thresholds

| Level | Normal Text | Large Text | UI Components |
|-------|-------------|------------|---------------|
| AA    | ≥ 4.5:1     | ≥ 3.0:1    | ≥ 3.0:1       |
| AAA   | ≥ 7.0:1     | ≥ 4.5:1    | —             |

### Audit Summary

| League | Light Mode | Dark Mode | Overall | Verdict |
|--------|-----------|-----------|---------|---------|
| OHL | 86% | 43% | 64% | Needs Work |
| WHL | 76% | 52% | 64% | Needs Work |
| QMJHL | 76% | 52% | 64% | Needs Work |
| NCAA | 76% | 52% | 64% | Needs Work |
| LIIGA | 57% | 71% | 64% | Needs Work |
| AlpsHL | 76% | 52% | 64% | Needs Work |
| CHL | 57% | 62% | 60% | Needs Work |
| KHL | 67% | 52% | 60% | Needs Work |
| SL | 57% | 62% | 60% | Needs Work |
| AHL | 48% | 62% | 55% | Needs Work |
| ICEHL | 57% | 52% | 54% | Needs Work |
| SHL | 57% | 43% | 50% | Needs Work |
| MHL | 57% | 43% | 50% | Needs Work |
| DEL | 48% | 52% | 50% | Needs Work |
| NHL | 43% | 52% | 48% | Poor |
| NL | 43% | 52% | 48% | Poor |
| ECHL | 38% | 43% | 40% | Poor |
| Czech Extraliga | 38% | 43% | 40% | Poor |
| EIHL | 38% | 43% | 40% | Poor |

> Scores reflect the % of color-pair checks (foreground/background combos) that pass at least AA level across normal text, large text, and UI component criteria.

To regenerate the audit:

```bash
python3 accessibility_audit.py
```
