#!/usr/bin/env bash
# apply.sh — install the auto-resolved Edge Pack selection (dry-run by default).
#
# Pipeline: resolve.py decides base + add-ons from hardware; this script then
# either prints the exact install command (dry-run) or, with --apply, runs it
# through the installer's tested, hardened `install` path (repo/key/HTTPS
# enforcement, debconf preseed, apt streaming, package BOM + logs).
#
# It refuses to --apply while the resolution still has tied options
# (needs_confirmation): the agent/user must settle them first with --base
# and/or --want (e.g. --want ipu to accept the IPU add-on).
#
# Usage:
#   apply.sh                      # dry-run: print the resolved install command
#   apply.sh --apply              # resolve and install (asks sudo if needed)
#   apply.sh --base base-standard --want tsn,ffmpeg --apply
#
# Exit codes: 0 ok/dry-run, 2 unsupported host, 3 needs confirmation, 1 error.
#
# SPDX-License-Identifier: MIT

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=./common.sh
. "$SCRIPT_DIR/common.sh"

APPLY=0
WANT=""
BASE=""
PASS=()

while [ $# -gt 0 ]; do
    case "$1" in
        --apply) APPLY=1; shift ;;
        --want)  WANT="$2"; PASS+=(--want "$2"); shift 2 ;;
        --want=*) WANT="${1#--want=}"; PASS+=("$1"); shift ;;
        --base)  BASE="$2"; PASS+=(--base "$2"); shift 2 ;;
        --base=*) BASE="${1#--base=}"; PASS+=("$1"); shift ;;
        -h|--help) grep '^#' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) echo "unknown flag: $1" >&2; exit 1 ;;
    esac
done

if ! edgepack_locate; then
    echo "error: could not locate the edgepack-installer source tree or binary." >&2
    echo "       Set EDGEPACK_REPO=/path/to/edge-pack, or install the edgepack-installer binary." >&2
    exit 1
fi

RESOLUTION="$(python3 "$SCRIPT_DIR/resolve.py" "${PASS[@]}")" || {
    echo "error: resolve.py failed" >&2; exit 1
}

# Extract the fields we need with python (no jq dependency).
read -r STATUS BASE_KEY ADDONS < <(
    printf '%s' "$RESOLUTION" | python3 -c '
import json, sys
d = json.load(sys.stdin)
print(d.get("status") or "error", d.get("base") or "-", " ".join(d.get("addons") or []))
'
)

case "$STATUS" in
    blocked)
        echo "This host is not supported by Edge Pack; not installing." >&2
        printf '%s\n' "$RESOLUTION" | python3 -c 'import json,sys;[print("  -",r) for r in (json.load(sys.stdin).get("reasons") or {}).values()]' >&2
        exit 2 ;;
    needs_confirmation)
        echo "The selection has choices that need confirmation before installing:" >&2
        printf '%s\n' "$RESOLUTION" | python3 -c '
import json, sys
for c in json.load(sys.stdin).get("needs_confirmation") or []:
    print(f"  - [{c[\"choice\"]}] {c[\"question\"]}", file=sys.stderr)
    print(f"      options: {\", \".join(c[\"options\"])} (suggested: {c[\"suggested\"]})", file=sys.stderr)
'
        echo "Re-run with --base <key> and/or --want <addon,...> to resolve (e.g. --want ipu to accept IPU)." >&2
        exit 3 ;;
    ready) : ;;
    *)
        echo "error: unexpected resolver status '$STATUS'" >&2; exit 1 ;;
esac

# shellcheck disable=SC2086
if [ "$APPLY" -eq 0 ]; then
    echo "Dry run — would install:"
    echo "  $(edgepack_install_cmd_string "$BASE_KEY" $ADDONS)"
    echo "Re-run with --apply to perform the installation."
    exit 0
fi

echo "Installing: base=$BASE_KEY add-ons=${ADDONS:-none}"
# shellcheck disable=SC2086
edgepack_exec_install "$BASE_KEY" $ADDONS
