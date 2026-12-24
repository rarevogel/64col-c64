#!/usr/bin/env python3
"""k64patch.py - turn your own C64 KERNAL ROM (901227-03) into the
64-column KERNALs of K64 (no tape support, LOAD/SAVE default to drive 8):

  kernal-64x25.bin   64 x 25 characters, 5x8 font
  kernal-64x28.bin   64 x 28 characters, 5x7 font

usage:  python3 k64patch.py [kernal-901227-03.bin] [--25 | --28]

Without a path the script looks for the KERNAL in the usual VICE locations
(also the Flatpak install). Both files are written to the current directory
unless you ask for one with --25 or --28. The patches only contain the new
bytes, not Commodore's code.
"""
import hashlib, os, sys, glob

SOURCE_SHA1 = "1d503e56df85a62fee696e7618dc5b4e781df1bb"   # kernal-901227-03
PATCHES = {
    "25": ("@@TARGET25@@", [
@@PATCH25@@
    ]),
    "28": ("@@TARGET28@@", [
@@PATCH28@@
    ]),
}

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
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    which = [a[2:] for a in sys.argv[1:] if a in ("--25", "--28")] or ["25", "28"]
    src = args[0] if args else find()
    if not src:
        sys.exit("No kernal-901227-03.bin found. Pass its path: python3 k64patch.py /path/to/kernal-901227-03.bin")
    orig = open(src, "rb").read()
    sha = hashlib.sha1(orig).hexdigest()
    if len(orig) != 8192 or sha != SOURCE_SHA1:
        sys.exit(src + " is not KERNAL 901227-03 (sha1 %s).\n"
                 "The patches only fit that revision (the one VICE uses by default)." % sha)
    print("read   ", src)
    for name in which:
        target, patch = PATCHES[name]
        data = bytearray(orig)
        for off, hexbytes in patch:
            b = bytes.fromhex(hexbytes)
            data[off:off + len(b)] = b
        assert hashlib.sha1(data).hexdigest() == target
        out = "kernal-64x%s.bin" % name
        open(out, "wb").write(data)
        print("wrote  ", out)

if __name__ == "__main__":
    main()
