#pragma once
// halowars-nx: the index that cuts a strip is a register of the console (VGT_MULTI_PRIM_IB_RESET_INDX), not the all-ones
// index of the buffer's format. Halo Wars' foliage has 32-bit indices cut by 0xFFFF: taken for a vertex, every cut drew
// long stray triangles. Checked by tests/halowars/test_strip_marker.py.
#include <cstdint>

namespace renut::gpu {

constexpr uint32_t kStripCutEnable = 1u << 21;  // of the mode control word (PA_SU_SC_MODE_CNTL)

// The guest index that cuts a strip. With the cut off, the all-ones index of the format, as before.
constexpr uint32_t StripMarker(bool is32, uint32_t mode_control, uint32_t reset_index) {
  const uint32_t all_ones = is32 ? 0xFFFFFFFFu : 0xFFFFu;
  return (mode_control & kStripCutEnable) ? reset_index & all_ones : all_ones;
}

}  // namespace renut::gpu
