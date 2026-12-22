#pragma once
// halowars-nx: Halo Wars describes most of its temporary targets with a new texture header each time, so the texture kept
// for every header a resolve went through is never asked for again. On the console they all name the same memory, which
// holds the last resolve only. Checked by tests/halowars/test_superseded_resolve.py.
#include <cstdint>

namespace renut::gpu {

constexpr uint64_t kSupersededCheckFrames = 64;
constexpr uint64_t kSupersededIdleFrames = 120;  // well past the frames still in flight

// True: another resolve owns this destination's memory now and no draw read it lately, so it can go.
constexpr bool SupersededResolve(bool render_target, bool owns_page, uint64_t frame, uint64_t used_frame) {
  return render_target && !owns_page && frame >= used_frame && frame - used_frame >= kSupersededIdleFrames;
}

}  // namespace renut::gpu
