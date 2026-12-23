// Checks the per speaker levels the diagnostic audio_levels_s logs. Run by test_channel_levels.py.
#include <rex/audio/channel_levels.h>

#include <cstdio>
#include <limits>
#include <vector>

int main() {
  constexpr uint32_t kSamples = 256;
  std::vector<uint32_t> frame(kSamples * 6);
  const auto put = [&](uint32_t c, uint32_t i, float v) {
    frame[c * kSamples + i] = __builtin_bswap32(std::bit_cast<uint32_t>(v));
  };
  for (uint32_t i = 0; i < kSamples; ++i) {
    put(0, i, i & 1 ? 0.5f : -0.5f);
    put(2, i, i & 1 ? 2147483648.0f : -2147483648.0f);  // what the broken centre channel held
    put(5, i, i == 7 ? -0.75f : 0.0f);
  }
  put(3, 0, std::numeric_limits<float>::quiet_NaN());
  rex::audio::ChannelLevels levels;
  levels.Add(frame.data(), kSamples);
  levels.Add(frame.data(), kSamples);
  int failures = 0;
  const auto check = [&](const char* what, double got, double want) {
    if (std::fabs(got - want) > 1e-6)
      ++failures, std::printf("%s: %g, not %g\n", what, got, want);
  };
  check("samples", double(levels.samples()), 512);
  check("left peak", levels.peak(0), 0.5);
  check("left rms", levels.rms(0), 0.5);
  check("right", levels.peak(1), 0);
  check("centre wild", double(levels.wild(2)), 512);
  check("centre peak", levels.peak(2), 0);
  check("NaN is wild", double(levels.wild(3)), 2);
  check("right surround peak", levels.peak(5), 0.75);
  check("right surround rms", levels.rms(5), 0.75 / 16);
  levels.Clear();
  check("cleared", double(levels.samples()) + levels.peak(0) + double(levels.wild(2)), 0);
  return failures != 0;
}
