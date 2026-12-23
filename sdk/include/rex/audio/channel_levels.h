/**
 * @file        channel_levels.h
 * @brief       Peak and RMS per speaker of what the game submits (the diagnostic audio_levels_s)
 *
 * halowars-nx (2026-12-22): a channel stuck at full scale does not show in a muted run, nor in a stereo fold.
 */
#pragma once

#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <string>

namespace rex::audio {

class ChannelLevels {
 public:
  static constexpr uint32_t kChannels = 6;  // left, right, centre, LFE, left surround, right surround

  // One frame as the game submits it: big-endian floats, the channels one after the other.
  void Add(const uint32_t* frame, uint32_t channel_samples) {
    for (uint32_t c = 0; c < kChannels; ++c) {
      for (uint32_t i = 0; i < channel_samples; ++i) {
        const float v = std::bit_cast<float>(__builtin_bswap32(frame[c * channel_samples + i]));
        if (!std::isfinite(v) || std::fabs(v) > 8.0f) {
          ++channels_[c].wild;  // no mix comes near this; left out of the peak and the RMS
          continue;
        }
        channels_[c].peak = std::fmax(channels_[c].peak, std::fabs(v));
        channels_[c].squares += double(v) * v;
      }
    }
    samples_ += channel_samples;
  }

  uint64_t samples() const { return samples_; }
  float peak(uint32_t c) const { return channels_[c].peak; }
  uint64_t wild(uint32_t c) const { return channels_[c].wild; }
  double rms(uint32_t c) const {
    const uint64_t n = samples_ - channels_[c].wild;
    return n ? std::sqrt(channels_[c].squares / double(n)) : 0.0;
  }
  void Clear() { *this = ChannelLevels(); }

 private:
  struct Channel {
    float peak = 0.0f;
    double squares = 0.0;
    uint64_t wild = 0;
  };
  std::array<Channel, kChannels> channels_{};
  uint64_t samples_ = 0;
};

}  // namespace rex::audio
