#!/bin/sh
# Install Unity Store for the current user (or a prefix with PREFIX=...).
# No root rights are needed to install the app itself.
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PREFIX="${PREFIX:-$HOME/.local}"
BIN_DIR="$PREFIX/bin"
APP_DIR="$PREFIX/share/unity-store"
DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}"
DESKTOP_DIR="$DATA_HOME/applications"
ICON_ROOT="$DATA_HOME/icons/hicolor"

printf 'Installing Unity Store to %s\n' "$PREFIX"
mkdir -p "$BIN_DIR" "$APP_DIR" "$DESKTOP_DIR" \
  "$ICON_ROOT/256x256/apps" "$ICON_ROOT/128x128/apps" "$ICON_ROOT/48x48/apps"

# Copy the Python package and its assets.
rm -rf "$APP_DIR/unity_store" "$APP_DIR/assets"
cp -R "$SCRIPT_DIR/unity_store" "$APP_DIR/unity_store"
cp -R "$SCRIPT_DIR/assets" "$APP_DIR/assets"
cp "$SCRIPT_DIR/unity-store" "$APP_DIR/unity-store"
chmod +x "$APP_DIR/unity-store"

# Small wrapper in $PREFIX/bin.
cat > "$BIN_DIR/unity-store" <<EOF
#!/bin/sh
exec python3 "$APP_DIR/unity-store" "\$@"
EOF
chmod +x "$BIN_DIR/unity-store"

# Desktop entry with the absolute launcher path, plus the PNG icons
# converted from unity-store.webp.
cp "$SCRIPT_DIR/assets/unity-store-256.png" "$ICON_ROOT/256x256/apps/unity-store.png"
cp "$SCRIPT_DIR/assets/unity-store-128.png" "$ICON_ROOT/128x128/apps/unity-store.png"
cp "$SCRIPT_DIR/assets/unity-store-48.png" "$ICON_ROOT/48x48/apps/unity-store.png"
sed "s|^Exec=.*|Exec=\"$BIN_DIR/unity-store\" %F|" "$SCRIPT_DIR/unity-store.desktop" \
  > "$DESKTOP_DIR/unity-store.desktop"

if command -v update-desktop-database >/dev/null 2>&1; then
  update-desktop-database "$DESKTOP_DIR" >/dev/null 2>&1 || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
  gtk-update-icon-cache -q "$DATA_HOME/icons/hicolor" >/dev/null 2>&1 || true
fi

printf 'Installed launcher: %s\n' "$BIN_DIR/unity-store"
printf 'Installed desktop entry: %s\n' "$DESKTOP_DIR/unity-store.desktop"
printf 'Installed icons: %s/{256x256,128x128,48x48}/apps/unity-store.png\n' "$ICON_ROOT"
printf '\nRun: unity-store\n'
printf 'If %s is not on your PATH, add it to PATH or use the full path above.\n' "$BIN_DIR"
