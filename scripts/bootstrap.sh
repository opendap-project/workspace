#!/bin/sh
# Rebuild the OpenDAP workspace with whatever repositories you can access.
#
#   scripts/bootstrap.sh [--public-only] [--update] [--dry-run] [--json]
#
# A shim over odw init: a fresh machine has no odw, so it first clones the tools repository into the folder
# manifest.toml gives it (unless that clone exists, or ODAP_TOOLS_DIR names one), then runs that checkout's
# odw init (odw update --init with --update, which also fast-forwards clean clones). That clones every public
# repository of manifest.toml, then the private overlay and each private repository it lists that your git
# credentials can reach; the rest are reported as skipped. It never prompts for passwords. --json prints
# opendap.workspace-clones/v1. Needs git and python3 (3.9 or later). ODAP_GIT_BASE replaces https://github.com/.
# Spec: https://github.com/opendap-project/tools/blob/main/workspace/docs/specs/workspace-manifest.md
set -eu
cd "$(dirname "$0")/.."
public_only=""; update=0; dry_run=""; json=""
for a in "$@"; do
  case "$a" in
    --public-only) public_only=--public-only ;;
    --update) update=1 ;;
    --dry-run) dry_run=--dry-run ;;
    --json) json=--json ;;
    -h|--help) sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) printf 'bootstrap.sh: error input.invalid: unknown option %s\n  hint: the usage is in scripts/bootstrap.sh --help\n  fix: scripts/bootstrap.sh --help\n' "$a" >&2
       exit 2 ;;
  esac
done
export GIT_TERMINAL_PROMPT=0 GCM_INTERACTIVE=never

fail() { # code message fix
  printf 'bootstrap.sh: error %s: %s\n  hint: the workspace root holds manifest.toml; git and python3 must be installed\n  fix: %s\n' \
    "$1" "$2" "$3" >&2
  exit 2
}
command -v git >/dev/null 2>&1 || fail tool.not_found "git is not installed" "xcode-select --install"
command -v python3 >/dev/null 2>&1 || fail tool.not_found "python3 is not installed" "xcode-select --install"
[ -f manifest.toml ] || fail manifest.not_found "no manifest.toml in $PWD" "git checkout -- manifest.toml"

# The tools row of manifest.toml: path, then repository.
row="$(awk '
  /^\[\[repository\]\]/ { t = 1; p = ""; r = ""; next }
  /^\[/ { t = 0 }
  t && /^path *=/ { split($0, a, "\""); p = a[2] }
  t && /^repository *=/ { split($0, a, "\""); r = a[2] }
  t && p != "" && r != "" { if (r ~ /\/tools$/ && p !~ /(^\/|\.\.)/) { print p " " r; exit } p = ""; r = "" }
' manifest.toml)"
[ -n "$row" ] || fail manifest.invalid "manifest.toml lists no tools repository" "git checkout -- manifest.toml"
tools_path="${row% *}"; tools_repo="${row#* }"
tools="${ODAP_TOOLS_DIR:-$tools_path}"

if [ ! -x "$tools/workspace/bin/odw-init" ]; then
  [ -n "${ODAP_TOOLS_DIR:-}" ] && fail tools.not_found "ODAP_TOOLS_DIR ($ODAP_TOOLS_DIR) holds no workspace/bin/odw-init" \
    "unset ODAP_TOOLS_DIR"
  url="$(printf '%s' "${ODAP_GIT_BASE:-https://github.com/}" | sed 's#/*$##')/$tools_repo.git"
  shown="$(printf '%s' "$url" | sed 's#://[^/]*@#://#')"  # what is printed: never a user or password
  if [ -n "$dry_run" ]; then
    # Nothing to plan with until tools is here: say so, and what would come first.
    echo "bootstrap.sh: would clone $shown into $tools_path, then run odw init" >&2
    if [ -n "$json" ]; then
      ws="$(pwd | sed 's/\\/\\\\/g; s/"/\\"/g')"
      printf '{"schema":"opendap.workspace-clones/v1","command":"init","workspace":"%s","dry_run":true,"items":[' "$ws"
      printf '{"path":"%s","repository":"%s","visibility":"public","status":"would-clone","detail":"%s"}]}\n' \
        "$tools_path" "$tools_repo" "$shown"
    fi
    exit 0
  fi
  if [ -e "$tools_path" ] && [ -n "$(ls -A "$tools_path" 2>/dev/null)" ]; then
    fail tools.occupied "$tools_path exists and is not a tools clone" "mv $tools_path $tools_path.old"
  fi
  mkdir -p "$(dirname "$tools_path")"
  git clone -q --recurse-submodules "$url" "$tools_path" 2>/dev/null ||
    { echo "bootstrap.sh: error tools.clone_failed: git clone $shown failed" >&2; exit 1; }
  echo "bootstrap.sh: cloned $tools_repo into $tools_path" >&2
fi

# The flags are single words or empty: unquoted, an empty one passes nothing.
# shellcheck disable=SC2086
if [ $update -eq 1 ]; then
  exec "$tools/workspace/bin/odw-update" --workspace "$PWD" --init $public_only $dry_run $json
fi
exec "$tools/workspace/bin/odw-init" --workspace "$PWD" $public_only $dry_run $json
