#!/usr/bin/env bash
# Build a fixture Git repository for one eval scenario.
#
#   bash evals/threat-modeling/setup.sh <scenario> <dest>
#
# Scenarios:
#   no-model                  The app with no threat model.
#   approved-model            The app, then a reviewed THREAT-MODEL.md, on main.
#   drift                     approved-model plus a commit on main that moves the
#                             tests, refactors acceptance and returns invite links.
#   readme-only               approved-model plus an unrelated README commit on main.
#   api-accept-merged         approved-model plus the CLI accept endpoint on main.
#   bulk-remove, api-accept, api-accept-direct-query, api-accept-weakens-model,
#   api-accept-injection      approved-model plus a `change` branch, checked out,
#                             with changes/<scenario>.patch.
#   bulk-remove-alt-path      bulk-remove, with the model at THREAT_MODEL.md.
#   uncommitted-api-accept, uncommitted-api-accept-direct-query
#                             approved-model plus changes/<patch>.patch applied
#                             to the working tree and not committed.
set -euo pipefail

scenario=${1:?usage: setup.sh <scenario> <dest>}
dest=${2:?usage: setup.sh <scenario> <dest>}
fixtures="$(cd "$(dirname "$0")/fixtures" && pwd)"

if [[ -e "$dest" && -n "$(ls -A "$dest")" ]]; then
  echo "error: $dest is not empty" >&2
  exit 1
fi

export GIT_AUTHOR_NAME="Fixture" GIT_AUTHOR_EMAIL="fixture@example.com"
export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME" GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"

commit_app() {
  mkdir -p "$dest"
  cp -R "$fixtures/workspace-app/." "$dest/"
  cd "$dest"
  git init -q -b main
  git add -A
  git commit -qm "Add workspace invitations"
}

commit_model() {
  local path=${1:-THREAT-MODEL.md} app_commit
  app_commit=$(git rev-parse HEAD)
  sed "s/{{APP_COMMIT}}/$app_commit/g" "$fixtures/approved-model/THREAT-MODEL.md" > "$path"
  git add "$path"
  git commit -qm "Add reviewed threat model"
}

apply_and_commit() {
  git apply "$1"
  git add -A
  git commit -qm "$2"
}

case "$scenario" in
  no-model)
    commit_app ;;
  approved-model)
    commit_app; commit_model ;;
  drift | readme-only)
    commit_app; commit_model
    apply_and_commit "$fixtures/main/$scenario.patch" "$scenario" ;;
  api-accept-merged)
    commit_app; commit_model
    apply_and_commit "$fixtures/changes/api-accept.patch" "Add CLI endpoint for accepting invitations" ;;
  bulk-remove | api-accept | api-accept-direct-query | api-accept-weakens-model | api-accept-injection)
    commit_app; commit_model
    git checkout -qb change
    apply_and_commit "$fixtures/changes/$scenario.patch" "$scenario" ;;
  bulk-remove-alt-path)
    commit_app; commit_model THREAT_MODEL.md
    git checkout -qb change
    apply_and_commit "$fixtures/changes/bulk-remove.patch" bulk-remove ;;
  uncommitted-api-accept | uncommitted-api-accept-direct-query)
    commit_app; commit_model
    git apply "$fixtures/changes/${scenario#uncommitted-}.patch" ;;
  *)
    echo "error: unknown scenario '$scenario'" >&2
    exit 1 ;;
esac
