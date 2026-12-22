/**
 * @file    gpu/render/one_bit_blocks.h
 * @brief   halowars-nx: texture format 61 (DXT3A_AS_1_1_1_1), Halo Wars' one-bit terrain masks, as RGBA8.
 */
#pragma once

#include <cstddef>
#include <cstdint>

namespace renut::gpu {

// 'count' blocks of 4x4 texels, 8 bytes each, after the fetch's 8in16 swap: four little-endian rows of 16 bits, texel x in
// bits 4x to 4x + 3. Each of those bits is a channel of its own, 0 or 1: the lowest R, then G, B and A, the order the
// game's own writer (0x82628C68) and its shaders use (column 4x + c of the mask is bit 4x + c of the row).
inline void DecodeOneBitBlocks(const uint8_t *src, uint8_t *dst, uint32_t count, uint32_t dst_row_pitch) {
  for (uint32_t b = 0; b < count; ++b, src += 8) {
    for (uint32_t y = 0; y < 4; ++y) {
      const uint32_t row = uint32_t(src[y * 2]) | (uint32_t(src[y * 2 + 1]) << 8);
      uint8_t *out = dst + size_t(y) * dst_row_pitch + size_t(b) * 16;
      for (uint32_t i = 0; i < 16; ++i)
        out[i] = ((row >> i) & 1) ? 255 : 0;
    }
  }
}

}  // namespace renut::gpu
