Name:           custom-edid
Version:        1.1
Release:        1%{?dist}
Summary:        Custom EDID for HDMI dummy plug (headless game streaming)

License:        MIT
URL:            https://github.com/bry-guy/dummy-edid
Source0:        new_edid.bin

%description
Custom EDID file for HDMI dummy plug used with Sunshine/Moonlight
game streaming. Provides display modes for 4K@60, 2880x1800@60,
2560x1440@60, 1080p@120, and more. Includes HDR static metadata.

Install with: sudo rpm-ostree install <rpm-path>
Then set kernel arg: sudo rpm-ostree kargs --append="drm.edid_firmware=HDMI-A-1:new_edid.bin"

%prep
# No preparation needed

%install
mkdir -p %{buildroot}/lib/firmware
cp %{SOURCE0} %{buildroot}/lib/firmware/new_edid.bin

%files
/lib/firmware/new_edid.bin

%changelog
* Sun Mar 16 2026 Bryan Smith <bryan@bry-guy.net> - 1.1-1
- Republished from dummy-edid project
- Same EDID binary as 1.0, packaging improvements only

* Wed Oct 08 2024 Bryan Smith <bryan@bry-guy.net> - 1.0-1
- Initial package with hand-edited EDID
- 4K@60, 2880x1800@60, 2560x1440@60, 1080p@120, 1280x800@90
- HDR nits boosted to ~993/658 cd/m²
