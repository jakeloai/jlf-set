#!/usr/bin/env bash
# JLF-SET — JLF Social Engineering Toolkit
# Installer: installs JLF-SET so it can be launched from anywhere with: jlf-set
#
# DEMO & EDUCATIONAL USE ONLY.

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
USER_MODE=0

for arg in "$@"; do
    case "$arg" in
        --user)
            USER_MODE=1
            ;;
        -h|--help)
            echo "Usage: ./install.sh [--user]"
            echo "  Default (system-wide): installs to /opt/jlf-set and /usr/local/bin/jlf-set (uses sudo if not root)"
            echo "  --user: installs to ~/.local/share/jlf-set and ~/.local/bin/jlf-set (no sudo needed)"
            exit 0
            ;;
    esac
done

if ! command -v python3 >/dev/null 2>&1; then
    echo "[!] python3 not found. Please install Python 3 first (e.g. sudo apt install python3)."
    exit 1
fi

for required in jlf-set.py engine.py data/scenarios.json data/psychology.json data/demos.json; do
    if [ ! -f "$SCRIPT_DIR/$required" ]; then
        echo "[!] Missing required file: $required — run this installer from inside the extracted jlf-set folder."
        exit 1
    fi
done

echo "=============================================================="
echo "  JLF-SET — JLF Social Engineering Toolkit Installer"
echo "  DEMO & EDUCATIONAL USE ONLY — do NOT use to attack anyone."
echo "=============================================================="

if [ "$USER_MODE" -eq 1 ]; then
    INSTALL_DIR="$HOME/.local/share/jlf-set"
    BIN_DIR="$HOME/.local/bin"
    BIN_PATH="$BIN_DIR/jlf-set"
    SUDO=""
else
    INSTALL_DIR="/opt/jlf-set"
    BIN_DIR="/usr/local/bin"
    BIN_PATH="$BIN_DIR/jlf-set"
    if [ "$(id -u)" -eq 0 ]; then
        SUDO=""
    elif command -v sudo >/dev/null 2>&1; then
        SUDO="sudo"
    else
        echo "[!] Root privileges needed for system install and sudo not found."
        echo "    Re-run as root, or use user-only install: ./install.sh --user"
        exit 1
    fi
fi

$SUDO mkdir -p "$INSTALL_DIR" "$BIN_DIR"
$SUDO rm -rf "$INSTALL_DIR/data"
$SUDO cp -r "$SCRIPT_DIR/data" "$INSTALL_DIR/data"
$SUDO cp "$SCRIPT_DIR/jlf-set.py" "$INSTALL_DIR/jlf-set.py"
$SUDO cp "$SCRIPT_DIR/engine.py" "$INSTALL_DIR/engine.py"
if [ -f "$SCRIPT_DIR/README.md" ]; then
    $SUDO cp "$SCRIPT_DIR/README.md" "$INSTALL_DIR/README.md"
fi

$SUDO chmod 755 "$INSTALL_DIR/jlf-set.py"
$SUDO chmod 644 "$INSTALL_DIR/engine.py"
$SUDO chmod -R a+rX "$INSTALL_DIR/data"

# Create launcher wrapper so `jlf-set` works from any working directory
$SUDO tee "$BIN_PATH" >/dev/null <<EOF
#!/usr/bin/env bash
# Launcher for JLF-SET — JLF Social Engineering Toolkit
exec python3 "$INSTALL_DIR/jlf-set.py" "\$@"
EOF
$SUDO chmod 755 "$BIN_PATH"

# Verify installation
if ! "$BIN_PATH" --list-presets >/dev/null 2>&1; then
    echo "[!] Installation verification failed when running $BIN_PATH --list-presets"
    exit 1
fi

echo ""
echo "[+] JLF-SET installed successfully!"
echo "    Files:    $INSTALL_DIR"
echo "    Launcher: $BIN_PATH"
echo ""

if ! command -v jlf-set >/dev/null 2>&1; then
    case ":$PATH:" in
        *":$BIN_DIR:"*) ;;
        *)
            echo "[!] Note: $BIN_DIR is not currently in your PATH."
            echo "    Add it for your shell with:"
            echo "    export PATH=\"$BIN_DIR:\$PATH\""
            echo "    (Or just run it directly via: $BIN_PATH)"
            ;;
    esac
fi

echo "Run from ANY directory by typing:"
echo ""
echo "    jlf-set"
echo ""
echo "Generated demo files are saved to ./output/ under your current working directory."
echo ""
