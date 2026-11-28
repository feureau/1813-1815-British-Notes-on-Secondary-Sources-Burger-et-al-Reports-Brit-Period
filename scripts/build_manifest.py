#!/usr/bin/env python3
"""Build data.json and transcriptions-data.json from jpg/ and transcriptions/."""

import json
import os
import re

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
JPG_DIR = os.path.join(REPO_ROOT, "jpg")
TRANS_DIR = os.path.join(REPO_ROOT, "transcriptions")
EXCLUDED_JPGS = {"IMG_1891.jpg", "IMG_1892.jpg"}


def extract_meta(md_path: str) -> dict:
    with open(md_path, "r", encoding="utf-8") as f:
        text = f.read()

    source = ""
    date_range = ""
    summary = ""

    m_src = re.search(r"^- \*\*Source:\*\*\s*(.+)$", text, re.M)
    if m_src:
        source = m_src.group(1).strip()
        # Shorten common prefix for concise card display
        source = re.sub(r"^Peter Carey Collection\s*/\s*Archival Research Notes\s*", "", source).strip(" ()")

    m_date = re.search(r"^- \*\*Date Range:\*\*\s*(.+)$", text, re.M)
    if m_date:
        date_range = m_date.group(1).strip()

    m_ev = re.search(r"^\s*- \*\*Key Events:\*\*\s*(.+)$", text, re.M)
    if m_ev:
        summary = m_ev.group(1).strip()
        if len(summary) > 180:
            summary = summary[:177].rstrip() + "..."

    return {
        "section": source or "Archival Folio",
        "dateRange": date_range or "1813–1815",
        "summary": summary,
    }


def main():
    jpgs = sorted(
        f for f in os.listdir(JPG_DIR)
        if f.lower().endswith(".jpg") and f not in EXCLUDED_JPGS
    )
    entries = []
    for fname in jpgs:
        stem = os.path.splitext(fname)[0]
        md_rel = f"transcriptions/{stem}.md"
        md_abs = os.path.join(REPO_ROOT, md_rel)
        if not os.path.exists(md_abs):
            raise FileNotFoundError(f"Missing transcription: {md_rel}")
        meta = extract_meta(md_abs)
        entries.append({
            "id": stem,
            "image": f"jpg/{fname}",
            "text": md_rel,
            "section": meta["section"],
            "dateRange": meta["dateRange"],
            "summary": meta["summary"],
        })

    for out_name in ("data.json", "transcriptions-data.json"):
        out_path = os.path.join(REPO_ROOT, out_name)
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(entries, f, indent=2, ensure_ascii=False)
            f.write("\n")
    print(f"Wrote {len(entries)} entries to data.json and transcriptions-data.json")


if __name__ == "__main__":
    main()
