# rsa_toy.py: textbook RSA with tiny primes, and why textbook RSA is not enough.
p, q = 61, 53
n = p * q                      # public modulus
phi = (p - 1) * (q - 1)        # secret: needs the factors
e = 17                         # public exponent
d = pow(e, -1, phi)            # private exponent: e*d = 1 mod phi
print(f"p = {p}, q = {q}, n = p*q = {n}, phi = {phi}")
print(f"public key (n, e) = ({n}, {e}), private d = {d}, e*d mod phi = {e * d % phi}")

m = 65
c = pow(m, e, n)
print(f"encrypt m = {m}: c = m^e mod n = {c}")
print(f"decrypt:   c^d mod n = {pow(c, d, n)}")

s = pow(m, d, n)
print(f"sign m = {m}: s = m^d mod n = {s}; verify s^e mod n = {pow(s, e, n)}")

print("--- problem 1: deterministic")
for vote in (2, 3):
    print(f"enc({vote}) = {pow(vote, e, n)}  (anyone can encrypt both guesses and compare)")

print("--- problem 2: malleable")
c2 = pow(2, e, n)
forged = c * c2 % n
print(f"enc(65) * enc(2) mod n = {forged}; decrypts to {pow(forged, d, n)} = 65 * 2")
