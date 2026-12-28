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
