#!/bin/sh
# build_repro.sh: the same source gives the same bytes.
set -e
export LC_ALL=C TZ=UTC                                        # sort order, time zone
export SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-1798416000}"   # not "now"
python3 gen_features.py --sorted > features.h                 # no set order
for f in $(find "$PWD" -name '*.c' | sort); do                # no directory order
    gcc -g -O2 -ffile-prefix-map="$PWD"=. -c "$f"             # no build path
done
gcc -g -o shrink $(find . -name '*.o' | sort)
tar --sort=name --mtime="@$SOURCE_DATE_EPOCH" --owner=0 --group=0 --numeric-owner \
    --mode=u=rwX,go=rX -cf - shrink | gzip -n > shrink.tar.gz
