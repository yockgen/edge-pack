# common.sh — shared helpers for the Edge Pack install skill (sourced, not run).
#
# Locates the edgepack-installer so the skill works both from inside the repo
# and from a copied-out skill dir (~/.claude/skills/...). Mirrors the detection
# order used by scripts/_bootstrap.py.
#
# SPDX-License-Identifier: MIT

# shellcheck shell=bash

EP_BIN=""   # path to an installed `edgepack-installer` binary, if found
EP_DIR=""   # path to the edgepack-installer source tree, if found

_ep_is_installer_dir() {
    [ -d "$1/edgepack_shared" ] && [ -d "$1/tui" ]
}

_ep_walk_up() {
    # Echo the first ancestor of $1 that contains edgepack-installer/ (or is it).
    local cur; cur="$(cd "$1" 2>/dev/null && pwd)" || return 1
    while [ -n "$cur" ]; do
        if _ep_is_installer_dir "$cur/edgepack-installer"; then echo "$cur/edgepack-installer"; return 0; fi
        if _ep_is_installer_dir "$cur"; then echo "$cur"; return 0; fi
        [ "$cur" = "/" ] && break
        cur="$(dirname "$cur")"
    done
    return 1
}

edgepack_locate() {
    # Populate EP_BIN and/or EP_DIR. Returns 0 if at least one is usable.
    local script_dir; script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

    if [ -n "${EDGEPACK_INSTALLER_DIR:-}" ] && _ep_is_installer_dir "$EDGEPACK_INSTALLER_DIR"; then
        EP_DIR="$(cd "$EDGEPACK_INSTALLER_DIR" && pwd)"
    elif [ -n "${EDGEPACK_REPO:-}" ] && _ep_is_installer_dir "$EDGEPACK_REPO/edgepack-installer"; then
        EP_DIR="$(cd "$EDGEPACK_REPO/edgepack-installer" && pwd)"
    else
        EP_DIR="$(_ep_walk_up "$script_dir" || true)"
        [ -z "$EP_DIR" ] && EP_DIR="$(_ep_walk_up "$PWD" || true)"
    fi

    if [ -n "${EDGEPACK_BIN:-}" ] && [ -x "$EDGEPACK_BIN" ]; then
        EP_BIN="$EDGEPACK_BIN"
    elif command -v edgepack-installer >/dev/null 2>&1; then
        EP_BIN="$(command -v edgepack-installer)"
    fi

    [ -n "$EP_BIN" ] || [ -n "$EP_DIR" ]
}

edgepack_install_cmd_string() {
    # Echo a human-readable command for a given base + add-ons (dry-run display).
    local base="$1"; shift
    if [ -n "$EP_BIN" ]; then
        echo "sudo $EP_BIN install $base $*"
    elif [ -n "$EP_DIR" ]; then
        echo "sudo python3 -m tui install $base $*   # run from $EP_DIR"
    else
        echo "edgepack-installer install $base $*"
    fi
}

edgepack_exec_install() {
    # Actually run the install. base=$1, rest=add-ons. Elevates with sudo when
    # not already root. Reuses the installer's tested unattended `install` path.
    local base="$1"; shift
    local sudo_prefix=""
    if [ "$(id -u)" -ne 0 ]; then
        if command -v sudo >/dev/null 2>&1; then sudo_prefix="sudo"; else
            echo "error: root privileges required and sudo not found" >&2; return 1
        fi
    fi
    if [ -n "$EP_BIN" ]; then
        # shellcheck disable=SC2086
        $sudo_prefix "$EP_BIN" install "$base" "$@"
    elif [ -n "$EP_DIR" ]; then
        # shellcheck disable=SC2086
        ( cd "$EP_DIR" && $sudo_prefix python3 -m tui install "$base" "$@" )
    else
        echo "error: could not locate edgepack-installer (set EDGEPACK_REPO)" >&2
        return 1
    fi
}
