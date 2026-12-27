#!/usr/bin/env bash
# Build the retained cores and matching data in a new private workspace.
# Run from a trusted checkout. The build interpreter needs build/setuptools/wheel.
set -euo pipefail
umask 077
unset PYTHONPATH
py=${PYTHON:-python3}
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"
work=$1
case "$work" in
  /*) ;;
  *) echo "Pass a new absolute directory outside the checkout" >&2; exit 2 ;;
esac
mkdir "$work"
if [[ "$(cd "$work" && pwd -P)/" == "$(pwd -P)/"* ]]; then
  echo "Use a directory outside the checkout" >&2
  exit 2
fi
build() {
  local revision=$1 dir="$work/$2" profile=$3
  mkdir "$dir"
  git rev-parse --verify "$revision^{commit}"
  if [[ -z "$profile" ]]; then
    git archive "$revision" -- src pyproject.toml README.md LICENSE | tar -xf - -C "$dir"
  else
    git archive "$revision" -- src pyproject.toml README.md LICENSE MANIFEST.in tools docs/INDEX.md |
      tar -xf - -C "$dir"
  fi
  "$py" -I -m build --no-isolation --wheel "$dir"
  if [[ -n "$profile" ]]; then
    PYTHONPATH="$dir/src" "$py" -B -s "$dir/tools/build_index.py" --profile "$profile" "$dir/data"
    PYTHONPATH="$dir/src" "$py" -B -s "$dir/tools/data_wheel.py" --profile "$profile" \
      "$dir/data/$profile-v1.lpx" "$dir/data"
  fi
}
build d211df4baf575b0cff09591059a30df4de61a81e baseline ""
build 77f003cb5fea1afe47ca6cb70c297123cdd31365 direct offset8
build c4f3a8701a10ec39611c821ce66986531a639ee3 bitmap wheel32
build HEAD target sparse10
"$py" -I "$root/tools/rehearse_recovery.py" "$work/rehearsal" \
  "$work"/{baseline,direct,bitmap,target}/dist/*.whl \
  "$work"/{direct,bitmap,target}/data/*.whl
