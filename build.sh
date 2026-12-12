#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p out
"${CLEVER:-clever}" c src/main.clvr --exe --release -o out/cleverquery
