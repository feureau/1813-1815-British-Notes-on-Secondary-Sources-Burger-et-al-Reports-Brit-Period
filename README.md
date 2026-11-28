# 1813–1815 British Interregnum: Notes on Secondary Sources & Reports

Archival transcription corpus, research database, and static digital portal covering Professor Peter Carey's 1813–1815 British Interregnum research notes on secondary sources (Burger et al., Valck, Van Ronkel, Veth, Boulger, Van der Kemp) and British-period archival reports on Java.

---

## Corpus Overview

- **Total Folios:** **238** synchronized scans (`jpg/IMG_1651.jpg`–`IMG_1890.jpg`) and Markdown transcriptions (`transcriptions/IMG_1651.md`–`IMG_1890.md`).
  *(Note: `IMG_1785` and `IMG_1855` were skipped in original archival photography; `IMG_1891` and `IMG_1892` are ColorChecker / focus calibration shots excluded from the folio index.)*
- **Manifest Index:** [`data.json`](data.json) (and synchronized compatibility copy [`transcriptions-data.json`](transcriptions-data.json)) using POSIX `/` paths.
- **Reference Glossary:** [`39_Expanded_Keyword_Index.md`](39_Expanded_Keyword_Index.md) (**strictly read-only ground truth**, indexed into `scripts/entity_database.json` and [`dictionary.html`](dictionary.html)).

---

## Launching Locally (Windows / CLI)

Because modern browsers block `fetch("data.json")` over `file://` CORS restrictions, launch the built-in local HTTP server:

- **One-click Windows launcher:** Double-click [`launch_server.bat`](launch_server.bat).
- **Command line:**
  ```powershell
  python scripts/serve.py
  ```
- **GitHub Pages:** Ready to serve statically as-is (`.nojekyll` disables Jekyll processing).

---

## Portal Pages & Features

1. **[`index.html`](index.html)** — Main landing portal with collection summary, GitHub repository link, whole-collection exporter (`js/export.js`), and navigation cards.
2. **[`transcriptions.html`](transcriptions.html)** — Side-by-side manuscript image viewer (zoom & pan) and rendered GFM Markdown panel with folio jump, keyboard navigation, per-folio downloads, and selection-aware GitHub Issue errata reporting.
3. **[`full.html`](full.html)** — Streaming full-corpus reader rendering all 238 folios sequentially with progress indicator, smooth-scroll jump selector, and whole-collection `.md`/`.html`/`.doc`/`.pdf`/`.zip` exports.
4. **[`dictionary.html`](dictionary.html)** — Searchable historical reference dictionary (650 entries across 12 categories) generated from `39_Expanded_Keyword_Index.md`.

---

## Maintenance & Verification Scripts (`scripts/`)

| Script | Purpose |
| :--- | :--- |
| `scripts/convert_cr3_to_jpg.py` | Parallel Canon `.CR3` → `.jpg` converter with locked orientation (`user_flip=5`) and Neutral-Ramp WB |
| `scripts/build_entity_index.py` | Parses read-only `39_Expanded_Keyword_Index.md` into `scripts/entity_database.json` |
| `scripts/build_manifest.py` | Builds `data.json` and `transcriptions-data.json` from `jpg/` and `transcriptions/` |
| `scripts/fix_table_pipes.py` | Escapes stray inner pipes `\|` inside Markdown table prose cells |
| `scripts/format_all_transcriptions_markdown.py` | Normalizes CommonMark/GFM spacing, metadata line breaks, and UTF-8 (no BOM) |
| `scripts/validate_transcriptions.py` | Full corpus validator checking concordance, structure, HTML balance, GFM columns, and `#L` citations |
| `scripts/build_dictionary_html.py` | Regenerates `dictionary.html` from `39_Expanded_Keyword_Index.md` |
| `scripts/serve.py` | Zero-dependency local HTTP server with `Cache-Control: no-store` |
