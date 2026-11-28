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

Every import from GitHub at its `ref`, failing on any warning (missing source, unresolvable link). This
is the goal for published builds; until scta-theme, scta-api and scta-interpretation have GitHub
remotes, releases build from the local checkouts instead (below).

```bash
.venv/bin/pytest
```

## Deploy

The site is static files in an nginx image (`Dockerfile`, `deploy/nginx.conf`), run on the Nomad cluster
as the `scta-docs` job (live since 2026-11-28). Traefik sends `scta.info/docs*` and `scta.info/community*` to it; the rest of
scta.info stays with sctasite.

```bash
scripts/release.sh                  # strict build into dist/, then an amd64 image, loaded locally
docker run --rm -p 8031:8080 docker.io/jeffreycwitt/scta-docs:latest   # try it: localhost:8031/docs/
scripts/release.sh --push           # the same, pushed to Docker Hub as :<date>-<commit> and :latest
```

Then, from `../scta-nomad` (on the Loyola VPN): `scripts/deploy.sh scta-docs -var image_tag=<tag>`.
A content change is a new image: commit, `release.sh --push`, deploy.

- `dist/` is built **before** the image, on this machine, because the build reads `../scta-theme` and
  local-only checkouts. The image holds no Python.
- The job file is `../scta-nomad/jobs/scta-docs.nomad`; `scta-docs.nomad` here is a gitignored symlink
  to it (`../scta-nomad/scripts/link-apps.sh`). Deploy from scta-nomad, not from here.
- Links to the rest of the site (`/`, `/resource/...`, `/api/...`) are root-relative, so they work once
  scta-catalogue and scta-api are deployed on scta.info; until then they reach the old scta-site.
- nginx answers `/health` for the Nomad check, redirects `/docs` → `/docs/` with a relative `Location`,
  and serves `404.html` (built with the site) for missing pages.

## Notes

- scta-api and scta-interpretation have no GitHub remote yet, so their pages (resource API, OAI-PMH, interpretation API) import only from the local
  checkout; a `--remote` build skips them with a warning.
- Imported content still has upstream gaps (e.g. links to `#expressiondivision` in the RDF schema, which
  has no such heading). Fix them in their repositories.
- Not yet: search (e.g. Pagefind over `dist/`), a sitemap, the scta-community blog, its older
  tutorials (2017 XML encoding and transcription guides, which rely on retired tools), the old technical
  overview (HTML). The FAQ's Reading Room question has no answer yet (a comment in `content/docs/faq.md`).
- Renamed from scta-community2 on 2026-11-27. Not to be confused with `archived/scta-docs`, an earlier
  Astro Starlight experiment.
