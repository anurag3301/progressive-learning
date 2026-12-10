"""arch05 scenes. Terminal text is copied from a real run of demo/run.sh as a
normal user on a small VPS (Ubuntu 24.04, kernel 6.8, QEMU guest with SeaBIOS);
the raw run is in demo/out/run.txt. Kernel code panels are simplified excerpts
of the v6.8 sources and say so. Embedded scenes are a general picture."""
from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, GrowArrow,
    GrowFromEdge, Indicate, LaggedStart, Line, Transform, VGroup, Write,
)

from kit import (
    BLUE, DIM, FG, GREEN, PURPLE, RED, YELLOW, Sec, T, box, chip, code, hl,
    term, title,
)

ENV = "bash  (small VPS: Ubuntu 24.04, kernel 6.8, QEMU guest; normal user)"
BOTTOM = -2.5


def fit(g, t=None, buff=0.3, w=13.2, bottom=BOTTOM):
    """Scale g to fit between the title (or y=3.3) and y=bottom, then place it
    under the title, centred."""
    if g.width > w:
        g.scale_to_fit_width(w)
    top = (t.get_bottom()[1] - buff) if t is not None else 3.3
    if g.height > top - bottom:
        g.scale_to_fit_height(top - bottom)
    g.move_to([0, top - g.height / 2, 0])
    return g


def reveal(tm, upto):
    for ln in tm.lines[upto:]:
        ln.set_opacity(0)


def show(tm, a, b):
    return VGroup(*tm.lines[a:b]).animate.set_opacity(1)


def swap(b, new):
    return Transform(b, new)


def rows(items, size=24, buff=0.28):
    g = VGroup()
    for c, s in items:
        g.add(VGroup(T("■", size - 6, c), T(s, size)).arrange(RIGHT, buff=0.25))
    return g.arrange(DOWN, buff=buff, aligned_edge=LEFT)


def chain(labels, colors, w=1.9, h=0.85, size=20, buff=0.4):
    bs = VGroup(*[box(s, w, h, c, size=size) for s, c in zip(labels, colors)]).arrange(RIGHT, buff=buff)
    return bs


def links(bs, color=DIM):
    return VGroup(*[Arrow(bs[i].get_right(), bs[i + 1].get_left(), buff=0.05, color=color, stroke_width=3,
                          max_tip_length_to_length_ratio=0.35) for i in range(len(bs) - 1)])


# ---------------------------------------------------------------- intro
class Intro(Sec):
    SID = "intro"

    def body(self):
        kick = T("SYSTEMS PROGRAMMING  ·  ARCHITECTURE AND OS  ·  05", 20, BLUE, weight="BOLD")
        big = T("How Linux boots", 60, weight="BOLD")
        bar = Line(LEFT * 3, RIGHT * 3, color=BLUE, stroke_width=6)
        who = chip("who started the first thread?", DIM, 22)
        span = chip("power on  ->  login prompt", GREEN, 22)
        stages = VGroup(*[chip(s, c, 20) for s, c in (("firmware", YELLOW), ("bootloader", PURPLE), ("kernel", BLUE),
                                                      ("initramfs", GREEN), ("init", RED))]).arrange(RIGHT, buff=0.25)
        env = T("evidence: this small VPS (Ubuntu 24.04, kernel 6.8, a QEMU guest), as a normal user", 20, GREEN)
        emb = chip("and an embedded board: boot ROM -> SPL -> U-Boot -> kernel", YELLOW, 20)
        allg = VGroup(kick, big, bar, who, span, stages, env, emb).arrange(DOWN, buff=0.3)
        fit(allg)
        self.L(0, [FadeIn(kick, shift=DOWN * 0.2), Write(big, run_time=1.0)], GrowFromEdge(bar, LEFT, run_time=0.5),
               FadeIn(who, shift=UP * 0.2))
        self.L(1, FadeIn(span, shift=UP * 0.2))
        self.L(2, LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in stages], lag_ratio=0.25, run_time=1.4))
        self.L(3, FadeIn(env, shift=UP * 0.2))
        self.L(4, FadeIn(emb, shift=UP * 0.2))


# ---------------------------------------------------------------- chain
class Chain(Sec):
    SID = "chain"

    def body(self):
        t = title("The boot chain")
        bs = chain(["power on", "firmware", "bootloader", "kernel", "initramfs", "init"],
                   [DIM, YELLOW, PURPLE, BLUE, GREEN, RED], w=1.85, size=19, buff=0.35)
        descs = ["CPU knows\nalmost nothing;\nno RAM yet", "brings up the\nhardware, finds\na boot device",
                 "loads kernel +\ninitramfs,\njumps in", "sets itself up,\nruns /init", "mounts the\nreal root",
                 "PID 1 starts\neverything else"]
        ds = VGroup(*[T(d, 16, DIM) for d in descs])
        boot = chip("each stage is bigger and knows more: bootstrapping", BLUE, 22)
        allg = VGroup(bs, ds, boot).arrange(DOWN, buff=0.5)
        fit(allg, t, buff=0.8)
        for d, b in zip(ds, bs):
            d.next_to(b, DOWN, buff=0.3)
        ar = links(bs)
        self.add(t)
        self.L(0, FadeIn(bs[0]))
        self.L(1, FadeIn(ds[0], shift=UP * 0.2))
        self.L(2, [GrowArrow(ar[0]), FadeIn(bs[1])], FadeIn(ds[1], shift=UP * 0.2))
        self.L(3, [GrowArrow(ar[1]), FadeIn(bs[2])], FadeIn(ds[2], shift=UP * 0.2))
        self.L(4, [GrowArrow(ar[2]), FadeIn(bs[3]), GrowArrow(ar[3]), FadeIn(bs[4])],
               [FadeIn(ds[3], shift=UP * 0.2)])
        self.L(5, [FadeIn(ds[4], shift=UP * 0.2), GrowArrow(ar[4]), FadeIn(bs[5])], FadeIn(ds[5], shift=UP * 0.2))
        self.L(6, FadeIn(boot, shift=UP * 0.2))


# ---------------------------------------------------------------- reset vector
class Reset(Sec):
    SID = "reset"

    def body(self):
        t = title("Step zero: the reset vector")
        rv = chip("out of reset, the CPU fetches from a fixed address", BLUE, 22)
        x_head = T("x86 PC", 26, YELLOW, weight="BOLD")
        x_box = box("firmware flash", 3.6, 1.0, YELLOW, size=22, sub="mapped just below 4 GiB")
        x_addr = T("0xFFFFFFF0", 24, YELLOW, mono=True)
        x_mode = T("starts in 16-bit real mode, like an 8086", 18, DIM)
        xc = VGroup(x_head, x_addr, x_box, x_mode).arrange(DOWN, buff=0.25)
        a_head = T("ARM system on chip", 26, GREEN, weight="BOLD")
        rom = box("boot ROM", 2.4, 0.8, GREEN, size=22, sub="mask ROM, set at the factory")
        soc = VGroup(rom)
        frame = box("", 4.2, 1.9, DIM).move_to(rom)
        soc_lab = T("the SoC", 18, DIM).next_to(frame, UP, buff=0.08).align_to(frame, LEFT).shift(RIGHT * 0.15)
        ac = VGroup(a_head, VGroup(soc_lab, frame, soc)).arrange(DOWN, buff=0.25)
        cols = VGroup(xc, ac).arrange(RIGHT, buff=1.5, aligned_edge=UP)
        hw = chip("the first code is fixed in hardware, not on your disk", RED, 22)
        allg = VGroup(rv, cols, hw).arrange(DOWN, buff=0.45)
        fit(allg, t)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(rv, shift=UP * 0.2))
        self.L(2, FadeIn(xc, shift=UP * 0.2))
        self.L(3, FadeIn(ac, shift=UP * 0.2))
        self.L(4, FadeIn(hw, shift=UP * 0.2))


# ---------------------------------------------------------------- firmware
FW_O = ["$ cat /sys/class/dmi/id/{bios_vendor,bios_version,sys_vendor,product_name}  # loop shortened",
        "bios_vendor   SeaBIOS",
        "bios_version  rel-1.16.3-0-ga6ed6b701f0a-prebuilt.qemu.org",
        "sys_vendor    QEMU",
        "product_name  Standard PC (i440FX + PIIX, 1996)",
        "$ ls -d /sys/firmware/efi",
        "ls: cannot access '/sys/firmware/efi': No such file or directory"]


class Firmware(Sec):
    SID = "firmware"

    def body(self):
        t = title("Firmware: BIOS or UEFI")
        post = chip("tests and initializes: memory, PCI devices, keyboard, screen", YELLOW, 20)
        bios = VGroup(T("BIOS", 24, YELLOW, weight="BOLD"),
                      T("reads sector 0 (512 bytes, the MBR)\ninto memory and jumps to it", 19)).arrange(DOWN, buff=0.15)
        uefi = VGroup(T("UEFI", 24, BLUE, weight="BOLD"),
                      T("reads the FAT EFI system partition,\nruns an executable from it", 19)).arrange(DOWN, buff=0.15)
        cols = VGroup(bios, uefi).arrange(RIGHT, buff=1.4, aligned_edge=UP)
        tm = term(FW_O, 19, head=ENV)
        allg = VGroup(post, cols, tm).arrange(DOWN, buff=0.35)
        fit(allg, t)
        reveal(tm, 0)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(post, shift=UP * 0.2))
        self.L(2, FadeIn(bios, shift=UP * 0.2))
        self.L(3, FadeIn(uefi, shift=UP * 0.2))
        b = hl(VGroup(*tm.lines[1:5]), YELLOW)
        self.L(4, FadeIn(tm), show(tm, 0, 5), Create(b))
        self.L(5, show(tm, 5, 7), swap(b, hl(tm.lines[6], RED)), Indicate(bios[0], color=YELLOW))


# ---------------------------------------------------------------- embedded
class Embedded(Sec):
    SID = "embedded"

    def body(self):
        t = title("On a board: boot ROM, SPL, U-Boot", "a general picture; details vary by SoC")
        bs = chain(["boot ROM", "SPL", "U-Boot", "kernel"], [GREEN, YELLOW, PURPLE, BLUE], w=2.4, size=22, buff=0.8)
        subs = ["in the SoC;\nreads boot pins / fuses:\neMMC, SD, SPI, USB",
                "runs from on-chip SRAM\n(DRAM not ready yet);\nsets up DRAM",
                "full bootloader,\nnow in DRAM",
                "+ device tree\n+ maybe an initramfs"]
        ds = VGroup(*[T(s, 16, DIM) for s in subs])
        hab = chip("i.MX: the ROM can check a signature on the first image -> secure boot", RED, 20)
        allg = VGroup(bs, ds, hab).arrange(DOWN, buff=0.5)
        fit(allg, t, buff=0.6)
        for d, b in zip(ds, bs):
            d.next_to(b, DOWN, buff=0.3)
        ar = links(bs)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, FadeIn(bs[0]), FadeIn(ds[0], shift=UP * 0.2))
        self.L(2, [GrowArrow(ar[0]), FadeIn(bs[1])], FadeIn(ds[1], shift=UP * 0.2))
        self.L(3, [GrowArrow(ar[1]), FadeIn(bs[2])], FadeIn(ds[2], shift=UP * 0.2))
        self.L(4, [GrowArrow(ar[2]), FadeIn(bs[3])], FadeIn(ds[3], shift=UP * 0.2))
        self.L(5, FadeIn(hab, shift=UP * 0.2), Indicate(bs[0], color=RED))


# ---------------------------------------------------------------- GRUB
GR_O = ["$ ls /boot/grub",
        "fonts gfxblacklist.txt grub.cfg grubenv i386-pc locale unicode.pf2",
        "$ ls -l /boot/grub/grub.cfg | awk '{print $1, $3, $9}'",
        "-rw------- root /boot/grub/grub.cfg"]


class Grub(Sec):
    SID = "grub"

    def body(self):
        t = title("The bootloader: GRUB")
        bs = chain(["MBR", "core image", "/boot/grub", "kernel"], [YELLOW, PURPLE, PURPLE, BLUE], w=2.4, size=21, buff=0.7)
        cap = T("BIOS mode: each piece loads the next", 18, DIM).next_to(bs, UP, buff=0.15)
        tm = term(GR_O, 21, head=ENV)
        did = chip("loads kernel + initramfs into RAM, sets the command line, jumps", GREEN, 20)
        proto = chip("Linux/x86 boot protocol: a header at offset 0x1F1 in the kernel image", BLUE, 20)
        allg = VGroup(VGroup(cap, bs), tm, did).arrange(DOWN, buff=0.4)
        fit(allg, t)
        proto.move_to(did)
        ar = links(bs)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(bs[0]), FadeIn(cap))
        self.L(1, LaggedStart(GrowArrow(ar[0]), FadeIn(bs[1]), GrowArrow(ar[1]), FadeIn(bs[2]), lag_ratio=0.3, run_time=1.4))
        b = hl(tm.lines[1], PURPLE)
        self.L(2, FadeIn(tm), show(tm, 0, 2), Create(b))
        self.L(3, show(tm, 2, 4), swap(b, hl(tm.lines[3], RED)))
        self.L(4, FadeOut(b), [GrowArrow(ar[2]), FadeIn(bs[3])], FadeIn(did, shift=UP * 0.2))
        self.L(5, [FadeOut(did), FadeIn(proto)])


# ---------------------------------------------------------------- command line
CMD_O = ["$ cat /proc/cmdline              # UUID hidden, wrapped",
         "BOOT_IMAGE=/boot/vmlinuz-6.8.0-31-generic root=UUID=... ro",
         "net.ifnames=0 biosdevname=0 netcfg/do_not_use_netplan=true"]
TOKENS = [("BOOT_IMAGE=...", "added by GRUB: the kernel file it loaded", PURPLE),
          ("root=UUID=...", "the partition with the real root file system", GREEN),
          ("ro", "mount it read-only first; read-write later, after fsck", YELLOW),
          ("net.ifnames=0", "old names like eth0; read by user space (udev)", BLUE)]


class Cmdline(Sec):
    SID = "cmdline"

    def body(self):
        t = title("The kernel command line")
        tm = term(CMD_O, 22, head=ENV)
        rws = VGroup()
        for tok, what, col in TOKENS:
            rws.add(VGroup(T(tok, 22, col, mono=True), T(what, 21)).arrange(RIGHT, buff=0.4))
        for r in rws:
            r[1].move_to([-1.6 + r[1].width / 2, r.get_y(), 0])
            r[0].move_to([-6.3 + r[0].width / 2, r.get_y(), 0])
        rws.arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        src = code(['pr_notice("Kernel command line: %s\\n", saved_command_line);'], 20,
                   head="init/main.c (v6.8), start_kernel()", language="c")
        allg = VGroup(tm, rws, src).arrange(DOWN, buff=0.4)
        fit(allg, t)
        self.add(t)
        self.L(0, FadeIn(tm, shift=UP * 0.2))
        for k in range(4):
            self.L(k + 1, FadeIn(rws[k], shift=RIGHT * 0.2))
        self.L(5, FadeIn(src, shift=UP * 0.2))


# ---------------------------------------------------------------- /boot
BOOT_O = ["$ ls -l /boot | grep -E 'vmlinuz-|initrd.img-|System.map|config-' | awk '{print $1, $5, $9}'",
          "-rw-r--r-- 287473 config-6.8.0-31-generic",
          "lrwxrwxrwx 27 initrd.img",
          "-rw-r--r-- 67114764 initrd.img-6.8.0-31-generic",
          "lrwxrwxrwx 27 initrd.img.old",
          "-rw------- 9047800 System.map-6.8.0-31-generic",
          "lrwxrwxrwx 24 vmlinuz",
          "-rw------- 14928264 vmlinuz-6.8.0-31-generic",
          "lrwxrwxrwx 24 vmlinuz.old"]


class BootDir(Sec):
    SID = "boot_dir"

    def body(self):
        t = title("What GRUB loaded: /boot")
        tm = term(BOOT_O, 21, head=ENV)
        fit(tm, t, buff=0.5)
        self.add(t)
        self.L(0, FadeIn(tm, shift=UP * 0.2))
        b = hl(tm.lines[7], BLUE)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(tm.lines[3], GREEN)))
        self.L(3, swap(b, VGroup(hl(tm.lines[5], DIM), hl(tm.lines[1], DIM))))
        self.L(4, swap(b, VGroup(hl(tm.lines[2], YELLOW), hl(tm.lines[4], YELLOW),
                                 hl(tm.lines[6], YELLOW), hl(tm.lines[8], YELLOW))))


# ---------------------------------------------------------------- kernel start
DM_O = ["$ dmesg",
        "dmesg: read kernel buffer failed: Operation not permitted",
        "$ cat /proc/sys/kernel/dmesg_restrict",
        "1"]


class Kernel(Sec):
    SID = "kernel"

    def body(self):
        t = title("The kernel starts")
        steps = ["decompression stub unpacks the real kernel",
                 "x86: switch to 64-bit long mode, first page tables",
                 "start_kernel()   (init/main.c)",
                 "memory, interrupts, timers, scheduler, command line",
                 "rootfs in RAM; unpack the initramfs into it"]
        cols = [DIM, YELLOW, BLUE, BLUE, GREEN]
        bs = VGroup(*[box(s, 8.4, 0.62, c, size=20) for s, c in zip(steps, cols)]).arrange(DOWN, buff=0.25)
        tm = term(DM_O, 20, head=ENV)
        allg = VGroup(bs, tm).arrange(DOWN, buff=0.35)
        fit(allg, t)
        self.add(t)
        for k in range(5):
            self.L(k, FadeIn(bs[k], shift=DOWN * 0.15))
        self.L(5, FadeIn(tm, shift=UP * 0.2), Create(hl(tm.lines[1], RED)))


# ---------------------------------------------------------------- PID 1 and 2
RI_C = ["/*",
        " * We need to spawn init first so that it obtains pid 1, ...",
        " */",
        "pid = user_mode_thread(kernel_init, NULL, CLONE_FS);",
        "...",
        "pid = kernel_thread(kthreadd, ...);"]
PS_O = ["$ ps -o pid,ppid,comm -p 1,2",
        "    PID    PPID COMMAND",
        "      1       0 systemd",
        "      2       0 kthreadd",
        "$ ps -e -o ppid= | grep -c '^ *2$'      # printed with a label",
        "kernel threads under kthreadd: 93"]


class Pid1(Sec):
    SID = "pid1"

    def body(self):
        t = title("rest_init(): PID 1 and PID 2")
        c = code(RI_C, 21, head="init/main.c (v6.8), rest_init(), simplified", language="c")
        tm = term(PS_O, 21, head=ENV)
        ex = chip("kernel_init finishes setup, then exec: PID 1 becomes a user-space program", GREEN, 20)
        allg = VGroup(c, tm, ex).arrange(DOWN, buff=0.3)
        c.align_to(tm, LEFT)
        fit(allg, t)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[1:4]), GREEN)
        self.L(1, Create(b))
        self.L(2, swap(b, hl(c.lines[5], BLUE)))
        self.L(3, FadeOut(b), FadeIn(tm), show(tm, 0, 4))
        self.L(4, show(tm, 4, 6), Create(hl(tm.lines[5], BLUE)))
        self.L(5, FadeIn(ex, shift=UP * 0.2))


# ---------------------------------------------------------------- why an initramfs
class WhyInitramfs(Sec):
    SID = "why_initramfs"

    def body(self):
        t = title("Why an initramfs?")
        kinds = VGroup(*[chip(s, DIM, 19) for s in ("SATA", "NVMe", "virtio", "RAID", "LVM", "encrypted", "network")]).arrange(RIGHT, buff=0.2)
        a = box("driver module", 3.0, 0.8, YELLOW, size=21)
        b = box("on the root fs", 3.0, 0.8, RED, size=21)
        c = box("need the driver\nto mount root", 3.0, 1.0, YELLOW, size=19)
        cyc = VGroup(a, b, c).arrange(RIGHT, buff=0.9)
        fix = chip("initramfs: a small file system in RAM with the tools and modules to find root", GREEN, 20)
        doc = T("\"...the kernel checks to see if rootfs contains a file \"init\",\n"
                "and if so it executes it as PID 1.\"   (Documentation/filesystems/ramfs-rootfs-initramfs.rst)", 17, BLUE)
        skip = chip("disk driver built in? you can skip it (common on embedded)", PURPLE, 20)
        allg = VGroup(kinds, cyc, fix, doc, skip).arrange(DOWN, buff=0.4)
        fit(allg, t)
        a1 = Arrow(a.get_right(), b.get_left(), buff=0.08, color=DIM, stroke_width=4)
        a2 = Arrow(b.get_right(), c.get_left(), buff=0.08, color=DIM, stroke_width=4)
        self.add(t)
        self.L(0, 0.3)
        self.L(1, LaggedStart(*[FadeIn(k, shift=UP * 0.2) for k in kinds], lag_ratio=0.15, run_time=1.2))
        self.L(2, FadeIn(a), [GrowArrow(a1), FadeIn(b)], [GrowArrow(a2), FadeIn(c)])
        self.L(3, FadeIn(fix, shift=UP * 0.2))
        self.L(4, FadeIn(doc, shift=UP * 0.2))
        self.L(5, FadeIn(skip, shift=UP * 0.2))


# ---------------------------------------------------------------- the real initramfs
IR_O = ["$ file -L /boot/initrd.img",
        "/boot/initrd.img: ASCII cpio archive (SVR4 with no CRC)",
        "$ unmkinitramfs /boot/initrd.img $T && du -sh $T/*      # shortened",
        "92K   early",
        "7.6M  early2",
        "46M   early3",
        "35M   main",
        "early/kernel/x86/microcode/AuthenticAMD.bin",
        "early2/kernel/x86/microcode/GenuineIntel.bin",
        "early3: 1138 files, 1001 of them .ko.zst modules",
        "main: 343 files, 0 of them .ko.zst modules"]


class InitrdParts(Sec):
    SID = "initrd_parts"

    def body(self):
        t = title("Unpacking the real initramfs")
        tm = term(IR_O, 21, head=ENV)
        fit(tm, t, buff=0.4)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm, shift=UP * 0.2))
        b = hl(tm.lines[1], GREEN)
        self.L(1, show(tm, 1, 2), Create(b))
        self.L(2, show(tm, 2, 7), swap(b, hl(VGroup(*tm.lines[3:7]), BLUE)))
        self.L(3, show(tm, 7, 9), swap(b, VGroup(hl(VGroup(*tm.lines[3:5]), YELLOW), hl(VGroup(*tm.lines[7:9]), YELLOW))))
        self.L(4, show(tm, 9, 10), swap(b, VGroup(hl(tm.lines[5], PURPLE), hl(tm.lines[9], PURPLE))))
        self.L(5, show(tm, 10, 11), swap(b, VGroup(hl(tm.lines[6], GREEN), hl(tm.lines[10], GREEN))))


# ---------------------------------------------------------------- /init
INIT_C = ["#!/bin/sh                                              # 388 lines",
          "17:  mount -t sysfs -o nodev,noexec,nosuid sysfs /sys",
          "18:  mount -t proc -o nodev,noexec,nosuid proc /proc",
          "21:  for x in $(cat /proc/cmdline); do",
          "106:     root=*)",
          "40:  mount -t devtmpfs -o nosuid,mode=0755 udev /dev",
          "292: mountroot",
          "scripts/local:218:  mount ${roflag} ... \"${ROOT}\" \"${rootmnt?}\"",
          "332: if ! validate_init \"$init\"; then",
          "333:     echo \"Target filesystem doesn't have requested ${init}.\"",
          "386: exec run-init ${drop_caps} \"${rootmnt}\" \"${init}\" \"$@\" ..."]


class InitScript(Sec):
    SID = "init_script"

    def body(self):
        t = title("/init: a 388-line shell script")
        c = code(INIT_C, 20, head="/init from this VPS's initramfs (grep -n excerpts, out of order)", language="bash")
        same = chip("exec replaces the program, not the process: still PID 1", GREEN, 21)
        allg = VGroup(c, same).arrange(DOWN, buff=0.3)
        fit(allg, t)
        self.add(t)
        b = hl(c.lines[0])
        self.L(0, FadeIn(c, shift=UP * 0.2), Create(b))
        self.L(1, swap(b, hl(VGroup(*c.lines[1:3]), BLUE)))
        self.L(2, swap(b, hl(VGroup(*c.lines[3:5]), YELLOW)))
        self.L(3, swap(b, hl(c.lines[5], BLUE)))
        self.L(4, swap(b, hl(VGroup(*c.lines[6:8]), GREEN)))
        self.L(5, swap(b, hl(VGroup(*c.lines[8:10]), RED)))
        self.L(6, swap(b, hl(c.lines[10], PURPLE)), FadeIn(same, shift=UP * 0.2))


# ---------------------------------------------------------------- fallback
KI_C = ["if (ramdisk_execute_command)      /* rdinit=, default \"/init\" */",
        "    run_init_process(ramdisk_execute_command);",
        "if (execute_command)              /* init= */",
        "    run_init_process(execute_command);",
        "if (CONFIG_DEFAULT_INIT[0] != '\\0')",
        "    run_init_process(CONFIG_DEFAULT_INIT);",
        "if (!try_to_run_init_process(\"/sbin/init\") ||",
        "    !try_to_run_init_process(\"/etc/init\") ||",
        "    !try_to_run_init_process(\"/bin/init\") ||",
        "    !try_to_run_init_process(\"/bin/sh\"))",
        "    return 0;",
        "panic(\"No working init found.  Try passing init= option to kernel. \"",
        "      \"See Linux Documentation/admin-guide/init.rst for guidance.\");"]


class Fallback(Sec):
    SID = "fallback"

    def body(self):
        t = title("No /init? kernel_init() tries a list")
        c = code(KI_C, 19, head="init/main.c (v6.8), kernel_init(), simplified (error checks dropped)", language="c")
        r1 = chip("rescue: boot with  init=/bin/sh", YELLOW, 21)
        r2 = chip("Ubuntu initramfs:  break=mountroot  (/init line 289: maybe_break mountroot)", BLUE, 20)
        allg = VGroup(c, r1, r2).arrange(DOWN, buff=0.25)
        fit(allg, t)
        self.add(t)
        self.L(0, FadeIn(c, shift=UP * 0.2))
        b = hl(VGroup(*c.lines[0:4]))
        self.L(1, Create(b))
        self.L(2, swap(b, hl(VGroup(*c.lines[4:11]))))
        self.L(3, swap(b, hl(VGroup(*c.lines[11:13]), RED)))
        self.L(4, FadeOut(b), FadeIn(r1, shift=UP * 0.2))
        self.L(5, FadeIn(r2, shift=UP * 0.2))


# ---------------------------------------------------------------- systemd
SD_O = ["$ ls -l /sbin/init | awk '{print $1, $9, $10, $11}'",
        "lrwxrwxrwx /sbin/init -> ../lib/systemd/systemd",
        "$ systemctl get-default",
        "graphical.target",
        "$ systemctl list-units --type=service --state=running --no-legend | wc -l",
        "21"]


class Systemd(Sec):
    SID = "systemd"

    def body(self):
        t = title("PID 1: systemd")
        tm = term(SD_O, 21, head=ENV)
        n1 = chip("PID 1 adopts orphans and reaps them (video linux03)", BLUE, 20)
        n2 = chip("PID 1 must never exit: if it dies, the kernel panics", RED, 20)
        n3 = chip("units: services, mounts, sockets, targets, with dependencies", PURPLE, 20)
        n4 = chip("units with no dependency between them start in parallel", GREEN, 20)
        notes = VGroup(n1, n2, n3, n4).arrange(DOWN, buff=0.2)
        allg = VGroup(tm, notes).arrange(DOWN, buff=0.35)
        fit(allg, t)
        reveal(tm, 0)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 0, 2))
        self.L(1, FadeIn(n1, shift=UP * 0.2))
        self.L(2, FadeIn(n2, shift=UP * 0.2))
        self.L(3, FadeIn(n3, shift=UP * 0.2), show(tm, 4, 6))
        self.L(4, show(tm, 2, 4), Create(hl(tm.lines[3], YELLOW)))
        self.L(5, FadeIn(n4, shift=UP * 0.2))


# ---------------------------------------------------------------- systemd-analyze
AN_O = ["$ systemd-analyze",
        "Startup finished in 2.923s (kernel) + 5.118s (userspace) = 8.041s",
        "graphical.target reached after 5.054s in userspace.",
        "$ systemd-analyze critical-chain          # shortened",
        "graphical.target @5.054s",
        "└─multi-user.target @5.049s",
        "  └─apport.service @4.411s +634ms",
        "    └─remote-fs.target @4.401s",
        "      └─remote-fs-pre.target @4.397s",
        "$ systemd-analyze blame | head -4           # shortened",
        "2.861s dev-sda1.device",
        "2.016s snapd.seeded.service",
        "1.903s certbot.service",
        "1.878s snapd.service"]


class Analyze(Sec):
    SID = "analyze"

    def body(self):
        t = title("How long did it take?")
        tm = term(AN_O, 20, head=ENV)
        n1 = chip("UEFI would add firmware + loader time; BIOS cannot tell", YELLOW, 20)
        n2 = chip("blame times overlap: optimize the critical chain", GREEN, 20)
        allg = VGroup(tm, n1).arrange(DOWN, buff=0.25)
        fit(allg, t)
        n2.move_to(n1)
        reveal(tm, 1)
        self.add(t)
        self.L(0, FadeIn(tm), show(tm, 1, 3))
        b = hl(tm.lines[1], BLUE)
        self.L(1, Create(b))
        self.L(2, FadeIn(n1, shift=UP * 0.2))
        self.L(3, show(tm, 3, 9), swap(b, hl(VGroup(*tm.lines[4:9]), PURPLE)))
        self.L(4, show(tm, 9, 14), swap(b, hl(VGroup(*tm.lines[10:13]), YELLOW)))
        self.L(5, FadeOut(b), [FadeOut(n1), FadeIn(n2)])


# ---------------------------------------------------------------- embedded end
CMP = [("hardware description", "ACPI tables", "a device tree blob (DTB) from U-Boot"),
       ("command line", "from the GRUB config", "U-Boot's bootargs variable"),
       ("root file system", "found by the initramfs", "often drivers built in, root= an eMMC partition"),
       ("init", "systemd", "systemd, BusyBox init, or one application")]


class EmbeddedEnd(Sec):
    SID = "embedded_end"

    def body(self):
        t = title("The same steps on a board", "a general picture; details vary by product")
        hdr = VGroup(T("", 20), T("this VPS", 22, YELLOW, weight="BOLD"), T("typical embedded board", 22, GREEN, weight="BOLD"))
        rws = [hdr] + [VGroup(T(a, 20, DIM), T(b, 20), T(c, 20)) for a, b, c in CMP]
        xs = [-6.4, -2.6, 0.9]
        for i, r in enumerate(rws):
            for j, cell in enumerate(r):
                cell.move_to([xs[j] + cell.width / 2, -i * 0.8, 0])
        table = VGroup(*rws)
        fit(table, t, buff=0.6)
        self.add(t)
        self.L(0, FadeIn(hdr))
        for k in range(1, 5):
            self.L(k, FadeIn(rws[k], shift=UP * 0.2))


# ---------------------------------------------------------------- debug
DBG = [("no output at all", "firmware, boot order, bootloader", YELLOW),
       ("VFS: Unable to mount root fs", "kernel: missing driver or wrong root=", BLUE),
       ("(initramfs) shell prompt", "initramfs: root device not found (UUID? modules?)", GREEN),
       ("No working init found", "root mounted, but no init could run", RED),
       ("systemd emergency mode", "PID 1 fine, a unit failed (often fstab)", PURPLE)]


class Debug(Sec):
    SID = "debug"

    def body(self):
        t = title("When the boot fails: which stage?")
        rws = VGroup()
        for sym, stage, col in DBG:
            r = VGroup(T(sym, 21, col, mono=True), T(stage, 21))
            r[0].move_to([-6.4 + r[0].width / 2, 0, 0])
            r[1].move_to([-0.4 + r[1].width / 2, 0, 0])
            rws.add(r)
        rws.arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        hdr = VGroup(T("symptom", 18, DIM), T("stage to look at", 18, DIM))
        hdr[0].move_to([-6.4 + hdr[0].width / 2, 0, 0])
        hdr[1].move_to([-0.4 + hdr[1].width / 2, 0, 0])
        allg = VGroup(hdr, rws).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        fit(allg, t, buff=0.5)
        self.add(t)
        self.L(0, FadeIn(hdr))
        for k in range(5):
            self.L(k + 1, FadeIn(rws[k], shift=RIGHT * 0.2))


# ---------------------------------------------------------------- recap
class Recap(Sec):
    SID = "recap"

    def body(self):
        t = title("Recap")
        items = rows([(YELLOW, "the CPU starts at a fixed reset vector: firmware or a boot ROM"),
                      (YELLOW, "BIOS: boot sector; UEFI: an .efi file; boards: ROM -> SPL -> U-Boot"),
                      (PURPLE, "the bootloader loads kernel + initramfs and passes the command line"),
                      (BLUE, "start_kernel, then rest_init: PID 1 (kernel_init) and PID 2 (kthreadd)"),
                      (GREEN, "/init mounts the real root, execs /sbin/init: systemd, 8 s after the kernel")], 22, buff=0.38)
        nxt = chip("next: the ELF format", GREEN, 24)
        allg = VGroup(items, nxt).arrange(DOWN, buff=0.55)
        fit(allg, t, buff=0.5)
        self.add(t)
        for k in range(5):
            self.L(k, FadeIn(items[k], shift=RIGHT * 0.2))
        self.L(5, FadeIn(nxt, shift=UP * 0.2))
