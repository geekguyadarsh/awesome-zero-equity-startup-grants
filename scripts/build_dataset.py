#!/usr/bin/env python3
"""Build the public ZeroEquity dataset (README.md, data/programs.json, data/programs.csv).

Reads ../../app/data/programs.json relative to this repo (override with --source).
Every program, amount, category, region, deadline and URL is copied from that file.
"""
import argparse
import csv
import datetime
import json
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEFAULT_SOURCE = os.path.normpath(os.path.join(ROOT, "..", "app", "data", "programs.json"))
SITE = "https://zeroequity.fund"

CATEGORIES = [
    ("ai-credits", "AI Credits"),
    ("cloud-credits", "Cloud Credits"),
    ("govt-grant", "Government Grants"),
    ("private-grant", "Private Grants"),
    ("fellowship", "Fellowships"),
    ("saas-perks", "SaaS and Startup Perks"),
]


def clean(text):
    """Make a value safe for a Markdown table cell, with no em-dashes."""
    s = "" if text is None else str(text)
    s = s.replace("\u2014", "-").replace("\r", " ").replace("\n", " ")
    s = s.replace("|", "\\|").replace("[", "\\[").replace("]", "\\]")
    return " ".join(s.split())


def public_record(p):
    return {
        "slug": p["slug"],
        "name": p["name"],
        "provider": p["provider"],
        "category": p["category"],
        "maxValue": p["maxValue"],
        "maxValueUsd": p.get("maxValueUsd"),
        "equity": p["equity"],
        "deadlineType": p["deadlineType"],
        "deadlineDate": p.get("deadlineDate"),
        "deadlineText": p.get("deadlineText"),
        "regions": [p["region"]] if isinstance(p["region"], str) else list(p["region"]),
        "stages": list(p["stage"]),
        "summary": p.get("summary"),
        "eligibility": list(p.get("eligibility", [])),
        "url": p["officialUrl"],
        "zeroequityUrl": f"{SITE}/program/{p['slug']}",
        "verifiedAt": p.get("verifiedAt"),
        "replacedBy": p.get("replacedBy"),
    }


def is_closed(r, today):
    """A program is closed when its own deadline text says so, or its fixed deadline date has passed."""
    text = (r.get("deadlineText") or "").strip().lower()
    if text.startswith("closed"):
        return True
    d = (r.get("deadlineDate") or "")[:10]
    if r.get("deadlineType") == "Fixed" and d:
        try:
            return datetime.date.fromisoformat(d) < today
        except ValueError:
            return False
    return False


def equity_short(equity):
    return "0%" if str(equity).startswith("0%") else clean(equity)


def build_readme(records):
    total = len(records)
    counts = Counter(r["category"] for r in records)
    known = {c for c, _ in CATEGORIES}
    extra = sorted(set(counts) - known)
    cats = CATEGORIES + [(c, c.replace("-", " ").title()) for c in extra]
    cats = [(c, label) for c, label in cats if counts.get(c)]
    rolling = sum(1 for r in records if r["deadlineType"] == "Rolling")
    solo = sum(1 for r in records if "Solo Founder Friendly" in r["stages"])
    global_n = sum(1 for r in records if "Global" in r["regions"])
    verified = max((r["verifiedAt"] or "") for r in records)
    today = datetime.date.today()
    names = {r["slug"]: r["name"] for r in records}
    closed = sum(1 for r in records if is_closed(r, today))

    L = []
    L.append("# Awesome Zero-Equity Startup Grants & AI Credits")
    L.append("")
    L.append(f"![Programs](https://img.shields.io/badge/verified%200%25--equity%20programs-{total}-2ea44f) ![Equity](https://img.shields.io/badge/equity%20taken-0%25-blue) ![License: MIT](https://img.shields.io/badge/license-MIT-lightgrey)")
    L.append("")
    L.append(f"A curated, open dataset of **{total} verified 0%-equity programs** for founders worldwide: startup grants, AI API credits, cloud credits, fellowships, and SaaS perks. None of them take equity.")
    L.append("")
    L.append(f"Maintained by [ZeroEquity]({SITE}), a 100% free directory of non-dilutive startup funding for founders worldwide. Each program below links to its ZeroEquity page with eligibility details, deadlines and application gotchas, plus the official application page.")
    L.append("")
    L.append(f"- **Find what you qualify for:** [Free Funding Calculator and Draft Preview]({SITE}/calculator)")
    L.append(f"- **Learn how to apply:** [{60} Founder Guides]({SITE}/blog) on stacking credits, writing grant applications and avoiding rejections")
    L.append(f"- **Browse and filter live:** [All programs on ZeroEquity]({SITE}/programs)")
    L.append("")
    L.append("## Download the data")
    L.append("")
    L.append("- [data/programs.json](data/programs.json): all programs as JSON")
    L.append("- [data/programs.csv](data/programs.csv): all programs as CSV")
    L.append("")
    L.append("## Summary")
    L.append("")
    L.append("| Category | Programs | Share |")
    L.append("| --- | ---: | ---: |")
    for c, label in cats:
        n = counts[c]
        L.append(f"| [{label}](#{label.lower().replace(' ', '-')}) | {n} | {n / total * 100:.1f}% |")
    L.append(f"| **Total** | **{total}** | **100%** |")
    L.append("")
    L.append(f"- {rolling} of {total} programs accept rolling applications.")
    if closed:
        L.append(f"- {closed} of {total} programs are marked closed to new applications (see the Deadline column); where the provider replaced a closed program, the data files name the replacement in `replacedBy`.")
    L.append(f"- {solo} of {total} programs are marked solo founder friendly.")
    L.append(f"- {global_n} of {total} programs are open globally; the rest are limited to specific countries or regions (see the Regions column in the data files).")
    if verified:
        L.append(f"- Most recent verification date in the dataset: {verified}.")
    L.append("")
    L.append("## Contents")
    L.append("")
    for c, label in cats:
        L.append(f"- [{label}](#{label.lower().replace(' ', '-')}) ({counts[c]})")
    L.append("- [Contributing](#contributing)")
    L.append("- [License](#license)")
    L.append("")

    for c, label in cats:
        rows = sorted((r for r in records if r["category"] == c), key=lambda r: r["name"].lower())
        L.append(f"## {label}")
        L.append("")
        L.append("| Program | Provider | Max Value | Equity | Stage / Eligibility | Deadline | Apply |")
        L.append("| --- | --- | --- | --- | --- | --- | --- |")
        for r in rows:
            stages = ", ".join(clean(s) for s in r["stages"]) or "-"
            if is_closed(r, today):
                deadline = "Closed"
                if r.get("deadlineDate"):
                    deadline += f" ({clean(r['deadlineDate'])[:10]})"
                if r.get("replacedBy"):
                    deadline += f", replaced by [{clean(names.get(r['replacedBy'], r['replacedBy']))}]({SITE}/program/{r['replacedBy']})"
            else:
                deadline = clean(r["deadlineType"])
                if r.get("deadlineDate"):
                    deadline += f" ({clean(r['deadlineDate'])[:10]})"
            L.append(
                f"| [{clean(r['name'])}]({r['zeroequityUrl']}) | {clean(r['provider'])} | {clean(r['maxValue'])} | "
                f"{equity_short(r['equity'])} | {stages} | {deadline} | [Official]({r['url']}) |"
            )
        L.append("")

    L.append("## Contributing")
    L.append("")
    L.append("Found a 0%-equity program that is missing, or a deadline, amount or link that changed? Pull requests and issues are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for the checklist.")
    L.append("")
    L.append(f"You can also submit a program directly on [ZeroEquity]({SITE}/submit).")
    L.append("")
    L.append("## License")
    L.append("")
    L.append("Released under the [MIT License](LICENSE). Please keep a link back to [zeroequity.fund](https://zeroequity.fund) when you reuse the data.")
    L.append("")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=DEFAULT_SOURCE)
    args = ap.parse_args()

    with open(args.source, encoding="utf-8") as f:
        source = json.load(f)
    if isinstance(source, dict):
        source = source["programs"]
    records = [public_record(p) for p in source]
    records.sort(key=lambda r: (r["category"], r["name"].lower()))
    today = datetime.date.today()

    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    out = []
    for r in records:
        rec = dict(r)
        rec["status"] = "closed" if is_closed(r, today) else "open"
        out.append(rec)
    with open(os.path.join(ROOT, "data", "programs.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")

    fields = ["slug", "name", "provider", "category", "maxValue", "maxValueUsd", "equity", "deadlineType",
              "deadlineDate", "deadlineText", "regions", "stages", "summary", "eligibility", "url",
              "zeroequityUrl", "verifiedAt", "status", "replacedBy"]
    with open(os.path.join(ROOT, "data", "programs.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in records:
            row = dict(r)
            row["regions"] = "; ".join(r["regions"])
            row["stages"] = "; ".join(r["stages"])
            row["eligibility"] = " | ".join(r["eligibility"])
            row["status"] = "closed" if is_closed(r, today) else "open"
            row["replacedBy"] = r.get("replacedBy") or ""
            row["deadlineDate"] = r["deadlineDate"] or ""
            w.writerow(row)

    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8") as f:
        f.write(build_readme(records))

    print(f"Wrote {len(records)} programs")


if __name__ == "__main__":
    main()
