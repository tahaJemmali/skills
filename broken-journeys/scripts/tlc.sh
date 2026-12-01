#!/usr/bin/env bash
# Run the TLC model checker on one TLA+ spec.
#
#   tlc.sh path/to/Spec.tla [path/to/Config.cfg] [extra TLC flags...]
#
# The config defaults to Spec.cfg next to the spec. The TLA+ tools jar is downloaded once
# (pinned release, checksum verified) into ~/.cache/tla and reused. TLC's scratch files go
# to a temp dir, so nothing is left beside the spec.
#
# Exit code is TLC's own: 0 = no error found, 12 = an invariant was violated,
# 11 = deadlock, 150 = the spec does not parse. For anything else, read the message.
set -euo pipefail

VERSION="v1.7.4"
SHA256="936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88"
CACHE="${TLA_TOOLS_DIR:-${XDG_CACHE_HOME:-$HOME/.cache}/tla}"
JAR="$CACHE/tla2tools-$VERSION.jar"

if [ $# -lt 1 ]; then
  echo "usage: tlc.sh path/to/Spec.tla [path/to/Config.cfg] [extra TLC flags...]" >&2
  exit 2
fi
if ! command -v java >/dev/null 2>&1; then
  echo "java not found. TLC needs a JDK 11 or newer (macOS: brew install openjdk). Ask the user before installing." >&2
  exit 127
fi

sha() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | cut -d' ' -f1; else shasum -a 256 "$1" | cut -d' ' -f1; fi; }

if [ ! -f "$JAR" ]; then
  mkdir -p "$CACHE"
  echo "downloading TLA+ tools $VERSION to $JAR" >&2
  curl -fsSL -o "$JAR.tmp" "https://github.com/tlaplus/tlaplus/releases/download/$VERSION/tla2tools.jar"
  got="$(sha "$JAR.tmp")"
  if [ "$got" != "$SHA256" ]; then
    rm -f "$JAR.tmp"
    echo "checksum mismatch for tla2tools.jar ($got), refusing to run it" >&2
    exit 1
  fi
  mv "$JAR.tmp" "$JAR"
fi

spec="$1"; shift
dir="$(cd "$(dirname "$spec")" && pwd)"
mod="$(basename "$spec" .tla)"
cfg="$dir/$mod.cfg"
if [ $# -gt 0 ] && [ "${1%.cfg}" != "$1" ]; then
  cfg="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; shift
fi

meta="$(mktemp -d)"
trap 'rm -rf "$meta"' EXIT
cd "$dir"
java -XX:+UseParallelGC -cp "$JAR" tlc2.TLC -config "$cfg" -metadir "$meta" -workers "${TLC_WORKERS:-auto}" "$@" "$mod.tla"
