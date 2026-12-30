#!/bin/bash
# Explicitly target the XMA1901 built-in line input, regardless of the default.
set -euo pipefail
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
clang -fobjc-arc -framework Foundation -framework CoreAudio -framework AudioToolbox \
      -framework AVFoundation linecheck.m -o "$tmp/linecheck"
python3 testline.py "$tmp/linecheck"
