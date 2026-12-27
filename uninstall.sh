#!/usr/bin/env bash
# Uninstaller for JLF-SET — removes installed files and the `jlf-set` command.

set -e

USER_MODE=0
for arg in "$@"; do
    case "$arg" in
        --user) USER_MODE=1 ;;
    esac
done

if [ "$USER_MODE" -eq 1 ]; then
    INSTALL_DIR="$HOME/.local/share/jlf-set"
    BIN_PATH="$HOME/.local/bin/jlf-set"
    SUDO=""
else
    INSTALL_DIR="/opt/jlf-set"
    BIN_PATH="/usr/local/bin/jlf-set"
    if [ "$(id -u)" -eq 0 ]; then
        SUDO=""
    elif command -v sudo >/dev/null 2>&1; then
        SUDO="sudo"
    else
        echo "[!] Root privileges required to remove $INSTALL_DIR (or pass --user for user install)."
        exit 1
    fi
fi

$SUDO rm -f "$BIN_PATH"
$SUDO rm -rf "$INSTALL_DIR"

echo "[+] JLF-SET has been uninstalled (command and program files removed)."
echo "    Any demo outputs previously saved in your ./output folders are left untouched."
