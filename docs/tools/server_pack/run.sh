#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
exec "${SDBF_JAVA:-java}" @user_jvm_args.txt @libraries/net/minecraftforge/forge/@VERSION@/unix_args.txt nogui "$@"
