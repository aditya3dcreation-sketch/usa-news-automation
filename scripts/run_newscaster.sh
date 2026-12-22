#!/usr/bin/env bash
# Start the show. The avatar server must be running and its page open.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -f .env ]; then set -a; . ./.env; set +a; fi
exec uv run --no-project --python 3.12 --with-requirements requirements.txt \
  python -m newscaster "$@"
