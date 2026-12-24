#!/bin/sh
# build.sh [kernal-901227-03.bin] - builds build/kernal-64.bin and build/64col.prg (64x25)
set -e
cd "$(dirname "$0")"
mkdir -p build
( cd font && python3 mkfont.py >/dev/null )
if [ -n "$1" ]; then cp "$1" build/kernal-orig.bin; fi
acme -DPRG=1 -l build/prg.sym src/k64.a
P=$(grep -E "^\s*pinit\s" build/prg.sym | sed 's/.*\$\([0-9a-f]*\).*/\1/')
acme -DPINIT_OFS=$((0x$P - 0xC000)) src/stub.a
if [ -f build/kernal-orig.bin ]; then acme -DPRG=0 -l build/kernal.sym src/k64.a; fi
ls -l build/*.bin build/*.prg
