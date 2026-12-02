#!/usr/bin/env python3
"""
Generate cv/cv_en.pdf directly from data/site-data.js using a RenderCV-Classic
academic serif layout rendered via headless Chrome.

Usage:
    python3 scripts/build_cv.py
"""

import datetime
import html
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT, "data", "site-data.js")
OUT_PDF = os.path.join(ROOT, "cv", "cv_en.pdf")
PREFIX = "window.SITE_DATA = "

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome"),
    shutil.which("chromium"),
    shutil.which("chrome"),
]


def load_site_data():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        raw = f.read().strip()
    if not raw.startswith(PREFIX):
        raise ValueError(f"Expected {DATA_PATH} to start with {PREFIX!r}")
    return json.loads(raw[len(PREFIX):].rstrip(";").strip())


def is_lead_author(authors):
    """Return True if Ling-An Zeng is first, co-first (†), or corresponding (*)."""
    for idx, author in enumerate(authors):
        if author.lower().startswith("ling-an zeng"):
            return idx == 0 or ("†" in author) or ("*" in author)
    return False


def format_authors(authors, lead):
    parts = []
    for author in authors:
        esc = html.escape(author)
        if author.lower().startswith("ling-an zeng"):
            cls = "self-lead" if lead else "self-co"
            parts.append(f'<span class="{cls}">{esc}</span>')
        else:
            parts.append(esc)
    return ", ".join(parts)


def format_pub_item(pub, label):
    title = html.escape(pub["title"])
    lead = is_lead_author(pub["authors"])
    authors = format_authors(pub["authors"], lead)
    venue = html.escape(pub["venueShort"])
    links = pub.get("links", {})

    primary = links.get("paper") or links.get("project") or links.get("code")
    title_html = f'<a href="{html.escape(primary)}">{title}</a>' if primary else title

    extras = []
    if links.get("paper"):
        extras.append(f'<a href="{html.escape(links["paper"])}">Paper</a>')
    if links.get("project"):
        extras.append(f'<a href="{html.escape(links["project"])}">Project</a>')
    if links.get("code"):
        extras.append(f'<a href="{html.escape(links["code"])}">Code</a>')
    links_html = f' <span class="pub-links">[{" / ".join(extras)}]</span>' if extras else ""

    venue_cls = "pub-venue lead" if lead else "pub-venue"
    num_cls = "pub-num lead" if lead else "pub-num"

    return (
        f'<li class="pub-item">'
        f'<span class="{num_cls}">[{label}]</span>'
        f'<div class="pub-content">'
        f'<span class="{venue_cls}">[{venue}]</span> '
        f'<span class="pub-title">{title_html}.</span> '
        f'<span class="pub-authors">{authors}.</span>'
        f'{links_html}'
        f'</div>'
        f'</li>'
    )


def build_html(data):
    p = data["profile"]
    pubs = data["publications"]
    preprints = [x for x in pubs if x.get("venueType") == "preprint"]
    peer_reviewed = [x for x in pubs if x.get("venueType") != "preprint"]
    lead_count = sum(1 for x in pubs if is_lead_author(x["authors"]))

    preprints_html = "\n".join(
        format_pub_item(x, f"P{i}") for i, x in enumerate(preprints, start=1)
    )
    peer_html = "\n".join(
        format_pub_item(x, str(i)) for i, x in enumerate(peer_reviewed, start=1)
    )

    journals_short = [
        "IEEE TPAMI",
        "IJCV",
        "IEEE TIP",
        "IEEE TMM",
        "TMLR",
    ]
    conferences = data["services"]["conferences"]

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{html.escape(p["name"])} — Curriculum Vitae</title>
<style>
  @page {{
    size: A4;
    margin: 14mm 16mm 14mm 16mm;
  }}

  * {{
    box-sizing: border-box;
  }}

  body {{
    margin: 0;
    padding: 0;
    font-family: "Charter", "STIXGeneral", "Georgia", "Times New Roman", serif;
    font-size: 9.5pt;
    line-height: 1.41;
    color: #1a202c;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  a {{
    color: #1e40af;
    text-decoration: none;
  }}

  /* Header */
  .header {{
    text-align: center;
    margin-bottom: 10pt;
    padding-bottom: 8pt;
    border-bottom: 1.2pt solid #1e293b;
  }}

  .name {{
    margin: 0;
    font-size: 20.5pt;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #0f172a;
    line-height: 1.15;
  }}

  .subtitle {{
    margin: 3.5pt 0 4.5pt;
    font-size: 10pt;
    color: #334155;
  }}

  .contact {{
    font-family: "Avenir Next", "Helvetica Neue", -apple-system, sans-serif;
    font-size: 8.9pt;
    color: #475569;
  }}

  .contact a {{
    color: #1e40af;
  }}

  .sep {{
    margin: 0 7pt;
    color: #94a3b8;
  }}

  /* Sections */
  section {{
    margin-top: 10pt;
  }}

  h2 {{
    margin: 0 0 5pt;
    font-size: 10.3pt;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #0f172a;
    border-bottom: 0.75pt solid #cbd5e1;
    padding-bottom: 2pt;
    page-break-after: avoid;
    break-after: avoid;
  }}

  h3 {{
    margin: 6pt 0 3.5pt;
    font-family: "Avenir Next", "Helvetica Neue", -apple-system, sans-serif;
    font-size: 8.3pt;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: #475569;
    page-break-after: avoid;
    break-after: avoid;
  }}

  .research-list {{
    list-style: none;
    margin: 0;
    padding: 0;
  }}

  .research-list li {{
    margin-bottom: 2.5pt;
    color: #334155;
  }}

  .research-list li:last-child {{
    margin-bottom: 0;
  }}

  .research-list strong {{
    color: #0f172a;
  }}

  /* Two-column rows */
  .entry-list {{
    list-style: none;
    margin: 0;
    padding: 0;
  }}

  .entry-row {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 12pt;
    margin-bottom: 3.5pt;
    break-inside: avoid;
  }}

  .entry-row:last-child {{
    margin-bottom: 0;
  }}

  .entry-left {{
    flex: 1;
  }}

  .entry-right {{
    flex-shrink: 0;
    font-family: "Avenir Next", "Helvetica Neue", -apple-system, sans-serif;
    font-size: 8.6pt;
    color: #475569;
    white-space: nowrap;
  }}

  .entry-org {{
    font-weight: 700;
    color: #0f172a;
  }}

  .entry-role {{
    color: #1e293b;
  }}

  .entry-meta {{
    color: #475569;
  }}

  /* Publications */
  .pub-note {{
    margin: -1pt 0 5pt;
    font-size: 8.4pt;
    color: #475569;
    line-height: 1.4;
  }}

  .pub-note em {{
    color: #64748b;
  }}

  .pub-list {{
    list-style: none;
    margin: 0;
    padding: 0;
  }}

  .pub-item {{
    display: flex;
    align-items: baseline;
    gap: 6pt;
    margin-bottom: 4.3pt;
    text-align: left;
    break-inside: avoid;
  }}

  .pub-item:last-child {{
    margin-bottom: 0;
  }}

  .pub-num {{
    flex-shrink: 0;
    width: 24pt;
    font-family: "Avenir Next", "Helvetica Neue", -apple-system, sans-serif;
    font-size: 8.2pt;
    color: #64748b;
    text-align: right;
  }}

  .pub-num.lead {{
    color: #1e40af;
    font-weight: 600;
  }}

  .pub-content {{
    flex: 1;
    min-width: 0;
  }}

  .pub-venue {{
    font-family: "Avenir Next", "Helvetica Neue", -apple-system, sans-serif;
    font-size: 8.3pt;
    font-weight: 600;
    color: #475569;
  }}

  .pub-venue.lead {{
    color: #1e40af;
  }}

  .pub-title a,
  .pub-title {{
    color: #0f172a;
    font-weight: 600;
  }}

  .pub-authors {{
    color: #334155;
  }}

  .self-co {{
    color: #0f172a;
    font-weight: 700;
  }}

  .self-lead {{
    color: #0f172a;
    font-weight: 700;
    text-decoration: underline;
    text-decoration-thickness: 0.8pt;
    text-underline-offset: 2pt;
  }}

  .pub-links {{
    font-family: "Avenir Next", "Helvetica Neue", -apple-system, sans-serif;
    font-size: 8.1pt;
    color: #64748b;
    white-space: nowrap;
  }}

  .pub-links a {{
    color: #1e40af;
  }}

  /* Services */
  .service-row {{
    margin: 0 0 3pt;
    color: #334155;
  }}

  .service-row strong {{
    color: #0f172a;
  }}

  .footer-note {{
    margin-top: 10pt;
    text-align: right;
    font-family: "Avenir Next", "Helvetica Neue", -apple-system, sans-serif;
    font-size: 7.9pt;
    color: #94a3b8;
  }}
</style>
</head>
<body>
  <header class="header">
    <h1 class="name">{html.escape(p["name"])}</h1>
    <div class="subtitle">{html.escape(p["role"])} &middot; {html.escape(p["affiliation"])}</div>
    <div class="contact">
      <a href="mailto:{html.escape(p["email"])}">{html.escape(p["email"])}</a>
      <span class="sep">|</span>
      <a href="{html.escape(p["websiteUrl"])}">Homepage</a>
      <span class="sep">|</span>
      <a href="{html.escape(p["scholarUrl"])}">Google Scholar</a>
    </div>
  </header>

  <section>
    <h2>Research Interests</h2>
    <ul class="research-list">
      <li><strong>Current Focus (LLM Post-Training &amp; Agentic RL):</strong> Online reinforcement learning and policy optimization for multi-turn tool-using agents, long-horizon credit assignment, and agentic/multimodal memory management.</li>
      <li><strong>Prior Research (Ph.D.):</strong> 3D human motion generation, text-guided human-object interaction (HOI) synthesis, and multimodal video understanding / action quality assessment.</li>
    </ul>
  </section>

  <section>
    <h2>Experience</h2>
    <ul class="entry-list">
      <li class="entry-row">
        <div class="entry-left">
          <span class="entry-org">Huawei Noah's Ark Lab</span>, <span class="entry-role">Researcher</span>
          <span class="entry-meta"> — LLM Post-Training &amp; Agentic Reinforcement Learning</span>
        </div>
        <div class="entry-right">2025 – Present</div>
      </li>
      <li class="entry-row">
        <div class="entry-left">
          <span class="entry-org">Bilibili</span>, <span class="entry-role">Research Intern</span>
          <span class="entry-meta"> — Anime Line Art Auto-Coloring (Image Generation)</span>
        </div>
        <div class="entry-right">2020.07 – 2020.11</div>
      </li>
      <li class="entry-row">
        <div class="entry-left">
          <span class="entry-org">ByteDance</span>, <span class="entry-role">Research Intern</span>
          <span class="entry-meta"> — Document Retrieval and Article Deduplication</span>
        </div>
        <div class="entry-right">2018.11 – 2019.01</div>
      </li>
    </ul>
  </section>

  <section>
    <h2>Education</h2>
    <ul class="entry-list">
      <li class="entry-row">
        <div class="entry-left">
          <span class="entry-org">Sun Yat-sen University</span>, Ph.D. in Computer Science and Technology
          <span class="entry-meta"> (Advisor: Prof. Wei-Shi Zheng)</span>
        </div>
        <div class="entry-right">2021 – 2025</div>
      </li>
      <li class="entry-row">
        <div class="entry-left">
          <span class="entry-org">Sun Yat-sen University</span>, M.S. in Computer Technology
          <span class="entry-meta"> (Advisor: Prof. Wei-Shi Zheng)</span>
        </div>
        <div class="entry-right">2019 – 2021</div>
      </li>
      <li class="entry-row">
        <div class="entry-left">
          <span class="entry-org">University of Electronic Science and Technology of China (UESTC)</span>, B.E. in Software Engineering
        </div>
        <div class="entry-right">2015 – 2019</div>
      </li>
    </ul>
  </section>

  <section>
    <h2>Publications</h2>
    <p class="pub-note">
      {len(pubs)} publications in total (<strong>{lead_count} as first / co-first / corresponding author</strong>, highlighted in blue &amp; underlined below), including CVPR, ICCV, ECCV, AAAI, IEEE TIP, TCSVT, and TMM.
      <em>† Equal contribution; * Corresponding author. Full metadata and BibTeX on my <a href="{html.escape(p["websiteUrl"])}">Homepage</a>.</em>
    </p>

    <h3>Preprints</h3>
    <ul class="pub-list">
      {preprints_html}
    </ul>

    <h3>Peer-Reviewed Conferences &amp; Journals</h3>
    <ul class="pub-list">
      {peer_html}
    </ul>
  </section>

  <section>
    <h2>Academic Services</h2>
    <p class="service-row"><strong>Journal Reviewer:</strong> {", ".join(journals_short)}</p>
    <p class="service-row"><strong>Conference Reviewer:</strong> {", ".join(conferences)}</p>
  </section>

  <section>
    <h2>Honours &amp; Awards</h2>
    <ul class="entry-list">
      <li class="entry-row">
        <div class="entry-left">NeurIPS 2024 Outstanding Reviewer Award</div>
        <div class="entry-right">2024</div>
      </li>
      <li class="entry-row">
        <div class="entry-left">Meritorious Winner, Mathematical Contest in Modeling (MCM)</div>
        <div class="entry-right">2018</div>
      </li>
      <li class="entry-row">
        <div class="entry-left">Bronze Medal, ICPC-ACM Shenyang Regional Contest; Gold Medal, ACM Sichuan Provincial Contest</div>
        <div class="entry-right">2017</div>
      </li>
    </ul>
  </section>

  <div class="footer-note">Updated {datetime.datetime.now().strftime("%B %Y")}</div>
</body>
</html>
"""


def find_chrome():
    for path in CHROME_CANDIDATES:
        if path and os.path.exists(path):
            return path
    return None


def main():
    chrome = find_chrome()
    if not chrome:
        print("Error: Google Chrome / Chromium not found.", file=sys.stderr)
        sys.exit(1)

    data = load_site_data()
    html_content = build_html(data)

    os.makedirs(os.path.dirname(OUT_PDF), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_html = os.path.join(tmp_dir, "cv.html")
        user_data_dir = os.path.join(tmp_dir, "chrome_profile")
        with open(tmp_html, "w", encoding="utf-8") as tf:
            tf.write(html_content)

        cmd = [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            f"--user-data-dir={user_data_dir}",
            "--no-pdf-header-footer",
            f"--print-to-pdf={OUT_PDF}",
            f"file://{tmp_html}",
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print(f"Generated {OUT_PDF} ({os.path.getsize(OUT_PDF) // 1024} KB)")


if __name__ == "__main__":
    main()
