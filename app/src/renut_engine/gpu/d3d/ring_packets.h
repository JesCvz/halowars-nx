/**
 * @file    gpu/d3d/ring_packets.h
 *
 * halowars-nx: the shader constants a game's own code writes straight into the GPU's command stream, past the D3D
 * functions the renderer hooks. Halo Wars does so for its terrain, units and effects: SET_CONSTANT packets with the values
 * after the header, and LOAD_ALU_CONSTANT packets with the address to load them from.
 *
 * No dependencies, so tests/halowars/ring_packets_test.cpp can compile it alone.
 */
#pragma once

#include <cstddef>
#include <cstdint>

namespace renut::gpu::ring {

inline uint32_t LoadWord(const uint32_t *p) {
  const uint8_t *b = reinterpret_cast<const uint8_t *>(p);
  return uint32_t(b[0]) << 24 | uint32_t(b[1]) << 16 | uint32_t(b[2]) << 8 | b[3];
}

// The type field of both packets.
enum ConstantType : uint32_t { kFloat = 0, kFetch = 1, kBool = 2, kLoop = 3 };

struct ConstantWrite {
  uint32_t type;            // ConstantType, or another register block
  uint32_t offset;          // the first word, from the start of the type's constants
  uint32_t count;           // words
  const uint32_t *values;   // big-endian, in the stream; null: at 'address'
  uint32_t address;         // physical
};

// Calls f(const ConstantWrite &) for each constant packet of [p, end), in order. False when the words stop being whole
// packets (the rest is left alone).
template <typename F>
bool ForEachConstantWrite(const uint32_t *p, const uint32_t *end, F &&f) {
  while (p < end) {
    const uint32_t header = LoadWord(p++);
    const uint32_t type = header >> 30;
    if (type == 2 || !header)  // padding
      continue;
    const uint32_t count = type == 1 ? 2 : ((header >> 16) & 0x3FFF) + 1;
    if (count > size_t(end - p))
      return false;
    if (type == 3) {
      const uint32_t opcode = (header >> 8) & 0x7F;
      if (opcode == 0x2D && count > 1) {  // SET_CONSTANT
        const uint32_t where = LoadWord(p);
        f(ConstantWrite{(where >> 16) & 0xFF, where & 0x7FF, count - 1, p + 1, 0});
      } else if (opcode == 0x2F && count == 3) {  // LOAD_ALU_CONSTANT
        const uint32_t where = LoadWord(p + 1);
        f(ConstantWrite{(where >> 16) & 0xFF, where & 0x7FF, LoadWord(p + 2) & 0xFFF, nullptr, LoadWord(p) & 0x3FFFFFFF});
      }
    }
    p += count;
  }
  return true;
}

}  // namespace renut::gpu::ring
