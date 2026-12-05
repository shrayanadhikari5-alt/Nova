#!/bin/sh

set -e

INSTALL_DIR="$HOME/.local/bin"

echo "Installing NOVA..."

mkdir -p "$INSTALL_DIR"

SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"

if [ ! -f "$SCRIPT_DIR/nova" ]; then
    echo "NOVA executable not found!"
    exit 1
fi

cp "$SCRIPT_DIR/nova" "$INSTALL_DIR/nova"
chmod +x "$INSTALL_DIR/nova"

echo "NOVA installed successfully!"
echo "Run it using: nova"
echo "Make sure $INSTALL_DIR is in your PATH."
