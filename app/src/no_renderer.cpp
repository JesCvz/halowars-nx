// Halo Wars: the renderer's functions that the rest of the app calls, for a build without it (BANJO_RENUT_RENDERER=OFF,
// the reference build that runs the emulated Xbox graphics). Each gives the answer the callers already handle as "not
// known": no display timing (the frame limiter uses its timer), no frame statistics, no draws counted.

#include <cstdint>

#include "renut_engine/display_sync.h"
#include "renut_engine/gpu/banjo_renut_tuning.h"
#include "renut_engine/perf/frame_stats.h"

namespace banjo::display_sync {
void Start() {}
uint64_t NextRelease(uint64_t, uint64_t, uint64_t, bool* anchored) {
  *anchored = false;
  return 0;
}
void NoteRelease(uint64_t, bool) {}
bool QueueDrainOn() { return false; }
bool FramePacingOn() { return false; }
void WaitForFrameStart() {}
bool TakeHold() { return false; }
}  // namespace banjo::display_sync

namespace banjo::renut_gpu {
uint64_t g_ab_draws = 0;
bool MsaaPerMode() { return false; }
bool SmaaPerMode() { return false; }
}  // namespace banjo::renut_gpu

namespace renut::frame_stats {
Snapshot Get() { return {}; }
PacingSnapshot GetPacingSnapshot() { return {}; }
void OnGameThreadWait(double, int) {}
}  // namespace renut::frame_stats
