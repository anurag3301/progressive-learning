#!/bin/sh
# Reproduces every command shown in crypto02. Run on Linux (small VPS, Ubuntu 24.04,
# coreutils 9.4, OpenSSL 3.0.13, Python 3.12). Secrets here are demo values only.
set -x
sha256sum --version | head -1
openssl version
python3 --version

# 1. a digest is a fixed-size fingerprint of any input
cat order.txt
sha256sum order.txt
printf 'pay 100 EUR to alice\n' | sha256sum
head -c 100000000 /dev/zero | sha256sum
printf '' | sha256sum
openssl dgst -sha256 order.txt

# 2. the avalanche effect
python3 avalanche.py 'pay 100 EUR to alice'

# 3. SHA-256 from scratch: padding, blocks, chaining values
python3 sha256.py 'abc'
python3 sha256.py 'pay 100 EUR to alice, and this line is long enough for two blocks'

# 4. generic attacks on a truncated hash: preimage 2^n vs collision 2^(n/2)
python3 birthday.py 16 20 24

# 5. length extension against SHA-256(secret || message), and HMAC
python3 length_ext.py

# 6. SHA-3 and SHA-512/256 are other options (not Merkle-Damgard with a full-state output)
openssl dgst -sha3-256 order.txt
openssl dgst -sha512-256 order.txt

rm -rf __pycache__
