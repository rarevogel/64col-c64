#!/usr/bin/env python3
"""k64patch.py - turn your own C64 KERNAL ROM (901227-03) into the
64-column KERNAL (K64): 64x25 text in hires bitmap mode, no tape support,
LOAD/SAVE default to drive 8.

usage:  python3 k64patch.py [kernal-901227-03.bin] [kernal-64col.bin]

Without arguments the script looks for the KERNAL in the usual VICE
locations (also the Flatpak install) and writes kernal-64col.bin in the
current directory. The patch only contains the new bytes, not Commodore's code.
"""
import hashlib, os, sys, glob

SOURCE_SHA1 = "1d503e56df85a62fee696e7618dc5b4e781df1bb"   # kernal-901227-03
TARGET_SHA1 = "@@TARGET@@"
PATCH = [
@@PATCH@@
]

CANDIDATES = [
    "kernal-901227-03.bin", "kernal",
    "/var/lib/flatpak/app/net.sf.VICE/current/active/files/share/vice/C64/kernal-901227-03.bin",
    "~/.local/share/flatpak/app/net.sf.VICE/current/active/files/share/vice/C64/kernal-901227-03.bin",
    "/usr/share/vice/C64/kernal-901227-03.bin", "/usr/lib/vice/C64/kernal-901227-03.bin",
    "/usr/local/share/vice/C64/kernal-901227-03.bin", "/usr/share/vice/C64/kernal",
    "~/.local/share/vice/C64/kernal-901227-03.bin",
]

def find():
    for c in CANDIDATES:
        for p in glob.glob(os.path.expanduser(c)):
            if os.path.isfile(p) and os.path.getsize(p) == 8192:
                if hashlib.sha1(open(p, "rb").read()).hexdigest() == SOURCE_SHA1:
                    return p
    return None

def main():
    src = sys.argv[1] if len(sys.argv) > 1 else find()
    out = sys.argv[2] if len(sys.argv) > 2 else "kernal-64col.bin"
    if not src:
        sys.exit("No kernal-901227-03.bin found. Pass its path: python3 k64patch.py /path/to/kernal-901227-03.bin")
    data = bytearray(open(src, "rb").read())
    sha = hashlib.sha1(data).hexdigest()
    if sha == TARGET_SHA1:
        sys.exit(src + " is already the 64-column KERNAL.")
    if len(data) != 8192 or sha != SOURCE_SHA1:
        sys.exit(src + " is not KERNAL 901227-03 (sha1 %s).\n"
                 "This patch only fits that revision (the one VICE uses by default)." % sha)
    for off, hexbytes in PATCH:
        b = bytes.fromhex(hexbytes)
        data[off:off + len(b)] = b
    assert hashlib.sha1(data).hexdigest() == TARGET_SHA1
    open(out, "wb").write(data)
    print("read   ", src)
    print("wrote  ", out, "(8192 bytes, sha1 %s)" % TARGET_SHA1)

if __name__ == "__main__":
    main()
