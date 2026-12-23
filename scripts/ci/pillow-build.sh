#!/usr/bin/env bash
set -euo pipefail
if ! test -f /usr/include/jpeglib.h || ! test -f /usr/include/zlib.h || ! test -f /usr/include/freetype2/ft2build.h; then
  sudo apt-get update -qq
  sudo apt-get install -y --no-install-recommends libjpeg-dev zlib1g-dev libfreetype-dev
fi
