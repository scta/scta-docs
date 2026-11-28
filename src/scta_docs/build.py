"""Build the static site: site.toml → dist/<section>/<slug>/index.html, in the shared scta.info theme."""
import os
import shutil
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

import scta_theme
from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup

from . import render, sources

ROOT = Path(__file__).resolve().parents[2]
TEMPLATES = Path(__file__).parent / "templates"


@dataclass
class Page:
    section: "Section"
    group: "Group"
    slug: str
    config: dict
    url: str = ""
    title: str = ""
    description: str = ""
    html: Markup = Markup("")
    toc: list = field(default_factory=list)
    source: sources.Source | None = None
    prev: "Page | None" = None
    next: "Page | None" = None


@dataclass
class Group:
    title: str
    key: str
    pages: list[Page] = field(default_factory=list)


@dataclass
class Section:
    key: str
    path: str
    title: str
    nav: str
    intro: str | None
    groups: list[Group] = field(default_factory=list)

    @property
    def pages(self) -> list[Page]:
        return [p for g in self.groups for p in g.pages]


@dataclass
class Report:
    pages: list[Page] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    inputs: set[Path] = field(default_factory=set)  # local files read, for the dev server


def load(root: Path = ROOT) -> tuple[dict, list[Section]]:
    config = tomllib.loads((root / "site.toml").read_text())
    sections = []
    for s in config.get("section", []):
        sec = Section(s["key"], s["path"].rstrip("/"), s["title"], s.get("nav", s["title"]), s.get("intro"))
        for g in s.get("group", []):
            grp = Group(g["title"], g.get("key") or render.slugify(g["title"]))
            for p in g.get("page", []):
                grp.pages.append(Page(sec, grp, p["slug"].strip("/"), p))
            sec.groups.append(grp)
        sections.append(sec)
    return config, sections


def environment(routes: str | None) -> Environment:
    env = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=select_autoescape(), trim_blocks=True,
                      lstrip_blocks=True)
    scta_theme.install(env, routes=routes)
    table = scta_theme.parse_routes(routes if routes is not None else os.environ.get("SCTA_SITE_ROUTES"))
    origin = os.environ.get("SCTA_PUBLIC_ORIGIN", "").rstrip("/")
    env.globals["link"] = lambda path: scta_theme.resolve(path, origin, table)
    env.globals["origin"] = origin
    return env


def build(out: Path, *, remote: bool = False, routes: str | None = None, root: Path = ROOT) -> Report:
    config, sections = load(root)
    site_repo, site_ref = config.get("site", {}).get("repo"), config.get("site", {}).get("ref")
    report = Report()
    env = environment(routes)

    # 1. Read every source first, so links between pages can be resolved.
    by_file: dict[tuple[str, str], str] = {}
    for sec in sections:
        for page in sec.pages:
            page.url = f"{sec.path}/{page.slug}/"
            try:
                if "file" in page.config:
                    page.source = sources.from_content(root, page.config["file"], site_repo, site_ref)
                else:
                    page.source = sources.from_import(root, page.config, remote)
            except sources.SourceMissing as e:
                report.warnings.append(f"{sec.key}/{page.slug}: skipped ({e})")
                continue
            by_file[(page.source.tree, page.source.path)] = page.url
            if page.source.local_file:
                report.inputs.add(page.source.local_file)
        for g in sec.groups:
            g.pages = [p for p in g.pages if p.source]

    def page_url_for(tree: str, path: str) -> str | None:
        url = by_file.get((tree, path))
        return env.globals["link"](url) if url else None

    # 2. Render.
    for sec in sections:
        pages = sec.pages
        for n, page in enumerate(pages):
            r = render.render(page.source, page_url_for, page.config.get("title"), env.globals["link"])
            page.title = r.title or page.slug
            page.description = page.config.get("description") or r.meta.get("description", "")
            page.html, page.toc = Markup(r.html), r.toc
            page.prev = pages[n - 1] if n else None
            page.next = pages[n + 1] if n + 1 < len(pages) else None
            report.warnings += r.warnings
            report.pages.append(page)

    # 3. Write.
    if out.exists():
        shutil.rmtree(out)
    for sec in sections:
        intro = None
        if sec.intro:
            src = sources.from_content(root, sec.intro, site_repo, site_ref)
            report.inputs.add(src.local_file)
            intro = render.render(src, page_url_for, site_link=env.globals["link"])
        _write(out, sec.path + "/", env.get_template("section.html").render(
            section=sec, intro=intro, intro_html=Markup(intro.html) if intro else "", nav_current=sec.nav))
        for page in sec.pages:
            _write(out, page.url, env.get_template("page.html").render(
                section=sec, page=page, nav_current=sec.nav))
    # Served by the web server for any missing path (see deploy/nginx.conf), so its links are root-relative.
    (out / "404.html").write_text(env.get_template("404.html").render(sections=sections, nav_current=None))
    return report


def _write(out: Path, url: str, html: str) -> None:
    f = out / url.strip("/") / "index.html"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(html)


def watched_files(report: Report, root: Path = ROOT) -> list[Path]:
    """Everything a rebuild depends on: the manifest, content, templates, the theme, imported files."""
    theme_dir = Path(scta_theme.__file__).parent
    files = [root / "site.toml", *report.inputs]
    for d in (root / "content", TEMPLATES, theme_dir):
        files += [p for p in d.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    return files
