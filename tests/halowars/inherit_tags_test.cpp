// Checks inherit_tags.h. Run by test_inherit_tags.py.
#include "../../app/src/renut_engine/gpu/guest/inherit_tags.h"

using renut::gpu::InheritsNothing;
constexpr uint64_t kAll = ~uint64_t(0);
constexpr uint64_t kTerrain[5] = {kAll, kAll, kAll, kAll, kAll};
constexpr uint64_t kModels[5] = {0, 0, 0, 0, 0};
constexpr uint64_t kOneTag[5] = {kAll, kAll, kAll & ~(uint64_t(1) << 26), kAll, kAll};
static_assert(InheritsNothing(kTerrain), "every tag dirty at Begin: the buffer writes its whole state");
static_assert(!InheritsNothing(kModels), "every tag inherited: the viewport is the running tile's");
static_assert(!InheritsNothing(kOneTag), "one inherited tag still comes from the running device");

int main() { return 0; }
