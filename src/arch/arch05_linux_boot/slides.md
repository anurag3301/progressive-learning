<!--
Slides for the course page: code you can copy and run, with its real output.
Format: slides are separated by a line containing only ---. Fenced blocks:
  ```txt out/run.txt  a committed file (the word after the language is its path in demo/)
  ```sh               commands to type
  ```output           what they printed (real, from demo/out.txt)
-->

## What you need

Any Linux shell, as a normal user (no root). The video ran these commands on a small VPS (Ubuntu 24.04, kernel 6.8, a QEMU guest); that run is kept in the file `demo/out/run.txt`, shown whole near the end.

The **output on these slides is from WSL2** (Ubuntu 24.04, kernel 6.18.33.2-microsoft-standard-WSL2, systemd 255). WSL boots in its own way: no BIOS or GRUB inside the VM, no `/boot`, systemd in its own PID namespace. Each slide says where that changes the result.

- packages: `initramfs-tools` (for `lsinitramfs`, `unmkinitramfs`), `file`, `procps`, `systemd`, all standard on Ubuntu
- for the full picture, run them on a real PC or VPS that boots through GRUB

---

## 1. The firmware

```sh
for f in bios_vendor bios_version sys_vendor product_name; do
    printf '%-13s %s\n' "$f" "$(cat /sys/class/dmi/id/$f)"
done
ls -d /sys/firmware/efi 2>&1
```

```output
cat: /sys/class/dmi/id/bios_vendor: No such file or directory
bios_vendor   
cat: /sys/class/dmi/id/bios_version: No such file or directory
bios_version  
cat: /sys/class/dmi/id/sys_vendor: No such file or directory
sys_vendor    
cat: /sys/class/dmi/id/product_name: No such file or directory
product_name  
ls: cannot access '/sys/firmware/efi': No such file or directory
```

- **WSL differs**: there is no `/sys/class/dmi` at all, so the firmware's (SMBIOS/DMI) tables are not visible from inside WSL
- on the VPS the same loop printed `SeaBIOS`, version `rel-1.16.3`, `QEMU`, `Standard PC (i440FX + PIIX, 1996)`
- no `/sys/firmware/efi` on either: the VPS booted the classic BIOS way; on a UEFI machine this directory exists

---

## 2. The bootloader and the command line

```sh
ls -l /boot/grub/grub.cfg | awk '{print $1, $3, $9}'
ls /boot/grub | head -8 | tr '\n' ' '; echo
cat /proc/cmdline | sed -E 's/root=UUID=[0-9a-f-]+/root=UUID=.../'
```

```output
ls: cannot access '/boot/grub/grub.cfg': No such file or directory
ls: cannot access '/boot/grub': No such file or directory

initrd=\initrd.img WSL_ROOT_INIT=1 panic=-1 nr_cpus=12 hv_utils.timesync_implicit=1 console=hvc0 debug pty.legacy_count=0 WSL_ENABLE_CRASH_DUMP=1
```

- **WSL has no GRUB**: the kernel and its initrd are files on the Windows side, loaded by WSL itself; note the Windows-style path `initrd=\initrd.img`
- `/proc/cmdline` is still the one message that survives from whoever loaded the kernel: here `console=hvc0` (a Hyper-V console) and `panic=-1`
- on the VPS: `grub.cfg` was root-only (`-rw------- root`), `/boot/grub` held `i386-pc` (BIOS-mode GRUB modules), and the command line was `BOOT_IMAGE=/boot/vmlinuz-6.8.0-31-generic root=UUID=... ro ...`

---

## 3. What is in /boot

```sh
ls -l /boot | grep -E 'vmlinuz-|initrd.img-|System.map|config-' | awk '{print $1, $5, $9}'
```

On WSL this prints **nothing**: `/boot` is empty, because the kernel is not part of the distro.

- on the VPS: `vmlinuz-6.8.0-31-generic` (14928264 bytes, root-only), `initrd.img-6.8.0-31-generic` (67114764 bytes, bigger than the kernel), `System.map-...` and `config-...`
- `vmlinuz` and `initrd.img` are symbolic links to the current version; the `.old` links keep the previous one bootable

---

## 4. The kernel

```sh
cat /proc/version | cut -c1-60
dmesg 2>&1 | head -1
cat /proc/sys/kernel/dmesg_restrict
grep -c . /proc/modules | sed 's/^/modules loaded now: /'
```

```output
Linux version 6.18.33.2-microsoft-standard-WSL2 (root@f1bbfb
[    0.000000] Linux version 6.18.33.2-microsoft-standard-WSL2 (root@f1bbfb02316b) (gcc (GCC) 13.2.0, GNU ld (GNU Binutils) 2.41) #1 SMP PREEMPT_DYNAMIC Thu Jun 18 21:54:43 UTC 2026
0
modules loaded now: 13
```

- the first kernel log line at time `0.000000` is the same banner as `/proc/version`
- **WSL differs**: `dmesg_restrict` is `0`, so a normal user can read the kernel log here; on the VPS it was `1` and `dmesg` said `Operation not permitted`
- only 13 modules on WSL (WSL's kernel builds in most of what it needs) against 87 on the VPS

---

## 5. The initramfs: list it

`run.sh` unpacks into the repo's `temp/` folder; any writable folder works:

```sh
T=/tmp/arch05_initrd
rm -rf "$T"
file -L /boot/initrd.img | cut -c1-90
lsinitramfs /boot/initrd.img | wc -l
lsinitramfs /boot/initrd.img | grep -E '^kernel/x86/microcode/|^init$|^scripts/local$|^usr/lib/modules/[^/]+$' | head -6
lsinitramfs /boot/initrd.img | grep -c '\.ko'
```

```output
/boot/initrd.img: cannot open `/boot/initrd.img' (No such file or directory)
/usr/bin/unmkinitramfs: 64: cannot open /boot/initrd.img: No such file
/usr/bin/unmkinitramfs: 57: cannot open /boot/initrd.img: No such file
/usr/bin/unmkinitramfs: 38: cannot open /boot/initrd.img: No such file
cpio: premature end of archive
0
```

(trimmed: the same four errors repeat for the last two commands, which print nothing and `0`.) **Does not apply on WSL**: there is no `/boot/initrd.img` (`lsinitramfs` is a wrapper around `unmkinitramfs`, hence its errors).

- on the VPS: a plain `ASCII cpio archive`, 1994 entries, CPU microcode under `kernel/x86/microcode/`, an `init` at the top, and 1001 `.ko` kernel modules

---

## 6. The initramfs: unpack it, read /init

```sh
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
```

On WSL every one of these fails with `No such file or directory` (nothing to unpack). From the VPS run in `demo/out/run.txt`:

- four archives glued together: `early` and `early2` (AMD and Intel microcode), `early3` (1001 `.ko.zst` modules, 46M), `main` (343 files, 35M)
- `/init` is a 388-line `#!/bin/sh` script: it mounts sysfs, proc and devtmpfs, reads `root=` from `/proc/cmdline`, calls `mountroot`, checks the target with `validate_init`, then `exec run-init`
- `scripts/local` holds `local_mount_root()`, which mounts the root device read-only (`${roflag}`)

---

## 7. PID 1 and PID 2

```sh
ls -l /sbin/init | awk '{print $1, $9, $10, $11}'
ps -o pid,ppid,comm -p 1,2
cat /proc/1/comm
ps -e -o ppid= | grep -c '^ *2$' | sed 's/^/kernel threads under kthreadd: /'
```

```output
lrwxrwxrwx /sbin/init -> ../lib/systemd/systemd
    PID    PPID COMMAND
      1       0 systemd
      2       1 init-systemd(Ub
systemd
kernel threads under kthreadd: 3
```

- `/sbin/init` is a link to systemd, and PID 1 is systemd, as on the VPS
- **WSL differs for PID 2**: the distro runs in its own PID namespace, where kthreadd is not visible; PID 2 here is WSL's own init (`init-systemd(Ubuntu-24.04)`, its command line is `/init`)
- so the last line counts that process's 3 children, **not** kernel threads; on the VPS PID 2 was `kthreadd` (parent 0) with 92 kernel threads under it

---

## 8. systemd: how long it took

```sh
systemd-analyze
systemctl get-default
```

```output
Startup finished in 1.890s (userspace) 
graphical.target reached after 1.876s in userspace.
graphical.target
```

- **WSL differs**: only a `userspace` time; the VPS showed `2.923s (kernel) + 5.118s (userspace) = 8.041s`
- WSL starts the distro's systemd some time after its kernel is up, and systemd reports no kernel time there; a UEFI machine would also show `firmware` and `loader` times
- the default target is `graphical.target`, as on the VPS

---

## 9. The critical chain and the blame list

```sh
systemd-analyze critical-chain --no-pager 2>&1 | head -16
systemd-analyze blame --no-pager | head -8
systemctl list-units --type=service --state=running --no-pager --no-legend | wc -l
```

```output
graphical.target @1.876s
└─multi-user.target @1.876s
  └─snapd.seeded.service @752ms +1.122s
    └─basic.target @735ms
      └─sockets.target @735ms
        └─snapd.socket @703ms +32ms
          └─sysinit.target @697ms
            └─systemd-resolved.service @566ms +129ms
              └─systemd-tmpfiles-setup.service @447ms +34ms
                └─local-fs.target @439ms
                  └─run-snapd-ns.mount @1.726s
                    └─local-fs-pre.target @369ms
                      └─systemd-tmpfiles-setup-dev.service @358ms +11ms
1.122s snapd.seeded.service
1.032s snapd.service
 627ms landscape-client.service
 329ms dev-sdd.device
 149ms wsl-pro.service
 140ms systemd-udev-trigger.service
 138ms user@1000.service
 129ms systemd-resolved.service
16
```

(trimmed: the two explanation lines and the blank line before the chain are left out.)

- `@` = when the unit became active, `+` = how long it took to start
- the chain is the path that decided the finish time: here `snapd.seeded.service`; on the VPS it was `apport.service`
- blame times overlap (units start in parallel), so they do not add up to the total: optimize the chain
- 16 services running at the end (21 on the VPS)

---

## 10. When it booted

```sh
uptime -s
grep btime /proc/stat
```

```output
2026-12-11 07:28:53
btime 1796974133
```

- `btime` is the boot time in seconds since 1970; `date -u -d @1796974133` gives the same `07:28:53`
- on WSL it can shift by some seconds between runs, as the VM's clock is synced with Windows

---

## The video's run on the VPS

This is the committed file `demo/out/run.txt`, the output of `run.sh` on the VPS the video uses (Ubuntu 24.04, kernel 6.8, QEMU with SeaBIOS). It was not reproduced here.

```txt out/run.txt
--- 1. firmware
bios_vendor   SeaBIOS
bios_version  rel-1.16.3-0-ga6ed6b701f0a-prebuilt.qemu.org
sys_vendor    QEMU
product_name  Standard PC (i440FX + PIIX, 1996)
ls: cannot access '/sys/firmware/efi': No such file or directory
--- 2. the bootloader: the command line GRUB passed (grub.cfg is root-only here)
-rw------- root /boot/grub/grub.cfg
fonts gfxblacklist.txt grub.cfg grubenv i386-pc locale unicode.pf2 
BOOT_IMAGE=/boot/vmlinuz-6.8.0-31-generic root=UUID=... ro net.ifnames=0 biosdevname=0 netcfg/do_not_use_netplan=true
--- 3. what is in /boot
-rw-r--r-- 287473 config-6.8.0-31-generic
lrwxrwxrwx 27 initrd.img
-rw-r--r-- 67114764 initrd.img-6.8.0-31-generic
lrwxrwxrwx 27 initrd.img.old
-rw------- 9047800 System.map-6.8.0-31-generic
lrwxrwxrwx 24 vmlinuz
-rw------- 14928264 vmlinuz-6.8.0-31-generic
lrwxrwxrwx 24 vmlinuz.old
--- 4. the kernel
Linux version 6.8.0-31-generic (buildd@lcy02-amd64-080) (x86
dmesg: read kernel buffer failed: Operation not permitted
1
modules loaded now: 87
--- 5. the initramfs
/boot/initrd.img: ASCII cpio archive (SVR4 with no CRC)
1994
kernel/x86/microcode/AuthenticAMD.bin
kernel/x86/microcode/.enuineIntel.align.0123456789abc
kernel/x86/microcode/GenuineIntel.bin
usr/lib/modules/6.8.0-31-generic
init
scripts/local
1001
early
early2
early3
main
92K	early
7.6M	early2
46M	early3
35M	main
early/kernel/x86/microcode/AuthenticAMD.bin
early2/kernel/x86/microcode/GenuineIntel.bin
early3: 1138 files, 1001 of them .ko.zst modules
main: 343 files, 0 of them .ko.zst modules
#!/bin/sh
17:mount -t sysfs -o nodev,noexec,nosuid sysfs /sys
18:mount -t proc -o nodev,noexec,nosuid proc /proc
21:for x in $(cat /proc/cmdline); do
40:mount -t devtmpfs -o nosuid,mode=0755 udev /dev
59:export ROOT=
101:for x in $(cat /proc/cmdline); do
106:	root=*)
264:run_scripts /scripts/init-top
289:maybe_break mountroot
292:mountroot
332:if ! validate_init "$init"; then
333:	echo "Target filesystem doesn't have requested ${init}."
386:exec run-init ${drop_caps} "${rootmnt}" "${init}" "$@" <"${rootmnt}/dev/console" >"${rootmnt}/dev/console" 2>&1
388 lines in /init
189:local_mount_root()
218:	mount ${roflag} ${FSTYPE:+-t "${FSTYPE}"} ${ROOTFLAGS} "${ROOT}" "${rootmnt?}"
263:		mount ${roflag} -o loop -t ${FSTYPE} ${LOOPFLAGS} "/host/${LOOP#/}" "${rootmnt?}"
291:	if ! mount ${roflag} -t "${MNT_TYPE}" -o "${MNT_OPTS}" "$MNT_FSNAME" "${rootmnt}${MNT_DIR}"; then
--- 6. PID 1 and PID 2
lrwxrwxrwx /sbin/init -> ../lib/systemd/systemd
    PID    PPID COMMAND
      1       0 systemd
      2       0 kthreadd
systemd
kernel threads under kthreadd: 92
--- 7. systemd: how long it took
Startup finished in 2.923s (kernel) + 5.118s (userspace) = 8.041s 
graphical.target reached after 5.054s in userspace.
graphical.target
The time when unit became active or started is printed after the "@" character.
The time the unit took to start is printed after the "+" character.

graphical.target @5.054s
└─multi-user.target @5.049s
  └─apport.service @4.411s +634ms
    └─remote-fs.target @4.401s
      └─remote-fs-pre.target @4.397s
2.861s dev-sda1.device
2.016s snapd.seeded.service
1.903s certbot.service
1.878s snapd.service
1.791s motd-news.service
1.170s apt-daily.service
1.162s rsyslog.service
1.152s apt-daily-upgrade.service
21
--- 8. when
2026-11-13 23:14:20
btime 1794591860
```

---

## Cheat sheet

- the CPU starts at a fixed **reset vector**: firmware flash on a PC, a boot ROM on an SoC
- `/sys/firmware/efi` exists: booted by **UEFI**; missing: classic BIOS (or no firmware view at all, as in WSL)
- the bootloader (GRUB, U-Boot) loads the kernel and initramfs and passes the **command line**: read it in `/proc/cmdline`
- `/boot` holds `vmlinuz`, `initrd.img`, `System.map` and `config` for each installed kernel
- the **initramfs** is a cpio archive; its `/init` mounts the real root and does `exec run-init`, so the PID stays 1
- PID 1 is init (`/sbin/init`, usually systemd), PID 2 is `kthreadd`, both children of PID 0
- `systemd-analyze`, `critical-chain` and `blame` show where boot time went; fix the chain, not the blame list
- WSL is not a normal boot: no GRUB, no `/boot`, systemd in its own PID namespace

Next: **arch06**, the ELF format.
