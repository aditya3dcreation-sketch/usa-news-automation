#!/usr/bin/env bash
# Start the avatar server on http://localhost:12393
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -f .env ]; then set -a; . ./.env; set +a; fi
cd vendor/Open-LLM-VTuber
exec uv run run_server.py "$@"
