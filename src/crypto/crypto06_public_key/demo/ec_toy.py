# ec_toy.py: elliptic-curve arithmetic on a tiny curve, y^2 = x^3 + 2x + 2 mod 17.
p, a, b = 17, 2, 2
G = (5, 1)
O = None                                   # the point at infinity (the identity)


def add(P, Q):
    if P is O:
        return Q
    if Q is O:
        return P
    (x1, y1), (x2, y2) = P, Q
    if x1 == x2 and (y1 + y2) % p == 0:
        return O                           # P + (-P) = O
    if P == Q:
        s = (3 * x1 * x1 + a) * pow(2 * y1, -1, p) % p   # tangent slope
    else:
        s = (y2 - y1) * pow(x2 - x1, -1, p) % p          # chord slope
    x3 = (s * s - x1 - x2) % p
    return (x3, (s * (x1 - x3) - y1) % p)


def mul(k, P):                             # double-and-add: k*P in O(log k) steps
    R = O
    while k:
        if k & 1:
            R = add(R, P)
        P = add(P, P)
        k >>= 1
    return R


pts = [(x, y) for x in range(p) for y in range(p) if (y * y - x**3 - a * x - b) % p == 0]
print(f"curve y^2 = x^3 + {a}x + {b} mod {p}: {len(pts)} points + infinity")
print("multiples of G = (5, 1):")
for k in range(1, 20):
    print(f"  {k:2}G = {mul(k, G)}")
alice, bob = 3, 10                         # secret scalars
A, B = mul(alice, G), mul(bob, G)
print(f"Alice: secret {alice}, sends A = {alice}G = {A}")
print(f"Bob:   secret {bob}, sends B = {bob}G = {B}")
print(f"Alice: {alice}*B = {mul(alice, B)}   Bob: {bob}*A = {mul(bob, A)}")
