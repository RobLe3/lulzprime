#!/usr/bin/env bash
# Build the committed tree twice in a new location. Never install, tag or upload.
set -euo pipefail
umask 077
unset PYTHONPATH
py=${PYTHON:-python3}
root=$(cd "$(dirname "$0")/.." && pwd -P)
cd "$root"
work=$1
case "$work" in
  /*) ;;
  *) echo "Pass a new absolute directory outside the checkout" >&2; exit 2 ;;
esac
parent=$(cd "$(dirname "$work")" && pwd -P)
if [[ "$parent/" == "$root/"* ]]; then
  echo "Use a directory outside the checkout" >&2
  exit 2
fi
mkdir "$work"
revision=$(git rev-parse --verify HEAD)
SOURCE_DATE_EPOCH=$(git show -s --format=%ct "$revision")
export SOURCE_DATE_EPOCH
for build in first second; do
  dir="$work/$build"
  mkdir "$dir"
  git archive "$revision" -- src pyproject.toml README.md LICENSE MANIFEST.in tools tests docs/INDEX.md |
    tar -xf - -C "$dir"
  "$py" -I -m build --no-isolation --wheel --sdist "$dir"
  for profile in offset8 wheel32 sparse10; do
    PYTHONPATH="$dir/src" "$py" -B -s "$dir/tools/build_index.py" --profile "$profile" "$dir/dist"
    PYTHONPATH="$dir/src" "$py" -B -s "$dir/tools/data_wheel.py" --profile "$profile" \
      "$dir/dist/$profile-v1.lpx" "$dir/dist"
  done
done
PYTHONPATH="$work/first/src" "$py" -B -s "$work/first/tools/artifact_evidence.py" \
  "$revision" "$work/first/dist" "$work/second/dist" > "$work/report.tmp"
mv "$work/report.tmp" "$work/report.json"
cat "$work/report.json"
