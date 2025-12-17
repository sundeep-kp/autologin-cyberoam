#!/bin/bash

# ------------------ PATHS ------------------
BASE="$HOME/.local/share/autologinc"
CONFIG="$HOME/.cyberoam.conf"
STATE="$BASE/state"
LOG="$BASE/logs/autologin.log"
PAUSE_FLAG="$BASE/paused"

mkdir -p "$BASE/logs"

# write initial state immediately
echo "INITIALIZING" > "$STATE"

# ------------------ UTIL ------------------
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "$LOG"
}

check_internet() {
    ping -c1 -W2 8.8.8.8 >/dev/null 2>&1
}

login() {
    curl -s -X POST "$PORTAL" \
        -d "mode=191&username=$USER&password=$PASS&producttype=0" \
        >> "$LOG"
    return $?
}


# ------------------ CONFIG LOAD ------------------
if [ ! -f "$CONFIG" ]; then
    echo "NO_CONFIG" > "$STATE"
    log "Config missing. Waiting."
    sleep infinity
fi

# shellcheck disable=SC1090
source "$CONFIG"

if [ -z "$PORTAL" ] || [ -z "$USER" ] || [ -z "$PASS" ]; then
    echo "BAD_CONFIG" > "$STATE"
    log "Config invalid or incomplete."
    sleep infinity
fi

echo "OK" > "$STATE"
log "Daemon started successfully."

# ------------------ MAIN LOOP ------------------
FAILS=0
MAX_FAILS=5

while true; do
    # -------- PAUSE HANDLING --------
    if [ -f "$PAUSE_FLAG" ]; then
        echo "PAUSED" > "$STATE"
        sleep 2
        continue
    fi
    # -------------------------------

    if check_internet; then
        echo "OK" > "$STATE"
        FAILS=0
        sleep 5
        continue
    fi

    log "Internet down. Attempting login."
    login
CURL_RC=$?
sleep 3

if check_internet; then
    echo "OK" > "$STATE"
    FAILS=0
else
    if [ "$CURL_RC" -ne 0 ]; then
        echo "NET_DOWN" > "$STATE"
        FAILS=0
    else
        FAILS=$((FAILS + 1))
    fi
fi


if [ "$FAILS" -ge "$MAX_FAILS" ]; then
    echo "AUTH_FAILED" > "$STATE"
    log "Authentication rejected by portal."
    sleep infinity
fi

done
