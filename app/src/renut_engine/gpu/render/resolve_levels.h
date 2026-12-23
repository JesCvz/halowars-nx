#pragma once
// halowars-nx: whether a resolve destination gets its texture's own mip levels. A resolve into level 1 needs that level;
// without it the copy is lost. The host's own extra levels (made above 1x) take the same place, so it is one or the
// other: the setting that allows them is not enough, at 1x there are none. Halo Wars draws the ground of its far terrain
// chunks into level 1 and compresses it from there. Checked by tests/halowars/test_resolve_levels.py.
#include <cstdint>

namespace renut::gpu {

constexpr bool ResolveGetsGuestLevels(bool host_mips_on, uint32_t host_extra_levels) {
  return !host_mips_on || host_extra_levels == 0;
}

}  // namespace renut::gpu
