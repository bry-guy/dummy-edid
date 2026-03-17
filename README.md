# dummy-edid

Custom EDID generator for HDMI dummy plugs used with headless game streaming
(Sunshine/Moonlight).

## Problem

HDMI dummy plugs ship with limited EDIDs that don't advertise all the
resolutions your streaming clients need. Manually hex-editing EDID binaries is
tedious and error-prone. This tool generates correct EDID binaries
programmatically from a plug profile and a list of desired display modes.

## Status

**Early development.** The current EDID binary (`edids/current/new_edid.bin`)
was hand-built and is in production use. The Python generator is planned.

### What works today

- Hand-built 256-byte EDID (Base + CTA-861 extension) for an HDMI 2.0 dummy plug
- Modes: 4K@60, 4096x2160@60, 2880x1800@60, 2560x1600@60, 2560x1440@60,
  1920x1080@120/60, 1280x800@90, and many more
- HDR Static Metadata with ~993 cd/m² max luminance
- Installed on Fedora Atomic (Bazzite) via `rpm-ostree` with a local RPM
- Kernel override via `drm.edid_firmware=HDMI-A-1:new_edid.bin`

### Planned

- Python CLI tool to generate EDIDs from plug profiles + resolution lists
- Support for HDMI 2.0 and 2.1 dummy plugs
- RPM and generic Linux installation methods
- See `docs/plan.md` for details

## Current EDID

The production EDID is at `edids/current/new_edid.bin`. Decode it with:

```bash
edid-decode edids/current/new_edid.bin
```

## Installation (manual, current method)

### Fedora Atomic (Bazzite, Kinoite, etc.)

```bash
# Build RPM
rpmbuild -ba packaging/rpm/custom-edid.spec

# Install as layered package
sudo rpm-ostree install ~/rpmbuild/RPMS/x86_64/custom-edid-*.rpm

# Set kernel arg to use the EDID
sudo rpm-ostree kargs --append="drm.edid_firmware=HDMI-A-1:new_edid.bin"

# Reboot
sudo reboot
```

### Generic Linux

```bash
sudo cp edids/current/new_edid.bin /lib/firmware/new_edid.bin

# Add to kernel cmdline (method varies by distro):
# drm.edid_firmware=HDMI-A-1:new_edid.bin

sudo reboot
```

## Dummy Plug

Currently tested with: [HDMI 2.0 Dummy Plug (Amazon B0C174243H)](https://www.amazon.com/dp/B0C174243H)

- Max TMDS: 600 MHz (HDMI 2.0 with SCDC)
- Max resolution: 4096x2160@60 (RGB), 3840x2160@60 (RGB)
- Supports HDR static metadata, 10-bit 4:2:0

## License

MIT
