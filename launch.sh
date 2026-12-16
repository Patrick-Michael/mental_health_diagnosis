#!/usr/bin/env bash
set -Eeuo pipefail

app_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
applications="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
desktop_file="$applications/mh.diagnosis.desktop"

case "${1:-}" in
  --register)
    mkdir -p "$applications"
    temporary="$(mktemp "$applications/.mh.diagnosis.XXXXXX")"

    escaped_path="${app_dir//\\/\\\\}"
    escaped_path="${escaped_path//\"/\\\"}"

    cat > "$temporary" <<EOF
[Desktop Entry]
Type=Application
Name=Mental Health Diagnosis
Comment=Local rule-based symptom classification demonstration
Exec=/usr/bin/bash "$escaped_path/launch.sh"
Icon=applications-science
Terminal=false
Categories=Education;Science;
X-MentalHealthDiagnosis-Plugin=mh.diagnosis
EOF

    mv -f -- "$temporary" "$desktop_file"
    exit 0
    ;;

  --unregister)
    if [[ -f "$desktop_file" ]] &&
       grep -Fxq 'X-MentalHealthDiagnosis-Plugin=mh.diagnosis' "$desktop_file"; then
      rm -f -- "$desktop_file"
    fi
    exit 0
    ;;

  "") ;;
  *)
    printf 'Unknown option: %s\n' "$1" >&2
    exit 2
    ;;
esac

runtime="${XDG_RUNTIME_DIR:-/tmp}"
state="${XDG_STATE_HOME:-$HOME/.local/state}/mental-health-diagnosis"
mkdir -p "$state"
log="$state/launch.log"

notify_error() {
    printf 'Error: %s\n' "$1" >> "$log"
    command -v notify-send >/dev/null 2>&1 &&
        notify-send "Mental Health Diagnosis" "$1" || true
    exit 1
}

# One application instance at a time.
exec 9>"$runtime/mental-health-diagnosis.$UID.lock"
flock -n 9 || exit 0
: > "$log"

ollama_pid=""
api_pid=""
profile=""

cleanup() {
    trap - EXIT

    if [[ -n "$api_pid" ]]; then
        kill "$api_pid" 2>/dev/null || true
        wait "$api_pid" 2>/dev/null || true
    fi

    if [[ -n "$ollama_pid" ]]; then
        kill "$ollama_pid" 2>/dev/null || true
        wait "$ollama_pid" 2>/dev/null || true
    fi

    if [[ -n "$profile" ]]; then
        rm -rf -- "$profile"
    fi
}

trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

# Verify dependencies and compiled frontend.
for program in python ollama chromium curl flock; do
    command -v "$program" >/dev/null 2>&1 ||
        notify_error "Missing dependency: $program"
done

[[ -f "$app_dir/dist/index.html" ]] ||
    notify_error "Observable build missing (dist/index.html)."

python -B -c 'import fastapi, pydantic, requests, uvicorn' 2>>"$log" ||
    notify_error "Python dependencies missing."

# Start Ollama only if necessary.
export OLLAMA_HOST=127.0.0.1:11434

if ! curl -fsS --max-time 2 \
    http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then

    ollama serve >>"$log" 2>&1 &
    ollama_pid=$!

    for ((i=0; i<60; i++)); do
        curl -fsS --max-time 1 \
            http://127.0.0.1:11434/api/tags >/dev/null 2>&1 && break

        kill -0 "$ollama_pid" 2>/dev/null ||
            notify_error "Ollama failed to start."

        sleep 0.5
    done

    curl -fsS --max-time 2 \
        http://127.0.0.1:11434/api/tags >/dev/null 2>&1 ||
        notify_error "Ollama did not become ready."
fi

# Ensure the required model is installed.
if ! ollama show llama3.2:3b >/dev/null 2>&1; then
    command -v notify-send >/dev/null 2>&1 &&
        notify-send "Mental Health Diagnosis" \
        "Downloading required Ollama model…" || true

    ollama pull llama3.2:3b >>"$log" 2>&1 ||
        notify_error "Model download failed."
fi

# Start FastAPI, which serves Observable.
cd "$app_dir"

python -B -m uvicorn api:app \
    --host 127.0.0.1 \
    --port 8765 >>"$log" 2>&1 &

api_pid=$!

for ((i=0; i<60; i++)); do
    curl -fsS --max-time 1 \
        http://127.0.0.1:8765/model/status >/dev/null 2>&1 && break

    kill -0 "$api_pid" 2>/dev/null ||
        notify_error "Application server failed to start."

    sleep 0.25
done

curl -fsS --max-time 2 \
    http://127.0.0.1:8765/model/status >/dev/null 2>&1 ||
    notify_error "Application server did not become ready."

# Open as a standalone desktop application.
profile="$(mktemp -d "$runtime/mental-health-browser.XXXXXX")"

chromium \
    --no-first-run \
    --no-default-browser-check \
    --disable-background-mode \
    --user-data-dir="$profile" \
    --app=http://127.0.0.1:8765 >>"$log" 2>&1