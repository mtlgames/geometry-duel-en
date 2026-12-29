; Player-name substitution for dialogue records, replacing ADV.BIN 0x800c94f4(a0=name, a1=count, a2=code).
; armips v0.11.0, run after halfwidth.asm in the extracted disc tree.
; Names stay fullwidth in RAM and saves; they are drawn as ASCII. The renderer takes two bytes at a time, so a
; two-byte letter starts on an even column and each line is padded to even length. R3000: every load has one delay slot.
.psx
.open "BIN/ADV.BIN", 0x800c6690
.org 0x800c94f4
    j names
    nop
; The game calls the routine once for the hero (a0 = 0x800bf24c) and once for the navigator. One pass expands both,
; so a marker character inside a name stays text.
.org 0x800c9148
    nop
.org 0x800cc298                    ; the speaker tag's draw call: the navigator's tag is the stored name
    jal speaker
.close

.open "SLPS_015.75", 0x8000f800
; Inside the retired sdebug_testdialog, past the paired renderer and its font (ends below 0x80021e00).
.org 0x80021e00
.area 0x314
names:
    move t8, ra
    blez a1, done_all
    addiu sp, sp, -0x100           ; buffer: sp+0 .. sp+0xff
    li t0, 0x800e2668              ; first record's text
record:
    lbu v0, 0(t0)
    nop
    beqz v0, next_record
    move t1, sp                    ; dst
    move t2, t0                    ; src
    move t3, sp                    ; start of the current line
    move t7, zero                  ; source of the last byte, when it is a name letter drawn as ASCII
char:
    lbu v0, 0(t2)
    addiu t4, sp, 196              ; leaves room for a last pair, the pad and the NUL
    beqz v0, line_end
    li v1, 0x0d
    beq v0, v1, line_end
    sltu t4, t1, t4                ; room for more (also in the slot of the CR branch)
    beqz t4, truncated
    sltiu v1, v0, 0x81
    bnez v1, single
    nop
    lbu v1, 1(t2)
    sll t5, v0, 8
    addiu t2, t2, 2
    or t5, t5, v1
    li t4, 0x81a6                  ; hero marker
    beq t5, t4, expand
    move t6, a0
    li t4, 0x8194                  ; navigator marker
    beq t5, t4, expand
    addiu t6, a0, 0x1a             ; its name follows the hero's
    jal align
    nop
    sb v0, 0(t1)
    sb v1, 1(t1)
    move t7, zero
    j char
    addiu t1, t1, 2
single:
    sb v0, 0(t1)
    move t7, zero
    addiu t2, t2, 1
    j char
    addiu t1, t1, 1

expand:                            ; t6 = name
    lbu v0, 0(t6)
    addiu t4, sp, 196
    beqz v0, char
    sltu t4, t1, t4
    beqz t4, truncated
    li v1, 0x82
    beq v0, v1, fullwidth
    li v1, 0x81
    beq v0, v1, symbol
    sltiu v1, v0, 0x81
    bnez v1, name_single
    nop
name_pair:
    jal align
    nop
    lbu v1, 1(t6)
    sb v0, 0(t1)
    addiu t6, t6, 2
    sb v1, 1(t1)
    move t7, zero
    j expand
    addiu t1, t1, 2
name_single:
    sb v0, 0(t1)
    move t7, zero
    addiu t6, t6, 1
    j expand
    addiu t1, t1, 1
symbol:                            ; only the ideographic space becomes ASCII
    lbu v1, 1(t6)
    li t4, 0x40
    bne v1, t4, name_pair
    li t5, 0x20
    j ascii
    nop
fullwidth:                         ; 824f-8258 digits, 8260-8279 A-Z, 8281-829a a-z
    lbu v1, 1(t6)
    nop
    addiu t4, v1, -0x4f
    sltiu t4, t4, 10
    bnez t4, ascii
    addiu t5, v1, -0x1f
    addiu t4, v1, -0x60
    sltiu t4, t4, 26
    bnez t4, ascii
    addiu t5, v1, -0x1f
    addiu t4, v1, -0x81
    sltiu t4, t4, 26
    bnez t4, ascii
    addiu t5, v1, -0x20
    j name_pair
    nop
ascii:
    sb t5, 0(t1)
    move t7, t6
    addiu t6, t6, 2
    j expand
    addiu t1, t1, 1

truncated:
    move t2, t0
    j pad
    li v0, 0                       ; end the record here
line_end:
    nop
pad:                               ; v0 = 0 (NUL) or 0x0d; strip trailing spaces, then make the line even
    beq t1, t3, even
    nop
    lbu t4, -1(t1)
    li t5, 0x20
    bne t4, t5, parity
    nop
    j pad
    addiu t1, t1, -1
parity:
    subu t4, t1, t3
    andi t4, t4, 1
    beqz t4, even
    li t5, 0x20
    sb t5, 0(t1)
    addiu t1, t1, 1
even:
    beqz v0, finish
    subu t4, t1, t3                ; a line filling whole 42-letter rows already broke itself
    beqz t4, keep_break
    nop
full_rows:
    addiu t4, t4, -42
    beqz t4, skip_break
    nop
    bgtz t4, full_rows
    nop
keep_break:
    li t4, 0x0d
    li t5, 0x0a
    sb t4, 0(t1)
    sb t5, 1(t1)
    addiu t1, t1, 2
skip_break:
    move t7, zero
    addiu t2, t2, 2
    j char
    move t3, t1

finish:
    sb zero, 0(t1)
    move t1, sp
    move t2, t0
copy_back:
    lbu v0, 0(t1)
    addiu t1, t1, 1
    sb v0, 0(t2)
    bnez v0, copy_back
    addiu t2, t2, 1
next_record:
    addiu a1, a1, -1
    bgtz a1, record
    addiu t0, t0, 0x13a
done_all:
    jr t8
    addiu sp, sp, 0x100

; Before a two-byte letter: t1 = dst, t3 = line start, t7 as above. On an odd column the name letter just written
; goes back to fullwidth (two bytes); without one, a space. Clobbers t4 and t5.
align:
    subu t4, t1, t3
    andi t4, t4, 1
    beqz t4, aligned
    nop
    beqz t7, pad_space
    nop
    lbu t4, 0(t7)
    lbu t5, 1(t7)
    sb t4, -1(t1)
    sb t5, 0(t1)
    jr ra
    addiu t1, t1, 1
pad_space:
    li t5, 0x20
    sb t5, 0(t1)
    addiu t1, t1, 1
aligned:
    jr ra
    nop

.endarea

; The speaker tag, at the top of the string pool's part of the card-commentary block (insert.SPEAKER).
.org 0x80011e00
.area 0x200
; a0 = speaker name. Draw a copy with fullwidth letters and digits as ASCII; a1-a3 and the stack args pass through.
speaker:
    move t8, ra
    move t0, a0
    la a0, tag
    move t1, a0
    move t3, a0
    move t7, zero
sp_char:
    lbu t2, 0(t0)
    li v1, 0x82
    beqz t2, sp_end
    addiu t4, a0, 40
    sltu t4, t1, t4
    beqz t4, sp_end
    sltiu t4, t2, 0x81
    bnez t4, sp_single
    nop
    lbu t5, 1(t0)
    bne t2, v1, sp_pair
    nop
    addiu t4, t5, -0x4f            ; digits
    sltiu t4, t4, 10
    bnez t4, sp_ascii
    addiu t6, t5, -0x1f
    addiu t4, t5, -0x60            ; A-Z
    sltiu t4, t4, 26
    bnez t4, sp_ascii
    addiu t6, t5, -0x1f
    addiu t4, t5, -0x81            ; a-z
    sltiu t4, t4, 26
    bnez t4, sp_ascii
    addiu t6, t5, -0x20
sp_pair:
    jal align
    nop
    lbu t5, 1(t0)
    sb t2, 0(t1)
    sb t5, 1(t1)
    move t7, zero
    addiu t0, t0, 2
    j sp_char
    addiu t1, t1, 2
sp_ascii:
    sb t6, 0(t1)
    move t7, t0
    addiu t0, t0, 2
    j sp_char
    addiu t1, t1, 1
sp_single:
    sb t2, 0(t1)
    move t7, zero
    addiu t0, t0, 1
    j sp_char
    addiu t1, t1, 1
sp_end:
    subu t4, t1, a0
    andi t4, t4, 1
    beqz t4, sp_draw
    li t5, 0x20
    sb t5, 0(t1)
    addiu t1, t1, 1
sp_draw:
    sh zero, 0(t1)
    move ra, t8
    j 0x8001c0f0
    nop
.align 2
tag:
    .fill 44
.endarea
.close
