#!/bin/bash
# Only build a local copy. No EFI partition or NVRAM access.
set -euo pipefail
cd "$(dirname "$0")/.."
exec python3 scripts/prepare.py "$@"
