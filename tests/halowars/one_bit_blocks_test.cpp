// Checks one_bit_blocks.h against the game's own way to set a mask bit. Run by test_one_bit_blocks.py.
#include "../../app/src/renut_engine/gpu/render/one_bit_blocks.h"

#include <cstdio>
#include <cstring>

// 82628C68: bit (x, y) of a mask 'width' bits wide, in blocks of 16 by 4 bits kept as one big-endian 64-bit word each.
static void SetBit(uint8_t *mask, uint32_t width, uint32_t x, uint32_t y) {
  uint8_t *block = mask + ((width >> 4) * (y >> 2) + (x >> 4)) * 8;
  const uint32_t from_top = ((y & 3) * 16 + 15 - (x & 15)) & 63;
  block[from_top >> 3] |= uint8_t(0x80 >> (from_top & 7));
}

int main() {
  constexpr uint32_t kWidth = 32, kHeight = 4;  // two blocks
  int failures = 0;
  for (uint32_t y = 0; y < kHeight; ++y) {
    for (uint32_t x = 0; x < kWidth; ++x) {
      uint8_t mask[16] = {}, swapped[16], out[kWidth * kHeight], wanted[kWidth * kHeight] = {};
      SetBit(mask, kWidth, x, y);
      for (uint32_t i = 0; i < 16; ++i)
        swapped[i] = mask[i ^ 1];  // the fetch's 8in16 swap
      renut::gpu::DecodeOneBitBlocks(swapped, out, 2, kWidth);
      wanted[y * kWidth + x] = 255;  // texel x / 4, channel x % 4
      if (std::memcmp(out, wanted, sizeof(out)) != 0) {
        std::printf("bit %u, %u is in the wrong place\n", x, y);
        ++failures;
      }
    }
  }
  if (!failures)
    std::printf("one-bit blocks: ok\n");
  return failures != 0;
}
