Name:           jinnos-apps
Version:        1.0.0
Release:        2%{?dist}
Summary:        JinnOS desktop apps: app drawer, flame, Burn & Shut Down, Keep Awake, battery widget
License:        MIT
URL:            https://github.com/th3n00bc0d3r/jinnos
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  desktop-file-utils
BuildRequires:  python3
Requires:       python3-gobject
Requires:       python3-cairo
Requires:       gtk3
Requires:       pipewire-utils
Requires:       upower
Requires:       power-profiles-daemon
Requires:       xfce4-session
Requires:       hicolor-icon-theme
# Keep Awake
Requires:       xset
Requires:       xfconf
Requires:       libnotify

%description
Small JinnOS desktop programs:
- jinn-drawer: Android-style full-screen app drawer with search over a blurred desktop
- jinn-flame: the JinnOS flame and smoke effect, played at login and after waking up
- jinn-burn: burns the desktop to ash, then shuts down (Esc cancels)
- jinn-keepawake: Keep Awake, one click stops sleep, screen dimming and the
  screensaver; another click restores them
- battery widget and power-mode popup for the Xfce panel (genmon)

%prep
%setup -q

%build
for f in bin/jinn-drawer bin/jinn-flame bin/jinn-flame-watch bin/jinn-burn bin/jinnos-battery-popup; do
  %{python3} -c "import ast, sys; ast.parse(open(sys.argv[1]).read())" $f
done

%install
install -Dpm 0755 bin/jinn-drawer %{buildroot}%{_bindir}/jinn-drawer
install -Dpm 0755 bin/jinn-flame  %{buildroot}%{_bindir}/jinn-flame
install -Dpm 0755 bin/jinn-burn   %{buildroot}%{_bindir}/jinn-burn
install -Dpm 0755 bin/jinn-keepawake %{buildroot}%{_bindir}/jinn-keepawake
install -Dpm 0755 bin/jinn-flame-watch      %{buildroot}%{_libexecdir}/jinnos/jinn-flame-watch
install -Dpm 0755 bin/jinnos-battery-panel  %{buildroot}%{_libexecdir}/jinnos/jinnos-battery-panel
install -Dpm 0755 bin/jinnos-battery-popup  %{buildroot}%{_libexecdir}/jinnos/jinnos-battery-popup
for i in icons/*.svg; do
  install -Dpm 0644 $i %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/$(basename $i)
done
install -d %{buildroot}%{_datadir}/sounds/jinnos
install -pm 0644 sounds/*.wav %{buildroot}%{_datadir}/sounds/jinnos/
for d in desktop/jinn-drawer.desktop desktop/jinn-flame.desktop desktop/jinn-burn.desktop desktop/jinn-keepawake.desktop; do
  desktop-file-install --dir=%{buildroot}%{_datadir}/applications $d
done
install -Dpm 0644 desktop/jinn-flame-autostart.desktop %{buildroot}%{_sysconfdir}/xdg/autostart/jinn-flame.desktop

%files
%license LICENSE
%{_bindir}/jinn-drawer
%{_bindir}/jinn-flame
%{_bindir}/jinn-burn
%{_bindir}/jinn-keepawake
%{_libexecdir}/jinnos/
%{_datadir}/icons/hicolor/scalable/apps/jinn-*.svg
%{_datadir}/sounds/jinnos/
%{_datadir}/applications/jinn-*.desktop
%config(noreplace) %{_sysconfdir}/xdg/autostart/jinn-flame.desktop

%changelog
* Sat Dec 12 2026 Muhammad Bilal <th3n00bc0d3r@users.noreply.github.com> - 1.0.0-2
- Add Keep Awake (jinn-keepawake): stops sleep, screen dimming and the
  screensaver until clicked again

* Sat Dec 12 2026 Muhammad Bilal <th3n00bc0d3r@users.noreply.github.com> - 1.0.0-1
- First release
