#!/bin/bash
# v1.0 referenced a private backup that was never part of the repository.
set -eu
cd "$(dirname "$0")/.."
echo "此入口仅检查 build/EFI，不写入磁盘分区。部署与回退请参阅 docs/04-重装与恢复.md。"
exec bash scripts/fetch-kexts.sh --check
