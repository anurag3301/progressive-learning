#!/bin/sh
# Reproduces every command shown in crypto08 (the TLS 1.3 handshake).
# Run on a small VPS (Ubuntu 24.04, OpenSSL 3.0.13, Python 3.12). Everything is local:
# one openssl s_server on 127.0.0.1, several openssl s_client connections to it.
r() { printf '%s\n' "\$ $*"; sh -c "$*" 2>&1; echo; }
rm -f keys1.txt keys2.txt
r "openssl version"
r "openssl req -x509 -newkey ed25519 -nodes -keyout key.pem -out cert.pem -days 1 -subj /CN=localhost 2>/dev/null"
r "openssl x509 -in cert.pem -noout -subject -issuer"

# one server for the next four connections
printf '%s\n\n' '$ openssl s_server -accept 4433 -cert cert.pem -key key.pem -www -naccept 4 &'
openssl s_server -accept 4433 -cert cert.pem -key key.pem -www -naccept 4 > /dev/null 2>&1 &
sleep 1
C="openssl s_client -connect 127.0.0.1:4433 -servername localhost -CAfile cert.pem"
S13="-tls1_3 -ciphersuites TLS_AES_128_GCM_SHA256"

# 1. a traced TLS 1.3 handshake
r "$C $S13 -trace -msgfile trace13.txt < /dev/null 2>&1 | grep -E '^New,|Peer signature|Server Temp Key|Verification:|has read'"
r "grep -E '^(Sent|Received) Record|Content Type|^    [A-Za-z]+, Length=|_version=|session_id|cipher_suite|\{0x13|extension_type=(server_name|supported_versions|signature_algorithms|key_share|psk_key)|ed25519 \(|TLS 1.3 \(772\)|NamedGroup|key_exchange:|psk_dhe_ke' trace13.txt"

# 2. two handshakes with -msg and a key log, checked by tls13_check.py
r "printf 'GET / HTTP/1.0\r\n\r\n' | $C $S13 -msg -msgfile msg1.txt -keylogfile keys1.txt -ign_eof 2>&1 | grep -E '^HTTP/'"
r "cut -c1-100 keys1.txt"
r "python3 tls13_check.py msg1.txt keys1.txt"
r "printf 'GET / HTTP/1.0\r\n\r\n' | $C $S13 -msg -msgfile msg2.txt -keylogfile keys2.txt -ign_eof 2>&1 | grep -E '^HTTP/'"
r "python3 tls13_check.py msg2.txt keys2.txt | grep -E 'share|Finished'"

# 3. the same server, TLS 1.2, for comparison
r "$C -tls1_2 -trace -msgfile trace12.txt < /dev/null 2>&1 | grep -E '^New,|Server Temp Key'"
r "grep -E '^(Sent|Received) Record|Content Type|^    [A-Za-z]+, Length=' trace12.txt"
wait

# 4. a HelloRetryRequest: the server only accepts P-256, the client guesses X25519
printf '%s\n\n' '$ openssl s_server -accept 4434 -cert cert.pem -key key.pem -www -groups P-256 -naccept 1 &'
openssl s_server -accept 4434 -cert cert.pem -key key.pem -www -groups P-256 -naccept 1 > /dev/null 2>&1 &
sleep 1
r "openssl s_client -connect 127.0.0.1:4434 -servername localhost -CAfile cert.pem -tls1_3 -groups X25519:P-256 -trace -msgfile trace_hrr.txt < /dev/null 2>&1 | grep -E '^New,|Server Temp Key'"
r "grep -E '^    [A-Za-z]+, Length=|key_share|NamedGroup' trace_hrr.txt"
wait
rm -f key.pem cert.pem trace13.txt trace12.txt trace_hrr.txt msg1.txt msg2.txt keys1.txt keys2.txt
