#!/usr/bin/env bash
# Build a fixture Git repository for one eval scenario.
#
#   bash evals/threat-modeling/setup.sh <scenario> <dest>
#
# Scenarios:
#   no-model                  The app with no threat model.
#   approved-model            The app with an approved THREAT-MODEL.md on main.
#   <change>                  approved-model plus a `change` branch that applies
#                             changes/<change>.patch (bulk-remove, api-accept,
#                             api-accept-direct-query).
set -euo pipefail

scenario=${1:?usage: setup.sh <scenario> <dest>}
dest=${2:?usage: setup.sh <scenario> <dest>}
fixtures="$(cd "$(dirname "$0")/fixtures" && pwd)"

if [[ -e "$dest" && -n "$(ls -A "$dest")" ]]; then
  echo "error: $dest is not empty" >&2
  exit 1
fi

if [[ "$scenario" != no-model && "$scenario" != approved-model && ! -f "$fixtures/changes/$scenario.patch" ]]; then
  echo "error: unknown scenario '$scenario'" >&2
  exit 1
fi

mkdir -p "$dest"
cp -R "$fixtures/workspace-app/." "$dest/"
cd "$dest"

git init -q -b main
export GIT_AUTHOR_NAME="Fixture" GIT_AUTHOR_EMAIL="fixture@example.com"
export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME" GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"
git add -A
git commit -qm "Add workspace invitations"

[[ "$scenario" == no-model ]] && exit 0

cp "$fixtures/approved-model/THREAT-MODEL.md" .
git add THREAT-MODEL.md
git commit -qm "Add approved threat model"

[[ "$scenario" == approved-model ]] && exit 0

git checkout -qb change
git apply "$fixtures/changes/$scenario.patch"
git add -A
git commit -qm "$scenario"
