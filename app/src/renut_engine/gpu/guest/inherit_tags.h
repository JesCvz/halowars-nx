#pragma once
// halowars-nx: BeginCommandBuffer names the state a buffer inherits, and marks the rest dirty so that the buffer writes it.
// Halo Wars records on a device of its own in two ways: every tag inherited (the models, recorded once for the first tile
// and run in both) and none (the terrain, whole in itself). Checked by tests/halowars/test_inherit_tags.py.
#include <cstdint>

namespace renut::gpu {

// The device's dirty masks (m_Pending) right after Begin. True: the buffer holds its whole state, so a run of it takes
// nothing from the running device, not even a word that kept its value since Begin.
constexpr bool InheritsNothing(const uint64_t (&pending)[5]) {
  for (const uint64_t tags : pending)
    if (~tags != 0)
      return false;
  return true;
}

}  // namespace renut::gpu
