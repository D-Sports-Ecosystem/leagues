# Team metadata (`teams.canonical.json`)

This folder holds **machine-readable team records** that are separate from the league logo and `colors.json` tree under `<Country>/<League>/`.

## Purpose

- Give importers a **single canonical name**, **stable slug**, and **league code** per team.
- Capture **aliases** so fuzzy or legacy strings from feeds, vendors, or user input can be normalized to one record.
- Reserve **`externalRefs`** for future IDs (API keys, federation IDs, etc.) without changing the core shape.
- **`branding`** (from schema `1.1.0+`): `primaryColor` / `secondaryColor` (hex), `logoUrl` (original download/reference URL), `logoPath` (path relative to **repository root** under `teams/assets/…`), and **`sources`** entries that explain provenance and confidence.
- **`branding.alternateColor`** (from schema `1.2.0+`, optional): the colour the club actually uses as its alternate or away look — an away jersey, a third jersey, or an official secondary brand colour — chosen so it still reads on a dark surface and differs in hue from `primaryColor`. See [Alternate colour](#alternate-colour-brandingalternatecolor) below.

## Alternate colour (`branding.alternateColor`)

`alternateColor` exists so that when two clubs in a fixture have similar primary colours, one side can switch to a colour that still reads clearly. It is an **additive, optional** field: a record without it is still valid, and importers must fall back to their own logic (hand-verified override, then `primaryColor`, then logo extraction) rather than assume a value.

Rules for the value:

1. **It is the club's real alternate, not a convenient one.** Prefer, in order: the away jersey base colour, the third jersey base colour, then an officially published secondary brand colour. Say which one it is in the `sources` note.
2. **It must read on `#0D1117`.** The dark-mode baseline surface is `#0D1117`; a colour that disappears into it is useless for a score bar or a widget snapshot.
3. **It must differ in hue from `primaryColor`.** A darker or lighter shade of the primary does not solve a colour clash. If a club's whole palette is one hue family, see [Approved exceptions](#approved-exceptions) rather than inventing a colour.
4. **Do not reuse a white, black or near-black `secondaryColor` as the alternate** unless the club genuinely has no other colour, and say so in `sources.note`. Several clubs do fall into that bucket — a red-and-white club with no third kit really does only have white — and those records state it explicitly.
5. **Every value needs a citation.** Add a `sources` entry with `"aspect": "alternateColor"`, a `citation` URL, a `quality` label, and a `note` that says whether the hex came from a published colour sheet, from club CSS, or was estimated from a kit photo or the crest. Never invent a hex.
6. **Leave it off when it cannot be verified.** A missing `alternateColor` is better than a guessed one. The club is then listed in the pull request with the reason.

Format: 6-digit uppercase hex, `^#[0-9A-F]{6}$`, same as `primaryColor` and `secondaryColor`.

`teams_readability_report.py` prints, per club, the contrast of `primaryColor` and `alternateColor` against `#0D1117`, the hue distance between them, and near-black / near-white / low-contrast flags. It is **report only** and exits 0 regardless of what it flags.

```bash
python3 teams_readability_report.py
```

### Approved exceptions

The hue rule is a rule, not an absolute. A club whose entire palette is a single hue family — one blue plus white, say — has no chromatic alternate at a useful hue distance, and the honest answers are either a white alternate or an exception. When an exception is taken it must be recorded here and in the club's `alternateColor` source note, so it is a decision a reviewer can see and reverse rather than a quiet inconsistency.

| Club | Exception | Why |
|---|---|---|
| `fehervar-av19` | Alternate `#14B1E7` sits 20° from the `#0D2548` navy primary, below the 30° floor | Fehérvár's palette is one blue family plus white. There is no chromatic third colour to reach for, and white would collide with the many white-away clubs. The lightness gap (1.24:1 versus 7.64:1 on `#0D1117`) is what separates the pair. |

Adding a row here is the only way to accept a hue-gap violation; the report will keep flagging the club so the exception stays visible.

## Logo assets (`teams/assets/`)

Logos are stored under:

`teams/assets/<leagueCode>/<slug>/logo.<ext>`

Example: `teams/assets/NHL/toronto-maple-leafs/logo.svg`.

- Paths in JSON use **forward slashes** and are relative to the **leagues repo root** (not this `teams/` folder only).
- Many files were sourced from **Wikimedia Commons** or **English Wikipedia** logo files. **Copyright and trademark rules still apply**; `branding.sources` notes whether a file is Commons-licensed or a Wikipedia *non-free / fair-use* logo. Do not assume redistribution rights for NHL, OHL, NCAA marks, etc., without your own clearance.

## Sourcing and color confidence

- **Official** university or league brand pages are preferred for hex values where available. For the Swiss and ICE Hockey League clubs the usable sources in practice are the club's own site CSS and crest SVG, its shop's jersey product pages, and league-published crest files (`ice.hockey` publishes a 1000×1000 SVG per club).
- **Aggregators** (e.g. team color code sites) are used only when no official hex is published; those rows are labeled in `sources.quality`.
- **Wikipedia and Eliteprospects** are treated as secondary. They are good for confirming which colours a club uses and which kit is the away kit, but their hex values are labelled `encyclopedic_summary` rather than being presented as official.
- When hex values are **estimated** from kits or logos, `sources.note` states that explicitly.
- `sources.quality` labels in use: `official_team_site`, `official_mark`, `official_shop`, `official_club_announcement`, `official_federation_statutes`, `official_league_site`, `official_university`, `official_nhl_team`, `platform_brand`, `derived_from_logo`, `encyclopedic_summary`, `aggregator`, `aggregator_aligned_nhl`, `wikimedia_commons`, `wikipedia_en_nonfree`, `wikipedia_de_logo`.

## Normalization intent

1. **Match on `slug`** when you control identifiers; it is stable and URL-safe.
2. **Match incoming strings** against `canonicalName`, `displayName`, and `aliases` (case-folding and trimming are recommended; collation is up to the importer).
3. **Use `leagueCode`** for league association. Codes here may be finer-grained than this repo’s folder layout (e.g. `NCAA-BigTen` vs `USA/NCAA/`). Importers should map `leagueCode` to their own league registry or to paths in this repo as needed.
4. **`country`** is ISO 3166-1 alpha-2 where the home market is unambiguous for the listed team.

`schemaVersion` documents the top-level JSON contract; bump it when you make breaking changes to required fields or types. `1.2.0` added the optional `branding.alternateColor` field; it is a minor bump because nothing was removed or retyped.

## Coverage

45 clubs across 9 league codes: `SL` (10, the full 2026/27 Sky Swiss League field), `ICEHL` (14, the full 2026/27 win2day ICE Hockey League field), `NL` (5), `OHL` (7), `NHL` (2), `NCAA-BigTen` (2), `NCAA-HockeyEast` (2), `USHL` (1), `DS` (2).

Every club carries `externalRefs.apiSportsHockeyTeamId` where API-Sports Hockey publishes one (24 of 45). API-Sports gives team IDs, names and logo URLs but **not** usable hex colours, so it is used here only to cross-check identity, never as a colour source.

## Official Teams

- House of Doge
- D-Sports