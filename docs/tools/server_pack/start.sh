#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
JAVA_BIN="${SDBF_JAVA:-${JAVA_HOME:+$JAVA_HOME/bin/}java}"
DIR="libraries/net/minecraftforge/forge/@VERSION@"
verify_file() {
    if command -v sha256sum >/dev/null 2>&1; then
        printf '%s  %s\n' "$1" "$2" | sha256sum -c - >/dev/null
    else
        printf '%s  %s\n' "$1" "$2" | shasum -a 256 -c - >/dev/null
    fi
}
"$JAVA_BIN" -Dfile.encoding=UTF-8 InstallMods.java
[ "${1:-}" != "--mods-only" ] || exit 0
INSTALLER="forge-@VERSION@-installer.jar"
if [ ! -f "$DIR/unix_args.txt" ] || [ ! -f "$DIR/forge-@VERSION@-server.jar" ] || [ ! -f "$DIR/forge-@VERSION@-universal.jar" ]; then
    echo "Installing Forge @VERSION@ with Java 21. Internet access is required."
    if [ ! -f "$INSTALLER" ]; then
        curl -fL --retry 3 --proto '=https' --proto-redir '=https' -o "$INSTALLER.part" '@URL@'
        mv "$INSTALLER.part" "$INSTALLER"
    fi
    verify_file '@SHA256@' "$INSTALLER"
    "$JAVA_BIN" -jar "$INSTALLER" --installServer .
    test -f "$DIR/forge-@VERSION@-server.jar"
fi
if [ "${1:-}" = "--install-only" ]; then exit 0; fi
exec "$JAVA_BIN" @user_jvm_args.txt "@$DIR/unix_args.txt" nogui "$@"
