"""Generate k64patch.py and the two IPS files from the original and the two
patched KERNALs (64x25/build and 64x28/build). Only changed bytes go into the
patches, so no Commodore ROM code is distributed."""
import hashlib, os
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)
o = open(os.path.join(root, '64x28/build/kernal-orig.bin'), 'rb').read()
assert hashlib.sha1(o).hexdigest() == '1d503e56df85a62fee696e7618dc5b4e781df1bb'
os.makedirs(os.path.join(root, 'dist'), exist_ok=True)

def runs(n):
    r, i = [], 0
    while i < len(o):
        if o[i] != n[i]:
            j = i
            while j < len(o) and o[j] != n[j]: j += 1
            r.append((i, n[i:j])); i = j
        else:
            i += 1
    return r

blocks = {}
for name in ('25', '28'):
    n = open(os.path.join(root, '64x%s/build/kernal-64.bin' % name), 'rb').read()
    rr = runs(n)
    blocks[name] = (hashlib.sha1(n).hexdigest(),
                    ',\n'.join('        (0x%04X, "%s")' % (off, b.hex()) for off, b in rr))
    ips = b'PATCH' + b''.join(off.to_bytes(3, 'big') + len(b).to_bytes(2, 'big') + b for off, b in rr) + b'EOF'
    open(os.path.join(root, 'dist/kernal-64x%s.ips' % name), 'wb').write(ips)
    print('64x%s: %d runs, %d bytes' % (name, len(rr), sum(len(b) for _, b in rr)))
t = open(os.path.join(here, 'k64patch.tpl.py')).read()
for name in ('25', '28'):
    t = t.replace('@@TARGET%s@@' % name, blocks[name][0]).replace('@@PATCH%s@@' % name, blocks[name][1])
open(os.path.join(root, 'dist/k64patch.py'), 'w').write(t)
