# cost.py: what one guess costs, in time and memory (crypto09).
import hashlib
import time

PW, SALT = b"Summer2024!", b"sixteen byte slt"


def bench(name, mem, f, budget=1.5):
    f()
    n, t = 0, time.perf_counter()
    while (dt := time.perf_counter() - t) < budget:
        f()
        n += 1
    ms = dt / n * 1000
    print(f"{name:<34} {mem:>8}   {ms:>10.4f} ms per guess")


def scrypt(log_n, p):
    n = 2**log_n
    return lambda: hashlib.scrypt(PW, salt=SALT, n=n, r=8, p=p, maxmem=256 * n * 8, dklen=32)


bench("sha256", "-", lambda: hashlib.sha256(SALT + PW).digest())
for rounds in (1_000, 100_000, 600_000):
    bench(f"pbkdf2-hmac-sha256, {rounds} rounds", "-", lambda: hashlib.pbkdf2_hmac("sha256", PW, SALT, rounds))
for log_n, p in ((12, 1), (13, 1), (14, 1), (15, 1), (14, 5)):
    bench(f"scrypt N=2^{log_n} r=8 p={p}", f"{128 * 2**log_n * 8 >> 20} MiB", scrypt(log_n, p))
