// Checks ring_packets.h with streams built the way Halo Wars' own functions build them. Run by test_ring_packets.py.
#include "../../app/src/renut_engine/gpu/d3d/ring_packets.h"

#include <cstdio>
#include <vector>

using renut::gpu::ring::ConstantWrite;

static int failures = 0;
#define CHECK(x) \
  do { \
    if (!(x)) { \
      std::printf("line %d: %s\n", __LINE__, #x); \
      ++failures; \
    } \
  } while (0)

struct Stream {
  std::vector<uint32_t> words;
  void Add(uint32_t w) { words.push_back(__builtin_bswap32(w)); }
};

static bool Parse(const Stream &s, std::vector<ConstantWrite> &out) {
  out.clear();
  return renut::gpu::ring::ForEachConstantWrite(s.words.data(), s.words.data() + s.words.size(),
                                                [&](const ConstantWrite &w) { out.push_back(w); });
}

int main() {
  std::vector<ConstantWrite> got;

  // 82397BD0: three words of padding, then SET_CONSTANT for pixel registers 180 to 183.
  Stream inline_values;
  for (int i = 0; i < 3; ++i)
    inline_values.Add(0x80000000);
  inline_values.Add(0xC0000000 | 16 << 16 | 0x2D00);
  inline_values.Add((256 + 180) * 4);
  for (uint32_t i = 0; i < 16; ++i)
    inline_values.Add(0x3F800000 + i);
  CHECK(Parse(inline_values, got));
  CHECK(got.size() == 1);
  if (got.size() == 1) {
    CHECK(got[0].type == renut::gpu::ring::kFloat && got[0].offset == 436 * 4 && got[0].count == 16);
    CHECK(got[0].values && renut::gpu::ring::LoadWord(got[0].values + 15) == 0x3F80000F);
  }

  // 826885A0: one LOAD_ALU_CONSTANT per light (pixel registers from c0, 8 a light), after a packet of another
  // kind; the predicate bit of the header is set.
  Stream from_memory;
  from_memory.Add(0xC0004600);  // EVENT_WRITE
  from_memory.Add(15);
  for (uint32_t light = 0; light < 2; ++light) {
    from_memory.Add(0xC0022F01);
    from_memory.Add(0x1A50C080 + light * 128);
    from_memory.Add(1024 + light * 32);
    from_memory.Add(32);
  }
  CHECK(Parse(from_memory, got));
  CHECK(got.size() == 2);
  if (got.size() == 2) {
    CHECK(!got[1].values && got[1].address == 0x1A50C100 && got[1].offset == 1056 && got[1].count == 32);
    CHECK(got[1].type == renut::gpu::ring::kFloat);
  }

  // 82397C70: the 40 words of booleans and loop constants.
  Stream booleans;
  booleans.Add(0xC0000000 | 40 << 16 | 0x2D00);
  booleans.Add(0x20000);
  for (int i = 0; i < 40; ++i)
    booleans.Add(i);
  CHECK(Parse(booleans, got));
  CHECK(got.size() == 1 && got[0].type == renut::gpu::ring::kBool && got[0].offset == 0 && got[0].count == 40);

  // Register writes are passed over whole, even when a value looks like a header; a packet cut short ends the walk.
  Stream registers;
  registers.Add(1 << 16 | 0x2000);
  registers.Add(0xC0022F00);
  registers.Add(0xC0022F00);
  CHECK(Parse(registers, got) && got.empty());
  Stream cut;
  cut.Add(0xC0022F00);
  cut.Add(0x1000);
  CHECK(!Parse(cut, got) && got.empty());
  CHECK(Parse(Stream{}, got) && got.empty());

  if (!failures)
    std::printf("ring packets: ok\n");
  return failures != 0;
}
