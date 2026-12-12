#!/bin/bash
# Build the JinnOS live ISO in a Fedora 45 container (needs podman and sudo).
# Output: build/iso/JinnOS-<version>-x86_64.iso and its .sha256 file.
#   scripts/build-rpms.sh     # first: the JinnOS packages -> build/repo
#   scripts/build-iso.sh
set -euo pipefail
cd "$(dirname "$0")/.."
VERSION=${JINNOS_VERSION:-45}
ISO=JinnOS-$VERSION-x86_64.iso
OUT=$PWD/build/iso
[ -f build/repo/repodata/repomd.xml ] || { echo "run scripts/build-rpms.sh first" >&2; exit 1; }
mkdir -p "$OUT"
sudo rm -rf "$OUT/result" "$OUT/$ISO"

sudo podman run --rm --privileged --security-opt label=disable --network host \
    -v /dev:/dev \
    -v "$PWD/kickstart:/ks:ro,z" \
    -v "$PWD/build/repo:/jinnos-repo:ro,z" \
    -v "$OUT:/out:z" \
    -v jinnos-dnf-cache:/var/cache/dnf \
    registry.fedoraproject.org/fedora:45 bash -euc "
        dnf -y -q install lorax anaconda-tui pykickstart >/dev/null
        livemedia-creator --ks /ks/jinnos-live.ks --no-virt --make-iso --squashfs-only \
            --resultdir /out/result --logfile /out/lmc.log \
            --project JinnOS --releasever $VERSION --volid JinnOS-$VERSION-x86_64 \
            --iso-only --iso-name $ISO --nomacboot
        mv /out/result/$ISO /out/$ISO
        rm -rf /out/result
    "
cd "$OUT"
sudo chown "$(id -u):$(id -g)" "$ISO"
sha256sum "$ISO" > "$ISO.sha256"
ls -lh "$ISO"; cat "$ISO.sha256"
