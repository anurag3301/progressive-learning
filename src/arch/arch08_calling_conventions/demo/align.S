# Calls show() with rsp aligned, or 8 bytes off.
    .intel_syntax noprefix
    .text
    .globl call_aligned, call_misaligned
call_aligned:
    sub  rsp, 8             # on entry rsp is 16n + 8; now a multiple of 16
    call show
    add  rsp, 8
    ret
call_misaligned:
    call show               # rsp is still 16n + 8: against the ABI
    ret
    .section .note.GNU-stack,"",@progbits
