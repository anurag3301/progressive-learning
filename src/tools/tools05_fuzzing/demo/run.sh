#!/bin/sh
# Reproduces every command shown in tools05. Run on a small VPS (Ubuntu 24.04,
# clang 18.1, 2 vCPU Xeon E5-2680 v4, 653 MB RAM). Fuzzer runs use -seed=1 so a
# re-run with the same binary takes the same path; timings and addresses vary.
# Stack frames inside libFuzzer itself (#2 and up) are filtered out with grep;
# -fdebug-prefix-map makes the source paths in reports relative.
r() { echo "\$ $*"; sh -c "$*" 2>&1; echo; }
rm -rf corpus corpus2 corpus3 nocmp crash*.bin min*.bin
r "clang --version | head -1"
r clang -g -O1 test_tlv.c tlv.c -o test_tlv
r ./test_tlv
r clang -g -O1 -fdebug-prefix-map=\$\(pwd\)=. -fsanitize=fuzzer,address fuzz_tlv.c tlv.c -o fuzz_tlv
r mkdir corpus
r "./fuzz_tlv -seed=1 -exact_artifact_path=crash1.bin corpus 2>&1 | grep -v -E '^ +#([2-9]|1[0-9]) '"
r xxd crash1.bin
r "./fuzz_tlv crash1.bin 2>&1 | grep -E 'ERROR|#0|#1|SUMMARY'"
r "./fuzz_tlv -minimize_crash=1 -runs=10000 -exact_artifact_path=min1.bin crash1.bin 2>&1 | grep CRASH_MIN"
r xxd min1.bin
r "ls corpus | wc -l"
r mkdir nocmp
r "./fuzz_tlv -seed=1 -use_cmp=0 -runs=2000000 nocmp 2>&1 | tail -2"
r clang -g -O1 -fdebug-prefix-map=\$\(pwd\)=. -DFIX2 -fsanitize=fuzzer,address fuzz_tlv.c tlv.c -o fuzz_tlv2
r mkdir corpus2
r "./fuzz_tlv2 -seed=1 -exact_artifact_path=crash2.bin corpus2 2>&1 | grep -E 'ERROR|READ of|in tlv_parse|in LLVMFuzzer|is located|SUMMARY|^0x|Test unit'"
r "./fuzz_tlv2 -minimize_crash=1 -runs=10000 -exact_artifact_path=min2.bin crash2.bin 2>&1 | grep CRASH_MIN | tail -2"
r xxd min2.bin
r clang -g -O1 -fdebug-prefix-map=\$\(pwd\)=. -DFIX1 -DFIX2 -fsanitize=fuzzer,address fuzz_tlv.c tlv.c -o fuzz_tlv3
r mkdir corpus3
r "./fuzz_tlv3 -seed=1 -max_total_time=10 corpus3 2>&1 | grep -E 'DONE|^Done'"
rm -rf fuzz_tlv fuzz_tlv2 fuzz_tlv3 test_tlv corpus corpus2 corpus3 nocmp crash*.bin min*.bin
