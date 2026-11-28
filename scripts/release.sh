#!/usr/bin/env bash
# Build the site and its image: scripts/release.sh [--push] [--remote] [tag]
#
#   1. python -m scta_docs build --strict   (fails on any warning)
#   2. docker buildx build --platform linux/amd64 → jeffreycwitt/scta-docs:<tag> and :latest
#   3. with --push, push both tags to Docker Hub; without it, load the image locally to try:
#        docker run --rm -p 8031:8080 jeffreycwitt/scta-docs:<tag>   → http://localhost:8031/docs/
#
# tag defaults to <date>-<commit> (e.g. 2026-11-28-45481bb). Then deploy from scta-nomad:
#   scripts/deploy.sh scta-docs -var image_tag=<tag>
# --remote imports every page from GitHub instead of local checkouts (only once the imported repos
# have remotes; today scta-api and scta-interpretation are local-only and would be skipped).
set -euo pipefail
cd "$(dirname "$0")/.."

PUSH=0; REMOTE=""
while [[ "${1:-}" == --* ]]; do
  case "$1" in
    --push) PUSH=1 ;;
    --remote) REMOTE="--remote" ;;
    *) echo "unknown option $1" >&2; exit 2 ;;
  esac
  shift
done
IMAGE="docker.io/jeffreycwitt/scta-docs"
TAG="${1:-$(date +%Y-%m-%d)-$(git rev-parse --short HEAD)}"

if [[ -n "$(git status --porcelain)" ]]; then
  echo "warning: scta-docs has uncommitted changes; they will be in the image" >&2
fi

# Production links are root-relative: no local port routing, no origin override.
SCTA_SITE_ROUTES= SCTA_PUBLIC_ORIGIN= .venv/bin/python -m scta_docs build --strict $REMOTE
grep -l "uncommitted local changes" -r dist >/dev/null && \
  echo "warning: some imported pages come from uncommitted local files (see 'uncommitted' in dist/)" >&2

if (( PUSH )); then out=(--push); else out=(--load); fi
docker buildx build --platform linux/amd64 -t "$IMAGE:$TAG" -t "$IMAGE:latest" "${out[@]}" .

echo
if (( PUSH )); then
  echo "pushed $IMAGE:$TAG (and :latest). Deploy: (cd ../scta-nomad && scripts/deploy.sh scta-docs -var image_tag=$TAG)"
else
  echo "built $IMAGE:$TAG locally. Try: docker run --rm -p 8031:8080 $IMAGE:$TAG  → http://localhost:8031/docs/"
fi
