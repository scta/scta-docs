"""scta-community2 build | serve. See README.md."""
import argparse
import sys
from pathlib import Path

from . import build, serve


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="scta-community2", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build the static site into dist/")
    b.add_argument("--out", type=Path, default=build.ROOT / "dist")
    b.add_argument("--remote", action="store_true", help="import from GitHub at each page's ref, not local checkouts")
    b.add_argument("--strict", action="store_true", help="fail on any warning")
    s = sub.add_parser("serve", help="preview locally, rebuilding on change")
    s.add_argument("--port", type=int, default=8030)
    s.add_argument("--out", type=Path, default=build.ROOT / "dist")
    s.add_argument("--remote", action="store_true")
    s.add_argument("--catalogue", default="http://localhost:8020", help="origin of scta-catalogue, for site links")
    args = ap.parse_args(argv)

    if args.cmd == "serve":
        serve.serve(args.port, args.out, args.remote, args.catalogue)
        return 0
    report = build.build(args.out, remote=args.remote)
    print(f"built {len(report.pages)} pages into {args.out}")
    for w in report.warnings:
        print(f"warning: {w}", file=sys.stderr)
    return 1 if args.strict and report.warnings else 0


if __name__ == "__main__":
    sys.exit(main())
