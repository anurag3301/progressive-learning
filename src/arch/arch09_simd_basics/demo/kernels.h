// kernels.h
#include <stdint.h>
void add(float *restrict a, const float *restrict b, const float *restrict c, int n);
void add1024(float *restrict a, const float *restrict b, const float *restrict c);
void add_u8(uint8_t *restrict a, const uint8_t *restrict b, const uint8_t *restrict c, int n);
void mul(float *a, const float *b, int n);
void clamp(float *a, int n, float hi);
void clamp_all(float *a, int n, float hi);
int sum_int(const int *a, int n);
float sum_float(const float *a, int n);
void prefix(float *a, int n);
int find(const int *a, int n, int x);
void apply(float *a, int n);
float other(float x);
