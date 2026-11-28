"""Markdown → HTML for one page: front matter, title, headings, and links that work on this site."""
import posixpath
import re
from dataclasses import dataclass, field

from markdown_it import MarkdownIt
from mdit_py_plugins.anchors import anchors_plugin
from mdit_py_plugins.deflist import deflist_plugin
from mdit_py_plugins.footnote import footnote_plugin
from mdit_py_plugins.tasklists import tasklists_plugin

from .sources import Source

FRONT_MATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)
# kramdown block attributes on a line of their own, as Jekyll-era files use them: {:#id}, {: .class}
KRAMDOWN_IAL = re.compile(r"^\{:\s*([^}]*)\}\s*$")
IMAGE_EXT = re.compile(r"\.(png|jpe?g|gif|svg|webp)$", re.I)


@dataclass
class Rendered:
    html: str
    title: str | None
    meta: dict
    toc: list[tuple[int, str, str]] = field(default_factory=list)  # (level, id, text)
    warnings: list[str] = field(default_factory=list)


def slugify(text: str) -> str:
    s = re.sub(r"[^\w\s-]", "", text.lower(), flags=re.U).strip()
    return re.sub(r"[\s_]+", "-", s) or "section"


def _demote(state) -> None:
    """With env["demote"], every heading goes down a level (H1 → H2 ...), before ids are assigned."""
    if state.env.get("demote"):
        for t in state.tokens:
            if t.type in ("heading_open", "heading_close"):
                t.tag = f"h{min(int(t.tag[1]) + 1, 6)}"


def _md() -> MarkdownIt:
    md = (MarkdownIt("commonmark", {"html": True, "typographer": False})
          .enable(["table", "strikethrough"])
          .use(anchors_plugin, min_level=2, max_level=6, slug_func=slugify, permalink=True,
               permalinkSymbol="#", permalinkBefore=False)
          .use(footnote_plugin).use(deflist_plugin).use(tasklists_plugin))
    md.core.ruler.before("anchor", "demote_headings", _demote)
    return md


MD = _md()


def front_matter(text: str) -> tuple[dict, str]:
    """Simple 'key: value' front matter (all the old Jekyll files use); the body without it."""
    m = FRONT_MATTER.match(text)
    if not m:
        return {}, text
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.lstrip().startswith("#") and not line.startswith((" ", "\t")):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip("'\"")
    return meta, text[m.end():]


def kramdown_attributes(body: str) -> str:
    """Turn kramdown's `{:#id}` lines into an anchor on the next block, so links to #id still work."""
    lines, out, pending = body.split("\n"), [], None
    for line in lines:
        m = KRAMDOWN_IAL.match(line)
        if m:
            ids = re.findall(r"#([\w-]+)", m.group(1))
            pending = ids[0] if ids else pending
            continue
        if pending and line.strip():
            marker = re.match(r"^(\s*(?:[*+-]|\d+[.)]|#{1,6})\s+)", line)
            anchor = f'<span id="{pending}"></span>'
            line = marker.group(1) + anchor + line[marker.end():] if marker else anchor + line
            pending = None
        out.append(line)
    return "\n".join(out)


def render(source: Source, page_url_for, title_hint: str | None = None, site_link=None) -> Rendered:
    """page_url_for(tree, path) -> URL of the page built from that file, or None.
    site_link(path) -> URL for a site path ("/community/members/"), as the templates' link() makes it."""
    meta, body = front_matter(source.text)
    body = kramdown_attributes(body)
    # The page has its own <h1>. A leading H1 in the file is the title when none is given (or when it
    # repeats the given one), and is then dropped so it isn't shown twice. If any H1 is left after
    # that (older docs use several), all headings go down a level so the page keeps one <h1>.
    probe = MD.parse(body)
    i = next((n for n, t in enumerate(probe) if t.type != "html_block" or t.content.strip()), 0)
    leading = (probe[i + 1].content.strip() if len(probe) > i + 2 and probe[i].type == "heading_open"
               and probe[i].tag == "h1" else None)
    given = title_hint or meta.get("title")
    title = given or leading
    drop = leading is not None and (not given or leading.lower() == given.lower())
    h1s = sum(1 for t in probe if t.type == "heading_open" and t.tag == "h1") - (1 if drop else 0)
    tokens = MD.parse(body, {"demote": h1s > 0})
    if drop:
        del tokens[i:i + 3]

    toc = []
    for n, t in enumerate(tokens):
        if t.type == "heading_open" and t.tag in ("h2", "h3") and t.attrGet("id"):
            text = re.sub(r"\s*#$", "", tokens[n + 1].content).strip()
            toc.append((int(t.tag[1]), t.attrGet("id"), re.sub(r"[`*_]", "", text)))

    html = MD.renderer.render(tokens, MD.options, {})
    warnings: list[str] = []
    html = rewrite_links(html, source, page_url_for, warnings, site_link)
    html = fix_fragment_case(html)
    return Rendered(html, title, meta, toc, warnings)


def fix_fragment_case(html: str) -> str:
    """GitHub lowercases heading ids and matches #Fragments case-insensitively; do the same for links
    within the page, so '#witDetail' finds the heading 'witDetail' (id 'witdetail')."""
    ids = set(re.findall(r'\bid="([^"]+)"', html))
    lower = {i.lower(): i for i in ids}

    def fix(m: re.Match) -> str:
        frag = m.group(1)
        return m.group(0) if frag in ids or frag.lower() not in lower else f'href="#{lower[frag.lower()]}"'

    return re.sub(r'href="#([^"]+)"', fix, html)


def rewrite_links(html: str, source: Source, page_url_for, warnings: list[str], site_link=None) -> str:
    """Relative links in a file point at files in its own tree. Make them work here: a link to a file
    that is a page on this site goes to that page; anything else goes to the file on GitHub."""

    def fix(m: re.Match) -> str:
        attr, url = m.group(1), m.group(2)
        if site_link and url.startswith("/") and not url.startswith("//"):
            return f'{attr}="{site_link(url)}"'  # a site path: same routing as the templates
        if re.match(r"^([a-z][a-z0-9+.-]*:|#|/|\{)", url, re.I):
            return m.group(0)  # absolute, scheme, fragment, root path, or a template placeholder
        path, _, frag = url.partition("#")
        if not path:
            return m.group(0)
        target = posixpath.normpath(posixpath.join(posixpath.dirname(source.path), path))
        for candidate in (target, target + ".md"):
            if (page := page_url_for(source.tree, candidate)) is not None:
                return f'{attr}="{page}{"#" + frag if frag else ""}"'
        if path.endswith("/"):
            return m.group(0)  # a page-style link written for this site ("../resource-api/")
        is_image = attr == "src" or IMAGE_EXT.search(path)
        new = source.raw_url(target) if is_image else source.blob_url(target)
        if new:
            return f'{attr}="{new}{"#" + frag if frag and not is_image else ""}"'
        warnings.append(f"{source.path}: relative link {url!r} has no page here and no GitHub repo")
        return m.group(0)

    return re.sub(r'\b(href|src)="([^"]*)"', fix, html)
