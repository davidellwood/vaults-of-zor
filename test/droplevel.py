"""Take a level out of a ZorEdit format 6 level file: droplevel.py IN.LEV LEVEL OUT.LEV"""
import sys


class Pack:
    def __init__(s, d):
        s.d = d
        assert d[:8] == b'ZORPACK\x06'
        s.n = d[10]
        s.ptrs = set(range(18, 30, 2)) | set(range(30, 30 + 2 * s.n, 2))        # where the pointers are
        p = 30 + 2 * s.n
        for _ in range(156): p += 1 + d[p]
        s.common = set(range(30 + 2 * s.n, p)) | set(range(30))
        v = s.w(22)
        while d[v]: v = d.index(0, v + 2) + 1
        s.common |= set(range(s.w(22), v + 1)) | set(range(s.w(24), s.w(24) + 6 * d[13])) | s.string(s.w(20))
        s.common |= set(range(s.w(18), s.w(20)))                                # title screen
        s.common |= s.rules(s.w(26)) | s.texts(s.w(28), s.ptrs)
        s.level = [s.lev(k) for k in range(s.n)]                                # (bytes, pointers) of each

    def w(s, o): return s.d[o] | s.d[o + 1] << 8
    def string(s, o): return set(range(o, s.d.index(0, o) + 1)) if o else set()

    def rules(s, o):
        if not o: return set()
        p = o + 1
        for _ in range(s.d[o]): p += 5 + 4 * (s.d[p + 3] + s.d[p + 4])
        return set(range(o, p))

    def texts(s, o, ptrs):
        if not o: return set()
        r = set(range(o, o + 1 + 2 * s.d[o]))
        for k in range(s.d[o]):
            ptrs.add(o + 1 + 2 * k); r |= s.string(s.w(o + 1 + 2 * k))
        return r

    def lev(s, k):
        q = set(); r = s.w(30 + 2 * k); b = set(range(r, r + 110))
        q |= set(range(r + 4, r + 14, 2))
        b |= s.string(s.w(r + 4)) | s.string(s.w(r + 6)) | s.rules(s.w(r + 10)) | s.texts(s.w(r + 12), q)
        i = s.w(r + 8)
        if i:
            b |= set(range(i, i + 1 + 8 * s.d[i]))
            for j in range(s.d[i]): q.add(i + 7 + 8 * j); b |= s.string(s.w(i + 7 + 8 * j))
        return b, q

    def view(s, k):
        """everything a level says, free of addresses, to compare"""
        r = s.w(30 + 2 * k); t = lambda o: s.d[o:s.d.index(0, o)] if o else b''
        i, u, x = s.w(r + 8), s.w(r + 10), s.w(r + 12)
        return (s.d[r:r + 4], t(s.w(r + 4)), t(s.w(r + 6)), s.d[r + 14:r + 110],
                [(s.d[i + 1 + 8 * j:i + 7 + 8 * j], t(s.w(i + 7 + 8 * j))) for j in range(s.d[i])] if i else 0,
                bytes(s.d[o] for o in sorted(s.rules(u))), [t(s.w(x + 1 + 2 * j)) for j in range(s.d[x])] if x else 0)


def drop(data, k):
    p = Pack(data)
    keep = set(p.common); ptrs = set(p.ptrs)
    for j, (b, q) in enumerate(p.level):
        if j != k: keep |= b; ptrs |= q
    gone = (p.level[k][0] - keep) | {30 + 2 * k, 31 + 2 * k}
    new, at = [], []
    for o in range(len(data)):
        at.append(len(new))
        if o not in gone: new.append(data[o])
    at.append(len(new))
    for o in ptrs - {30 + 2 * k}:
        assert o not in gone and o + 1 not in gone
        v = p.w(o)
        if v:
            assert v not in gone, (o, v)
            new[at[o]], new[at[o] + 1] = at[v] & 255, at[v] >> 8
    new[10] -= 1; new[8], new[9] = len(new) & 255, len(new) >> 8
    new = bytes(new)
    a = Pack(new)
    assert [a.view(j) for j in range(a.n)] == [p.view(j) for j in range(p.n) if j != k]
    return new


if __name__ == '__main__':
    src, k, out = sys.argv[1:]
    data = open(src, 'rb').read(); assert len(data) == data[8] | data[9] << 8
    new = drop(data, int(k) - 1)
    open(out, 'wb').write(new); print('%d -> %d bytes, %d levels' % (len(data), len(new), new[10]))
