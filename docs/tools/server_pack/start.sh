#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
JAVA_BIN="${SDBF_JAVA:-${JAVA_HOME:+$JAVA_HOME/bin/}java}"
DIR="libraries/net/minecraftforge/forge/@VERSION@"
SETUP=unix
[ "${1:-}" != "--mods-only" ] || SETUP=--mods-only
echo "[SDBF 1/4] Checking the mod list and local files..."
"$JAVA_BIN" -Dfile.encoding=UTF-8 InstallMods.java "$SETUP"
[ "${1:-}" != "--mods-only" ] || exit 0
if [ "${1:-}" = "--install-only" ]; then
    echo "[SDBF] Installation complete. Server not started."
    exit 0
fi
echo "[SDBF 4/4] Starting Minecraft. Wait for the server's Done message."
"$JAVA_BIN" -Xmx64m -XX:+UseSerialGC -XX:TieredStopAtLevel=1 StartupProgress.java &
exec "$JAVA_BIN" @user_jvm_args.txt "@$DIR/unix_args.txt" nogui "$@"
