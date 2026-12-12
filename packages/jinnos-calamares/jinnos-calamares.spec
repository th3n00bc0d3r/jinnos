Name:           jinnos-calamares
Version:        1.0.0
Release:        1%{?dist}
Summary:        JinnOS installer: Calamares branding, settings and live-session welcome
License:        MIT
URL:            https://github.com/th3n00bc0d3r/jinnos
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  desktop-file-utils
Requires:       calamares
Requires:       jinnos-logos
Requires:       python3-gobject
Requires:       gtk3
Requires:       grub2-tools
Requires:       efibootmgr
Requires:       dracut
Requires:       livesys-scripts

%description
Configuration and gold-on-black branding for the Calamares installer on the
JinnOS live image: a short guided setup (language, keyboard, disk, user),
a "Try or Install" welcome window in the live session, and a final step that
sets up booting on the installed system. Removed from the installed system.

%prep
%setup -q

%build

%install
cp -a root/. %{buildroot}/
desktop-file-validate %{buildroot}%{_datadir}/applications/jinnos-install.desktop

%files
%license LICENSE
%dir %{_sysconfdir}/calamares
%config %{_sysconfdir}/calamares/settings.conf
%config %{_sysconfdir}/calamares/modules/
%{_sysconfdir}/xdg/autostart/jinnos-live-welcome.desktop
%{_bindir}/jinnos-install
%{_libexecdir}/jinnos/jinnos-install-finish
%{_libexecdir}/jinnos/jinnos-live-welcome
%{_libexecdir}/livesys/sessions.d/livesys-jinnos
%{_datadir}/applications/jinnos-install.desktop
%{_datadir}/calamares/branding/jinnos/

%changelog
* Sat Dec 12 2026 Muhammad Bilal <th3n00bc0d3r@users.noreply.github.com> - 1.0.0-1
- First release
