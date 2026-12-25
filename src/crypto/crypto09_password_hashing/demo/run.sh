#!/bin/sh
# Reproduces every command shown in crypto09. Run on a small VPS (Ubuntu 24.04, Python 3.12,
# OpenSSL 3.0.13, 2 vCPU Xeon E5-2680 v4). Users and passwords are invented. Salts are random
# and timings vary. OpenSSL 3.0 has no Argon2 (it came with 3.2), so Argon2 is not run here.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
r python3 --version
r openssl version
r python3 wordlist.py
python3 leak.py
r cat plain.txt
r python3 crack.py plain
r cat salted.txt
r python3 crack.py salted
r "openssl speed -seconds 1 -bytes 16 sha256 2>/dev/null | tail -1"
r python3 pbkdf2.py
r python3 cost.py
# RFC 7914, section 12: scrypt("password", "NaCl", N=1024, r=8, p=16) starts with fdbabe1c
r openssl kdf -keylen 32 -kdfopt pass:password -kdfopt salt:NaCl -kdfopt n:1024 -kdfopt r:8 -kdfopt p:16 SCRYPT
r "python3 -c 'import hashlib; print(hashlib.scrypt(b\"password\", salt=b\"NaCl\", n=1024, r=8, p=16, dklen=32).hex())'"
r python3 crack.py scrypt
r python3 store.py
r openssl passwd -6 -salt Zk3nQ8sVt1 Summer2024!
rm -rf plain.txt salted.txt scrypt.txt __pycache__
