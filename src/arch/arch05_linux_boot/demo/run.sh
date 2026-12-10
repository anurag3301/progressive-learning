#!/bin/sh
# Reproduces every command shown in arch05. Run as a normal user on a small VPS
# (Ubuntu 24.04, kernel 6.8, a KVM/QEMU guest). Kernel logs (dmesg) are not
# readable without root here, so the evidence is what userspace can see.
# The initramfs is unpacked into the repo's gitignored temp/ and removed again.
T=$(cd ../../../.. && pwd)/temp/arch05_initrd
rm -rf "$T"

echo '--- 1. firmware'
for f in bios_vendor bios_version sys_vendor product_name; do
    printf '%-13s %s\n' "$f" "$(cat /sys/class/dmi/id/$f)"
done
ls -d /sys/firmware/efi 2>&1

echo '--- 2. the bootloader: the command line GRUB passed (grub.cfg is root-only here)'
ls -l /boot/grub/grub.cfg | awk '{print $1, $3, $9}'
ls /boot/grub | head -8 | tr '\n' ' '; echo
cat /proc/cmdline | sed -E 's/root=UUID=[0-9a-f-]+/root=UUID=.../'

echo '--- 3. what is in /boot'
ls -l /boot | grep -E 'vmlinuz-|initrd.img-|System.map|config-' | awk '{print $1, $5, $9}'

echo '--- 4. the kernel'
cat /proc/version | cut -c1-60
dmesg 2>&1 | head -1
cat /proc/sys/kernel/dmesg_restrict
grep -c . /proc/modules | sed 's/^/modules loaded now: /'

echo '--- 5. the initramfs'
file -L /boot/initrd.img | cut -c1-90
lsinitramfs /boot/initrd.img | wc -l
lsinitramfs /boot/initrd.img | grep -E '^kernel/x86/microcode/|^init$|^scripts/local$|^usr/lib/modules/[^/]+$' | head -6
lsinitramfs /boot/initrd.img | grep -c '\.ko'
unmkinitramfs /boot/initrd.img "$T"
ls "$T"
du -sh "$T"/* | sed "s#$T/##"
find "$T/early" "$T/early2" -type f | sed "s#$T/##"
for d in early3 main; do
    echo "$d: $(find "$T/$d" -type f | wc -l) files, $(find "$T/$d" -name '*.ko.zst' | wc -l) of them .ko.zst modules"
done
I="$T/main/init"
head -1 "$I"
grep -n -E 'mount -t (sysfs|proc|devtmpfs)|^export ROOT=|cat /proc/cmdline|^\s+root=\*\)|run_scripts /scripts/init-top|mountroot$|^exec run-init|validate_init "\$init"|Target filesystem' "$I" | head -14
echo "$(wc -l < "$I") lines in /init"
grep -n -E '^local_mount_root\(\)|mount \$\{roflag\}' "$T/main/scripts/local" | head -4
rm -rf "$T"

echo '--- 6. PID 1 and PID 2'
ls -l /sbin/init | awk '{print $1, $9, $10, $11}'
ps -o pid,ppid,comm -p 1,2
cat /proc/1/comm
ps -e -o ppid= | grep -c '^ *2$' | sed 's/^/kernel threads under kthreadd: /'

echo '--- 7. systemd: how long it took'
systemd-analyze
systemctl get-default
systemd-analyze critical-chain --no-pager 2>&1 | head -16
systemd-analyze blame --no-pager | head -8
systemctl list-units --type=service --state=running --no-pager --no-legend | wc -l

echo '--- 8. when'
uptime -s
grep btime /proc/stat
