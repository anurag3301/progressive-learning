# gen_features.py: writes features.h. With --sorted the order is fixed.
import sys

features = {"threads", "crc32", "dict", "stream", "stats"}      # a set of strings
order = sorted(features) if "--sorted" in sys.argv else features
print("static const char *const features[] = {")
for f in order:
    print(f'    "{f}",')
print("};")
print(f"enum {{ FEATURE_COUNT = {len(features)} }};")
