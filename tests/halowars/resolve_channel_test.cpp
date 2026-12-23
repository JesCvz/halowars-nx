// Checks resolve_channel.h. Run by test_resolve_channel.py.
#include "../../app/src/renut_engine/gpu/render/resolve_channel.h"

using renut::gpu::ResolveKeepsAlpha;
constexpr uint32_t kZeroZeroZeroX = 4 | 4 << 3 | 4 << 6 | 0 << 9;  // alpha only
constexpr uint32_t kXZeroZeroOne = 0 | 4 << 3 | 4 << 6 | 5 << 9;   // red only
static_assert(ResolveKeepsAlpha(2, kZeroZeroZeroX), "the fog of war's maps");
static_assert(!ResolveKeepsAlpha(2, kXZeroZeroOne), "the same memory's red view");
static_assert(!ResolveKeepsAlpha(6, 2 | 1 << 3 | 0 << 6 | 3 << 9), "four channels: red and blue are exchanged instead");

int main() { return 0; }
