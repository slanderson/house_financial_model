#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEPLOY_DIR="${DEPLOY_DIR:-/var/www/housingmodel}"

python3 "$SCRIPT_DIR/build.py"

if [[ ! -d "$DEPLOY_DIR" ]]; then
  echo "Error: deploy directory $DEPLOY_DIR does not exist." >&2
  exit 1
fi

install -m 644 "$SCRIPT_DIR/index.html" "$DEPLOY_DIR/index.html"
echo "Deployed $SCRIPT_DIR/index.html -> $DEPLOY_DIR/index.html"
