# JinnOS 45.1 (Ifrit) live image: Xfce, x86_64
# Built by scripts/build-iso.sh (livemedia-creator --no-virt --make-iso --squashfs-only)

lang en_US.UTF-8
keyboard us
timezone Asia/Dubai --utc
selinux --enforcing
firewall --enabled --service=mdns
xconfig --startxonboot
zerombr
clearpart --all
part / --size 14336 --fstype ext4
services --enabled=NetworkManager,ModemManager --disabled=sshd
network --bootproto=dhcp --device=link --activate
rootpw --lock
shutdown

# Mirrors from a few well-connected countries: a failed download moves on to the next
# mirror (the unrestricted list could hand out mirrors that stall)
url --mirrorlist=https://mirrors.fedoraproject.org/mirrorlist?repo=fedora-45&arch=x86_64&country=DE,US,NL,GB,AU
# not named "updates": Anaconda silently skips a repo with that name, which left Fedora updates out of the 45 ISO
repo --name=fedora-updates-released --mirrorlist=https://mirrors.fedoraproject.org/mirrorlist?repo=updates-released-f45&arch=x86_64&country=DE,US,NL,GB,AU
repo --name=cachyos-addons --baseurl=https://download.copr.fedorainfracloud.org/results/bieszczaders/kernel-cachyos-addons/fedora-45-x86_64/
repo --name=jinn-blackboard --baseurl=https://download.copr.fedorainfracloud.org/results/th3n00bc0d3r/jinn-blackboard/fedora-45-x86_64/
repo --name=jinn-system-monitor --baseurl=https://download.copr.fedorainfracloud.org/results/th3n00bc0d3r/jinn-system-monitor/fedora-45-x86_64/
repo --name=jinnos --baseurl=file:///jinnos-repo

%packages
@^xfce-desktop-environment
@xfce-apps
@xfce-media
@xfce-extra-plugins

# JinnOS
jinnos-release
jinnos-logos
jinnos-backgrounds
jinnos-desktop
jinnos-apps
jinnos-about
jinnos-calamares
jinn-blackboard
jinn-system-monitor
firefox

# boot: Fedora's signed kernel and boot loaders (Secure Boot)
kernel
kernel-modules
kernel-modules-extra
linux-firmware
shim-x64
grub2-efi-x64
grub2-efi-x64-cdboot
grub2-pc
grub2-tools
grub2-tools-extra
efibootmgr
plymouth-plugin-script
zram-generator-defaults

# graphics: open drivers for AMD/Radeon, NVIDIA (nouveau) and Intel, listed so they never drop out
amd-gpu-firmware
nvidia-gpu-firmware
intel-gpu-firmware
xorg-x11-drv-amdgpu
xorg-x11-drv-ati
xorg-x11-drv-nouveau
xorg-x11-drv-intel
mesa-dri-drivers
# (VA-API and VDPAU video drivers are inside mesa-dri-drivers on Fedora 45)
mesa-vulkan-drivers
vulkan-loader
libva-utils
vulkan-tools
glx-utils

# live image + installer
dracut-live
# media check ("Test this media" boot entry) runs checkisomd5 from the initramfs
isomd5sum
livesys-scripts
calamares
glibc-all-langpacks

# not in JinnOS
-fedora-release*
-fedora-logos*
-generic-release*
-generic-logos*
-desktop-backgrounds-compat
-anaconda*
-initial-setup*
-xfce4-screensaver
# jinn-notifyd (jinnos-apps) shows notifications instead
-xfce4-notifyd
-greybird-xfce4-notifyd-theme
# Nemo is the file manager; Thunar stays only for xfdesktop's library (CHANGE-001)
-thunar-archive-plugin
-thunar-media-tags-plugin
-thunar-volman
-dnfdragora*
-xscreensaver*
# optional extras pulled in by Nemo that JinnOS doesn't use
-inxi
-switcheroo-control
-folder-color-switcher*
-f45-backgrounds-gnome-time-of-day
-catdoc*
# stable sched-ext schedulers, not the nightly build (it is replaced on the server several times a day)
-scx-scheds-git
# cloud libraries pulled in as weak dependencies (keeps the ISO under 2 GiB)
-python3-boto3
-python3-botocore
-python3-s3transfer
%end

%post
# live system services (livesys-scripts)
systemctl enable livesys.service livesys-late.service
systemctl enable tmp.mount
sed -i 's/^livesys_session=.*/livesys_session="jinnos"/' /etc/sysconfig/livesys

# graphical login (LightDM) and the JinnOS services
systemctl enable lightdm.service
systemctl set-default graphical.target
systemctl preset scx_loader.service ananicy-cpp.service thermald.service power-profiles-daemon.service \
    NetworkManager-wait-online.service || :
sed -i 's|^background=/usr/share/backgrounds/default.jxl|#&|' /etc/lightdm/lightdm-gtk-greeter.conf || :
plymouth-set-default-theme jinnos || :

# package sources for updates on the installed system
copr() {  # owner project
    cat > /etc/yum.repos.d/_copr:copr.fedorainfracloud.org:$1:$2.repo <<EOF
[copr:copr.fedorainfracloud.org:$1:$2]
name=Copr repo for $2 owned by $1
baseurl=https://download.copr.fedorainfracloud.org/results/$1/$2/fedora-\$releasever-\$basearch/
type=rpm-md
skip_if_unavailable=True
gpgcheck=1
gpgkey=https://download.copr.fedorainfracloud.org/results/$1/$2/pubkey.gpg
repo_gpgcheck=0
enabled=1
enabled_metadata=1
EOF
}
copr th3n00bc0d3r jinnos
copr th3n00bc0d3r jinn-blackboard
copr th3n00bc0d3r jinn-system-monitor
copr bieszczaders kernel-cachyos-addons

# keep temporary files off the live overlay
cat >> /etc/fstab <<EOF
vartmp   /var/tmp    tmpfs   defaults   0  0
EOF

# image clean-up
rm -f /var/lib/rpm/__db*
rm -f /core*
rm -f /var/lib/systemd/random-seed
rm -f /boot/*-rescue*
echo 'File created by kickstart. See systemd-update-done.service(8).' | tee /etc/.updated >/var/.updated
rm -f /etc/machine-id
touch /etc/machine-id

echo "Packages in this image:"
rpm -qa --qf '%{size}\t%{name}-%{version}-%{release}.%{arch}\n' | sort -rn | head -40
%end
