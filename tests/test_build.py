import re
import textwrap
from pathlib import Path

import pytest

from scta_docs import build, render
from scta_docs.sources import Source


def src(text: str, path="docs/a.md", tree="scta/x", repo="scta/x", ref="main") -> Source:
    return Source(textwrap.dedent(text), path, tree, "github", repo=repo, ref=ref)


def no_pages(tree, path):
    return None


# ---- rendering ----

def test_front_matter_and_leading_h1_become_title():
    r = render.render(src("""\
        ---
        layout: page
        title:  "Old title"
        ---
        # Old title

        Body.
        """), no_pages)
    assert r.title == "Old title"
    assert "<h1" not in r.html and "<h2" not in r.html  # the repeated H1 is dropped
    assert "<p>Body.</p>" in r.html


def test_leading_h1_kept_when_a_different_title_is_given():
    r = render.render(src("# Introduction\n\nText.\n\n## Detail\n"), no_pages, title_hint="EDF")
    assert r.title == "EDF"
    assert re.search(r'<h2 id="introduction">Introduction', r.html)  # demoted, not lost
    assert re.search(r'<h3 id="detail">', r.html)


def test_several_h1s_are_demoted():
    r = render.render(src("# Title\n\n# Part one\n\n## Sub\n"), no_pages)
    assert r.title == "Title"
    assert "<h1" not in r.html
    assert [t[:2] for t in r.toc] == [(2, "part-one"), (3, "sub")]


def test_kramdown_ids_become_anchors():
    r = render.render(src("Intro\n\n{:#group-member}\n* **Group**\n  * nested\n"), no_pages)
    assert '<li><span id="group-member"></span><strong>Group</strong>' in r.html
    assert "{:" not in r.html
    assert "<ul>\n<li>nested</li>" in r.html  # two-space nested lists work (CommonMark)


def test_fragment_case_follows_github():
    r = render.render(src("See [below](#witDetail).\n\n## witDetail\n"), no_pages)
    assert 'href="#witdetail"' in r.html and 'id="witdetail"' in r.html


def test_site_paths_get_site_routing():
    r = render.render(src("[m](/community/members/) [r](/resource/lectio1)"), no_pages,
                      site_link=lambda p: "http://cat" + p if p.startswith("/resource") else p)
    assert 'href="/community/members/"' in r.html and 'href="http://cat/resource/lectio1"' in r.html


def test_relative_links():
    pages = {("scta/x", "docs/b.md"): "/docs/b/"}
    r = render.render(src("""\
        [page](b.md#sec) [file](../src/schema.rng) [abs](https://x.org/) [frag](#here) [site](../other/)

        ![img](images/fig.png)
        """), lambda tree, path: pages.get((tree, path)))
    assert 'href="/docs/b/#sec"' in r.html
    assert 'href="https://github.com/scta/x/blob/main/src/schema.rng"' in r.html
    assert 'src="https://raw.githubusercontent.com/scta/x/main/docs/images/fig.png"' in r.html
    assert 'href="https://x.org/"' in r.html and 'href="#here"' in r.html and 'href="../other/"' in r.html
    assert not r.warnings


def test_extensionless_link_to_md_page_and_local_only_warning():
    pages = {("content", "content/community/policy/membership.md"): "/community/policy/membership/"}
    s = Source("[m](policy/membership#x) [gone](missing.txt)", "content/community/members.md", "content", "content")
    r = render.render(s, lambda tree, path: pages.get((tree, path)))
    assert 'href="/community/policy/membership/#x"' in r.html
    assert r.warnings and "missing.txt" in r.warnings[0]


# ---- the whole site ----

@pytest.fixture(scope="module")
def site(tmp_path_factory) -> tuple[Path, build.Report]:
    out = tmp_path_factory.mktemp("dist")
    return out, build.build(out, routes="")


def test_site_builds_every_page(site):
    out, report = site
    _, sections = build.load()
    written_here = {f"{s.path}/{p.slug}/" for s in sections for p in s.pages if "file" in p.config}
    built = {p.url for p in report.pages}
    assert written_here <= built  # imported pages also need their checkout or GitHub
    for url in built:
        assert (out / url.strip("/") / "index.html").is_file()
    assert (out / "docs/index.html").is_file() and (out / "community/index.html").is_file()


def test_pages_use_the_shared_theme_and_link_root_relative(site):
    out, _ = site
    html = (out / "community/members/index.html").read_text()
    assert "--scta-rubric" in html and 'name="generator" content="scta-theme"' in html
    assert '<a href="/community/" aria-current="page">Community</a>' in html
    assert 'href="/community/policy/membership/#association-member"' in html
    membership = (out / "community/policy/membership/index.html").read_text()
    assert 'id="association-member"' in membership


def test_faq_and_architecture(site):
    out, _ = site
    faq = (out / "docs/faq/index.html").read_text()
    assert 'href="/community/policy/membership/#association-member"' in faq
    arch = (out / "docs/architecture/index.html").read_text()
    assert "<svg" in arch and "<figcaption>" in arch  # the inline diagram survives Markdown
    assert "<p><svg" not in arch


def test_imported_page_shows_provenance(site):
    out, report = site
    imported = [p for p in report.pages if p.source.origin != "content"]
    if not imported:
        pytest.skip("no imported sources available")
    html = (out / imported[0].url.strip("/") / "index.html").read_text()
    assert "Imported from" in html


def test_404_page_links_root_relative(site):
    out, _ = site
    html = (out / "404.html").read_text()
    assert "Page not found" in html and 'name="robots" content="noindex"' in html
    assert 'href="/docs/"' in html and 'href="/community/"' in html


def test_section_cards_name_the_source_repository(site):
    out, report = site
    if not any(p.slug == "interpretation-api" for p in report.pages):
        pytest.skip("scta-api checkout not available")
    html = (out / "docs/index.html").read_text()
    assert "From scta/scta-api" in html or "From scta-api" in html
