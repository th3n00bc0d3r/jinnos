#!/bin/bash
# Build every JinnOS package into build/RPMS and make build/repo a dnf repository.
# Usage: scripts/build-rpms.sh [package ...]     (default: all)
set -euo pipefail
cd "$(dirname "$0")/.."
TOP=$PWD/build
mkdir -p "$TOP"/{SOURCES,RPMS,SRPMS,BUILD,SPECS}
pkgs=("$@"); [ ${#pkgs[@]} -gt 0 ] || pkgs=(jinnos-release jinnos-logos jinnos-about jinnos-apps jinnos-desktop jinnos-calamares)

for p in "${pkgs[@]}"; do
    d=packages/$p
    ver=$(rpmspec -q --srpm --qf '%{version}' "$d/$p.spec" 2>/dev/null)
    src=$PWD/$d
    # packages whose Source0 is <name>-<version>.tar.gz are made from their folder
    if grep -q '^Source0:.*%{name}-%{version}.tar.gz' "$d/$p.spec"; then
        tar --exclude="$p.spec" --exclude='*.tar.*' --transform "s|^\.|$p-$ver|" \
            -czf "$TOP/SOURCES/$p-$ver.tar.gz" -C "$d" .
        src=$TOP/SOURCES
    fi
    echo "== $p $ver"
    rpmbuild -ba --quiet --define "_topdir $TOP" --define "_sourcedir $src" "$d/$p.spec"
done

rm -rf "$TOP/repo"; mkdir -p "$TOP/repo"
cp "$TOP"/RPMS/*/*.rpm "$TOP/repo/"
createrepo_c -q "$TOP/repo"
ls "$TOP/repo"
