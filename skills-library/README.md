# WGU Skills Library Browser

A self-contained, searchable web app for exploring the **WGU / OSMT Competency
Index** skills dataset while preserving its full hierarchy.

## Just use it

Open **[`index.html`](index.html)** in any web browser — double-click it, or
drag it into a browser tab. That's it.

- No server, no install, no internet connection required.
- All data is embedded in the single file, so it works completely offline.
- Bookmark/share a deep link to any skill, collection, occupation, or keyword
  (the URL updates as you browse, e.g. `index.html#s1250`).

## What you can explore

The dataset is a graph; the app lets you walk it from three angles (tabs at the
top), and every item cross-links to the others.

```
Collections ──▶ Skill (RichSkillDescriptor) ──▶ Keywords & Standards (typed)
                       │
                       └────────────────────────▶ Occupations  (BLS/SOC codes)
                                                   Major ▸ Minor ▸ Broad ▸ Detailed
```

| Tab | Hierarchy you browse |
|-----|----------------------|
| **Collections** | 9 curated collections → their skills (plus an *Uncategorized* group for skills in no collection) |
| **Occupations** | The 4-level BLS/SOC occupation tree → the skills mapped to each code |
| **Keywords & Standards** | Grouped by type (Keyword, Standard, Alignment, Category, Certification, …) → the skills tagged with each |

Plus a global **search** box across skill names, statements, keywords, and
occupation titles/codes.

### A skill's detail page shows
- its statement,
- which collections it belongs to,
- all of its keywords/standards grouped by type, and
- its related occupations, nested under their BLS/SOC major groups.

## Dataset

| Table | Count |
|-------|------:|
| Collections | 9 |
| Skills | 1,265 |
| Keywords / standards | 4,169 |
| Occupation codes (referenced) | 408 |

Source CSVs (exported from the OSMT "Competency Index" database) live in
[`source_data/`](source_data/). See `source_data/DATASET_README.txt` for the
original export notes.

## Rebuilding

The app is generated from the source CSVs, so it's fully reproducible:

```bash
python3 build.py
```

This reads `source_data/*.csv`, reconstructs the hierarchy, and writes:
- `index.html` — the self-contained app (HTML template + embedded data),
- `skills_data.json` — the same data as a machine-readable JSON export.

Files:
- `build.py` — data processing + page generation (standard library only).
- `template.html` — the HTML/CSS/JS app shell; `build.py` injects the data into it.
- `test.mjs` — optional headless smoke test (`npm i jsdom && node test.mjs`).
