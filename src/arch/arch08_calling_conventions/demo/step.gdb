set pagination off
set confirm off
set disassembly-flavor intel
set style enabled off
set debuginfod enabled off
break *main
run > /dev/null
echo --- step to the call instruction (opcode e8)\n
while *(unsigned char *)$pc != 0xe8
  stepi
end
x/2i $pc
printf "rdi=%ld rsi=%ld rdx=%ld\n", $rdi, $rsi, $rdx
printf "rsp=%p\n", $rsp
echo --- stepi: the call\n
stepi
x/i $pc
printf "rsp=%p\n", $rsp
x/a $rsp
echo --- stepi 3: endbr64, push rbp, mov rbp,rsp\n
stepi 3
x/i $pc
printf "rsp=%p rbp=%p\n", $rsp, $rbp
x/2a $rbp
echo --- step to the ret (opcode c3)\n
while *(unsigned char *)$pc != 0xc3
  stepi
end
x/i $pc
printf "rax=%ld rsp=%p\n", $rax, $rsp
x/a $rsp
echo --- stepi: the ret\n
stepi
x/i $pc
printf "rax=%ld rsp=%p\n", $rax, $rsp
kill
