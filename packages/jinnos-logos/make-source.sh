#!/bin/bash
# Build the jinnos-logos source tarball: Fedora's generic-logos tree with every image replaced by
# JinnOS artwork at the same size (file names stay, so all Fedora tools find them).
# Usage: make-source.sh <generic-logos-VERSION.tar.bz2>     (needs ImageMagick 7 + python3-gobject)
set -euo pipefail
VER=1.0.0
HERE=$(cd "$(dirname "$0")" && pwd)
ART=$HERE/../../artwork
SRC=${1:?generic-logos tarball}
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
tar xjf "$SRC" -C "$W"
T=$W/jinnos-logos-$VER
mv "$W"/generic-logos-* "$T"
rm -f "$T"/generic-logos.spec "$T"/ksplash/*

# emblem PNG at any size (GdkPixbuf renders the SVG)
emblem() { python3 -c "
import gi,sys; gi.require_version('GdkPixbuf','2.0'); from gi.repository import GdkPixbuf as P
P.Pixbuf.new_from_file_at_size('$ART/jinnos-logo-icon.svg',$1,$1).savev('$2','png',[],[])"; }

# wordmark with black turned into transparency (keeps the glow)
magick "$ART/jinnos-wordmark.png" -fx "mx=max(r,max(g,b)); mx>0.004 ? u/mx : 0" \
  \( "$ART/jinnos-wordmark.png" -separate -evaluate-sequence max \) \
  -alpha off -compose CopyOpacity -composite "$W/wm-alpha.png"

canvas() { magick -size "$1" gradient:'#1a1209-#050302' "$2"; }               # dark gradient
onblack() { # onblack WxH out wordmark-height
  magick -size "$1" xc:black \( "$ART/jinnos-wordmark.png" -resize "x$3" \) -gravity center -composite "$2"; }

emblem 512 "$W/e512.png"
# pixmaps
magick -size 240x310 xc:none \( "$W/e512.png" -resize 220x220 \) -gravity center -composite "$T/pixmaps/fedora-logo.png"
cp "$T/pixmaps/fedora-logo.png" "$T/pixmaps/system-logo-white.png"
emblem 128 "$T/pixmaps/fedora-logo-small.png"
cp "$ART/jinnos-logo-icon.svg" "$T/pixmaps/fedora-logo-sprite.svg"
magick -size 88x31 xc:none \( "$W/wm-alpha.png" -resize 88x31 \) -gravity center -composite "$T/pixmaps/poweredby.png"
# installer (anaconda) + boot menu
canvas 800x88 "$T/anaconda/anaconda_header.png"
magick "$T/anaconda/anaconda_header.png" \( "$W/wm-alpha.png" -resize x80 \) -gravity west -geometry +12+0 -composite "$T/anaconda/anaconda_header.png"
canvas 406x767 "$T/anaconda/sidebar-bg.png"
canvas 1040x132 "$T/anaconda/topbar-bg.png"
emblem 128 "$T/anaconda/sidebar-logo.png"
onblack 416x265 "$T/anaconda/splash.png" 120
cp "$T/anaconda/splash.png" "$T/anaconda/progress_first.png"
onblack 640x300 "$T/anaconda/syslinux-splash.png" 170
magick "$T/anaconda/syslinux-splash.png" -alpha off "$T/anaconda/syslinux-splash.png"
onblack 640x480 "$T/anaconda/syslinux-vesa-splash.png" 170
onblack 420x293 "$T/gnome-splash/gnome-splash.png" 130
# firstboot
canvas 160x600 "$T/firstboot/firstboot-left.png"
magick "$T/firstboot/firstboot-left.png" \( "$W/e512.png" -resize 120x120 \) -gravity north -geometry +0+40 -composite "$T/firstboot/firstboot-left.png"
emblem 48 "$T/firstboot/workstation.png"
# installer icon
emblem 48 "$T/icons/Fedora/48x48/apps/anaconda.png"
cp "$ART/jinnos-logo-icon.svg" "$T/icons/Fedora/scalable/apps/anaconda.svg"
# the JinnOS logo icon itself (os-release LOGO=jinnos-logo-icon)
mkdir -p "$T/jinnos"
cp "$ART/jinnos-logo-icon.svg" "$T/jinnos/jinnos-logo-icon.svg"
for s in 16 22 24 32 48 64 128 256; do emblem $s "$T/jinnos/jinnos-logo-icon-$s.png"; done
cp "$ART/jinnos-wordmark.png" "$T/jinnos/jinnos-wordmark.png"
cp "$W/wm-alpha.png" "$T/jinnos/jinnos-wordmark-alpha.png"
rm -f "$T/bootloader/fedora.icns"

cat > "$T/README" <<'EOF'
jinnos-logos: JinnOS artwork that replaces Fedora's trademarked logos.
Built from Fedora's generic-logos (GPL-2.0-only) with every image swapped
for JinnOS artwork. JinnOS artwork (c) Jinn Systems.
EOF
tar cjf "$HERE/jinnos-logos-$VER.tar.bz2" -C "$W" "jinnos-logos-$VER"
echo "wrote $HERE/jinnos-logos-$VER.tar.bz2"
