"""Join the assembled engine and a level file into a game, as ZorEdit /cmd does:
   python mkcmd.py zout/zor.cmd ZOR.LEV ZOR.CMD"""
import sys


def read(f):
    mem, i = {}, 0
    while True:
        t, n = f[i], f[i + 1]
        if t == 1:
            n = n + 256 if n < 3 else n
            a = f[i + 2] | f[i + 3] << 8
            for k in range(n - 2): mem[a + k] = f[i + 4 + k]
        elif t == 2: return mem, f[i + 2] | f[i + 3] << 8
        i += 2 + n


def join(engine, pack):
    mem, entry = read(engine); lo, hi = min(mem), max(mem)
    b = bytes(mem.get(a, 0) for a in range(lo, hi + 1))
    at = lo + b.rindex(b'ZORPACK\x06')
    if at + len(pack) > 0xFF00: sys.exit('pack too large: %d bytes, %d free' % (len(pack), 0xFF00 - at))
    b = b[:at - lo] + pack; o = bytearray()
    for k in range(0, len(b), 256):
        c = b[k:k + 256]; o += bytes([1, len(c) + 2 & 255, lo + k & 255, lo + k >> 8]) + c
    return bytes(o + bytes([2, 2, entry & 255, entry >> 8])), 0xFF00 - at - len(pack)


if __name__ == '__main__':
    e, l, out = sys.argv[1:]
    data, free = join(open(e, 'rb').read(), open(l, 'rb').read())
    open(out, 'wb').write(data); print('%s: %d bytes, %d bytes of memory free' % (out, len(data), free))
