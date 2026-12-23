// Checks resolve_levels.h. Run by test_resolve_levels.py.
#include "../../app/src/renut_engine/gpu/render/resolve_levels.h"

using renut::gpu::ResolveGetsGuestLevels;
static_assert(ResolveGetsGuestLevels(true, 0), "at 1x the host makes none: the terrain's level 1 needs its place");
static_assert(!ResolveGetsGuestLevels(true, 1), "above 1x the host's levels are there");
static_assert(ResolveGetsGuestLevels(false, 0) && ResolveGetsGuestLevels(false, 1), "host levels off");

int main() { return 0; }
