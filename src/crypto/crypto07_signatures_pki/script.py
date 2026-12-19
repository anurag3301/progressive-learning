"""crypto07: Signatures and certificates. All output is real: demo/run.sh on a small VPS
(Ubuntu 24.04, OpenSSL 3.0.13, Python 3.12), saved in demo/out.txt. Keys and dates are new
on every run. Ed25519 facts (32-byte public key, 64-byte signature, deterministic nonce
derived from the key and the message) are RFC 8032; the deterministic signature is also
shown by the demo. X.509 field and extension names are RFC 5280 and the openssl x509 -text
output. Verification error numbers and texts are OpenSSL's, as printed.
Recalled, hedged in the narration: the PlayStation 3 ECDSA nonce reuse (2010); Certificate
Transparency (RFC 6962) and browsers requiring it; public TLS certificate lifetimes being cut
in steps toward 47 days by 2029 (CA/Browser Forum vote in 2025). Why the fake-root leaf fails
with error 20 rather than a signature error: most likely the authority key identifier does not
match the real root's key, so OpenSSL never even tries the real root as its issuer."""

SCENES = [
    ("intro", [
        "Last time we built a shared secret with X25519, and saw that it falls to a man in the middle. Today we fix that, with signatures and certificates.",
        "First, digital signatures: what they prove, and how Ed25519 works from the outside.",
        "Then the hard part, which is not mathematical at all: how do you know whose public key you are looking at?",
        "The answer is certificates. We build a tiny certificate authority with OpenSSL: a root, an intermediate, and a server certificate.",
        "Then we attack it: a tampered certificate, a forged root, and a server that tries to act as a certificate authority. Each attack has a precise error.",
        "Everything runs on a small VPS, with OpenSSL 3.0.",
    ]),
    ("why", [
        "We already have a tool for integrity: a MAC, from the fourth crypto video.",
        "But a MAC uses one shared key. Whoever can check the tag can also create one.",
        "That is fine between two parties. It does not work when millions of browsers must check a server, or when anyone must check a software update.",
        "A signature splits the key in two. Only the private key can sign. Anyone with the public key can verify.",
        "So a valid signature says: whoever holds this private key approved exactly these bytes.",
        "Not more than that. It says nothing yet about who holds the key. Keep that in mind.",
    ]),
    ("sign_verify", [
        "The interface is three functions.",
        "Generate a key pair. Sign: private key and message in, signature out.",
        "Verify: public key, message and signature in. The answer is just yes or no.",
        "Change a single bit of the message, or of the signature, and verify must say no.",
        "And without the private key, producing any new valid signature must be infeasible, even after seeing many signed messages. That property is called existential unforgeability.",
    ]),
    ("ed25519", [
        "The signature scheme we use is Ed25519, specified in RFC 8032. It uses the same curve family as X25519 from last time.",
        "The public key is thirty two bytes. A signature is sixty four bytes. Signing and verifying are fast.",
        "Its most important design choice: the per signature secret, the nonce, is not random. It is derived from the private key and the message, by hashing.",
        "That matters, because older schemes like ECDSA need a fresh random nonce for every signature. Reuse one, and the private key can be computed from two signatures.",
        "That is reportedly how the PlayStation 3's signing key was recovered in 2010: the same nonce, every time.",
        "With Ed25519, the same message always gives the same signature, and there is no random number generator to get wrong.",
    ]),
    ("demo_sign", [
        "Let us sign something. openssl genpkey with algorithm ed25519 makes a private key.",
        "openssl pkey with pubout extracts the public key, as PEM: base64 between two marker lines.",
        "In binary form it is forty four bytes: a twelve byte header naming the algorithm, and the thirty two byte key.",
        "Our message is one line: pay bob ten euros.",
        "openssl pkeyutl sign makes the signature. The minus rawin flag is needed, because Ed25519 hashes the whole message itself, and does not accept a precomputed digest.",
        "The signature is sixty four bytes. Here are the first thirty two of them.",
    ]),
    ("demo_verify", [
        "pkeyutl verify, with only the public key: Signature Verified Successfully.",
        "Now change the message to pay bob ninety nine euros, and verify the same signature again.",
        "Signature Verification Failure. The signature is bound to the exact bytes.",
        "Restore the message and sign it a second time. cmp finds no difference: same signature twice. Deterministic, as promised.",
        "So we can sign. Now the real problem.",
    ]),
    ("key_problem", [
        "A signature proves that someone with this private key signed. But whose key is it?",
        "Remember the man in the middle from last time. Mallory simply sent her own public key, and claimed to be Bob.",
        "Signatures do not fix that by themselves. Mallory can sign with her own key, and her signatures verify perfectly, with her public key.",
        "What we need is a trusted statement: this public key belongs to this name.",
        "And a statement can be signed. A signed statement binding a name to a public key is a certificate.",
    ]),
    ("certificate", [
        "An X.509 certificate is that statement, in a standard format, from RFC 5280.",
        "It contains the subject, the name it is about. For a web server, that is the host name.",
        "The subject's public key.",
        "The issuer: the name of the authority that signed it. And a validity period: not before, not after.",
        "Extensions, which limit what the certificate may be used for.",
        "And at the end, the issuer's signature over all of the above.",
    ]),
    ("x509_text", [
        "Here is our server certificate, printed by openssl x509 minus text. We will see how it was made in a moment.",
        "Version three, a serial number, and the signature algorithm: ED25519.",
        "The issuer is our Tiny Intermediate CA. The subject is server dot test.",
        "Valid from today, for ninety days.",
        "The subject's public key is an Ed25519 key. The hex dump of the key is filtered out here.",
        "And then the extensions. We will go through them one by one after we build the chain.",
    ]),
    ("asn1", [
        "Underneath, a certificate is a DER encoded structure. openssl asn1parse shows its outline.",
        "The outer sequence holds three things. First, the to be signed part, two hundred ninety four bytes. Everything we just read lives in there.",
        "Second, the signature algorithm: ED25519.",
        "Third, a bit string of sixty five bytes: one byte of padding information, and the sixty four byte signature.",
        "The signature covers exactly the to be signed bytes. Change any of them, and the certificate is invalid. We will try that.",
    ]),
    ("chain", [
        "So who signs the certificates? A certificate authority, whose own public key must be trusted somehow.",
        "At the top is a root certificate. It is self signed: its issuer is itself, and its signature proves nothing on its own.",
        "Roots are trusted because they are installed on your system. This VPS has a hundred forty six of them in its CA bundle.",
        "Roots rarely sign servers directly. They sign intermediate CAs, and the intermediates sign servers.",
        "That way, the root's private key can stay offline, and a compromised intermediate can be replaced without touching every system's trust store.",
        "Verification walks this chain: from the server certificate up to a root you already trust, checking a signature at every step.",
    ]),
    ("build_ca", [
        "Now let us build that chain. Every key is Ed25519.",
        "The root: a key, then openssl req minus x509 makes a self signed certificate, named Tiny Root CA, valid for ten years.",
        "The intermediate: a key, and a certificate signing request, a CSR. That is the subject name and public key, signed with the intermediate's own key.",
        "openssl x509 minus req turns the CSR into a certificate, signed with the root's key. Valid for five years.",
        "The server: a key, a CSR for server dot test, and a certificate signed by the intermediate. Valid for ninety days.",
        "The extensions come from a small config file, ext dot cnf, one section per kind of certificate.",
    ]),
    ("extensions", [
        "Those extensions are where the security policy lives.",
        "Basic constraints says whether the certificate belongs to a CA. Root and intermediate say true. The server says false.",
        "The intermediate also has a path length of zero: it may sign end entities, but no further CAs.",
        "Key usage limits what the key may do. CAs get key cert sign. The server only gets digital signature.",
        "Extended key usage says what for: TLS web server authentication.",
        "And the subject alternative name holds the DNS name. Clients check host names there; the common name is only a legacy fallback.",
    ]),
    ("verify_ok", [
        "Now verify. openssl verify, trusting only our root with minus CAfile, and given the intermediate as an untrusted helper.",
        "leaf dot crt: OK.",
        "With minus show chain, it prints the path it built. Depth zero, server dot test. Depth one, the intermediate. Depth two, the root, the only one not marked untrusted.",
        "Now leave out the intermediate. Error twenty, unable to get local issuer certificate.",
        "The verifier cannot find who signed the server certificate, so the chain is broken.",
        "This is also a classic misconfiguration: a server that sends only its own certificate, without the intermediate.",
    ]),
    ("checks", [
        "A valid chain is not enough. The certificate must also be for the right name.",
        "With minus verify hostname server dot test: OK.",
        "With bank dot example: error sixty two, hostname mismatch. A valid certificate, for a different site.",
        "And time: minus attime pretends it is a hundred days from now. Error ten, certificate has expired.",
        "Our server certificate lives ninety days. Short lifetimes limit how long a stolen key stays useful.",
    ]),
    ("attack_tamper", [
        "Now the attacks. First: take the real server certificate and edit it.",
        "tamper dot py changes one byte inside the subject name: server dot test becomes server dot tesu. The signature is left as it was.",
        "Verify: error seven, certificate signature failure.",
        "The intermediate's signature covers the to be signed bytes, and one of them changed.",
        "So you cannot edit a certificate. You can only get a new one signed.",
    ]),
    ("attack_ca", [
        "Second attack: we own a valid server certificate. Why not use its key to sign a certificate for bank dot example?",
        "OpenSSL happily creates it. Signing is just math, and nothing stops us from producing the bytes.",
        "But verification refuses it, with three errors.",
        "Error seventy nine, invalid CA certificate: server dot test has basic constraints CA false.",
        "Error twenty five, path length constraint exceeded: the intermediate allowed no CAs below it.",
        "Error thirty two: its key usage does not include certificate signing. Three independent rules, each enough to stop it.",
    ]),
    ("attack_root", [
        "Third attack: Mallory makes her own root, with exactly the same name, Tiny Root CA.",
        "She signs a certificate for server dot test with it. Same subject, same public key as the real one.",
        "Verify, trusting the real root: error twenty, unable to get local issuer certificate.",
        "Names are only labels. Trust comes from the root's key, installed in the trust store, and Mallory does not have that key.",
        "Most likely OpenSSL does not even try the real root here, because the certificate's authority key identifier does not match the real root's key.",
    ]),
    ("real_world", [
        "In the real world, a few more pieces complete the picture.",
        "Revocation: a CA can revoke a certificate before it expires, with revocation lists or OCSP. In practice, checking is patchy, which is one more reason for short lifetimes.",
        "Certificate Transparency: public CAs log every certificate they issue in public append only logs, and browsers expect proof of logging. A mis issued certificate becomes visible.",
        "Lifetimes keep shrinking. If I recall correctly, a CA Browser Forum vote in 2025 set the schedule: two hundred days from 2026, down to forty seven days by 2029.",
        "Common mistakes: forgetting to send the intermediate, checking the chain but not the host name, and turning verification off to make an error go away.",
        "And protect the private keys. A certificate is public; the key is the only secret in the whole system.",
    ]),
    ("recap", [
        "Let us recap.",
        "A signature lets anyone verify, and only the private key holder sign. Ed25519: thirty two byte keys, sixty four byte signatures, deterministic.",
        "A certificate is a signed statement binding a name to a public key, with a validity period and extensions.",
        "Chains run from a trusted root, through intermediates, to the server. Each link is a signature check, plus the constraints in the extensions.",
        "Our tiny CA rejected a tampered certificate, a server acting as a CA, and a forged root, each with its own error.",
        "Next in the crypto track: the TLS 1.3 handshake, where all of these pieces meet.",
    ]),
]
