"""Generate k64patch.py (and kernal-64col.ips) from the original and the patched KERNAL.
Only the changed bytes go into the patch, so no Commodore ROM code is distributed."""
import hashlib, sys
o = open('build/kernal-orig.bin', 'rb').read()
n = open('build/kernal-64.bin', 'rb').read()
assert hashlib.sha1(o).hexdigest() == '1d503e56df85a62fee696e7618dc5b4e781df1bb'
runs = []
i = 0
while i < len(o):
    if o[i] != n[i]:
        j = i
        while j < len(o) and o[j] != n[j]:
            j += 1
        runs.append((i, n[i:j])); i = j
    else:
        i += 1
target = hashlib.sha1(n).hexdigest()
lines = ',\n'.join('    (0x%04X, "%s")' % (off, b.hex()) for off, b in runs)
tpl = open('tools/k64patch.tpl.py').read()
tpl = tpl.replace('@@PATCH@@', lines).replace('@@TARGET@@', target)
open('build/k64patch.py', 'w').write(tpl)
# IPS
ips = b'PATCH'
for off, b in runs:
    ips += off.to_bytes(3, 'big') + len(b).to_bytes(2, 'big') + b
ips += b'EOF'
open('build/kernal-64col.ips', 'wb').write(ips)
print(len(runs), 'runs,', sum(len(b) for _, b in runs), 'bytes; target sha1', target)
