#!/usr/bin/env bash
# shellcheck disable=SC2034

iso_name="VeltOS"
iso_label="VELTOS_$(date --date="@${SOURCE_DATE_EPOCH:-$(date +%s)}" +%Y%m)"
iso_publisher="VeltOS Revival <https://github.com/remitton/veltos-revival>"
iso_application="VeltOS Live and Installer"
iso_version="$(date --date="@${SOURCE_DATE_EPOCH:-$(date +%s)}" +%Y.%m.%d)"
install_dir="veltos"
arch="x86_64"
bootmodes=('bios.syslinux' 'uefi.systemd-boot')
pacman_conf="pacman.conf"
airootfs_image_type="squashfs"
airootfs_image_tool_options=('-comp' 'xz' '-Xbcj' 'x86' '-b' '1M' '-Xdict-size' '1M')

file_permissions=(
  ["/etc/shadow"]="0:0:400"
  ["/etc/sudoers.d/10-veltos-live"]="0:0:440"
  ["/usr/local/lib/veltos/apply-live-appearance"]="0:0:755"
  ["/usr/local/lib/veltos/prepare-live-user"]="0:0:755"
)
