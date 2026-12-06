#!/bin/sh
# Reproduces every command shown in crypto03. Run on Linux (small VPS, Ubuntu 24.04,
# OpenSSL 3.0.13, Python 3.12). Keys and IVs are public test values (FIPS 197,
# NIST SP 800-38A): never use fixed keys or IVs in real code.
# Writes the ECB/CBC/CTR images to ../assets/ (used by the scenes).
set -x
openssl version
python3 --version
K=2b7e151628aed2a6abf7158809cf4f3c
IV=000102030405060708090a0b0c0d0e0f
CTR=f0f1f2f3f4f5f6f7f8f9fafbfcfdfeff

# 1. AES is a keyed permutation on 16-byte blocks: FIPS 197 appendix C.1
python3 aes.py 000102030405060708090a0b0c0d0e0f 00112233445566778899aabbccddeeff
printf '00112233445566778899aabbccddeeff' | xxd -r -p | openssl enc -aes-128-ecb -K 000102030405060708090a0b0c0d0e0f -nopad | xxd -p

# 2. ECB: equal plaintext blocks give equal ciphertext blocks
printf 'ATTACK AT DAWN!!ATTACK AT DAWN!!RETREAT AT NOON!' > blocks.txt
xxd -c 16 blocks.txt
openssl enc -aes-128-ecb -K $K -nopad -in blocks.txt | xxd -c 16 -p

# 3. the ECB picture: a padlock, encrypted with ECB, CBC and CTR
python3 img.py make lock.raw
openssl enc -aes-128-ecb -K $K -nopad -in lock.raw -out lock.ecb
openssl enc -aes-128-cbc -K $K -iv $IV -nopad -in lock.raw -out lock.cbc
openssl enc -aes-128-ctr -K $K -iv $CTR -in lock.raw -out lock.ctr
ls -l lock.raw lock.ecb lock.cbc lock.ctr
python3 img.py blocks lock.raw
python3 img.py blocks lock.ecb
python3 img.py blocks lock.cbc
for f in raw ecb cbc ctr; do python3 img.py png lock.$f ../assets/lock_$f.png; done

# 4. padding: CBC pads to whole blocks (PKCS#7), CTR does not
printf 'hello' | openssl enc -aes-128-cbc -K $K -iv $IV | wc -c
printf '0123456789abcdef' | openssl enc -aes-128-cbc -K $K -iv $IV | wc -c
printf 'hello' | openssl enc -aes-128-cbc -K $K -iv $IV | openssl enc -d -aes-128-cbc -K $K -iv $IV -nopad | xxd
printf 'hello' | openssl enc -aes-128-ctr -K $K -iv $CTR | wc -c

# 5. CBC: same message, new IV, new ciphertext; and a bit flip
cat order.txt
openssl enc -aes-128-cbc -K $K -iv $IV -in order.txt | xxd -p
openssl enc -aes-128-cbc -K $K -iv 0f0e0d0c0b0a09080706050403020100 -in order.txt | xxd -p
cat memo.txt
openssl enc -aes-128-cbc -K $K -iv $IV -in memo.txt -out memo.cbc
python3 xor.py flip memo.cbc 4 08
openssl enc -d -aes-128-cbc -K $K -iv $IV -in memo.cbc | xxd

# 6. CTR: a keystream, NIST SP 800-38A F.5.1 test vector, then a bit flip
printf '6bc1bee22e409f96e93d7e117393172a' | xxd -r -p | openssl enc -aes-128-ctr -K $K -iv $CTR | xxd -p
openssl enc -aes-128-ctr -K $K -iv $CTR -in order.txt -out order.ctr
python3 xor.py flip order.ctr 4 08
openssl enc -d -aes-128-ctr -K $K -iv $CTR -in order.ctr

# 7. CTR nonce reuse: two messages, same key and same counter block
cat secret.txt
openssl enc -aes-128-ctr -K $K -iv $CTR -in order.txt -out c1
openssl enc -aes-128-ctr -K $K -iv $CTR -in secret.txt -out c2
python3 xor.py xor c1 c2 order.txt

# 8. speed: AES-NI on, then masked off (OPENSSL_ia32cap, bit 57 = AES-NI, bit 33 = PCLMULQDQ)
grep -o -m1 -w aes /proc/cpuinfo
openssl speed -elapsed -seconds 2 -bytes 16384 -evp aes-128-ctr 2>/dev/null | tail -1
OPENSSL_ia32cap="~0x200000200000000" openssl speed -elapsed -seconds 2 -bytes 16384 -evp aes-128-ctr 2>/dev/null | tail -1

rm -f blocks.txt lock.raw lock.ecb lock.cbc lock.ctr memo.cbc order.ctr c1 c2
