#!/bin/sh
# Reproduces every command shown in arch09 (SIMD basics). Run on a small VPS (Ubuntu 24.04,
# gcc 13.3, 2 vCPU Xeon E5-2680 v4: SSE2 and AVX2, no AVX-512). Timings vary.
r() { printf '%s\n' "\$ $*"; sh -c "$*" 2>&1; echo; }

r "gcc --version | head -1"
r "grep -owE 'sse2|avx|avx2|fma|avx512f' /proc/cpuinfo | sort -u"

echo '--- 1. one loop, three ways'
r "gcc -O2 -fno-tree-vectorize -c kernels.c -o scalar.o"
r "objdump -d --no-show-raw-insn --disassemble=add scalar.o | grep '^ '"
r "gcc -O3 -c kernels.c -o sse.o"
r "objdump -d --no-show-raw-insn --disassemble=add sse.o | grep '^ '"
r "gcc -O3 -mavx2 -c kernels.c -o avx2.o"
r "objdump -d --no-show-raw-insn --disassemble=add avx2.o | grep '^ ' | head -17"

echo '--- 2. timing (ns per 1000 elements, measured on a small VPS)'
r "gcc -O2 -fno-tree-vectorize bench.c kernels.c -o b_scalar && ./b_scalar"
r "gcc -O2 bench.c kernels.c -o b_o2 && ./b_o2"
r "gcc -O3 bench.c kernels.c -o b_o3 && ./b_o3"
r "gcc -O3 -mavx2 bench.c kernels.c -o b_avx2 && ./b_avx2"

echo '--- 3. ask the compiler'
r "gcc -O2 -fopt-info-vec -c kernels.c -o /dev/null"
r "gcc -O3 -fopt-info-vec -c kernels.c -o /dev/null"
r "gcc -O3 -fopt-info-vec-missed -c kernels.c -o /dev/null 2>&1 | grep \"couldn't vectorize loop\" | sort -u"
r "clang --version | head -1"
r "clang -O2 -Rpass-analysis=loop-vectorize -c kernels.c -o /dev/null 2>&1 | grep -oE 'kernels.*(loop not vectorized: [^;.[]*)'"

echo '--- 4. float sums and the order of additions'
r "objdump -d --no-show-raw-insn --disassemble=sum_float sse.o | grep '^ ' | sed -n '10,24p'"
r "gcc -O3 order.c kernels.c -o order && ./order"
r "gcc -O3 -ffast-math order.c kernels.c -o order_fast && ./order_fast"
r "gcc -O3 -mavx2 -ffast-math bench.c kernels.c -o b_fast && ./b_fast | grep sum_float"

echo '--- 5. by hand, with intrinsics'
r "gcc -O2 -Wall hand.c -o hand && ./hand"
r "objdump -d --no-show-raw-insn --disassemble=sum_avx2 hand | grep -m1 -A4 'vaddps (%rax)'"

echo '--- 6. when memory is the limit (ns per 1000 elements)'
r "gcc -O2 -fno-tree-vectorize sizes.c kernels.c -o s_scalar && ./s_scalar"
r "gcc -O3 -mavx2 sizes.c kernels.c -o s_avx2 && ./s_avx2"

echo '--- 7. the right instructions for the right CPU'
r "gcc -O3 -mavx512f -mprefer-vector-width=512 bench.c kernels.c -o b_512"
r "./b_512; echo exit status \$?"
r "gcc -O3 clones.c -o clones && ./clones"
r "nm clones | grep scale"

rm -f scalar.o sse.o avx2.o b_scalar b_o2 b_o3 b_avx2 b_fast b_512 order order_fast hand s_scalar s_avx2 clones
