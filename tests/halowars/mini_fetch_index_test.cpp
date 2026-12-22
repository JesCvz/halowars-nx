// Checks mini_fetch_index.h with the destination swizzles Halo Wars' final composite uses. Run by test_mini_fetch_index.py.
#include "../../app/thirdparty/reblue-XenosRecomp/XenosRecomp/mini_fetch_index.h"

#include <cstdio>

int main() {
  int failures = 0;
  const auto check = [&](const char *what, bool got, bool wanted) {
    if (got != wanted) {
      std::printf("%s: %d\n", what, int(got));
      ++failures;
    }
  };
  check("all of r0 over the index r0.x", fetchWritesIndex(0, 0x688, 0, 0), true);
  check("all of r2, not the index's register", fetchWritesIndex(2, 0x688, 0, 0), false);
  check("r0.xy only, the index in r0.w", fetchWritesIndex(0, 0xFC8, 0, 3), false);
  check("r0.xy only, the index in r0.x", fetchWritesIndex(0, 0xFC8, 0, 0), true);
  check("r0.yzw only, the index in r0.x", fetchWritesIndex(0, 0x68F, 0, 0), false);
  if (!failures)
    std::printf("mini fetch index: ok\n");
  return failures != 0;
}
