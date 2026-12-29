; Deck names on the rename screen (MEMEDIT.BIN). armips v0.11.0, run in the extracted disc tree after names.asm.
; The screen edits two-byte letters. A name of ASCII letters ("Deck 5", the default) is widened for it, and a name
; that comes back with nothing but letters, digits and spaces is stored as ASCII, which fits the narrow deck list.
; R3000: every load has one delay slot.
.psx
.open "BIN/MEMEDIT.BIN", 0x800c6690
.org 0x800ca9e0                    ; the deck's name into the edit buffer
    jal widen
.org 0x800caa14                    ; the edit buffer into the deck's name
    jal narrow
.close

.open "SLPS_015.75", 0x8000f800
.org 0x80011c00                    ; insert.DECK, above the string pool
.area 0x200
; a0 = source, a1 = destination, a2 = size without the NUL, as in the game's own copy at 0x800cb79c
widen:
    move t0, a0
    move t1, a1
    addu t2, a1, a2
w_char:
    lbu v0, 0(t0)
    sltu t3, t1, t2
    beqz v0, w_end
    nop
    beqz t3, w_end
    sltiu t3, v0, 0x80
    beqz t3, w_pair
    addiu t3, v0, -0x30            ; digits
    sltiu t3, t3, 10
    bnez t3, w_letter
    addiu v1, v0, 0x1f
    addiu t3, v0, -0x41            ; A-Z
    sltiu t3, t3, 26
    bnez t3, w_letter
    addiu v1, v0, 0x1f
    addiu t3, v0, -0x61            ; a-z
    sltiu t3, t3, 26
    bnez t3, w_letter
    addiu v1, v0, 0x20
    lbu t3, 1(t0)                  ; a space; the last one only pads the name to even length
    li v1, 0x40
    beqz t3, w_end
    nop
    j w_store
    li t4, 0x81
w_letter:
    li t4, 0x82
w_store:
    sb t4, 0(t1)
    sb v1, 1(t1)
    addiu t0, t0, 1
    j w_char
    addiu t1, t1, 2
w_pair:
    lbu v1, 1(t0)
    addiu t0, t0, 1
    j w_store
    move t4, v0
w_end:
    jr ra
    sb zero, 0(t1)

narrow:
    move t0, a0
    move t1, a1
n_char:
    lbu v0, 0(t0)
    li t4, 0x82
    beqz v0, n_end
    nop
    lbu v1, 1(t0)
    beq v0, t4, n_letter
    li t4, 0x81
    bne v0, t4, n_keep
    li t4, 0x40
    bne v1, t4, n_keep
    nop
    j n_store
    li t5, 0x20
n_letter:
    addiu t4, v1, -0x4f            ; digits
    sltiu t4, t4, 10
    bnez t4, n_store
    addiu t5, v1, -0x1f
    addiu t4, v1, -0x60            ; A-Z
    sltiu t4, t4, 26
    bnez t4, n_store
    addiu t5, v1, -0x1f
    addiu t4, v1, -0x81            ; a-z
    sltiu t4, t4, 26
    bnez t4, n_store
    addiu t5, v1, -0x20
n_keep:                            ; anything else: the name stays two-byte, copied by the game
    j 0x800cb79c
    nop
n_store:
    sb t5, 0(t1)
    addiu t0, t0, 2
    j n_char
    addiu t1, t1, 1
n_end:
    subu t4, t1, a1
    andi t4, t4, 1
    beqz t4, n_done
    li t5, 0x20
    sb t5, 0(t1)
    addiu t1, t1, 1
n_done:                            ; clear the rest, as the copied buffer would
    addu t2, a1, a2
    addiu t2, t2, -1               ; its last byte
n_clear:
    sltu t3, t1, t2
    sb zero, 0(t1)
    bnez t3, n_clear
    addiu t1, t1, 1
    jr ra
    nop
.endarea
.close
