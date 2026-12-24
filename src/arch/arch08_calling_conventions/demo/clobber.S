# Two functions in assembly. Both use rbx; only the second one gives it back.
    .intel_syntax noprefix
    .text
    .globl bad_twice, good_twice
bad_twice:                  # long bad_twice(long x)
    mov  rbx, rdi           # rbx belongs to the caller: broken promise
    lea  rax, [rbx + rbx]
    ret
good_twice:
    push rbx                # save the caller's value
    mov  rbx, rdi
    lea  rax, [rbx + rbx]
    pop  rbx                # restore it
    ret
    .section .note.GNU-stack,"",@progbits
