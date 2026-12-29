; armips v0.11.0. The working directory is a temporary extracted disc tree.
.psx
.open "SLPS_015.75", 0x8000f800
.org 0x8001c288
    j pair
    addiu v0, v1, 0x7ec0

; Retired sdebug_testdialog. No heap allocation or kanji glyph replacements.
.org 0x80021714
.area 0xa00
pair:
    addiu t0, v1, -0x2000
    sltiu t0, t0, 0x5f00
    bnez t0, latin
    andi v0, v0, 0xffff
    j 0x8001c290       ; original SJIS, NUL and CRLF dispatch
    nop
latin:
    srl t0, v1, 8
    andi t1, v1, 0xff
    addiu t1, t1, -32
    sltiu t2, t1, 95
    bnez t2, valid
    addiu t0, t0, -32
    move t1, zero
valid:
    la t2, font
    sll t0, t0, 4
    sll t1, t1, 4
    addu t0, t0, t2
    addu t1, t1, t2
    la s1, scratch
    move t2, s1
    addiu t3, t0, 11
row:
    lbu t4, 0(t0)
    lbu t5, 0(t1)
    sll t4, t4, 6
    or t4, t4, t5
    srl t5, t4, 3
    sll t4, t4, 5
    sb t5, 0(t2)
    sb t4, 1(t2)
    addiu t0, t0, 1
    addiu t1, t1, 1
    bne t0, t3, row
    addiu t2, t2, 2
    j 0x8001c63c       ; game's original expansion, CLUT and VRAM upload
    nop
scratch:
    .fill 22
.align 4
font:
    .incbin "latin.raw"
.endarea
.close
