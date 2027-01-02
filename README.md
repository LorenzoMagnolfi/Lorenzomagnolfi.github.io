# lorenzomagnolfi.com

Source of Lorenzo Magnolfi's academic website, built with Jekyll and served by GitHub Pages at <https://www.lorenzomagnolfi.com>.

## Where things live

| Path | Contents |
|---|---|
| `_data/research.yml` | Every paper: title, authors, status or journal, links, summary. The research page and the three papers on the homepage are generated from this file. |
| `_data/coauthors.yml` | Coauthor names and their homepages. |
| `_data/navigation.yml` | Links in the header. |
| `_pages/` | Home, Research, Bio, CV, Privacy, Sitemap, and the 404 page. |
| `_layouts/academic.html` | The single page layout: head tags, link previews, structured data, header, footer. |
| `_includes/paper.html` | One paper entry. |
| `_includes/profiles.html` | The icon links on the homepage: email, LinkedIn, Google Scholar, ORCID. |
| `_includes/analytics.html` | Google Analytics snippet, loaded in production builds only. |
| `assets/css/academic.css`, `assets/js/academic.js` | Styles, and the script behind the research tabs and summaries. |
| `files/` | CV, research statement, and paper PDFs (`files/papers/`). |
| `images/` | Portraits and icons. `LMprofile-square.jpg` is the image used in link previews. |
| `scripts/check_site.py` | Smoke test for a built site. |

## Updating content

- To add or edit a paper, change `_data/research.yml` and put its PDF in `files/papers/`. A paper with `featured: 1`, `2` or `3` appears on the homepage in that order.
- The CV and research statement are compiled in a separate repository. Copy the PDFs to `files/cv_magnolfi.pdf` and `files/research_statement.pdf`, and update the date in `_pages/cv.md`.
- The site name, description, email, profile links and analytics ID are in `_config.yml`.
- The Bio page links to papers by their titles in `_data/research.yml`. If one of those titles changes, update it in `_pages/bio.html` too; until then the link leads to the research page.

## Building and publishing

A push to `master` builds and deploys the site (`.github/workflows/jekyll.yml`).

A push to `redesign/papers-first` builds the site without analytics, runs `scripts/check_site.py`, and uploads the pages as a downloadable artifact without deploying (`.github/workflows/preview.yml`).

To build locally with Ruby installed:

```
bundle install
bundle exec jekyll serve
```

or with Docker, `docker compose up`. Both serve the site at <http://localhost:4000>. To check a build, run `python scripts/check_site.py _site`.

## Credits

The repository started from the [Academic Pages](https://github.com/academicpages/academicpages.github.io) template, which is MIT licensed (see `LICENSE`). The current design does not use the template's theme. The profile icons come from [Simple Icons](https://simpleicons.org/) (CC0) and Material Symbols (Apache 2.0).

## Paper addresses

A slug in `_data/research.yml` links the title to `/research/<slug>/`. Keep the slug stable across revisions. Pair it with `_pages/papers/<slug>.html` for citation order, date, required full abstract and optional archive. Keep summaries in the expandable list entries only. Keep citation dates and display dates in sync. The journal name and file link on Research still go directly to the source. Both sitemaps list the paper pages.

After a local Jekyll build run `python scripts/paper_aliases.py _site` before `python scripts/check_site.py _site`. Both workflows do this automatically. Replace current PDFs at their stable paths. Store earlier versions under `files/papers/archive/`. Legacy URLs serve copies of the current PDF.
