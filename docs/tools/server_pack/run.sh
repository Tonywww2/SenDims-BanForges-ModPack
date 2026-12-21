#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
JAVA_BIN="${SDBF_JAVA:-java}"
echo "[SDBF] Starting Minecraft. Wait for the server's Done message."
"$JAVA_BIN" -Xmx64m -XX:+UseSerialGC -XX:TieredStopAtLevel=1 StartupProgress.java &
exec "$JAVA_BIN" @user_jvm_args.txt @libraries/net/minecraftforge/forge/@VERSION@/unix_args.txt nogui "$@"
