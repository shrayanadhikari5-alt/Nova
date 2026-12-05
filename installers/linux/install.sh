#!/bin/sh

set -e

INSTALL_DIR="$HOME/.local/bin"

echo "Installing NOVA..."

mkdir -p "$INSTALL_DIR"

SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
PROJECT_DIR="$(dirname "$(dirname "$SCRIPT_DIR")")"

cp "$PROJECT_DIR/release/linux/nova" "$INSTALL_DIR/nova"
chmod +x "$INSTALL_DIR/nova"

echo "NOVA installed successfully!"
echo "Run it using: nova"
echo "Make sure $INSTALL_DIR is in your PATH."
