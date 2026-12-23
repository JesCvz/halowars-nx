#pragma once
// halowars-nx: which channel a resolve keeps in an 8-bit, one-component texture. The game's Resolve (82207AD8) asks for a
// swapped copy when the texture's x swizzle is not X, as an alpha-only texture's is (x, y, z zero, w the value). With four
// channels that exchanges red and blue; with one it keeps alpha. Halo Wars' fog of war is drawn so, with red, green and
// blue zero: taken for red, the whole map read as visible. Checked by tests/halowars/test_resolve_channel.py.
#include <cstdint>

namespace renut::gpu {

constexpr bool ResolveKeepsAlpha(uint32_t guest_format, uint32_t swizzle) {
  constexpr uint32_t k_8 = 2;
  return guest_format == k_8 && (swizzle & 7) != 0;
}

}  // namespace renut::gpu
