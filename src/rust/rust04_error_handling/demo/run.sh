#!/bin/sh
# Reproduces every command shown in rust04. Run on a small VPS (Ubuntu 24.04,
# rustc 1.75, x86-64). Several runs fail on purpose; each prints its exit code.
rustc --version

echo '--- 1. Result values, sizes, unwrap'
rustc --edition 2021 basics.rs -o basics 2>&1
./basics; echo "exit code $?"

echo '--- 2. ignoring a Result'
rustc --edition 2021 mustuse.rs -o mustuse 2>&1 | head -8

echo '--- 3. the config parser'
rustc --edition 2021 config.rs -o config 2>&1
for f in good.conf nosuch.conf bad_port.conf bad_line.conf unknown.conf no_port.conf; do
    echo "\$ ./config $f"
    ./config $f; echo "exit code $?"
done
sed -i 's/^verbose = yes/verbose = true/' no_port.conf
echo '$ ./config no_port.conf      # after fixing verbose = true'
./config no_port.conf; echo "exit code $?"
sed -i 's/^verbose = true/verbose = yes/' no_port.conf

echo '--- 4. Box<dyn Error> and main returning Result'
rustc --edition 2021 dynerr.rs -o dynerr 2>&1
for f in good.conf nosuch.conf bad_port.conf; do
    echo "\$ ./dynerr $f"
    ./dynerr $f; echo "exit code $?"
done

echo '--- 5. context, anyhow style (hand-written imitation)'
rustc --edition 2021 context.rs -o context 2>&1
for f in nosuch.conf bad_port.conf; do
    echo "\$ ./context $f"
    ./context $f; echo "exit code $?"
done

rm -f basics mustuse config dynerr context
