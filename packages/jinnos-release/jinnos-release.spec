# JinnOS release files. Based on Fedora's generic-release (MIT), the package Fedora provides
# for remixes that replace the trademarked fedora-release.
%global release_name Ifrit
%global dist_version %{?fedora}%{!?fedora:45}
# JinnOS point release shown to people (os-release VERSION, PRETTY_NAME); VERSION_ID stays the Fedora base
%global point_version %{dist_version}.1
%global home_url https://jinn.systems/jinnos/
%global repo_url https://github.com/th3n00bc0d3r/jinnos

Summary:        JinnOS release files
Name:           jinnos-release
# Must equal the Fedora base version: dnf derives $releasever from it.
Version:        %{dist_version}
Release:        2
License:        MIT
URL:            %{repo_url}
Source0:        LICENSE
BuildArch:      noarch

Provides:       jinnos-release = %{version}-%{release}
Provides:       jinnos-release-variant = %{version}-%{release}
Provides:       jinnos-release-identity = %{version}-%{release}
Conflicts:      system-release
Provides:       system-release
Provides:       system-release(%{version})
Provides:       system-release(releasever) = %{version}
Conflicts:      fedora-release
Conflicts:      fedora-release-identity
Conflicts:      generic-release
Requires:       jinnos-release-common = %{version}-%{release}
Requires:       distribution-systemd-presets

%description
Release files that identify the system as JinnOS: os-release, issue, the
dist RPM macros and dnf defaults. JinnOS is a Fedora Remix; this package
replaces the trademarked fedora-release packages.

%package common
Summary:        JinnOS release files common to all variants
Requires:       jinnos-release-variant = %{version}-%{release}
Suggests:       jinnos-release
Requires:       fedora-repos(%{version})
Conflicts:      fedora-release-common
Conflicts:      generic-release-common

%description common
Release files common to all JinnOS variants.

%prep

%build

%install
install -d %{buildroot}%{_prefix}/lib %{buildroot}%{_sysconfdir}
echo "JinnOS release %{point_version} (%{release_name})" > %{buildroot}%{_prefix}/lib/fedora-release
echo "cpe:/o:jinnsystems:jinnos:%{version}" > %{buildroot}%{_prefix}/lib/system-release-cpe
ln -s ../usr/lib/fedora-release %{buildroot}%{_sysconfdir}/fedora-release
ln -s ../usr/lib/system-release-cpe %{buildroot}%{_sysconfdir}/system-release-cpe
ln -s fedora-release %{buildroot}%{_sysconfdir}/redhat-release
ln -s fedora-release %{buildroot}%{_sysconfdir}/system-release

cat > %{buildroot}%{_prefix}/lib/os-release << EOF
NAME="JinnOS"
VERSION="%{point_version} (%{release_name})"
RELEASE_TYPE=stable
ID=jinnos
ID_LIKE=fedora
VERSION_ID=%{dist_version}
VERSION_CODENAME=ifrit
PRETTY_NAME="JinnOS %{point_version} (%{release_name})"
IMAGE_VERSION=%{point_version}
ANSI_COLOR="0;38;2;220;172;82"
LOGO=jinnos-logo-icon
CPE_NAME="cpe:/o:jinnsystems:jinnos:%{dist_version}"
DEFAULT_HOSTNAME="jinnos"
HOME_URL="%{home_url}"
DOCUMENTATION_URL="%{repo_url}#readme"
SUPPORT_URL="%{repo_url}/discussions"
BUG_REPORT_URL="%{repo_url}/issues"
SUPPORT_END=2027-12-08
VARIANT="Xfce"
VARIANT_ID=xfce
EOF
ln -s ../usr/lib/os-release %{buildroot}%{_sysconfdir}/os-release

printf '\\S\nKernel \\r on \\m (\\l)\n\n' > %{buildroot}%{_prefix}/lib/issue
printf '\\S\nKernel \\r on \\m (\\l)\n' > %{buildroot}%{_prefix}/lib/issue.net
ln -s ../usr/lib/issue %{buildroot}%{_sysconfdir}/issue
ln -s ../usr/lib/issue.net %{buildroot}%{_sysconfdir}/issue.net

# dist tag macros: keep .fcNN so Fedora and COPR packages resolve unchanged
install -d -m 755 %{buildroot}%{_rpmconfigdir}/macros.d
cat > %{buildroot}%{_rpmconfigdir}/macros.d/macros.dist << EOF
# dist macros.

%%fedora                %{dist_version}
%%dist                %%{?distprefix}.fc%{dist_version}%%{?with_bootstrap:~bootstrap}
%%fc%{dist_version}                1
%%jinnos                %{dist_version}
%%dist_name             JinnOS
%%dist_vendor           Jinn Systems
%%dist_home_url         %{home_url}
%%dist_bug_report_url   %{repo_url}/issues
EOF

install -d %{buildroot}%{_datadir}/dnf5/libdnf.conf.d
cat > %{buildroot}%{_datadir}/dnf5/libdnf.conf.d/20-defaults.conf << EOF
[main]
allow_vendor_change=False
best=False
pkg_gpgcheck=True
skip_if_unavailable=True
EOF
install -d %{buildroot}%{_datadir}/dnf5/vendors.d
cat > %{buildroot}%{_datadir}/dnf5/vendors.d/allow-cmdline.conf << EOF
version = '1.1'

[[incoming_packages]]
filters = [
  { filter = 'cmdline_repo', value = 'true' }
]
EOF
# COPR: JinnOS uses Fedora chroots
install -d %{buildroot}%{_datadir}/dnf/plugins
cat > %{buildroot}%{_datadir}/dnf/plugins/copr.vendor.conf << EOF
[main]
distribution = fedora
releasever = %{dist_version}
EOF

install -d licenses && install -pm 0644 %{SOURCE0} licenses/LICENSE

%files common
%license licenses/LICENSE
%{_prefix}/lib/fedora-release
%{_prefix}/lib/system-release-cpe
%{_sysconfdir}/os-release
%{_sysconfdir}/fedora-release
%{_sysconfdir}/redhat-release
%{_sysconfdir}/system-release
%{_sysconfdir}/system-release-cpe
%attr(0644,root,root) %{_prefix}/lib/issue
%config(noreplace) %{_sysconfdir}/issue
%attr(0644,root,root) %{_prefix}/lib/issue.net
%config(noreplace) %{_sysconfdir}/issue.net
%attr(0644,root,root) %{_rpmconfigdir}/macros.d/macros.dist
%dir %{_datadir}/dnf5
%dir %{_datadir}/dnf5/libdnf.conf.d
%{_datadir}/dnf5/libdnf.conf.d/20-defaults.conf
%dir %{_datadir}/dnf5/vendors.d
%{_datadir}/dnf5/vendors.d/allow-cmdline.conf
%dir %{_datadir}/dnf/plugins
%{_datadir}/dnf/plugins/copr.vendor.conf

%files
%{_prefix}/lib/os-release

%changelog
* Sat Dec 19 2026 Muhammad Bilal <th3n00bc0d3r@users.noreply.github.com> - 45-2
- JinnOS 45.1: os-release and /etc/fedora-release show 45.1; VERSION_ID stays 45

* Sat Dec 12 2026 Muhammad Bilal <th3n00bc0d3r@users.noreply.github.com> - 45-1
- JinnOS 45 (Ifrit), based on Fedora's generic-release 45-0.4
