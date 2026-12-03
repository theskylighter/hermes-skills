#!/bin/bash
# conditional-gate-wrapper.sh — skeleton for a systemd user daemon that only
# runs its payload when a machine condition is met.
#
# Place OUTSIDE any git repo you intend to keep upstream-clean, e.g.
# ~/.local/bin/<name>.sh, and point the unit's ExecStart at it via a drop-in.
#
#   ~/.config/systemd/user/<unit>.service.d/override.conf:
#     [Service]
#     ExecStart=
#     ExecStart=/bin/bash %h/.local/bin/<name>.sh
#
# Key properties of this skeleton:
#   - project root overridable, so a moved repo does not kill the service
#   - fails loudly when the payload is missing
#   - polls internally instead of exiting and relying on Restart=always
#   - --check and DRY_RUN modes for side-effect-free testing
#   - rotates its own log

set -uo pipefail

CONFIG_FILE="${GATE_CONFIG:-${XDG_CONFIG_HOME:-$HOME/.config}/<name>-allowed-values}"
PROJECT_ROOT="${GATE_PROJECT_ROOT:-/path/to/repo}"
PAYLOAD_SH="${PROJECT_ROOT}/<payload>.sh"
GATE_LOG="${PROJECT_ROOT}/log/gate.log"
POLL_SLEEP="${GATE_POLL_SLEEP:-30}"
MAX_LOG_BYTES="${GATE_MAX_LOG_BYTES:-1048576}"   # 1 MiB

# --- fail loudly on a missing payload -------------------------------------
if [ ! -f "$PAYLOAD_SH" ]; then
    echo "gate: FATAL - payload not found at $PAYLOAD_SH" >&2
    echo "gate: set GATE_PROJECT_ROOT to the repo root" >&2
    exit 1
fi

# --- read the condition ---------------------------------------------------
# Example: active NetworkManager SSID. See references/condition-providers.md
# for other providers and for nmcli escaping rules.
current_value() {
    nmcli -t -f active,ssid dev wifi 2>/dev/null \
        | grep '^yes:' \
        | cut -d: -f2- \
        | head -n1 \
        | sed -e 's/\\:/:/g' -e 's/\\\\/\\/g'
}

# --- exact-match against the allowlist ------------------------------------
is_allowed() {
    local value="$1"
    [ -n "$value" ] || return 1
    [ -f "$CONFIG_FILE" ] || return 1
    grep -Fxq -- "$value" < <(
        grep -v '^[[:space:]]*#' "$CONFIG_FILE" \
            | sed 's/^[[:space:]]*//;s/[[:space:]]*$//' \
            | grep -v '^$'
    )
}

# --- size-capped logging --------------------------------------------------
gate_log() {
    local msg="$1"
    mkdir -p "$(dirname "$GATE_LOG")"
    if [ -f "$GATE_LOG" ]; then
        local size
        size=$(stat -c %s "$GATE_LOG" 2>/dev/null || echo 0)
        if [ "$size" -gt "$MAX_LOG_BYTES" ]; then
            mv -f "$GATE_LOG" "${GATE_LOG}.1"
        fi
    fi
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $msg" >> "$GATE_LOG"
}

CUR="$(current_value)"

# --- side-effect-free inspection -----------------------------------------
if [ "${1:-}" = "--check" ]; then
    echo "current_value=${CUR:-<none>}"
    echo "config=${CONFIG_FILE}"
    echo "project_root=${PROJECT_ROOT}"
    if is_allowed "$CUR"; then echo "verdict=WOULD_RUN"; else echo "verdict=WOULD_IDLE"; fi
    exit 0
fi

if [ "${DRY_RUN:-0}" = "1" ]; then
    if is_allowed "$CUR"; then echo "WOULD_RUN value=$CUR"; else echo "WOULD_IDLE value=${CUR:-<none>}"; fi
    exit 0
fi

# --- poll loop: stay resident, do not rely on systemd restarts -------------
while true; do
    CUR="$(current_value)"
    if is_allowed "$CUR"; then
        gate_log "ALLOWED on '${CUR}' -> starting payload"
        exec /bin/bash "$PAYLOAD_SH"
    fi
    gate_log "IDLE on '${CUR:-<none>}' (not allowed), sleeping ${POLL_SLEEP}s"
    sleep "$POLL_SLEEP"
done
