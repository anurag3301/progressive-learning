#!/bin/sh
# Reproduces every command shown in crypto04. Run on a small VPS (Ubuntu 24.04,
# Python 3.12, python3-cryptography 41.0.7 on OpenSSL 3.0.13). libsodium is not
# installed on that VPS, so the AEAD demos use OpenSSL through Python's cryptography
# package. All keys and nonces are public demo values (common.py).
openssl version
python3 -c 'import cryptography; print("cryptography", cryptography.__version__)'

echo '--- 1. HMAC (RFC 2104), RFC 4231 test case 2'
python3 hmac_check.py
printf 'what do ya want for nothing?' | openssl dgst -sha256 -hmac Jefe

echo '--- 2. encrypt-then-MAC by hand'
python3 etm.py

echo '--- 3. Poly1305 from scratch, RFC 8439 2.5.2'
python3 poly1305.py

echo '--- 4. AEAD: ChaCha20-Poly1305 and AES-GCM, tampering'
python3 aead.py

echo '--- 5. GCM = CTR + GHASH, and nonce reuse'
python3 gcm_parts.py

echo '--- 6. speed (16 KiB buffers, 2 s each), then AES-NI and PCLMULQDQ masked off'
grep -o -m1 -w -E 'aes|pclmulqdq' /proc/cpuinfo | sort -u | tr '\n' ' '; echo
for a in aes-128-gcm aes-256-gcm chacha20-poly1305; do
  openssl speed -elapsed -seconds 2 -bytes 16384 -evp $a 2>/dev/null | tail -1
done
OPENSSL_ia32cap="~0x200000200000000" openssl speed -elapsed -seconds 2 -bytes 16384 -evp aes-128-gcm 2>/dev/null | tail -1

rm -rf __pycache__
