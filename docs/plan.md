# dummy-edid: Python EDID Generator Plan

## Goal

Replace hand-hex-editing of EDID binaries with a Python CLI tool that
generates correct EDID files from a plug profile and a list of desired
display modes.

## Architecture

```
dummy-edid/
├── src/dummy_edid/
│   ├── cli.py              # CLI entry point (click or argparse)
│   ├── edid.py             # Base EDID block builder (Block 0, 128 bytes)
│   ├── cta861.py           # CTA-861 extension block builder (Block 1)
│   ├── dtd.py              # Detailed Timing Descriptor generator
│   │                         Input: WxH@R → Output: 18-byte DTD
│   │                         Uses CVT/GTF timing formulas
│   ├── hdmi.py             # HDMI + HDMI Forum vendor-specific data blocks
│   ├── hdr.py              # HDR Static Metadata data block
│   ├── vic.py              # VIC (Video Identification Code) lookup table
│   └── profiles/           # TOML plug profiles
│       ├── hdmi20_4k.toml  # Current plug (B0C174243H)
│       └── hdmi21_8k.toml  # Future HDMI 2.1 plug
├── packaging/
│   ├── rpm/                # Fedora Atomic RPM spec
│   └── install.sh          # Generic Linux installer
├── edids/                  # Generated .bin outputs
│   └── current/            # Currently deployed EDID
└── pyproject.toml          # pip-installable package
```

## Plug Profiles (TOML)

Profiles describe the physical capabilities of the dummy plug hardware.
The generator validates that requested modes fit within these limits.

```toml
# profiles/hdmi20_4k.toml
[plug]
name = "HDMI 2.0 4K Dummy Plug"
amazon_asin = "B0C174243H"
hdmi_version = "2.0"
max_tmds_mhz = 600           # HDMI 2.0 with SCDC
scdc = true

[manufacturer]
code = "IDV"                  # 3-letter PNPID from original plug
model = 60689
serial = 19201080

[capabilities]
max_bpc = 12                  # bits per color channel
ycbcr444 = true
ycbcr422 = true
ycbcr420 = true               # required for 4K@60 on HDMI 2.0
audio = true
audio_channels = 2
audio_sample_rates = [48000, 44100, 32000]

[hdr]
enabled = true
eotf = ["sdr", "hdr", "st2084"]
max_luminance_cdm2 = 1000     # peak brightness
max_frame_avg_cdm2 = 700      # frame average
min_luminance_cdm2 = 0.2      # minimum
```

```toml
# profiles/hdmi21_8k.toml
[plug]
name = "HDMI 2.1 8K Dummy Plug"
hdmi_version = "2.1"
max_tmds_mhz = 1200          # HDMI 2.1 FRL
scdc = true
frl_rate = 12                 # 12 Gbps per lane × 4 lanes = 48 Gbps

[capabilities]
max_bpc = 16
ycbcr444 = true
ycbcr422 = true
ycbcr420 = true
# ... etc
```

## CLI Interface

```bash
# Generate EDID from profile + mode list
dummy-edid generate \
  --profile profiles/hdmi20_4k.toml \
  --modes "3840x2160@60,2560x1440@60,1920x1080@120,1920x1080@60,2880x1800@60,5120x2880@60" \
  --hdr \
  --output edids/custom.bin

# Validate an existing EDID
dummy-edid validate edids/current/new_edid.bin

# Decode (wrapper around edid-decode with human-friendly output)
dummy-edid decode edids/current/new_edid.bin

# Install to system
sudo dummy-edid install --method=firmware --connector=HDMI-A-1 edids/custom.bin
sudo dummy-edid install --method=rpm edids/custom.bin

# List supported modes for a profile
dummy-edid modes --profile profiles/hdmi20_4k.toml
```

## EDID Binary Layout

### Block 0: Base EDID (128 bytes)

| Offset | Size | Content |
|--------|------|---------|
| 0-7    | 8    | Header (00 FF FF FF FF FF FF 00) |
| 8-17   | 10   | Manufacturer, model, serial |
| 18-19  | 2    | Manufacture date |
| 20-24  | 5    | EDID version, display params |
| 25-34  | 10   | Color characteristics |
| 35-37  | 3    | Established timings |
| 38-53  | 16   | Standard timings (8 × 2 bytes) |
| 54-125 | 72   | 4 × DTD (18 bytes each) |
| 126    | 1    | Extension block count |
| 127    | 1    | Checksum |

### Block 1: CTA-861 Extension (128 bytes)

| Offset | Size | Content |
|--------|------|---------|
| 0      | 1    | Tag (0x02) |
| 1      | 1    | Revision (0x03) |
| 2      | 1    | DTD offset |
| 3      | 1    | Flags (audio, YCbCr support) |
| 4-N    | var  | Data blocks (VDB, ADB, VSDB, etc.) |
| N-124  | var  | DTDs (up to 3 more) |
| 125-126| var  | Padding |
| 127    | 1    | Checksum |

### DTD Format (18 bytes)

Generated from resolution + refresh rate using CVT timing formulas:
- Pixel clock, horizontal/vertical active, blanking, sync, porch
- The `dtd.py` module implements the CVT 1.2 reduced blanking formula

## Bandwidth Validation

The generator validates each requested mode against the plug's max TMDS:

```
pixel_clock_mhz = h_total × v_total × refresh_rate / 1e6
tmds_clock_mhz = pixel_clock_mhz × (bpc / 8)  # for RGB
# Must be ≤ plug.max_tmds_mhz
```

For modes exceeding HDMI 2.0 bandwidth at RGB:
- Automatically mark for 4:2:0 chroma subsampling (halves bandwidth)
- Add to YCbCr 4:2:0 Capability Map in CTA extension
- Warn the user

## Slot Allocation

An EDID has limited space for modes:
- **4 DTD slots** in Block 0 (72 bytes)
- **3 DTD slots** in Block 1 CTA extension (~54 bytes, after data blocks)
- **VIC codes** in Video Data Block (1 byte each, ~18 standard modes)
- **Standard Timings** in Block 0 (8 slots, limited to specific ratios)

Strategy:
1. Non-standard resolutions (2880x1800, 3024x1964, etc.) → DTD slots
2. Standard resolutions with VIC codes (4K@60=VIC97, 1080p@120=VIC63) → VDB
3. Common resolutions with DMT entries → Established/Standard timings
4. Overflow: warn user, prioritize by resolution (highest first)

## Implementation Priority

1. **DTD generator** (`dtd.py`): CVT timing math → 18-byte DTD
2. **Base EDID builder** (`edid.py`): Assemble Block 0 with DTDs + timings
3. **CTA-861 builder** (`cta861.py`): VDB, ADB, vendor blocks, HDR, more DTDs
4. **CLI** (`cli.py`): Wire it together
5. **Profiles**: TOML loading, bandwidth validation
6. **Packaging**: RPM spec template, install script

## Testing

- Round-trip test: generate EDID → decode with `edid-decode` → verify no errors
- Validate against current hand-built EDID (modes should match)
- Test on actual hardware with kscreen-doctor mode enumeration
