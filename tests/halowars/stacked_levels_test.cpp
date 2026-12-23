// Checks where texture_layout.cpp looks for a texture's mip levels. Run by test_stacked_levels.py.
#include "../../app/src/renut_engine/gpu/render/texture_layout.cpp"

#include <cstdio>

using namespace renut::gpu;

static int failures = 0;
static void Check(const char *what, u32 got, u32 want) {
  if (got != want)
    ++failures, std::printf("%s: %X, not %X\n", what, got, want);
}

int main() {
  // A tiled DXT1 of 256x64 with 9 levels and a packed tail.
  TextureFetch plain;
  const u32 words[6] = {0x820000FE, 0x0FFA0052, 0x0007E0FF, 0x04A80D10, 0x00000E03, 0x1B3CCA00};
  for (int i = 0; i < 6; ++i)
    plain.dword[i] = words[i];
  TextureFetch sampled = plain, array = plain;
  sampled.SetSampledAsStacked();
  array.dword[1] |= 1u << 10;
  Check("sampled as stacked", sampled.Stacked(), 1);
  Check("level 2", GetTextureLevelLayout(plain, 2).offset, 0x2000);
  for (u32 level = 0; level < 9; ++level) {
    const TextureLevelLayout a = GetTextureLevelLayout(plain, level), b = GetTextureLevelLayout(sampled, level);
    Check("offset", b.offset, a.offset);
    Check("page", b.page, a.page);
    Check("tail x", b.tail_x_blocks, a.tail_x_blocks);
    Check("tail y", b.tail_y_blocks, a.tail_y_blocks);
  }
  u32 base, mips, sampled_base, sampled_mips;
  GetTextureDataSizes(plain, base, mips);
  GetTextureDataSizes(sampled, sampled_base, sampled_mips);
  Check("base bytes", sampled_base, base);
  Check("mip bytes", sampled_mips, mips);
  Check("a real array's level 2", GetTextureLevelLayout(array, 2).offset, 0x8000);
  // The game's own clamp policy bit (dword 1 bit 11) on an array changes nothing about where its levels are.
  TextureFetch clamped = array;
  clamped.dword[1] |= 1u << 11;
  Check("a clamped array's level 2", GetTextureLevelLayout(clamped, 2).offset, 0x8000);
  // The mark is in no field of the constant that the sampler or the layout reads.
  for (u32 axis = 0; axis < 3; ++axis)
    Check("clamp mode", u32(sampled.Address(axis)), u32(plain.Address(axis)));
  Check("pitch", sampled.PitchTexels(), plain.PitchTexels());
  Check("tiled", sampled.Tiled(), plain.Tiled());
  Check("dword 1 but for the stacked bit", sampled.dword[1], plain.dword[1] | 1u << 10);
  return failures != 0;
}
