"""Where a page's Markdown comes from: this repo's content/, a local checkout, or GitHub."""
import subprocess
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path


class SourceMissing(Exception):
    pass


@dataclass
class Source:
    text: str
    path: str  # the file's path inside its tree (repo-relative, or relative to this repo for content/)
    tree: str  # identity of the tree the file is in, for resolving relative links between pages
    origin: str  # "content", "local" or "github"
    repo: str | None = None  # "owner/name" on GitHub, if known
    ref: str | None = None  # the branch or tag that was read
    commit: str | None = None
    date: str | None = None  # date of the last commit touching the file
    dirty: bool = False  # local file has uncommitted changes
    local_file: Path | None = None  # for the dev server's change detection

    @property
    def view_url(self) -> str | None:
        return f"https://github.com/{self.repo}/blob/{self.ref}/{self.path}" if self.repo and self.ref else None

    def blob_url(self, path: str) -> str | None:
        return f"https://github.com/{self.repo}/blob/{self.ref}/{path}" if self.repo and self.ref else None

    def raw_url(self, path: str) -> str | None:
        return f"https://raw.githubusercontent.com/{self.repo}/{self.ref}/{path}" if self.repo and self.ref else None


def _git(cwd: Path, *args: str) -> str:
    try:
        return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True,
                              timeout=10).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def git_info(checkout: Path, path: str) -> dict:
    log = _git(checkout, "log", "-1", "--format=%h %cs", "--", path).split()
    return {
        "ref": _git(checkout, "rev-parse", "--abbrev-ref", "HEAD") or None,
        "commit": log[0] if log else None,
        "date": log[1] if len(log) > 1 else None,
        "dirty": bool(_git(checkout, "status", "--porcelain", "--", path)),
    }


def from_content(root: Path, file: str, site_repo: str | None, site_ref: str | None) -> Source:
    f = root / file
    if not f.is_file():
        raise SourceMissing(f"{file} not found")
    info = git_info(root, file)
    return Source(f.read_text(), file, "content", "content", repo=site_repo or None,
                  ref=site_ref if site_repo else None, commit=info["commit"], date=info["date"],
                  dirty=info["dirty"], local_file=f)


def from_import(root: Path, page: dict, remote: bool) -> Source:
    repo, ref, path, local = page.get("repo") or None, page.get("ref") or None, page["path"], page.get("local")
    tree = repo or str((root / local).resolve()) if local else repo
    checkout = (root / local) if local else None
    if checkout and not remote and (checkout / path).is_file():
        info = git_info(checkout, path)
        return Source((checkout / path).read_text(), path, tree, "local", repo=repo,
                      ref=info["ref"] or ref, commit=info["commit"], date=info["date"],
                      dirty=info["dirty"], local_file=checkout / path)
    if repo and ref:
        url = f"https://raw.githubusercontent.com/{repo}/{ref}/{path}"
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                text = r.read().decode("utf-8")
        except (urllib.error.URLError, TimeoutError) as e:
            raise SourceMissing(f"{url}: {e}") from e
        return Source(text, path, tree, "github", repo=repo, ref=ref)
    where = f"{local}/{path}" if local else path
    raise SourceMissing(f"{where} not found, and no GitHub repo to fetch it from")
