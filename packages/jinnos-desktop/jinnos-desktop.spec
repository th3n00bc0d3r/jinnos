Name:           jinnos-desktop
Version:        1.0.0
Release:        3%{?dist}
Summary:        JinnOS desktop defaults, theme and performance settings
License:        MIT
URL:            https://github.com/th3n00bc0d3r/jinnos
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  systemd-rpm-macros

Requires:       jinnos-release
Requires:       jinnos-logos
Requires:       jinnos-backgrounds = %{version}-%{release}
Requires:       jinnos-apps >= 1.0.0-2
Requires:       jinnos-about
Requires:       jinn-system-monitor
Requires:       jinn-blackboard
# desktop
Requires:       picom
Requires:       light-locker
Requires:       lightdm-gtk
Requires:       xfce4-genmon-plugin
Requires:       xfce4-pulseaudio-plugin
Requires:       plymouth-plugin-script
Requires:       dconf
# performance
Requires:       scx-scheds
Requires:       scx-tools
Requires:       ananicy-cpp
Requires:       cachyos-ananicy-rules
Requires:       thermald
Requires:       power-profiles-daemon
Requires(post): dconf
Requires(post): plymouth-scripts
Requires(post): sed

%description
The JinnOS look and behaviour: default panel and dock layout, gold-on-black
panel theme, window animations (picom), boot splash, login and lock screen
theme, and performance settings (sched-ext scx_lavd scheduler, ananicy-cpp,
zram-friendly memory tuning, NVMe I/O scheduler, lid/power-key suspend).
Desktop defaults apply to users created after installation (/etc/skel).

%package -n jinnos-backgrounds
Summary:        JinnOS wallpaper, used as the system default background
License:        MIT
Provides:       system-backgrounds-compat = %{version}-%{release}
Provides:       desktop-backgrounds-compat = %{version}-%{release}
Obsoletes:      desktop-backgrounds-compat < 99
Conflicts:      desktop-backgrounds-compat

%description -n jinnos-backgrounds
The JinnOS wallpaper, installed as the default desktop and login background.

%prep
%setup -q

%build

%install
cp -a root/. %{buildroot}/
# default-background paths Fedora tools look for
install -d %{buildroot}%{_datadir}/backgrounds/images
for f in default.jxl default-dark.jxl; do
  ln -s jinnos/jinnos.jxl %{buildroot}%{_datadir}/backgrounds/$f
done
for f in default-16_10.jxl default-16_9.jxl default-5_4.jxl default.jxl default-dark-16_10.jxl default-dark.jxl; do
  ln -s ../jinnos/jinnos.jxl %{buildroot}%{_datadir}/backgrounds/images/$f
done

%post
if [ $1 -eq 1 ]; then
  systemctl --no-reload preset scx_loader.service ananicy-cpp.service thermald.service \
      power-profiles-daemon.service NetworkManager-wait-online.service >/dev/null 2>&1 || :
  # Fedora's greeter config hard-codes its own wallpaper; let ours (conf.d) apply
  sed -i 's|^background=/usr/share/backgrounds/default.jxl|#&|' %{_sysconfdir}/lightdm/lightdm-gtk-greeter.conf 2>/dev/null || :
  plymouth-set-default-theme jinnos >/dev/null 2>&1 || :
fi
dconf update >/dev/null 2>&1 || :

%postun
dconf update >/dev/null 2>&1 || :

%files
%license LICENSE
%{_sysconfdir}/skel/.config/
%{_libexecdir}/jinnos/jinnos-picom
%config(noreplace) %{_sysconfdir}/xdg/picom.conf
%config(noreplace) %{_sysconfdir}/scx_loader/config.toml
%{_sysconfdir}/systemd/user/xdg-desktop-portal.service
%{_sysconfdir}/systemd/user/xdg-desktop-portal-gtk.service
%{_sysconfdir}/dconf/db/local.d/00-jinnos
%{_sysctldir}/90-jinnos.conf
%{_udevrulesdir}/60-jinnos-ioscheduler.rules
%{_prefix}/lib/systemd/logind.conf.d/90-jinnos.conf
%{_presetdir}/80-jinnos.preset
%{_datadir}/lightdm/lightdm-gtk-greeter.conf.d/90-jinnos.conf
%{_datadir}/themes/JinnOS-Greeter/
%{_datadir}/plymouth/themes/jinnos/

%files -n jinnos-backgrounds
%license LICENSE
%dir %{_datadir}/backgrounds/jinnos
%{_datadir}/backgrounds/jinnos/jinnos.jxl
%{_datadir}/backgrounds/default.jxl
%{_datadir}/backgrounds/default-dark.jxl
%{_datadir}/backgrounds/images/

%changelog
* Sat Dec 12 2026 Muhammad Bilal <th3n00bc0d3r@users.noreply.github.com> - 1.0.0-3
- Dock: Keep Awake toggle next to Jinn Blackboard

* Sat Dec 12 2026 Muhammad Bilal <th3n00bc0d3r@users.noreply.github.com> - 1.0.0-2
- picom: xrender backend on virtual machines and without a GPU driver (fixes frozen screen)
- Trim the default xfce4-session settings

* Sat Dec 12 2026 Muhammad Bilal <th3n00bc0d3r@users.noreply.github.com> - 1.0.0-1
- First release
