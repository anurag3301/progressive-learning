"""Tiny image helper for the ECB demo (std only).
  python3 img.py make lock.raw          draw a 192x128 grayscale padlock, 1 byte per pixel
  python3 img.py png in.raw out.png     wrap raw pixels (first 192*128 bytes) as a PNG
  python3 img.py blocks in.raw          count 16-byte blocks and distinct blocks"""
import struct
import sys
import zlib

W, H = 192, 128          # 192 = 12 AES blocks per pixel row, so blocks never straddle rows


def make():
    px = bytearray(W * H)
    for y in range(H):
        for x in range(W):
            v = 0xE0                                            # light background
            in_body = 56 <= x < 136 and 56 <= y < 116
            dx, dy = x - 96, y - 56
            r2 = dx * dx + dy * dy
            in_shackle = y < 60 and 24 * 24 <= r2 < 36 * 36 and y >= 16
            in_shackle |= (60 <= x < 72 or 120 <= x < 132) and 56 <= y < 60
            if in_shackle:
                v = 0x60                                        # grey shackle
            if in_body:
                v = 0x30                                        # dark body
                kx, ky = x - 96, y - 78
                if kx * kx + ky * ky < 64 or (abs(kx) < 3 and 0 <= ky < 22):
                    v = 0xE0                                    # keyhole
            px[y * W + x] = v
    return bytes(px)


def png(raw, path):
    raw = raw[:W * H]
    rows = b"".join(b"\x00" + raw[y * W:(y + 1) * W] for y in range(H))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
    out = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 0, 0, 0, 0))
    out += chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b"")
    open(path, "wb").write(out)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "make":
        open(sys.argv[2], "wb").write(make())
    elif cmd == "png":
        png(open(sys.argv[2], "rb").read(), sys.argv[3])
    elif cmd == "blocks":
        d = open(sys.argv[2], "rb").read()[:W * H]
        blocks = [d[i:i + 16] for i in range(0, len(d), 16)]
        print(f"{sys.argv[2]}: {len(blocks)} blocks, {len(set(blocks))} distinct")
