#!/usr/bin/env python3
"""
Add a paper directly from arXiv into data/site-data.js.

Usage:
    python3 scripts/add_paper.py 2610.29671 --topic agentic-rl --selected
    python3 scripts/add_paper.py 2604.23264 --venue "CVPR 2026" --code https://github.com/ai-lh/MotionHiFlow
"""

import argparse
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "site-data.js")
PREFIX = "window.SITE_DATA = "


def load_site_data():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        raw = f.read().strip()
    if not raw.startswith(PREFIX):
        raise ValueError(f"Expected {DATA_PATH} to start with {PREFIX!r}")
    body = raw[len(PREFIX):].rstrip(";").strip()
    return json.loads(body)


def save_site_data(data):
    serialized = json.dumps(data, ensure_ascii=False, indent=2)
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        f.write(f"{PREFIX}{serialized};\n")


def fetch_arxiv(arxiv_id):
    clean_id = re.sub(r"^https?://arxiv\.org/(abs|pdf)/", "", arxiv_id).replace(".pdf", "").strip()
    url = f"https://export.arxiv.org/api/query?id_list={clean_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "HomepageUpdater/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        xml_text = resp.read().decode("utf-8")
    root = ET.fromstring(xml_text)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    entry = root.find("a:entry", ns)
    if entry is None:
        raise RuntimeError(f"No arXiv entry found for {clean_id}")
    title = " ".join(entry.find("a:title", ns).text.split())
    authors = [a.find("a:name", ns).text.strip() for a in entry.findall("a:author", ns)]
    year = int(entry.find("a:published", ns).text[:4])
    summary = " ".join(entry.find("a:summary", ns).text.split())
    first_sentence = summary.split(". ")[0].rstrip(".") + "."
    return clean_id, title, authors, year, first_sentence


def make_bibtex(paper_id, title, authors, year, venue, arxiv_id):
    bib_authors = " and ".join(authors)
    if venue.lower().startswith("arxiv"):
        return (
            f"@article{{{paper_id},\n"
            f"  title={{{title}}},\n"
            f"  author={{{bib_authors}}},\n"
            f"  journal={{arXiv preprint arXiv:{arxiv_id}}},\n"
            f"  year={{{year}}}\n"
            f"}}"
        )
    return (
        f"@inproceedings{{{paper_id},\n"
        f"  title={{{title}}},\n"
        f"  author={{{bib_authors}}},\n"
        f"  booktitle={{{venue}}},\n"
        f"  year={{{year}}}\n"
        f"}}"
    )


def main():
    parser = argparse.ArgumentParser(description="Fetch paper metadata from arXiv and prepend to data/site-data.js")
    parser.add_argument("arxiv_id", help="arXiv ID or URL (e.g. 2610.29671)")
    parser.add_argument("--venue", default="", help="Full venue name (default: arXiv Preprint)")
    parser.add_argument("--venue-short", default="", help="Short badge label (e.g. NeurIPS 2026)")
    parser.add_argument("--venue-type", choices=["conference", "journal", "preprint"], default="preprint")
    parser.add_argument("--topic", choices=["agentic-rl", "motion-hoi", "video-aqa", "robotics"], default="agentic-rl")
    parser.add_argument("--selected", action="store_true", help="Mark as selected publication")
    parser.add_argument("--image", default="", help="Optional teaser image path (e.g. images/my_paper.jpg)")
    parser.add_argument("--code", default="", help="Optional GitHub repo URL")
    parser.add_argument("--project", default="", help="Optional project page URL")
    parser.add_argument("--dry-run", action="store_true", help="Print JSON entry without saving")
    args = parser.parse_args()

    arxiv_id, title, authors, year, tldr = fetch_arxiv(args.arxiv_id)
    slug = re.sub(r"[^a-z0-9]+", "", title.split(":")[0].lower())[:18] or "paper"
    paper_id = f"{slug}{year}"

    venue = args.venue or "arXiv Preprint"
    venue_short = args.venue_short or (f"arXiv {year}" if venue == "arXiv Preprint" else venue)
    links = {"paper": f"https://arxiv.org/abs/{arxiv_id}"}
    if args.project:
        links["project"] = args.project
    if args.code:
        links["code"] = args.code

    entry = {
        "id": paper_id,
        "title": title,
        "shortName": title.split(":")[0].strip() if ":" in title else title[:24],
        "authors": authors,
        "venue": venue,
        "venueShort": venue_short,
        "venueType": args.venue_type,
        "year": year,
        "topic": args.topic,
        "selected": args.selected,
        "tldr": tldr,
        "links": links,
        "bibtex": make_bibtex(paper_id, title, authors, year, venue, arxiv_id),
    }
    if args.image:
        entry["image"] = args.image

    if args.dry_run:
        print(json.dumps(entry, ensure_ascii=False, indent=2))
        return

    data = load_site_data()
    if any(p.get("id") == paper_id for p in data["publications"]):
        print(f"Paper with id '{paper_id}' already exists in data/site-data.js.", file=sys.stderr)
        sys.exit(1)

    data["publications"].insert(0, entry)
    save_site_data(data)
    print(f"Added '{title}' ({venue_short}) to data/site-data.js!")


if __name__ == "__main__":
    main()
