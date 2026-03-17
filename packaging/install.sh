#!/bin/bash
# Generic Linux installer for custom EDID firmware.
# Usage: sudo ./install.sh [--connector HDMI-A-1] [--edid path/to/edid.bin]
set -euo pipefail

CONNECTOR="${1:-HDMI-A-1}"
EDID="${2:-$(dirname "$0")/../edids/current/new_edid.bin}"
DEST="/lib/firmware/new_edid.bin"

if [ ! -f "$EDID" ]; then
  echo "EDID file not found: $EDID" >&2
  exit 1
fi

echo "Installing EDID to $DEST"
cp "$EDID" "$DEST"
chmod 644 "$DEST"

KARG="drm.edid_firmware=${CONNECTOR}:new_edid.bin"
echo ""
echo "EDID installed. Add this to your kernel command line:"
echo "  $KARG"
echo ""
echo "Methods by distro:"
echo "  Fedora Atomic:  sudo rpm-ostree kargs --append=\"$KARG\""
echo "  GRUB:           Add to GRUB_CMDLINE_LINUX_DEFAULT in /etc/default/grub, then update-grub"
echo "  systemd-boot:   Add to /boot/loader/entries/*.conf"
echo ""
echo "Then reboot."
