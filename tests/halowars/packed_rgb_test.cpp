// Checks packed_rgb.h against the vertex fetches' reading of the same formats. Run by test_packed_rgb.py.
#include "../../app/src/renut_engine/gpu/render/packed_rgb.h"

#include <cstdio>

int main() {
  int failures = 0;
  const auto check = [&](uint32_t format, uint32_t red, uint32_t green, uint32_t blue) {
    uint32_t bits[4];
    renut::gpu::PackedRgbBits(format, bits);
    if (bits[0] != red || bits[1] != green || bits[2] != blue || bits[3] != 0 || red + green + blue != 32) {
      std::printf("format %u: %u %u %u %u\n", format, bits[0], bits[1], bits[2], bits[3]);
      ++failures;
    }
  };
  check(16, 11, 11, 10);  // 10_11_11, named from the high end
  check(55, 11, 11, 10);
  check(17, 10, 11, 11);  // 11_11_10
  check(56, 10, 11, 11);
  // A terrain normal straight up (0.5, 1, 0.5) in format 56 keeps its full green channel.
  const uint32_t up = 512u | 2047u << 10 | 1024u << 21;
  uint32_t bits[4];
  renut::gpu::PackedRgbBits(56, bits);
  if (((up >> bits[0]) & ((1u << bits[1]) - 1)) != 2047u) {
    std::printf("the up normal is not up\n");
    ++failures;
  }
  if (!failures)
    std::printf("packed rgb: ok\n");
  return failures != 0;
}
