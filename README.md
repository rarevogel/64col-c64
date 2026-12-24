# K64: 64 columns for the Commodore 64

I have always hated the 80-column visuals that are available for the C64. So I asked Claude to make
me a 64-character per line kernal-rom. Pretty satisfied with the result. Claude came up with this.

K64 replaces the C64's screen editor with one that shows **64 × 25 characters** in a monospaced 5×8 font. It runs in hires bitmap mode, because the VIC-II has no 64-column text mode. Everything that prints through the KERNAL uses it: `PRINT`, `LIST`, `INPUT`, error messages and the full-screen editor (cursor keys, INST/DEL, quote mode, reverse, lower case).

![LIST and RUN in 64 columns](screenshots/screenshot-run.png)

![All PETSCII characters](screenshots/screenshot-petscii.png)

There are two versions:

| | What it is | Use it when |
|---|---|---|
| **KERNAL version** | A patched KERNAL ROM (`kernal-64col.bin`). The machine starts up in 64 columns. Tape support is removed to make room. | You want 64 columns all the time, for typing and editing code. |
| **PRG version** | `64col.prg`, a driver you load and run on a normal C64. It lives at `$C000-$CCxx`. | You want to try it out, or you sometimes need the normal KERNAL. |

## Quick start (VICE)

1. Make the patched KERNAL from your own ROM. The patch contains only the new bytes, so you need the original `kernal-901227-03.bin` (the default KERNAL in VICE):

   ```
   python3 k64patch.py
   ```

   Without arguments the script searches the usual VICE folders, including the Flatpak install under `/var/lib/flatpak/...` and `~/.local/share/flatpak/...`. You can also pass the path yourself:

   ```
   python3 k64patch.py /path/to/kernal-901227-03.bin kernal-64col.bin
   ```

   The script checks the SHA1 checksum of the input. It refuses any other KERNAL revision, and also refuses JiffyDOS.

2. In VICE, open *Settings → Machine → ROM*, set **Kernal** to `kernal-64col.bin` and reset the machine. Alternatively, start VICE with `x64sc -kernal kernal-64col.bin`.

   With the Flatpak version, put the file somewhere in your home folder so that VICE is allowed to read it.

`kernal-64col.ips` holds the same patch as a standard IPS file, for IPS tools such as Lunar IPS or Flips.

**Real hardware:** the result is a normal 8 KB KERNAL image. You can burn it to a 2764 or 27C64 EPROM, or use it with a KERNAL switcher, an EasyFlash 3, or an Ultimate 64 / 1541 Ultimate.

## PRG version

```
LOAD"64COL",8
RUN
```

The loader copies the driver to `$C000`, switches to 64 columns and clears itself away with `NEW`. RUN/STOP+RESTORE returns you to 64 columns, not to 40. To go back to 40 columns, reset the machine.

## What is different from a normal C64

* **64 × 25 screen.** It is still 320 × 200 pixels, with 5 pixels per character.
* **Lines up to 88 characters.** A logical line can span two screen rows (128 positions). BASIC itself accepts at most 88 characters per line, which is more than the normal 80. A longer line gives `?STRING TOO LONG ERROR`, and the text stays on screen so that you can fix it.
* **One text colour for the whole screen.** Colour codes such as `CHR$(5)`, CTRL-colour keys and `POKE 646,x` change all the text at once, and `POKE 53281,x` changes the background. In hires mode the colours belong to 8×8 cells, and 5-pixel characters don't line up with those cells. The border colour (`POKE 53280,x`) works normally.
* **Lower case** works as usual: `CHR$(14)` / `CHR$(142)`, SHIFT+C=, `CHR$(8)` / `CHR$(9)` to lock and unlock, and even `POKE 53272,23` / `POKE 53272,21`.
* **Speed.** Characters are drawn in software and scrolling moves 8 KB of bitmap. In a test, 50 full 64-column lines took 8.7 s, against 4 s for the same text on a normal C64 (where it takes 100 lines). LIST is fine for reading code, just not instant.
* **KERNAL version only:**
  * There is no tape. Device 1 gives `?DEVICE NOT PRESENT ERROR`.
  * `LOAD` and `SAVE` default to **drive 8**, so `LOAD"PROGRAM"` and `SAVE"PROGRAM"` work without `,8`.
  * SHIFT+RUN/STOP types `L(shift-O)"*"` and `RUN`, which loads and runs the first file on the disk.
  * The KERNAL call SCREEN (`$FFED`) returns 64 columns. PLOT (`$FFF0`) works with columns 0-63.

## What does not work

Anything that bypasses the KERNAL and touches screen memory directly:

* `POKE 1024+x, ...` / `PEEK(1024+x)`, `POKE 55296+x` (colour RAM)
* custom character sets
* BASIC programs that switch on their own graphics in VIC bank 0

Games and demos that you load and start are not affected, because they set up the VIC chip themselves. For the odd BASIC program that pokes the screen, switch VICE back to the normal KERNAL or use the PRG version and reset.

## Memory map

| Address | Use |
|---|---|
| `$A000-$A63F` | text buffer, 64×25 screen codes (RAM under the BASIC ROM) |
| `$A640-$ADFF` | helper routines, shift tables and the unpacked font (RAM under BASIC ROM) |
| `$D000-$D3E7` | colour matrix (RAM under the I/O area) |
| `$E000-$FF3F` | bitmap (RAM under the KERNAL ROM) |
| `$FFFA-$FFFF` | RAM copies of the CPU vectors |
| `$02A7-$02FF` | trampoline and variables |
| `$C000-$CCxx` | PRG version only: the driver itself |

BASIC keeps its **38911 bytes free**. In the KERNAL version `$C000-$CFFF` is free for your own machine code, and so is the cassette buffer at 828-1019.

The KERNAL zero-page locations keep their meaning: `$D3` cursor column, `$D6` row, `$C7` reverse, `$D4` quote mode, `$0286` colour, `$CC` cursor on/off. `POKE 204,0` still turns on the cursor during GET.

## How it works

* **Drawing.** The text lives in a 64×25 buffer. Each character is drawn into the bitmap from a 5×8 font through shift tables, built in RAM at startup, that place it at any pixel offset.
* **Running with the ROMs switched off.** Reading the bitmap (to merge a character into its 8-pixel byte, or to scroll) has to happen with the KERNAL ROM switched off. Those few routines are copied into RAM under the BASIC ROM. A trampoline at `$02A7` switches the ROMs off and on around them. An IRQ in that window goes through RAM vectors at `$FFFA` to a stub that switches the KERNAL back on, so the clock and keyboard keep running while the screen scrolls.
* **Where the code sits.** In the KERNAL version the new editor takes the space of the old screen editor and of the tape routines. The callers (CHRIN, CHROUT, PLOT, CINT, the IRQ and RUN/STOP+RESTORE) are pointed at the new code. Each tape branch now ends in `DEVICE NOT PRESENT`.
* **Font.** Letters, digits and punctuation come from the public-domain X11 *misc-fixed 5x8* font. The PETSCII graphics characters were drawn for the 5-pixel cell (see `font/preview.png`). The font is stored packed in ROM (5 bytes per character) and unpacked into RAM at startup.

## Building from source

You need [ACME](https://sourceforge.net/projects/acme-crossass/) (`sudo apt install acme`), Python 3 with Pillow, and for the font the X11 fonts (`sudo apt install xfonts-base`).

```
./build.sh /path/to/kernal-901227-03.bin    # builds build/kernal-64.bin and build/64col.prg
python3 tools/mkpatch.py                     # makes build/k64patch.py and build/kernal-64col.ips
```

* `src/k64.a`: the editor; one source for both versions (`-DPRG=0/1`)
* `src/layout.a`: where each piece goes in the KERNAL ROM
* `src/stub.a`: the BASIC loader for the PRG version
* `font/mkfont.py`: builds the font
