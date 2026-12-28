#!/bin/sh
# Reproduces every command shown in crypto10. Needs only sh and openssl.
# A model of a boot chain: files stand for the flash and the fuses.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
clean() { rm -rf keys flash good old fuses ram_kernel.pub mallory.key mallory.pub; }
restore() { rm -rf flash; cp -r good flash; }
clean

echo "--- build and boot"
r openssl version
r sh build.sh
r ls flash
r head -4 flash/bootloader
r cat flash/kernel
r wc -c flash/kernel.sig
r cat fuses
r sh boot.sh
cp -r flash good

echo "--- Mallory climbs the chain"
for n in 1 2 3 4; do
  r sh attack.sh $n
  r sh boot.sh
  restore
done

echo "--- an update, then an old image comes back"
cp -r flash old
echo "rootfs v2: login (bug fixed), network, apps" > flash/rootfs
echo "kernel v2" > flash/kernel
echo "rootfs-hash $(sha256sum < flash/rootfs | cut -d' ' -f1)" >> flash/kernel
openssl dgst -sha256 -sign keys/kernel.key -out flash/kernel.sig flash/kernel
r sh boot.sh
r cp old/kernel old/kernel.sig old/rootfs flash/
r sh boot.sh
clean
