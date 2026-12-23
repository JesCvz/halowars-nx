// Checks 2^x as the generated code computes it (vexptefp with vmx_expte_range) against the console's own table, over the
// range the game's sound engine uses and past both ends. Run by test_vexptefp_range.py.
#include <rex/ppc/estimates.h>
#include <rex/ppc/intrinsics.h>

#include <bit>
#include <cmath>
#include <cstdio>
#include <limits>

// What build_vexptefp (sdk/src/codegen/builders/vector.cpp) writes out: right only in [-126, 128).
static simde__m128 Polynomial(simde__m128 x) {
  simde__m128 n = simde_mm_round_ps(x, SIMDE_MM_FROUND_TO_NEG_INF | SIMDE_MM_FROUND_NO_EXC);
  simde__m128 f = simde_mm_sub_ps(x, n);
  simde__m128 p = simde_mm_set1_ps(1.8775767e-3f);
  for (float k : {8.9893397e-3f, 5.5826318e-2f, 2.4015361e-1f, 6.9315308e-1f, 1.0f})
    p = simde_mm_add_ps(simde_mm_mul_ps(p, f), simde_mm_set1_ps(k));
  simde__m128i bits = simde_mm_slli_epi32(simde_mm_add_epi32(simde_mm_cvttps_epi32(n), simde_mm_set1_epi32(127)), 23);
  return simde_mm_mul_ps(p, simde_mm_castsi128_ps(bits));
}

static int failures = 0;
static void Check(float x) {
  const simde__m128 v = simde_mm_set1_ps(x);
  float out[4];
  simde_mm_storeu_ps(out, rex::ppc::vmx_expte_range_ps(v, Polynomial(v)));
  const float console = std::bit_cast<float>(rex::ppc::hw_est::EstimatePow2(std::bit_cast<uint32_t>(x)));
  for (float got : out) {
    const bool same = std::isnan(console)   ? std::isnan(got)
                      : std::isinf(console) ? got == console
                                            : std::fabs(got - console) <= console / 128;  // the table is the coarser
    if (!same && ++failures <= 20)
      std::printf("2^%g: %g, not %g\n", x, got, console);
  }
}

int main() {
  // The gains measured in mission 1: 0 as decibels (-765) less 17.7 dB, times log2(10) / 20. It came out as -8.9e37.
  const simde__m128 silent = simde_mm_set1_ps((-764.6f - 17.7f) * 0.1660964f);
  if (!(simde_mm_cvtss_f32(Polynomial(silent)) < -1e30f))
    ++failures, std::printf("the polynomial alone no longer goes wrong: this test checks nothing\n");
  if (simde_mm_cvtss_f32(rex::ppc::vmx_expte_range_ps(silent, Polynomial(silent))) != 0.0f)
    ++failures, std::printf("a silent speaker's gain is not 0\n");
  for (float x = -300.0f; x < 300.0f; x += 0.0371f)
    Check(x);
  const float inf = std::numeric_limits<float>::infinity();
  for (float x : {-inf, -1e30f, -128.0f, -127.0f, -126.5f, -126.0f, -0.0f, 0.0f, 1.0f, 127.0f, 128.0f, 1e30f, inf,
                  std::numeric_limits<float>::quiet_NaN()})
    Check(x);
  return failures != 0;
}
