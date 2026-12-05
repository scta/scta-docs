# scta-docs

`scta.info/docs` and `scta.info/community` as one static site. Read `README.md`, and `../CLAUDE.md` for
the ecosystem.

## Rules

- **Static output.** `build` writes `dist/`; production serves it as files. No server-side code in the
  published site, no client-side JS for content.
- **Import, don't copy.** Documentation owned by another repository (schemas, scta-api) is imported by
  `site.toml` at build time. Fix its content in that repository, not here. Only docs that belong to no
  repository, and the community pages, live in `content/`.
- **The look comes from `../scta-theme`.** Templates extend `scta_theme/layout.html`; page CSS
  (`templates/docs.css`) uses the `--scta-*` tokens only. Shared components go into the theme.
- **Links:** pages link with the `link()` global (root-relative in production; `SCTA_SITE_ROUTES` for
  local ports). In Markdown, link other pages as `../slug/`, by relative path to their source file, or
  by site path (`/community/members/`, `/resource/lectio1`); site paths get the same routing.
- Every page in `site.toml` has a slug that stays stable (it is a public URL). Policies keep the old
  community.scta.info paths (`/community/policy/<name>/`) so redirects are simple.
- Tests: `.venv/bin/pytest`. Preview: `.venv/bin/python -m scta_docs serve` (port 8030).
- **Deploy:** `scripts/release.sh [--push]` builds `dist/` and the nginx image; the Nomad job is
  `../scta-nomad/jobs/scta-docs.nomad` (`scta-docs.nomad` here is a symlink; deploy from scta-nomad).
  Pushing the image and deploying are the user's call. See README "Deploy".
- Git: public at github.com/scta/scta-docs (since 2026-12-05).
