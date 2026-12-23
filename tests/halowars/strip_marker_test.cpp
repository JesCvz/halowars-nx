// Checks strip_marker.h. Run by test_strip_marker.py.
#include "../../app/src/renut_engine/gpu/render/strip_marker.h"

using renut::gpu::StripMarker;
constexpr uint32_t kCutOn = 0x00218000, kCutOff = 0x00018000;
static_assert(StripMarker(true, kCutOn, 0xFFFF) == 0xFFFF, "the foliage: 32-bit indices cut by 0xFFFF");
static_assert(StripMarker(true, kCutOn, 0xFFFFFFFF) == 0xFFFFFFFF, "the register can hold all ones");
static_assert(StripMarker(false, kCutOn, 0xFFFFFFFF) == 0xFFFF, "a 16-bit index has only the low half");
static_assert(StripMarker(true, kCutOff, 0xFFFF) == 0xFFFFFFFF, "cut off: as before");
static_assert(StripMarker(false, kCutOff, 0) == 0xFFFF, "cut off: as before");

int main() { return 0; }
