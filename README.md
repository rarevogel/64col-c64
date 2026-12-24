# K64: 64 columns for the Commodore 64

I have always hated the 80-column visuals that are available for the C64. So I asked Claude to make
me a 64-character per line kernal-rom. Pretty satisfied with the end-result. Claude came up with this.

K64 replaces the C64's screen editor with one that shows **64 characters per line** in a monospaced font. It runs in hires bitmap mode, because the VIC-II has no 64-column text mode. Everything that prints through the KERNAL uses it: `PRINT`, `LIST`, `INPUT`, error messages and the full-screen editor (cursor keys, INST/DEL, quote mode, reverse, lower case).

It comes in **two variants**:

* **64×25** with a 5×8 font
* **64×28** with a 5×7 font

Each variant is available as a patched KERNAL and as a loadable PRG.

| 64×25 (5×8 font) | 64×28 (5×7 font) |
|---|---|
| ![64x25](screenshots/screenshot-64x25-run.png) | ![64x28](screenshots/screenshot-64x28-run.png) |
| ![64x25 PETSCII](screenshots/screenshot-64x25-petscii.png) | ![64x28 PETSCII](screenshots/screenshot-64x28-petscii.png) |
| ![64x25 start-up](screenshots/screenshot-64x25-boot.png) | ![64x28 start-up](screenshots/screenshot-64x28-boot.png) |

## The two variants

| | **64×25** | **64×28** |
|---|---|---|
| Screen | 64 × 25 characters | 64 × 28 characters (12% more lines) |
| Font | 5×8, from X11 *misc-fixed 5x8* | 5×7, from X11 *misc-fixed 5x7* |
| Look | taller letters with a free pixel line between rows; descenders (g, j, p, q, y) don't touch the next row | slightly smaller letters; lower-case descenders touch the row below |
| Character cells | line up with the C64's 8-line bitmap cells | 7-line rows straddle the 8-line cells |
| Scrolling | moves whole cells | moves the bitmap up 7 pixel lines, about 15% slower |
| Speed (50 full lines of 64 characters) | 8.7 s | 9.6 s |
| Bottom of the screen | all 200 pixel lines used | 196 lines used; the last 4 stay empty |
| PETSCII graphics | drawn for 8 lines | squeezed to 7 lines |
| Line link table | at `$D9-$F2`, as in the normal KERNAL | moved to `$02E2-$02FE` (its zero page now holds variables) |
| KERNAL space used | old screen editor and tape routines | also the tape messages and the tape part of the IRQ |
| PRG version | `64col25.prg` | `64col28.prg` |
| KERNAL image | `kernal-64x25.bin` | `kernal-64x28.bin` |
| Start-up banner | `**** COMMODORE 64 BASIC V2  64X25 VERSION ****` | `**** COMMODORE 64 BASIC V2  64X28 VERSION ****` |

**Which one to use:**
* Take **64×25** if you mostly read and type BASIC and want the clearest font.
* Take **64×28** if you want more of a listing on screen at once.

Everything else is the same in both variants: the editor, the 88-character line limit, colours, lower case, disk defaults and the memory left for BASIC.

## Quick start (VICE)

1. Make the patched KERNALs from your own ROM. The patches contain only the new bytes, so you need the original `kernal-901227-03.bin` (the default KERNAL in VICE):

   ```
   python3 k64patch.py            # writes kernal-64x25.bin and kernal-64x28.bin
   python3 k64patch.py --28       # only the 64x28 one (or --25)
   ```

   Without a path the script searches the usual VICE folders, including the Flatpak install under `/var/lib/flatpak/...` and `~/.local/share/flatpak/...`. You can also pass the path yourself:

   ```
   python3 k64patch.py /path/to/kernal-901227-03.bin
   ```

   The script checks the SHA1 checksum of the input. It refuses any other KERNAL revision, and also refuses JiffyDOS.

2. In VICE, open *Settings → Machine → ROM*, set **Kernal** to `kernal-64x25.bin` or `kernal-64x28.bin` and reset the machine. Alternatively, start VICE with `x64sc -kernal kernal-64x28.bin`.

   With the Flatpak version, put the files somewhere in your home folder so that VICE is allowed to read them.

`kernal-64x25.ips` and `kernal-64x28.ips` hold the same patches as standard IPS files, for IPS tools such as Lunar IPS or Flips.

**Real hardware:** each result is a normal 8 KB KERNAL image. You can burn it to a 2764 or 27C64 EPROM, or use it with a KERNAL switcher, an EasyFlash 3, or an Ultimate 64 / 1541 Ultimate. A switcher with several slots can hold both variants next to the original KERNAL.

## PRG versions

```
LOAD"64COL28",8        (or "64COL25")
RUN
```

The loader copies the driver to `$C000`, switches to 64 columns and clears itself away with `NEW`. RUN/STOP+RESTORE returns you to 64 columns, not to 40. To go back to 40 columns, reset the machine.

## What is different from a normal C64 (both variants)

* **64 columns.** It is still 320 × 200 pixels, with 5 pixels per character.
* **Colours.** The screen starts with a black border and background and light green text (colour 13). RUN/STOP+RESTORE brings these colours back.
* **Start-up banner** (KERNAL versions). It says which variant is running, with the version underlined. The banner and the `64K RAM SYSTEM` line are both centred for 64 columns.
* **Lines up to 88 characters.** A logical line can span two screen rows (128 positions). BASIC itself accepts at most 88 characters per line, which is more than the normal 80. A longer line gives `?STRING TOO LONG ERROR`, and the text stays on screen so that you can fix it.
* **One text colour for the whole screen.** Colour codes such as `CHR$(5)`, CTRL-colour keys and `POKE 646,x` change all the text at once, and `POKE 53281,x` changes the background. In hires mode the colours belong to 8×8 cells, and 5-pixel characters don't line up with those cells. The border colour (`POKE 53280,x`) works normally.
* **Lower case** works as usual: `CHR$(14)` / `CHR$(142)`, SHIFT+C=, `CHR$(8)` / `CHR$(9)` to lock and unlock, and even `POKE 53272,23` / `POKE 53272,21`.
* **Speed.** Characters are drawn in software and scrolling moves 8 KB of bitmap. A normal C64 prints the 50 lines of the speed test in 4 s; there they take 100 rows of 40 columns. LIST is fine for reading code, just not instant.
* **KERNAL versions only:**
  * There is no tape. Device 1 gives `?DEVICE NOT PRESENT ERROR`.
  * `LOAD` and `SAVE` default to **drive 8**, so `LOAD"PROGRAM"` and `SAVE"PROGRAM"` work without `,8`.
  * SHIFT+RUN/STOP types `L(shift-O)"*"` and `RUN`, which loads and runs the first file on the disk.
  * The KERNAL call SCREEN (`$FFED`) returns 64 columns and 25 or 28 rows. PLOT (`$FFF0`) works with columns 0-63.
  * The start-up screen is printed by a small routine (`banner`) from compressed text at `$E473`, where the old banner text was. The 10-byte routine that followed the old text (called by `CMD`) moved to the end of that text, into unused bytes at the end of the BASIC part of the ROM.

## What does not work

Anything that bypasses the KERNAL and touches screen memory directly:

* `POKE 1024+x, ...` / `PEEK(1024+x)`, `POKE 55296+x` (colour RAM)
* custom character sets
* BASIC programs that switch on their own graphics in VIC bank 0

Games and demos that you load and start are not affected, because they set up the VIC chip themselves. For the odd BASIC program that pokes the screen, switch VICE back to the normal KERNAL or use a PRG version and reset.

## Memory map

| Use | 64×25 | 64×28 |
|---|---|---|
| text buffer (RAM under the BASIC ROM) | `$A000-$A63F` | `$A000-$A6FF` |
| helper routines, shift tables, unpacked font (RAM under the BASIC ROM) | `$A640-$ADCF` | `$A700-$AFCF` |
| colour matrix (RAM under the I/O area) | `$D000-$D3E7` | `$D000-$D3E7` |
| bitmap (RAM under the KERNAL ROM) | `$E000-$FF3F` | `$E000-$FF3F` |
| RAM copies of the CPU vectors | `$FFFA-$FFFF` | `$FFFA-$FFFF` |
| trampoline and glyph buffer | `$02A7-$02E1` | `$02A7-$02E1` |
| other variables | `$02E2-$02F6` | `$D9-$F1` (zero page) |
| line link table | `$D9-$F2` | `$02E2-$02FE` |
| PRG versions only: the driver | `$C000-$CC41` | `$C000-$CCAF` |

BASIC keeps its **38911 bytes free** in both variants. In the KERNAL versions `$C000-$CFFF` is free for your own machine code, and so is the cassette buffer at 828-1019.

The KERNAL zero-page locations keep their meaning: `$D3` cursor column, `$D6` row, `$C7` reverse, `$D4` quote mode, `$0286` colour, `$CC` cursor on/off. `POKE 204,0` still turns on the cursor during GET.

## How it works

* **Drawing.** The text lives in a 64-column buffer of screen codes. Each character is drawn into the bitmap from the font through shift tables, built in RAM at startup, that place it at any pixel offset. In 64×28 a 7-line row doesn't line up with the C64's 8-line cells, so a character is often split over two cells.
* **Running with the ROMs switched off.** Reading the bitmap (to merge a character into its 8-pixel byte, or to scroll) has to happen with the KERNAL ROM switched off. Those few routines are copied into RAM under the BASIC ROM. A trampoline at `$02A7` switches the ROMs off and on around them. An IRQ in that window goes through RAM vectors at `$FFFA` to a stub that switches the KERNAL back on, so the clock and keyboard keep running while the screen scrolls.
* **Where the code sits.** In the KERNAL versions the new editor takes the space of the old screen editor and the tape routines. 64×28 needs more room, so it also uses the tape messages, and its RAM routines are stored in five small pieces that are put back together at startup. The callers (CHRIN, CHROUT, PLOT, CINT, the IRQ and RUN/STOP+RESTORE) are pointed at the new code. Each tape branch now ends in `DEVICE NOT PRESENT`.
* **Font.**
  * Letters, digits and punctuation come from the public-domain X11 *misc-fixed* fonts, with a slashed zero. In 5×7 the `m` and `w` are wider.
  * The PETSCII graphics characters were drawn for the 5-pixel cell (see `font/preview.png` in each variant folder).
  * The font is stored packed in ROM and unpacked into RAM at startup: 64×25 uses 5 bytes per character, 64×28 a bitstream of 35 bits per character.

## Building from source

You need [ACME](https://sourceforge.net/projects/acme-crossass/) (`sudo apt install acme`), Python 3 with Pillow, and for the fonts the X11 fonts (`sudo apt install xfonts-base`).

```
./build.sh /path/to/kernal-901227-03.bin        # builds both variants and dist/k64patch.py + the IPS files
```

or one variant at a time:

```
64x25/build.sh /path/to/kernal-901227-03.bin    # 64x25/build/kernal-64.bin and 64col.prg
64x28/build.sh /path/to/kernal-901227-03.bin    # 64x28/build/...
python3 tools/mkpatch.py                         # dist/k64patch.py and the two IPS files
```

Layout of the package:

```
k64/
  build.sh              builds everything
  k64patch.py           ready-made patcher (both variants)
  kernal-64x25.ips      the same patches as IPS files
  kernal-64x28.ips
  64col25.prg           ready-made PRG versions
  64col28.prg
  64x25/                source of the 64x25 variant: build.sh, src/, font/
  64x28/                source of the 64x28 variant: build.sh, src/, font/
  tools/                patch generator
  screenshots/
```

Each variant folder has:

* `src/k64.a`: the editor; one source for the KERNAL and PRG versions (`-DPRG=0/1`)
* `src/layout.a`: where each piece goes in the KERNAL ROM
* `src/stub.a`: the BASIC loader for the PRG version
* `font/mkfont.py`: builds the font
* 64×28 only: `src/ramcode.a` (the routines that run in RAM with the ROMs switched off) and `src/const.a` (shared addresses and variables)
