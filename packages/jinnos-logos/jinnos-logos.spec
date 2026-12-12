# JinnOS logos. Packaging based on Fedora's generic-logos (GPL-2.0-only); every image is
# replaced with JinnOS artwork by make-source.sh.
Name:       jinnos-logos
Version:    1.0.0
Release:    1%{?dist}
Summary:    JinnOS icons and pictures
URL:        https://github.com/th3n00bc0d3r/jinnos
Source0:    %{name}-%{version}.tar.bz2
License:    GPL-2.0-only
BuildArch:  noarch

Obsoletes:  redhat-logos
Provides:   redhat-logos = %{version}-%{release}
Provides:   system-logos = %{version}-%{release}
Provides:   system-logos-icewm = %{version}-%{release}
Conflicts:  fedora-logos
Conflicts:  generic-logos
Conflicts:  anaconda-images <= 10
BuildRequires: make
BuildRequires: fdupes
BuildRequires: kf6-rpm-macros
BuildRequires: libicns-utils
Requires(post): coreutils

%description
JinnOS logos and artwork used by the boot loader, the installer, menus and
other system tools. Replaces the trademarked fedora-logos package.

%package httpd
Summary:    JinnOS "powered by" logo for httpd
Provides:   system-logos-httpd = %{version}-%{release}
Provides:   system-logos(httpd-logo-ng)
Conflicts:  fedora-logos-httpd
Conflicts:  generic-logos-httpd
BuildArch:  noarch

%description httpd
JinnOS "powered by" image used by httpd.

%prep
%setup -q

%build
make

%install
mkdir -p %{buildroot}%{_datadir}/firstboot/themes/generic
install -p -m 644 firstboot/* %{buildroot}%{_datadir}/firstboot/themes/generic

mkdir -p %{buildroot}%{_datadir}/pixmaps/bootloader
install -p -m 644 bootloader/fedora.icns bootloader/fedora.vol bootloader/fedora-media.vol \
    %{buildroot}%{_datadir}/pixmaps/bootloader

mkdir -p %{buildroot}%{_datadir}/pixmaps/splash
install -p -m 644 gnome-splash/* %{buildroot}%{_datadir}/pixmaps/splash

mkdir -p %{buildroot}%{_datadir}/pixmaps
install -p -m 644 pixmaps/* %{buildroot}%{_datadir}/pixmaps

mkdir -p %{buildroot}%{_datadir}/icons/hicolor/scalable/apps %{buildroot}%{_datadir}/icons/hicolor/48x48/apps
install -p -m 644 pixmaps/fedora-logo-sprite.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/fedora-logo-icon.svg
install -p -m 644 pixmaps/fedora-logo-sprite.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/start-here.svg
install -p -m 644 icons/Fedora/48x48/apps/* %{buildroot}%{_datadir}/icons/hicolor/48x48/apps/
install -p -m 644 icons/Fedora/scalable/apps/* %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/
mkdir -p %{buildroot}%{_datadir}/icons/hicolor/scalable/places
ln -s ../apps/start-here.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/places/start-here.svg

# JinnOS logo icon (os-release LOGO=jinnos-logo-icon) and wordmarks
install -p -m 644 jinnos/jinnos-logo-icon.svg %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/jinnos-logo-icon.svg
for s in 16 22 24 32 48 64 128 256; do
  install -Dpm 644 jinnos/jinnos-logo-icon-$s.png %{buildroot}%{_datadir}/icons/hicolor/${s}x${s}/apps/jinnos-logo-icon.png
done
install -Dpm 644 jinnos/jinnos-wordmark.png %{buildroot}%{_datadir}/pixmaps/jinnos-wordmark.png
install -Dpm 644 jinnos/jinnos-wordmark-alpha.png %{buildroot}%{_datadir}/pixmaps/jinnos-wordmark-alpha.png

mkdir -p %{buildroot}%{_kf6_datadir}/oxygen/48x48/apps/
install -p -m 644 icons/Fedora/48x48/apps/* %{buildroot}%{_kf6_datadir}/oxygen/48x48/apps/

mkdir -p %{buildroot}%{_datadir}/plymouth/themes/charge/
install -p -m 644 plymouth/charge/* %{buildroot}%{_datadir}/plymouth/themes/charge/

(cd anaconda; make DESTDIR=%{buildroot} install)

%fdupes %{buildroot}/

%post
touch --no-create %{_datadir}/icons/hicolor &>/dev/null || :

%files
%license COPYING
%doc README
%{_datadir}/firstboot/themes/*
%{_datadir}/anaconda/boot/*
%{_datadir}/anaconda/pixmaps/*
%{_datadir}/icons/hicolor/*/apps/*
%{_datadir}/icons/hicolor/*/places/*
%{_datadir}/pixmaps/*
%exclude %{_datadir}/pixmaps/poweredby.png
%{_datadir}/plymouth/themes/charge/*
%{_kf6_datadir}/oxygen/

%files httpd
%license COPYING
%{_datadir}/pixmaps/poweredby.png

%changelog
* Sat Dec 12 2026 Muhammad Bilal <th3n00bc0d3r@users.noreply.github.com> - 1.0.0-1
- JinnOS artwork, packaging based on Fedora's generic-logos 18.0.0-29
