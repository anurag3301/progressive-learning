#!/bin/sh
# Reproduces every command shown in crypto07 (signatures and certificates). Run on a
# small VPS (Ubuntu 24.04, OpenSSL 3.0.13, Python 3.12). Keys and dates are new on
# every run, so your hex values differ. Some verifications fail on purpose.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
rm -f *.key *.pub *.crt *.csr *.sig msg.txt

r openssl version

echo '--- 1. Ed25519: sign and verify'
r openssl genpkey -algorithm ed25519 -out alice.key
r openssl pkey -in alice.key -pubout -out alice.pub
r cat alice.pub
r "openssl pkey -in alice.pub -pubin -outform DER | wc -c"
r "echo 'pay bob 10 euros' > msg.txt"
r openssl pkeyutl -sign -inkey alice.key -rawin -in msg.txt -out msg.sig
r "wc -c < msg.sig; od -An -tx1 msg.sig | head -2"
r openssl pkeyutl -verify -pubin -inkey alice.pub -rawin -in msg.txt -sigfile msg.sig
r "echo 'pay bob 99 euros' > msg.txt"
r openssl pkeyutl -verify -pubin -inkey alice.pub -rawin -in msg.txt -sigfile msg.sig
r "echo 'pay bob 10 euros' > msg.txt"
r "openssl pkeyutl -sign -inkey alice.key -rawin -in msg.txt | cmp - msg.sig && echo same signature twice"

echo '--- 2. a tiny CA: root, intermediate, leaf'
r openssl genpkey -algorithm ed25519 -out root.key
r "openssl req -x509 -new -key root.key -subj '/CN=Tiny Root CA' -days 3650 -set_serial 1 -config ext.cnf -extensions v3_root -out root.crt"
r openssl genpkey -algorithm ed25519 -out inter.key
r "openssl req -new -key inter.key -subj '/CN=Tiny Intermediate CA' -out inter.csr"
r "openssl x509 -req -in inter.csr -CA root.crt -CAkey root.key -set_serial 4097 -days 1825 -extfile ext.cnf -extensions v3_inter -out inter.crt"
r openssl genpkey -algorithm ed25519 -out leaf.key
r "openssl req -new -key leaf.key -subj '/CN=server.test' -out leaf.csr"
r "openssl x509 -req -in leaf.csr -CA inter.crt -CAkey inter.key -set_serial 8193 -days 90 -extfile ext.cnf -extensions v3_leaf -out leaf.crt"
r "openssl x509 -in leaf.crt -noout -text | grep -v -E '^ +[0-9a-f]{2}:'"
r "openssl asn1parse -in leaf.crt | head -4; openssl asn1parse -in leaf.crt | tail -3"

echo '--- 3. verifying the chain'
r openssl verify -CAfile root.crt -untrusted inter.crt leaf.crt
r "openssl verify -CAfile root.crt -untrusted inter.crt -show_chain leaf.crt"
r openssl verify -CAfile root.crt leaf.crt
r openssl verify -CAfile root.crt -untrusted inter.crt -verify_hostname server.test leaf.crt
r openssl verify -CAfile root.crt -untrusted inter.crt -verify_hostname bank.example leaf.crt
r "openssl verify -CAfile root.crt -untrusted inter.crt -attime \$(date -d '+100 days' +%s) leaf.crt"

echo '--- 4. attacks that fail'
r python3 tamper.py leaf.crt evil.crt
r openssl verify -CAfile root.crt -untrusted inter.crt evil.crt
r "openssl req -new -key leaf.key -subj '/CN=bank.example' -out bank.csr"
r "openssl x509 -req -in bank.csr -CA leaf.crt -CAkey leaf.key -set_serial 666 -days 90 -extfile ext.cnf -extensions v3_leaf -out bank.crt"
r "cat inter.crt leaf.crt > untrusted.pem && openssl verify -CAfile root.crt -untrusted untrusted.pem bank.crt"
r openssl genpkey -algorithm ed25519 -out mallory.key
r "openssl req -x509 -new -key mallory.key -subj '/CN=Tiny Root CA' -days 3650 -set_serial 1 -config ext.cnf -extensions v3_root -out fake_root.crt"
r "openssl x509 -req -in leaf.csr -CA fake_root.crt -CAkey mallory.key -set_serial 7 -days 90 -extfile ext.cnf -extensions v3_leaf -out fake_leaf.crt"
r openssl verify -CAfile root.crt fake_leaf.crt

echo '--- 5. the real trust store'
r "awk '/BEGIN CERT/' /etc/ssl/certs/ca-certificates.crt | wc -l"

rm -f *.key *.pub *.crt *.csr *.sig *.pem msg.txt
