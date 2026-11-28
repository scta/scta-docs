# scta-docs

`scta.info/docs` and `scta.info/community`: one static site, built from Markdown, in the shared
scta.info theme (`../scta-theme`). Provisional; it is meant to replace scta-community
(community.scta.info).

- **Docs** (`/docs`): how the data is structured, how to retrieve it, the formats and schemas. Pages are
  written here or **imported from the repository that owns them** (a schema's docs, scta-api's), so the
  documentation stays next to the code.
- **Community** (`/community`): members, policies, donating. Ported from scta-community on 2026-11-27.

Pages written here include an FAQ (started in `archived/scta-docs`), "From GitHub to the graph" (adapted
from scta-wiki's architecture notes and scta-rdf's readme), and two contributing tutorials ported from
scta-community (corrections and issues, pull requests).

## How it works

`site.toml` lists the sections, groups and pages. A page is either written here (`file = "content/..."`)
or imported (`repo`, `ref`, `path`, optional `local` checkout). `python -m scta_docs build` renders
them to `dist/<section>/<slug>/index.html`, with a section index at `dist/<section>/index.html`.

The importer, compared with scta-community's `getDocs.sh`:

| getDocs.sh (scta-community) | here |
| --- | --- |
| run by hand; copies committed, so they go stale | read at build time; nothing copied into this repo |
| always `master` | each page names its `ref`; `build --remote` publishes exactly that |
| prepends a header; old front matter left in the page | front matter dropped (its title used if none is given) |
| relative links and images break | links to other imported files go to their pages here; others go to the file on GitHub |
| no record of the version | each page shows repo, file, branch, commit and date, and an edit link |
| index built from `category` loops in Liquid | groups and order set in `site.toml` |

Also handled: several H1s in a file (headings shifted down so a page has one `<h1>`), kramdown `{:#id}`
anchors, GitHub-style case-insensitive `#fragments`, two-space nested lists (CommonMark, via markdown-it-py).

The page writing guide is [content/docs/writing-docs.md](content/docs/writing-docs.md) (it is also a page).

## Run

```bash
python3.13 -m venv .venv
.venv/bin/pip install -e ../scta-theme -e '.[dev]'
.venv/bin/python -m scta_docs serve
```

Opens http://localhost:8030/docs/, rebuilding when a page, `site.toml`, a template, the theme, or an
imported local file changes (Python code changes need a restart). Or the `scta-docs` configuration
in `../.claude/launch.json`. Links to the rest of the site (header, footer) go to the catalogue at
`http://localhost:8020` (`--catalogue` to change, or `SCTA_SITE_ROUTES`).

```bash
.venv/bin/python -m scta_docs build --remote --strict
```

The published build: every import from GitHub at its `ref`, failing on any warning (missing source,
unresolvable link). Output in `dist/`, served as static files at `/docs` and `/community` (a Traefik
rule to a static server).

```bash
.venv/bin/pytest
```

## Notes

- scta-api has no GitHub remote yet, so its two pages (resource API, OAI-PMH) import only from the local
  checkout; a `--remote` build skips them with a warning.
- Imported content still has upstream gaps (e.g. links to `#expressiondivision` in the RDF schema, which
  has no such heading). Fix them in their repositories.
- Not yet: search (e.g. Pagefind over `dist/`), a sitemap, the scta-community blog, its older
  tutorials (2017 XML encoding and transcription guides, which rely on retired tools), the old technical
  overview (HTML). The FAQ's Reading Room question has no answer yet (a comment in `content/docs/faq.md`).
- Renamed from scta-community2 on 2026-11-27. Not to be confused with `archived/scta-docs`, an earlier
  Astro Starlight experiment.
