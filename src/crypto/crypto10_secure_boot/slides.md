<!-- Code slides for crypto10: files from demo/, output from demo/out.txt (small VPS). -->

---

## What you need

Only a shell and **openssl**, on Linux. No board, no root.

```sh
openssl version
```

```output
$ openssl version
OpenSSL 3.0.13 30 Jan 2024 (Library: OpenSSL 3.0.13 30 Jan 2024)
```

- This is a **model**: files in a folder stand for the flash chip and for the fuses.
- `sh run.sh` in `demo/` runs everything on these slides, in order.
- Keys are new on every run, so your hashes will differ.
- `mkimage` (U-Boot's signing tool) was not installed on this machine, so no real FIT image is built here.

---

## The factory: build.sh

Work from the end of the chain back to the start: filesystem, kernel, bootloader, fuses.

```sh build.sh
# build.sh: what the manufacturer does, once, in a safe place
mkdir -p keys flash
for k in root kernel; do
  openssl genrsa -out keys/$k.key 2048 2>/dev/null
  openssl rsa -in keys/$k.key -pubout -out keys/$k.pub 2>/dev/null
done
sign() { openssl dgst -sha256 -sign keys/$1.key -out flash/$2.sig flash/$2; }

# the root filesystem: just some data
echo "rootfs v1: login, network, apps" > flash/rootfs

# the kernel carries the hash of the rootfs, and is signed with the kernel key
echo "kernel v1" > flash/kernel
echo "rootfs-hash $(sha256sum < flash/rootfs | cut -d' ' -f1)" >> flash/kernel
sign kernel kernel

# the bootloader carries the kernel public key, and is signed with the root key
echo "bootloader v1" > flash/bootloader
cat keys/kernel.pub >> flash/bootloader
sign root bootloader

# the root public key is in flash; only its hash is burned into the chip
cp keys/root.pub flash/root.pub
sha256sum < keys/root.pub | cut -d' ' -f1 > fuses
```

- The kernel carries a **hash**. The bootloader carries a **public key**.
- The private keys stay in `keys/`. They never go into `flash/`.

---

## What ended up in flash

```sh
sh build.sh
ls flash
head -4 flash/bootloader
cat flash/kernel
wc -c flash/kernel.sig
cat fuses
```

```output
$ ls flash
bootloader
bootloader.sig
kernel
kernel.sig
rootfs
root.pub

$ head -4 flash/bootloader
bootloader v1
-----BEGIN PUBLIC KEY-----
MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAwlysATnEPEr4/ApxIrmd
/4RePHO4VroeH8XDO1uuGk9MeMmwJqoZp0ZbmUTbdVhWYU0hv31tmU2fMb2eQwOz

$ cat flash/kernel
kernel v1
rootfs-hash 15875eaa4cec24ee2fa4cb12ac76fda41913fbc83724a4b79cda8bc31e7bee8d

$ wc -c flash/kernel.sig
256 flash/kernel.sig

$ cat fuses
6693d9a235dc328f096415b3952b5c7876a4fe487cba705949ca5dca6fdb464d
```

- A 2048-bit RSA signature is always 256 bytes, however large the kernel is.
- `fuses` holds the SHA-256 hash of the root public key, not the key.

---

## The board: boot.sh

Four checks. Each one uses only something that was already checked, or the fuses.

```sh boot.sh
# boot.sh: what the board does at every power on
check() {                       # check "who" "what" command...
  who=$1; what=$2; shift 2
  if "$@" >/dev/null 2>&1; then printf '%-11s %-28s ok\n' "$who" "$what"
  else printf '%-11s %-28s BAD\n' "$who" "$what"; echo "STOP"; exit 1; fi
}
hash_is()   { [ "$(sha256sum < $1 | cut -d' ' -f1)" = "$2" ]; }
signed_by() { openssl dgst -sha256 -verify $1 -signature $2.sig $2; }

# 1. boot ROM: trusts only the fuses
check "boot ROM"   "root key matches the fuses" hash_is flash/root.pub "$(cat fuses)"
check "boot ROM"   "bootloader signature"       signed_by flash/root.pub flash/bootloader

# 2. bootloader: trusts the key it carries
sed -n '/BEGIN/,/END/p' flash/bootloader > ram_kernel.pub
check "bootloader" "kernel signature"           signed_by ram_kernel.pub flash/kernel

# 3. kernel: trusts the hash it carries
want=$(sed -n 's/^rootfs-hash //p' flash/kernel)
check "kernel"     "rootfs hash"                hash_is flash/rootfs "$want"

echo "running: $(cat flash/rootfs)"
```

- `check` stops the boot at the first failure.
- The bootloader's key is read **after** the bootloader's own signature was verified. The order matters.

---

## A normal boot

```sh
sh boot.sh
```

```output
$ sh boot.sh
boot ROM    root key matches the fuses   ok
boot ROM    bootloader signature         ok
bootloader  kernel signature             ok
kernel      rootfs hash                  ok
running: rootfs v1: login, network, apps
```

---

## Mallory's tools: attack.sh

She can write everything in `flash/`. She does not have our private keys, and she cannot change `fuses`.

```sh attack.sh
# attack.sh N: Mallory can write the whole flash, but has none of our private keys
fix_hash() { sed -i "s/^rootfs-hash .*/rootfs-hash $(sha256sum < flash/rootfs | cut -d' ' -f1)/" flash/kernel; }
sign()     { openssl dgst -sha256 -sign mallory.key -out flash/$1.sig flash/$1; }

# 1. change the root filesystem
echo "rootfs v1: login, network, apps, SPYWARE" > flash/rootfs
[ $1 -ge 2 ] || exit 0

# 2. also write the new hash into the kernel
fix_hash
[ $1 -ge 3 ] || exit 0

# 3. also sign that kernel with her own key, and put her key in the bootloader
openssl genrsa -out mallory.key 2048 2>/dev/null
openssl rsa -in mallory.key -pubout -out mallory.pub 2>/dev/null
sign kernel
{ echo "bootloader v1"; cat mallory.pub; } > flash/bootloader
[ $1 -ge 4 ] || exit 0

# 4. also sign that bootloader, and replace the root key
sign bootloader
cp mallory.pub flash/root.pub
```

- Attack 2 includes attack 1, attack 3 includes attack 2, and so on.

---

## Attacks 1 and 2

```sh
sh attack.sh 1
sh boot.sh
```

```output
$ sh boot.sh
boot ROM    root key matches the fuses   ok
boot ROM    bootloader signature         ok
bootloader  kernel signature             ok
kernel      rootfs hash                  BAD
STOP
```

```sh
sh attack.sh 2
sh boot.sh
```

```output
$ sh boot.sh
boot ROM    root key matches the fuses   ok
boot ROM    bootloader signature         ok
bootloader  kernel signature             BAD
STOP
```

- Attack 1: the filesystem no longer matches the hash in the kernel.
- Attack 2: the hash is right now, but the kernel was edited, so its signature is wrong.
- `run.sh` restores the original flash between the attacks.

---

## Attacks 3 and 4

```sh
sh attack.sh 3
sh boot.sh
```

```output
$ sh boot.sh
boot ROM    root key matches the fuses   ok
boot ROM    bootloader signature         BAD
STOP
```

```sh
sh attack.sh 4
sh boot.sh
```

```output
$ sh boot.sh
boot ROM    root key matches the fuses   BAD
STOP
```

- Attack 3: her key is in the bootloader, so the bootloader's signature is wrong.
- Attack 4: every signature is valid, but her root key does not match the fuses.
- Each repair moves the failure **one link closer to the hardware**.

---

## Rollback: an old image is still signed

After an update to version 2, put the version 1 files back.

```sh
cp old/kernel old/kernel.sig old/rootfs flash/
sh boot.sh
```

```output
$ cp old/kernel old/kernel.sig old/rootfs flash/

$ sh boot.sh
boot ROM    root key matches the fuses   ok
boot ROM    bootloader signature         ok
bootloader  kernel signature             ok
kernel      rootfs hash                  ok
running: rootfs v1: login, network, apps
```

- All four checks pass, because version 1 really was signed by us.
- The fix is a **minimum version** in hardware that can only go up, compared at boot.
- Exercise: add a `version` line to the kernel and a `min_version` file next to `fuses`, and refuse old kernels.

---

## The same thing on a real board

- **i.MX (HABv4)**: the ROM code checks a table of keys against the SRK hash in the fuses, then verifies U-Boot.
- The chip starts **open**: a failed check is reported, but it still boots. Burning one more fuse makes it **closed**. This can't be undone.
- **U-Boot**: verifies a FIT image with a public key stored in its own control device tree.
- **Root filesystem**: a real one is too large to hash at every boot. **dm-verity** uses a tree of hashes and checks each block when it is read.

The documented U-Boot command, not run here:

```sh
mkimage -f kernel.its -k keys -K u-boot.dtb -r kernel.fit
```

- `-k`: the folder with the private key. `-K`: where to put the public key. `-r`: a valid signature is **required**.

---

## Cheat sheet

- Check the next stage **before** you run it.
- Each stage carries a key or a hash for the next one.
- The first link must be something nobody can rewrite: ROM code plus fuses.
- The device holds only **public** keys.
- A valid signature says who made it, not that it is new.
- Test on an open chip first. Close it last.
- Keep the root private key offline: if it is lost or stolen, the fuses can't be changed.

Next: **crypto11_constant_time**, secrets that leak through time.
