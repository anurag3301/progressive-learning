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
