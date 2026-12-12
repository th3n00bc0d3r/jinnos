#!/bin/bash
# Boot the JinnOS ISO (or the installed disk) in a headless UEFI Secure Boot VM.
# Control it with scripts/vm.py (screenshots, keys, mouse); the serial console is logged.
#   scripts/test-vm.sh iso     boot the live ISO with a blank 30 GB disk
#   scripts/test-vm.sh disk    boot the installed disk
set -euo pipefail
cd "$(dirname "$0")/.."
V=build/vm; mkdir -p $V
ISO=$(ls build/iso/JinnOS-*-x86_64.iso | head -1)
[ -f $V/disk.qcow2 ] && [ "${1:-iso}" = disk ] || { rm -f $V/disk.qcow2; qemu-img create -q -f qcow2 $V/disk.qcow2 30G; }
[ -f $V/vars.fd ] || cp /usr/share/edk2/ovmf/OVMF_VARS.secboot.fd $V/vars.fd
# VM_W/VM_H: screen size (EDID), e.g. VM_W=1920 VM_H=1080 for website screenshots; use the same for vm.py
GFX=(-vga std); [ -n "${VM_W:-}" ] && GFX=(-vga none -device "VGA,edid=on,xres=$VM_W,yres=${VM_H:-1080}")
CD=(); [ "${1:-iso}" = iso ] && CD=(-drive "file=$ISO,media=cdrom,readonly=on,if=none,id=cd" -device ide-cd,drive=cd,bootindex=1)
exec qemu-system-x86_64 -enable-kvm -machine q35,smm=on -cpu host -smp 4 -m 4096 \
    -global driver=cfi.pflash01,property=secure,value=on \
    -drive if=pflash,format=raw,unit=0,readonly=on,file=/usr/share/edk2/ovmf/OVMF_CODE.secboot.fd \
    -drive if=pflash,format=raw,unit=1,file=$V/vars.fd \
    -drive file=$V/disk.qcow2,if=none,id=hd -device virtio-blk-pci,drive=hd,bootindex=2 \
    "${CD[@]}" \
    "${GFX[@]}" -device qemu-xhci -device usb-tablet \
    -nic user,model=virtio-net-pci \
    -display none -qmp unix:$V/qmp.sock,server,nowait -serial file:$V/serial.log
