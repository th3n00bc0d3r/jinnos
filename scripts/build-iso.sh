#!/bin/bash
# Build the JinnOS live ISO in a Fedora 45 container (needs podman and sudo).
# Output: build/iso/JinnOS-<version>-x86_64.iso and its .sha256 file.
#   scripts/build-rpms.sh     # first: the JinnOS packages -> build/repo
#   scripts/build-iso.sh
set -euo pipefail
cd "$(dirname "$0")/.."
VERSION=${JINNOS_VERSION:-45.1}         # name of the release (ISO file name, volume id)
RELEASEVER=${JINNOS_RELEASEVER:-45}     # Fedora base: dnf $releasever
ISO=JinnOS-$VERSION-x86_64.iso
OUT=$PWD/build/iso
[ -f build/repo/repodata/repomd.xml ] || { echo "run scripts/build-rpms.sh first" >&2; exit 1; }
mkdir -p "$OUT"
sudo rm -rf "$OUT/result" "$OUT/$ISO"

PODMAN="sudo podman --cgroup-manager=cgroupfs"
# livemedia-creator --no-virt needs SELinux permissive: package scriptlets (e.g. *-selinux %post)
# load policy into the shared host kernel, and in enforcing mode the install transaction then dies.
if [ "$(getenforce 2>/dev/null)" = Enforcing ]; then
    sudo setenforce 0
    trap 'sudo setenforce 1' EXIT
fi
# builder image: Fedora 45 + livemedia-creator (made once, then reused)
if ! $PODMAN image exists localhost/jinnos-builder:$RELEASEVER; then
    $PODMAN rm -f jinnos-builder-prep >/dev/null 2>&1 || :
    $PODMAN run --name jinnos-builder-prep --security-opt label=disable -v "$OUT:/out" \
        registry.fedoraproject.org/fedora:$RELEASEVER bash -euc "
        exec >/out/builder-prep.log 2>&1
        echo max_parallel_downloads=10 >> /etc/dnf/dnf.conf
        dnf -y install lorax anaconda-tui pykickstart
        dnf clean all" || { tail -20 "$OUT/builder-prep.log"; exit 1; }
    $PODMAN commit -q jinnos-builder-prep localhost/jinnos-builder:$RELEASEVER
    $PODMAN rm jinnos-builder-prep >/dev/null
fi

$PODMAN run --rm --privileged --security-opt label=disable --network host \
    -v /dev:/dev \
    -v "$PWD/kickstart:/ks:ro,z" \
    -v "$PWD/build/repo:/jinnos-repo:ro,z" \
    -v "$OUT:/out:z" \
    -v jinnos-dnf-cache:/var/cache/libdnf5 \
    localhost/jinnos-builder:$RELEASEVER bash -euc "
        exec >/out/container.log 2>&1
        mkdir -p /out/logs
        ( while sleep 20; do cp -f /tmp/*.log /out/logs/ 2>/dev/null; done ) &
        livemedia-creator --ks /ks/jinnos-live.ks --no-virt --make-iso --squashfs-only \
            --resultdir /out/result --logfile /out/lmc.log \
            --project JinnOS --releasever $RELEASEVER --volid JinnOS-${VERSION//./_}-x86_64 \
            --iso-only --iso-name $ISO --nomacboot \
            --compression xz --compress-arg=-b --compress-arg=1M --compress-arg=-Xbcj --compress-arg=x86
        cp -f /tmp/*.log /out/logs/ 2>/dev/null || :
        mv /out/result/$ISO /out/$ISO
        rm -rf /out/result
    " || { tail -30 "$OUT/container.log"; exit 1; }
cd "$OUT"
sudo chown "$(id -u):$(id -g)" "$ISO"
sha256sum "$ISO" > "$ISO.sha256"
ls -lh "$ISO"; cat "$ISO.sha256"
