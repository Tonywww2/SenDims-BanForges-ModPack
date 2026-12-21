#!/bin/sh
set -eu
dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
java_bin="${SDBF_JAVA:-${JAVA_HOME:+$JAVA_HOME/bin/}java}"
exec "$java_bin" -jar "$dir/install.jar" "$@"
