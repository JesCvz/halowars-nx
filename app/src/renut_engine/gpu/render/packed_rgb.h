// halowars-nx: the component widths of the three-channel 32-bit texture formats, from bit 0 up.
//
// The Xenos names a packed format from its high end: 10_11_11 (16, 55) has red and green in 11 bits and blue in the top
// 10, and 11_11_10 (17, 56) has red in the low 10 bits. The vertex fetches read them so too (shader_common.h).
#pragma once

#include <cstdint>

namespace renut::gpu {

// 'format': 16 or 55 for 10_11_11, 17 or 56 for 11_11_10.
inline void PackedRgbBits(uint32_t format, uint32_t (&bits)[4]) {
  const bool red_first_10 = format == 17 || format == 56;
  bits[0] = red_first_10 ? 10 : 11;
  bits[1] = 11;
  bits[2] = red_first_10 ? 11 : 10;
  bits[3] = 0;
}

}  // namespace renut::gpu
