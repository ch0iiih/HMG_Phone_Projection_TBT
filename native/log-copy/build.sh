#!/bin/sh
set -eu
cd "$(dirname "$0")"
: "${TBT_ZIG:=zig}"
"$TBT_ZIG" cc -target arm-linux-musleabi -Os -static -s log-copy.c -o ../prebuilt/tbt-log-copy
