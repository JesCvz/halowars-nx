// Checks superseded_resolve.h. Run by test_superseded_resolve.py.
#include "../../app/src/renut_engine/gpu/render/superseded_resolve.h"

using renut::gpu::SupersededResolve;
static_assert(SupersededResolve(true, false, 220, 100), "memory taken by another header's resolve, unread for 120 frames");
static_assert(!SupersededResolve(true, false, 219, 100), "read too lately");
static_assert(!SupersededResolve(true, true, 100000, 100), "the memory's last resolve stays, however old");
static_assert(!SupersededResolve(false, false, 100000, 100), "a texture made from guest memory has rules of its own");
static_assert(!SupersededResolve(true, false, 5, 10), "a frame count behind the last use is no age");

int main() { return 0; }
