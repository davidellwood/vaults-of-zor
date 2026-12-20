"""A test game that begins at one spot: startgame.py LEVEL X Y DIR(0-3 NESW) OUT.CMD"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/..']
from droplevel import drop
import mkcmd
lv, x, y, dr = map(int, sys.argv[1:5])
d = open(H + '/../ZOR.LEV', 'rb').read()
for _ in range(lv - 1): d = drop(d, 0)
d = bytearray(d); r = d[30] | d[31] << 8
d[r:r + 3] = bytes([x, y, dr])
open(sys.argv[5], 'wb').write(mkcmd.join(open(H + '/../zout/zor.cmd', 'rb').read(), bytes(d))[0])
