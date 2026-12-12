Name:           jinnos-about
Version:        1.0.0
Release:        1%{?dist}
Summary:        About JinnOS: system information, credits and links
License:        MIT
URL:            https://github.com/th3n00bc0d3r/jinnos
Source0:        jinnos-about
Source1:        jinnos-about.desktop
Source2:        jinnos-wordmark.png
Source3:        LICENSE
BuildArch:      noarch
BuildRequires:  desktop-file-utils
Requires:       python3-gobject
Requires:       gtk3
Requires:       pciutils
Requires:       jinnos-logos

%description
A small GTK application that shows the JinnOS version and system information
(kernel, desktop, processor, graphics, memory, disk), what JinnOS is, its
creator and the open-source projects it is built on.

%prep

%build

%install
install -Dpm 0755 %{SOURCE0} %{buildroot}%{_bindir}/jinnos-about
install -Dpm 0644 %{SOURCE2} %{buildroot}%{_datadir}/jinnos-about/jinnos-wordmark.png
desktop-file-install --dir=%{buildroot}%{_datadir}/applications %{SOURCE1}
install -Dpm 0644 %{SOURCE3} %{buildroot}%{_licensedir}/%{name}/LICENSE

%files
%license %{_licensedir}/%{name}/LICENSE
%{_bindir}/jinnos-about
%{_datadir}/jinnos-about/
%{_datadir}/applications/jinnos-about.desktop

%changelog
* Sat Dec 12 2026 Muhammad Bilal <th3n00bc0d3r@users.noreply.github.com> - 1.0.0-1
- First release
