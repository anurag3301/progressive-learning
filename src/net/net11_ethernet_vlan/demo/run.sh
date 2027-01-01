#!/bin/sh
# Reproduces every command shown in net11. Run on a small VPS (Ubuntu 24.04, Python 3.12).
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r 'python3 --version'

echo '--- 1. two hand-made frames'
r 'python3 make_frames.py'
r 'xxd -g1 -l 24 plain.bin'
r 'python3 frame.py plain.bin'

echo '--- 2. the same frame with a VLAN tag'
r 'xxd -g1 -l 24 tagged.bin'
r 'python3 frame.py tagged.bin'
r 'ls -l plain.bin tagged.bin | awk "{print \$5, \$9}"'

echo '--- 3. a toy switch'
r 'python3 switch.py'

echo '--- 4. the numbers, as the Linux headers know them'
r 'grep -E "define ETH_(ALEN|HLEN|ZLEN|DATA_LEN|P_IP|P_ARP|P_8021Q|P_IPV6)\s" /usr/include/linux/if_ether.h'

rm -f plain.bin tagged.bin
