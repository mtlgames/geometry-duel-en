; English on the movies (CHIM/TUTO.STR and STAFF.STR), painted into each decoded 24-bit strip before its upload.
; armips v0.11.0, run in the extracted disc tree after tools/movie.py wrote movie.bin there.
; Code and data sit in the card-commentary block of the executable (docs/decisions.md D10). R3000: every load has
; one delay slot.
.psx

MOVIE_CODE equ 0x80012000
MOVIE_DATA equ 0x80012600
END_FRAME equ 0x800d70a8          ; last frame of the movie playing: 3523 the tutorial, 1933 the credits
LOAD_IMAGE equ 0x8004ef64
DCT_IN equ 0x80052470

.open "BIN/STFROL.BIN", 0x800c6690
.org 0x800c6e30                    ; strNextVlc, after StGetNext: a0 = sector header
    j grab
    nop
.org 0x800c6910                    ; main loop: the fetched frame goes to the MDEC
    jal submit
.org 0x800c6d40                    ; slice callback: LoadImage(rect, strip)
    jal strip
.close

.open "SLPS_015.75", 0x8000f800
.org MOVIE_CODE
.area MOVIE_DATA - MOVIE_CODE

grab:
    lw v1, 8(a0)                   ; the frame number, counted from 1
    la t0, MOVIE_DATA
    sw v1, 16(t0)
    j 0x800c6e38
    nop

submit:
    la t0, MOVIE_DATA
    lw t1, 16(t0)
    nop
    addiu t1, t1, -1
    j DCT_IN
    sw t1, 20(t0)

; a0 = RECT (x in halfwords), a1 = strip of 16 x 240 pixels, 3 bytes each
; s0 strip, s1 left edge in pixels, s2 data, s3 frame, s4 entry, s5 entries left, s6 colour, s7 font
strip:
    addiu sp, sp, -0x38
    sw ra, 0x34(sp)
    sw s7, 0x30(sp)
    sw s6, 0x2c(sp)
    sw s5, 0x28(sp)
    sw s4, 0x24(sp)
    sw s3, 0x20(sp)
    sw s2, 0x1c(sp)
    sw s1, 0x18(sp)
    sw s0, 0x14(sp)
    sw a1, 0x10(sp)
    sw a0, 0x0c(sp)
    lh t0, 0(a0)
    li t1, 3
    sll t0, t0, 1
    divu zero, t0, t1
    move s0, a1
    la s2, MOVIE_DATA
    lw s3, 20(s2)
    lw s7, 12(s2)
    lui t2, hi(END_FRAME)
    lw t2, lo(END_FRAME)(t2)
    mflo s1
    sltiu t2, t2, 2500
    bnez t2, credits
    nop

    lhu s5, 0(s2)
    lhu s4, 4(s2)
    nop
    addu s4, s4, s2
record:
    beqz s5, leave
    nop
    lhu t0, 0(s4)                  ; on
    lhu t1, 2(s4)                  ; off
    nop
    slt t2, s3, t0
    bnez t2, next_record
    slt t2, t1, s3
    bnez t2, next_record
    nop
    lbu t3, 11(s4)                 ; colour set
    lhu t4, 8(s2)
    lbu t5, 7(s4)                  ; kind
    sll t6, t3, 3
    sll t3, t3, 2
    addu t3, t3, t6                ; set * 12
    addu t3, t3, t4
    addu s6, t3, s2
    beqz t5, rect
    li t6, 1
    beq t5, t6, bitmap
    nop

    lhu a2, 8(s4)                  ; text: the string
    lhu a3, 4(s4)
    lbu t9, 6(s4)
    addu a2, a2, s2
    addiu s6, s6, 8                ; level 3
    jal text
    subu a3, a3, s1
    j next_record
    nop

rect:
    lhu t0, 4(s4)                  ; x
    lhu t1, 8(s4)                  ; width
    lbu t2, 6(s4)                  ; y
    lbu t3, 10(s4)                 ; height
    subu t0, t0, s1                ; left in the strip
    addu t1, t0, t1                ; right
    bgez t0, rect_left
    nop
    move t0, zero
rect_left:
    slti t4, t1, 17
    bnez t4, rect_right
    nop
    li t1, 16
rect_right:
    slt t4, t0, t1
    beqz t4, next_record
    addu t3, t2, t3                ; bottom
    slti t4, t3, 241
    bnez t4, rect_start
    nop
    li t3, 240
rect_start:
    lbu t5, 8(s6)
    lbu t6, 9(s6)
    lbu t7, 10(s6)
    sll t4, t2, 5
    sll t8, t2, 4
    addu t4, t4, t8                ; y * 48
    addu t4, t4, s0
    sll t8, t0, 1
    addu t8, t8, t0
    addu t4, t4, t8                ; first pixel
    subu t1, t1, t0                ; width in the strip
rect_row:
    move t8, t1
    move t9, t4
rect_pixel:
    sb t5, 0(t9)
    sb t6, 1(t9)
    sb t7, 2(t9)
    addiu t8, t8, -1
    bgtz t8, rect_pixel
    addiu t9, t9, 3
    addiu t2, t2, 1
    slt t8, t2, t3
    bnez t8, rect_row
    addiu t4, t4, 48
    j next_record
    nop

bitmap:
    lhu t0, 8(s4)
    lhu t1, 4(s4)                  ; x
    lbu t2, 6(s4)                  ; y
    addu t0, t0, s2                ; bitmap
    lbu t3, 0(t0)                  ; width
    lbu a0, 1(t0)                  ; height
    subu t1, t1, s1                ; left in the strip, may be negative
    addiu a1, t3, 3
    srl a1, a1, 2                  ; bytes a row
    addiu t0, t0, 2
    subu t4, zero, t1              ; first column inside the strip
    bgez t4, col_first
    nop
    move t4, zero
col_first:
    li t5, 16
    subu t5, t5, t1                ; past the last column inside the strip
    slt t6, t3, t5
    beqz t6, col_last
    nop
    move t5, t3
col_last:
    slt t6, t4, t5
    beqz t6, next_record
    addu a0, t2, a0                ; bottom
bit_row:
    sltiu t6, t2, 240
    beqz t6, next_record
    sll t7, t2, 5
    sll t8, t2, 4
    addu t7, t7, t8
    addu t7, t7, s0                ; this row of the strip
    move t8, t4                    ; column
bit_pixel:
    srl t6, t8, 2
    addu t6, t6, t0
    lbu t6, 0(t6)
    andi t9, t8, 3
    sll t9, t9, 1
    li a2, 6
    subu t9, a2, t9
    srlv t6, t6, t9
    andi t6, t6, 3
    beqz t6, bit_next
    addu a2, t1, t8                ; column in the strip
    addiu t6, t6, -1
    sll t6, t6, 2
    addu t6, t6, s6                ; this level's (R, G, B, alpha)
    sll a3, a2, 1
    addu a2, a2, a3
    addu a2, a2, t7                ; the pixel
    lbu a3, 3(t6)                  ; alpha
    li t9, 255
    beq a3, t9, opaque
    li v1, 3                       ; channels
blend:
    lbu t9, 0(a2)
    lbu v0, 0(t6)
    nop
    subu v0, v0, t9
    mult v0, a3
    mflo v0
    sra v0, v0, 8
    addu t9, t9, v0
    sb t9, 0(a2)
    addiu a2, a2, 1
    addiu v1, v1, -1
    bgtz v1, blend
    addiu t6, t6, 1
    j bit_next
    nop
opaque:
    lbu t9, 0(t6)
    lbu v0, 1(t6)
    lbu v1, 2(t6)
    sb t9, 0(a2)
    sb v0, 1(a2)
    sb v1, 2(a2)
bit_next:
    addiu t8, t8, 1
    slt t6, t8, t5
    bnez t6, bit_pixel
    nop
    addiu t2, t2, 1
    slt t6, t2, a0
    bnez t6, bit_row
    addu t0, t0, a1
next_record:
    addiu s5, s5, -1
    j record
    addiu s4, s4, 12

; the credits: black, then the lines of the scroll that are on screen
credits:
    move t0, s0
    addiu t1, s0, 11520
clear:
    sw zero, 0(t0)
    sw zero, 4(t0)
    sw zero, 8(t0)
    sw zero, 12(t0)
    addiu t0, t0, 16
    bne t0, t1, clear
    nop
    lhu s5, 2(s2)
    lhu s4, 6(s2)
    sll s3, s3, 1                  ; the scroll moves two rows a frame
    addu s4, s4, s2
    la s6, white
credit:
    beqz s5, leave
    nop
    lhu t9, 0(s4)                  ; row
    lhu a3, 2(s4)                  ; x
    lhu a2, 4(s4)                  ; string
    subu t9, t9, s3
    addiu t0, t9, 10
    sltiu t0, t0, 250              ; -10 <= row < 240
    beqz t0, next_credit
    addu a2, a2, s2
    jal text
    subu a3, a3, s1
next_credit:
    addiu s5, s5, -1
    j credit
    addiu s4, s4, 6

leave:
    lw a0, 0x0c(sp)
    lw a1, 0x10(sp)
    lw s0, 0x14(sp)
    lw s1, 0x18(sp)
    lw s2, 0x1c(sp)
    lw s3, 0x20(sp)
    lw s4, 0x24(sp)
    lw s5, 0x28(sp)
    lw s6, 0x2c(sp)
    lw s7, 0x30(sp)
    lw ra, 0x34(sp)
    j LOAD_IMAGE
    addiu sp, sp, 0x38

; a2 = string, a3 = x in the strip, t9 = y (may be above the screen); s6 = (R, G, B). Uses t0-t8, v0, v1.
text:
    lbu t0, 0(a2)
    addiu a2, a2, 1
    beqz t0, text_done
    addiu t1, a3, 5
    sltiu t1, t1, 21               ; -5 <= x < 16
    beqz t1, text_next
    addiu t0, t0, -32
    sll t0, t0, 4
    addu t0, t0, s7                ; glyph: 16 rows, 5 bits wide
    move t2, zero                  ; row
text_row:
    addu t3, t9, t2
    sltiu t4, t3, 240
    beqz t4, text_row_next
    addu t4, t0, t2
    lbu t4, 0(t4)
    sll t5, t3, 5
    sll t6, t3, 4
    addu t5, t5, t6
    addu t5, t5, s0                ; this row of the strip
    move t6, zero                  ; column
text_pixel:
    li t7, 16
    srlv t7, t7, t6
    and t7, t4, t7
    beqz t7, text_pixel_next
    addu t8, a3, t6
    sltiu t7, t8, 16
    beqz t7, text_pixel_next
    sll t7, t8, 1
    addu t7, t7, t8
    addu t7, t7, t5
    lbu t8, 0(s6)
    lbu v0, 1(s6)
    lbu v1, 2(s6)
    sb t8, 0(t7)
    sb v0, 1(t7)
    sb v1, 2(t7)
text_pixel_next:
    addiu t6, t6, 1
    slti t7, t6, 5
    bnez t7, text_pixel
    nop
text_row_next:
    addiu t2, t2, 1
    slti t4, t2, 11
    bnez t4, text_row
    nop
text_next:
    j text
    addiu a3, a3, 6
text_done:
    jr ra
    nop

white:
    .byte 255, 255, 255, 255
.endarea

.org MOVIE_DATA
.area 0x800178c0 - MOVIE_DATA
    .incbin "movie.bin"
.endarea
.close