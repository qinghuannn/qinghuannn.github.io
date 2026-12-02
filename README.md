# Ling-An Zeng's Personal Homepage

Live at **[lingan.art](https://lingan.art)**.

Pure static HTML / CSS / Vanilla JS site (zero build step, deploys directly via GitHub Pages) with all content separated into a single structured data file.

## Local Preview

```bash
python3 -m http.server 8000
```

Then open `http://localhost:8000` (or open `index.html` directly in a browser).

## How to Maintain & Update

All profile info, news, publications, timeline, services, and awards live in [`data/site-data.js`](data/site-data.js).

### Quick way: Add a new paper from arXiv

```bash
python3 scripts/add_paper.py <ARXIV_ID> --topic agentic-rl --selected --code https://github.com/...
```

Examples:

```bash
# Preview generated JSON entry without modifying files
python3 scripts/add_paper.py 2610.29671 --dry-run

# Add an accepted paper with venue, teaser image, and code link
python3 scripts/add_paper.py 2604.23264 \
  --venue "IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)" \
  --venue-short "CVPR 2026" \
  --venue-type conference \
  --topic motion-hoi \
  --selected \
  --image images/motionhiflow.jpg \
  --code https://github.com/ai-lh/MotionHiFlow
```

### Manual edits
- **Add/edit papers**: edit the `publications` array in `data/site-data.js` (`selected: true` puts it into the visual Selected list; `false` keeps it in All Publications).
- **Add news**: prepend an entry to the `news` array in `data/site-data.js`.
- **Regenerate CV PDF** (auto-synced with `data/site-data.js`):
  ```bash
  python3 scripts/build_cv.py
  ```
