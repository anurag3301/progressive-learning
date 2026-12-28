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
