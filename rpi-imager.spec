%bcond_without telemetry
%bcond_without check_version

%if %{with telemetry}
%global telemetry_cmake ON
%else
%global telemetry_cmake OFF
%endif

%if %{with check_version}
%global check_version_cmake ON
%else
%global check_version_cmake OFF
%endif

%global udevrulesdir %{_prefix}/lib/udev/rules.d
%global upstream_version 2.1.0
%global upstream_tag v%{upstream_version}

Name:           rpi-imager
Version:        2.1.0
Release:        1%{?dist}
Summary:        Raspberry Pi Imaging utility

License:        Apache-2.0
URL:            https://github.com/raspberrypi/rpi-imager
Source0:        %{url}/archive/refs/tags/%{upstream_tag}/%{name}-%{upstream_version}.tar.gz
Source1:        apply-system-library-overrides.py

Patch0:         0002-allow-version-override-for-archive-builds.patch
Patch1:         0003-use-system-protobuf.patch

ExclusiveArch:  x86_64 aarch64

BuildRequires:  cmake >= 3.22
BuildRequires:  desktop-file-utils
BuildRequires:  gcc-c++
BuildRequires:  git-core
BuildRequires:  libappstream-glib
BuildRequires:  libxml2
BuildRequires:  make
BuildRequires:  ninja-build
BuildRequires:  pkgconfig
BuildRequires:  protobuf-compiler
BuildRequires:  python3
BuildRequires:  shared-mime-info

BuildRequires:  cmake(Qt6Core) >= 6.9
BuildRequires:  cmake(Qt6DBus) >= 6.9
BuildRequires:  cmake(Qt6Gui) >= 6.9
BuildRequires:  cmake(Qt6LinguistTools) >= 6.9
BuildRequires:  cmake(Qt6Network) >= 6.9
BuildRequires:  cmake(Qt6Quick) >= 6.9
BuildRequires:  cmake(Qt6Svg) >= 6.9

BuildRequires:  /usr/bin/lsblk
BuildRequires:  pkgconfig(gnutls)
BuildRequires:  pkgconfig(gpgme)
BuildRequires:  pkgconfig(libarchive)
BuildRequires:  pkgconfig(libcurl)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libidn2)
BuildRequires:  pkgconfig(liblzma)
BuildRequires:  pkgconfig(libnghttp2)
BuildRequires:  pkgconfig(libusb-1.0)
BuildRequires:  pkgconfig(libudev)
BuildRequires:  pkgconfig(liburing)
BuildRequires:  pkgconfig(libzstd)
BuildRequires:  pkgconfig(nettle)
BuildRequires:  pkgconfig(protobuf)
BuildRequires:  pkgconfig(zlib)

Requires:       dosfstools
Requires:       hicolor-icon-theme
Requires:       polkit
Requires:       shared-mime-info
Requires:       util-linux
Recommends:     udisks2

%description
Raspberry Pi Imager is a user-friendly tool for creating bootable media for
Raspberry Pi devices.

%prep
%autosetup -n %{name}-%{upstream_version} -p1
python3 %{SOURCE1}

%build
export RPM_USE_SYSTEM_LIBS=1
export IMAGER_VERSION_OVERRIDE=%{upstream_tag}
export IMAGER_OFFLINE_BUILD=1

%cmake src \
    -DBUILD_TESTING=OFF \
    -DENABLE_CHECK_VERSION=%{check_version_cmake} \
    -DENABLE_TELEMETRY=%{telemetry_cmake} \
    -DFETCHCONTENT_FULLY_DISCONNECTED=ON

%cmake_build

%install
%cmake_install
install -Dpm 0644 debian/com.raspberrypi.rpi-imager.policy \
    %{buildroot}%{_datadir}/polkit-1/actions/com.raspberrypi.rpi-imager.policy
install -Dpm 0644 debian/com.raspberrypi.rpi-imager-manifest.xml \
    %{buildroot}%{_datadir}/mime/packages/com.raspberrypi.rpi-imager-manifest.xml
install -Dpm 0644 doc/man/rpi-imager.1 \
    %{buildroot}%{_mandir}/man1/rpi-imager.1

%check
test -x %{buildroot}%{_bindir}/rpi-imager-writer
desktop-file-validate %{buildroot}%{_datadir}/applications/com.raspberrypi.rpi-imager.desktop
appstream-util validate-relax --nonet %{buildroot}%{_metainfodir}/com.raspberrypi.rpi-imager.metainfo.xml
xmllint --noout %{buildroot}%{_datadir}/mime/packages/com.raspberrypi.rpi-imager-manifest.xml
xmllint --noout %{buildroot}%{_datadir}/polkit-1/actions/com.raspberrypi.rpi-imager.policy

%files
%license license.txt
%doc CONTRIBUTING.md README.md
%{_bindir}/rpi-imager
%{_bindir}/rpi-imager-writer
%{_docdir}/%{name}/sbom
%{_datadir}/applications/com.raspberrypi.rpi-imager.desktop
%{_datadir}/icons/hicolor/scalable/apps/rpi-imager.svg
%{_metainfodir}/com.raspberrypi.rpi-imager.metainfo.xml
%{_datadir}/mime/packages/com.raspberrypi.rpi-imager-manifest.xml
%{_datadir}/polkit-1/actions/com.raspberrypi.rpi-imager.policy
%{_mandir}/man1/rpi-imager.1*
%{udevrulesdir}/99-rpiboot.rules

%changelog
* Tue Dec 29 2026 GitHub Actions <actions@github.com> - 2.1.0-1
- Update to upstream 2.1.0.
* Thu Oct 08 2026 GitHub Actions <actions@github.com> - 2.0.12-1
- Update to upstream 2.0.12.
* Tue Sep 22 2026 phattmatt <19799332+phattmatt@users.noreply.github.com> - 2.0.11.1-2
- Declare the Python build dependency used during source preparation.
- Consolidate builds and validate clean installation and release metadata.
- Guard version updates against downgrades and refresh packaging documentation.

* Sat Aug 22 2026 GitHub Actions <actions@github.com> - 2.0.11.1-1
- Update to upstream 2.0.11.1.
* Fri Aug 14 2026 GitHub Actions <actions@github.com> - 2.0.11-1
- Update to upstream 2.0.11.
* Mon Jul 13 2026 GitHub Actions <actions@github.com> - 2.0.11~rc1-1
- Update to upstream 2.0.11-rc1.
* Wed Jul 08 2026 GitHub Actions <actions@github.com> - 2.0.10-1
- Update to upstream 2.0.10.
* Wed May 27 2026 rpi-imager-rpm maintainers <packagers@example.invalid> - 2.0.9-1
- Update to upstream 2.0.9 prerelease.
- Publish prerelease RPMs as GitHub prereleases with an explicit release note.
* Sun Apr 19 2026 rpi-imager-rpm maintainers <packagers@example.invalid> - 2.0.8-1
- Initial RPM package for upstream 2.0.8.
- Ship upstream Polkit policy, MIME registration, man page, and rpiboot udev rules.
- Use package-level runtime dependencies so local dnf installs do not require filelists metadata.
