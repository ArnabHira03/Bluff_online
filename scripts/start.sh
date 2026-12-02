#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

BLUFF_PORT="${BLUFF_PORT:-8000}"
BLUFF_HOST="${BLUFF_HOST:-0.0.0.0}"
CLOUDFLARED="${CLOUDFLARED:-cloudflared}"
TUNNEL_TIMEOUT="${BLUFF_TUNNEL_TIMEOUT:-60}"
HEALTH_TIMEOUT=30
export BLUFF_PORT BLUFF_HOST

server_pid=""
tunnel_pid=""
sleep_pid=""
tmp_dir=""
cleaned=0

log() {
  printf '%s\n' "$*" >&2
}

fail() {
  log "Error: $*"
  exit 1
}

start_group() {
  if command -v setsid >/dev/null 2>&1; then
    setsid "$@" &
  else
    set -m
    "$@" &
    set +m
  fi
  last_pid=$!
}

alive() {
  [ -n "$1" ] && kill -0 "$1" 2>/dev/null
}

group_alive() {
  kill -0 -- "-$1" 2>/dev/null || kill -0 "$1" 2>/dev/null
}

stop_group() {
  local pid="$1"
  local i
  [ -n "$pid" ] || return 0
  kill -TERM -- "-$pid" 2>/dev/null || kill -TERM "$pid" 2>/dev/null || true
  for ((i = 0; i < 100; i++)); do
    group_alive "$pid" || break
    sleep 0.1
  done
  if group_alive "$pid"; then
    kill -KILL -- "-$pid" 2>/dev/null || kill -KILL "$pid" 2>/dev/null || true
  fi
  wait "$pid" 2>/dev/null || true
}

cleanup() {
  [ "$cleaned" = 1 ] && return 0
  cleaned=1
  trap '' INT TERM
  if [ -n "$sleep_pid" ]; then
    kill "$sleep_pid" 2>/dev/null || true
    wait "$sleep_pid" 2>/dev/null || true
  fi
  stop_group "$tunnel_pid"
  tunnel_pid=""
  stop_group "$server_pid"
  server_pid=""
  if [ -n "$tmp_dir" ] && [ -d "$tmp_dir" ]; then
    rm -rf "$tmp_dir"
  fi
}

on_signal() {
  log "Stopping Bluff..."
  cleanup
  exit 0
}

trap on_signal INT TERM
trap cleanup EXIT

command -v uv >/dev/null 2>&1 || fail "uv is not installed (https://docs.astral.sh/uv/)."
command -v curl >/dev/null 2>&1 || fail "curl is not installed."
if [ "${BLUFF_SKIP_BUILD:-}" != 1 ]; then
  command -v npm >/dev/null 2>&1 || fail "npm is not installed (needed to build web/; set BLUFF_SKIP_BUILD=1 to skip)."
fi

tmp_dir="$(mktemp -d "${TMPDIR:-/tmp}/bluff-start.XXXXXX")"

if [ "${BLUFF_SKIP_BUILD:-}" != 1 ]; then
  log "Building the web client..."
  if [ ! -d web/node_modules ]; then
    (cd web && npm ci) >&2 || fail "npm ci failed."
  fi
  (cd web && npm run build) >&2 || fail "npm run build failed."
fi

if (exec 3<>"/dev/tcp/127.0.0.1/$BLUFF_PORT") 2>/dev/null; then
  fail "Port $BLUFF_PORT is already in use."
fi

log "Starting the server on $BLUFF_HOST:$BLUFF_PORT..."
start_group uv run bluff
server_pid=$last_pid

health_url="http://127.0.0.1:$BLUFF_PORT/api/health"
deadline=$((SECONDS + HEALTH_TIMEOUT))
until [ "$(curl -s -o /dev/null -w '%{http_code}' --max-time 2 "$health_url" 2>/dev/null || true)" = 200 ]; do
  alive "$server_pid" || fail "The server exited during startup."
  [ "$SECONDS" -lt "$deadline" ] || fail "The server did not answer $health_url within $HEALTH_TIMEOUT s."
  sleep 0.25
done
alive "$server_pid" || fail "The server exited during startup."

app_url=""
if [ "${BLUFF_NO_TUNNEL:-}" = 1 ]; then
  app_url="unavailable (tunnel disabled)"
elif ! command -v "$CLOUDFLARED" >/dev/null 2>&1; then
  app_url="unavailable (cloudflared not found)"
else
  log "Starting the Cloudflare tunnel..."
  tunnel_log="$tmp_dir/cloudflared.log"
  : >"$tunnel_log"
  start_group "$CLOUDFLARED" tunnel --no-autoupdate --url "http://127.0.0.1:$BLUFF_PORT" >"$tunnel_log" 2>&1 </dev/null
  tunnel_pid=$last_pid
  deadline=$((SECONDS + TUNNEL_TIMEOUT))
  while :; do
    found="$(grep -Eo 'https://[A-Za-z0-9-]+\.trycloudflare\.com' "$tunnel_log" 2>/dev/null | grep -v '^https://api\.' | head -n 1 || true)"
    if [ -n "$found" ]; then
      app_url="$found"
      break
    fi
    if ! alive "$tunnel_pid"; then
      wait "$tunnel_pid" 2>/dev/null || true
      tunnel_pid=""
      app_url="unavailable (cloudflared exited)"
      break
    fi
    if [ "$SECONDS" -ge "$deadline" ]; then
      stop_group "$tunnel_pid"
      tunnel_pid=""
      app_url="unavailable (no tunnel URL after $TUNNEL_TIMEOUT s)"
      break
    fi
    alive "$server_pid" || fail "The server stopped."
    sleep 0.25
  done
fi

lan_ip=""
if command -v hostname >/dev/null 2>&1; then
  for addr in $(hostname -I 2>/dev/null || true); do
    if [[ "$addr" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]] && [[ "$addr" != 127.* ]]; then
      lan_ip="$addr"
      break
    fi
  done
fi
if [ -z "$lan_ip" ] && command -v ip >/dev/null 2>&1; then
  lan_ip="$(ip -4 route get 1.1.1.1 2>/dev/null | sed -n 's/.* src \([0-9.]*\).*/\1/p' | head -n 1 || true)"
  [[ "$lan_ip" == 127.* ]] && lan_ip=""
fi
if [ -z "$lan_ip" ] && command -v ipconfig >/dev/null 2>&1; then
  lan_ip="$(ipconfig getifaddr en0 2>/dev/null || true)"
fi

if [ -n "$lan_ip" ]; then
  lan_url="http://$lan_ip:$BLUFF_PORT"
else
  lan_url="unavailable"
fi

printf '%s\n' \
  "Bluff is running." \
  "App URL: $app_url" \
  "LAN URL: $lan_url" \
  "Local URL: http://127.0.0.1:$BLUFF_PORT" \
  "Press Ctrl+C to stop."

while :; do
  sleep 1 &
  sleep_pid=$!
  wait "$sleep_pid" 2>/dev/null || true
  sleep_pid=""
  if ! alive "$server_pid"; then
    log "The server stopped unexpectedly."
    exit 1
  fi
  if [ -n "$tunnel_pid" ] && ! alive "$tunnel_pid"; then
    wait "$tunnel_pid" 2>/dev/null || true
    tunnel_pid=""
    printf '%s\n' "Tunnel stopped; LAN URL still works."
  fi
done
