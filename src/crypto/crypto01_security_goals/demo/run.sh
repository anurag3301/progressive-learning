#!/bin/sh
# Reproduces every command shown in crypto01. Run on Linux (small VPS, Ubuntu 24.04,
# OpenSSL 3.0.13, Python 3.12). Keys and passwords here are demo values only.
# The salt is random, so hex dumps and HMAC values differ on every run.
set -x
openssl version

# 1. encrypt a payment order with AES-256-CTR (key derived from a password)
cat order.txt
od -An -c order.txt | head -2
openssl enc -aes-256-ctr -pbkdf2 -pass pass:correct-horse -in order.txt -out order.enc
wc -c order.txt order.enc
xxd order.enc

# 2. the attacker has no key, only knows the format; flip bits in the ciphertext
cp order.enc order.orig.enc
python3 flip.py order.enc 36 00000100 99000100
python3 flip.py order.enc 20 alice mallo
cmp -l order.orig.enc order.enc | wc -l
openssl enc -d -aes-256-ctr -pbkdf2 -pass pass:correct-horse -in order.enc; echo "exit status $?"

# 3. CBC is no better: flipping a byte in block 1 garbles block 1 and edits block 2
openssl enc -aes-256-cbc -pbkdf2 -pass pass:correct-horse -in order.txt -out cbc.enc
python3 flip.py cbc.enc 20 0 9
openssl enc -d -aes-256-cbc -pbkdf2 -pass pass:correct-horse -in cbc.enc | od -An -c; echo "exit status $?"

# 4. a plain hash does not help: the attacker recomputes it
cp order.orig.enc order.enc
sha256sum order.enc > order.enc.sha256
python3 flip.py order.enc 36 00000100 99000100
sha256sum -c order.enc.sha256
sha256sum order.enc > order.enc.sha256
sha256sum -c order.enc.sha256

# 5. a MAC needs a key the attacker does not have: encrypt-then-MAC with HMAC-SHA256
MK=6d61632d6b65792d6e6f742d7468652d656e632d6b65792d6465616d6f2121
cp order.orig.enc order.enc
openssl dgst -sha256 -mac HMAC -macopt hexkey:$MK order.enc | tee order.enc.mac
python3 flip.py order.enc 36 00000100 99000100
openssl dgst -sha256 -mac HMAC -macopt hexkey:$MK order.enc
openssl dgst -sha256 -mac HMAC -macopt hexkey:$MK order.enc | cmp -s - order.enc.mac && echo "MAC ok" || echo "MAC MISMATCH: reject, do not decrypt"

# 6. openssl enc refuses authenticated modes on purpose
openssl enc -aes-256-gcm -pbkdf2 -pass pass:correct-horse -in order.txt -out gcm.enc; echo "exit status $?"

# 7. Kerckhoffs: a secret algorithm with a short key falls to one known plaintext
python3 homebrew.py enc K3yS3cr3 order.txt order.hb
python3 homebrew.py enc K3yS3cr3 memo.txt memo.hb
xxd memo.hb | head -2
python3 homebrew.py crack order.txt order.hb memo.hb

set +x
rm -f order.enc order.orig.enc cbc.enc order.enc.sha256 order.enc.mac gcm.enc order.hb memo.hb
