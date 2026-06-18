#!/usr/bin/env python3
"""
Build a self-contained, searchable HTML browser for the WGU / OSMT skills library.

It reads the source CSVs (exported from the OSMT "Competency Index" database),
reconstructs the library hierarchy, and emits a single double-clickable
`index.html` with all data embedded (no web server required).

Hierarchy preserved
--------------------
Collection  ->  Skill (RichSkillDescriptor)  ->  Keywords (typed) + Job Codes
Job Codes additionally form a 4-level BLS/SOC tree: Major -> Minor -> Broad -> Detailed

Usage
-----
    python3 build.py [--source DIR] [--out FILE]
"""

import argparse
import csv
import datetime as dt
import json
import os
import sys

# CSV cells in this dataset can be large (long statements, huge job-code lists).
csv.field_size_limit(10_000_000)

HERE = os.path.dirname(os.path.abspath(__file__))


def read_csv(path):
    """Read a CSV into a list of dict rows using the header line."""
    with open(path, newline="", encoding="utf-8", errors="replace") as fh:
        return list(csv.DictReader(fh))


def soc_level(code):
    """Classify a BLS/SOC code into its hierarchy level by trailing zeros.

    11-0000 -> major | 11-1000 -> minor | 11-1010 -> broad | 11-1011 -> detailed
    """
    suffix = code.split("-")[-1] if "-" in code else code
    if not suffix.isdigit():
        return 3
    if suffix == "0000":
        return 0  # major
    if suffix.endswith("000"):
        return 1  # minor
    if suffix.endswith("0"):
        return 2  # broad
    return 3      # detailed


def parent_code(code):
    """Return the SOC parent code for a given code, or None for a major group."""
    if "-" not in code:
        return None
    head, suffix = code.split("-", 1)
    if not suffix.isdigit() or len(suffix) != 4:
        return None
    lvl = soc_level(code)
    if lvl == 0:                       # major has no parent
        return None
    if lvl == 1:                       # minor -> major
        return f"{head}-0000"
    if lvl == 2:                       # broad -> minor
        return f"{head}-{suffix[0]}000"
    return f"{head}-{suffix[:3]}0"     # detailed -> broad


def build_dataset(source):
    """Load CSVs and assemble the compact data object embedded in the app."""
    collections_raw = read_csv(os.path.join(source, "Collection.csv"))
    coll_skills_raw = read_csv(os.path.join(source, "CollectionSkills.csv"))
    skills_raw = read_csv(os.path.join(source, "RichSkillDescriptor.csv"))
    keywords_raw = read_csv(os.path.join(source, "Keyword.csv"))
    rsk_kw_raw = read_csv(os.path.join(source, "RichSkillKeywords.csv"))
    jobcodes_raw = read_csv(os.path.join(source, "JobCode.csv"))
    rsk_jc_raw = read_csv(os.path.join(source, "RichSkillJobCodes.csv"))

    # --- skill -> collections (and collection -> skills) -------------------
    skill_to_cols = {}
    col_to_skills = {}
    for row in coll_skills_raw:
        cid = int(row["collection_id"])
        sid = int(row["skill_id"])
        skill_to_cols.setdefault(sid, []).append(cid)
        col_to_skills.setdefault(cid, []).append(sid)

    # --- skill -> keyword ids / job-code ids -------------------------------
    skill_to_kw = {}
    used_kw = set()
    for row in rsk_kw_raw:
        sid = int(row["richskill_id"])
        kid = int(row["keyword_id"])
        skill_to_kw.setdefault(sid, []).append(kid)
        used_kw.add(kid)

    skill_to_jc = {}
    used_jc = set()
    for row in rsk_jc_raw:
        sid = int(row["richskill_id"])
        jid = int(row["jobcode_id"])
        skill_to_jc.setdefault(sid, []).append(jid)
        used_jc.add(jid)

    # --- keywords (only those actually referenced) -------------------------
    kw_by_id = {}
    keywords = []
    for row in keywords_raw:
        kid = int(row["id"])
        if kid not in used_kw:
            continue
        value = (row.get("value") or "").strip()
        ktype = (row.get("keyword_type_enum") or "").strip() or "Other"
        kw_by_id[kid] = value
        keywords.append({"id": kid, "v": value, "t": ktype})

    # --- job codes (only those referenced) ---------------------------------
    jc_by_id = {}
    jobcodes = []
    for row in jobcodes_raw:
        jid = int(row["id"])
        if jid not in used_jc:
            continue
        code = (row.get("code") or "").strip()
        entry = {
            "id": jid,
            "c": code,
            "n": (row.get("name") or "").strip(),
            "lvl": soc_level(code),
            "mj": (row.get("major") or "").strip(),
            "mn": (row.get("minor") or "").strip(),
            "br": (row.get("broad") or "").strip(),
        }
        jc_by_id[jid] = entry
        jobcodes.append(entry)

    # --- collections -------------------------------------------------------
    collections = []
    for row in collections_raw:
        cid = int(row["id"])
        collections.append({
            "id": cid,
            "name": (row.get("name") or "").strip(),
            "status": (row.get("status") or "").strip(),
            "desc": (row.get("description") or "").strip(),
            "skills": sorted(col_to_skills.get(cid, [])),
        })

    # --- skills ------------------------------------------------------------
    skills = []
    for row in skills_raw:
        sid = int(row["id"])
        skills.append({
            "id": sid,
            "name": (row.get("name") or "").strip(),
            "stmt": (row.get("statement") or "").strip(),
            "cols": sorted(skill_to_cols.get(sid, [])),
            "kws": sorted(set(skill_to_kw.get(sid, []))),
            "jcs": sorted(set(skill_to_jc.get(sid, []))),
        })

    skills.sort(key=lambda s: s["name"].lower())

    data = {
        "meta": {
            "source": "WGU / OSMT Competency Index dataset",
            "generated": dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "counts": {
                "collections": len(collections),
                "skills": len(skills),
                "keywords": len(keywords),
                "jobcodes": len(jobcodes),
            },
        },
        "collections": collections,
        "skills": skills,
        "keywords": keywords,
        "jobcodes": jobcodes,
    }
    return data


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", default=os.path.join(HERE, "source_data"))
    ap.add_argument("--out", default=os.path.join(HERE, "index.html"))
    ap.add_argument("--json", default=os.path.join(HERE, "skills_data.json"))
    args = ap.parse_args()

    print(f"Reading source CSVs from {args.source} ...")
    data = build_dataset(args.source)
    c = data["meta"]["counts"]
    print("  collections: {collections}\n  skills:      {skills}\n"
          "  keywords:    {keywords}\n  jobcodes:    {jobcodes}".format(**c))

    with open(args.json, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))
    print(f"Wrote {args.json} ({os.path.getsize(args.json) / 1024:.0f} KB)")

    template = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    # Keep the JSON safe inside a <script> tag.
    payload = payload.replace("<", "\\u003c").replace(">", "\\u003e")
    html = template.replace("/*__DATA__*/", payload)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"Wrote {args.out} ({os.path.getsize(args.out) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
