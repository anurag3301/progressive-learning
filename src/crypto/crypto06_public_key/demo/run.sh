#!/bin/sh
# Reproduces every command shown in crypto06. Run on a small VPS (Ubuntu 24.04,
# kernel 6.8, OpenSSL 3.0.13, Python 3.12, python3-cryptography 41.0.7, x86-64).
# libsodium is not installed there, so X25519 comes from OpenSSL (CLI and Python).
# Keys are random by design: your hex values will differ.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }

r openssl version
r python3 --version
r "python3 -c 'import cryptography; print(\"cryptography\", cryptography.__version__)'"

echo '--- 1. Diffie-Hellman: toy numbers, then ffdhe2048'
r openssl genpkey -genparam -algorithm DH -pkeyopt group:ffdhe2048 -out ffdhe2048.pem
r python3 dh_toy.py ffdhe2048.pem

echo '--- 2. the discrete log, by brute force'
r python3 dlog.py

echo '--- 3. textbook RSA'
r python3 rsa_toy.py
r python3 factor.py

echo '--- 4. a real RSA key'
r openssl genpkey -quiet -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out rsa.pem
r "openssl pkey -in rsa.pem -text -noout | grep -E -A3 '^(Private-Key|modulus|publicExponent)'"
r python3 rsa_real.py rsa.pem

echo '--- 5. elliptic curves: a toy curve'
r python3 ec_toy.py

echo '--- 6. X25519 from the RFC, and with OpenSSL'
r python3 x25519_scratch.py
r python3 exchange.py
r openssl genpkey -algorithm X25519 -out alice.pem
r openssl genpkey -algorithm X25519 -out bob.pem
r openssl pkey -in alice.pem -pubout -out alice.pub
r openssl pkey -in bob.pem -pubout -out bob.pub
r cat alice.pub
r "openssl pkeyutl -derive -inkey alice.pem -peerkey bob.pub | od -An -tx1"
r "openssl pkeyutl -derive -inkey bob.pem -peerkey alice.pub | od -An -tx1"
r "wc -c < alice.pem; wc -c < rsa.pem"

echo '--- 7. why DH alone is not enough'
r python3 mitm.py

echo '--- 8. speed (measured on a small VPS; varies between runs)'
r "openssl speed -seconds 2 rsa2048 2>/dev/null | tail -2"
r "openssl speed -seconds 2 ecdhx25519 2>/dev/null | tail -2"
r "openssl speed -seconds 2 ffdh2048 2>/dev/null | tail -2"

rm -rf __pycache__ ffdhe2048.pem rsa.pem alice.pem bob.pem alice.pub bob.pub
