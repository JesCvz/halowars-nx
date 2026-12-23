// Checks pixel_params.h. Run by test_pixel_params.py.
#include "../../app/thirdparty/reblue-XenosRecomp/XenosRecomp/pixel_params.h"

static_assert(HasPixelParams(0x10040100, 0), "the fog of war's map: only the hardware's enable");
static_assert(HasPixelParams(0x10000000, 0x4), "the point coordinate's bit alone, as before");
static_assert(HasPixelParams(0x10000000, 0x2), "the position's bit alone, as before");
static_assert(HasPixelParams(0x10000000, 0x100), "the register byte alone, as before");
static_assert(!HasPixelParams(0x10000100, 0), "neither");

int main() { return 0; }
